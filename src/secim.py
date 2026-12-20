"""
Sigma · FET445 · ASHRAE — bireysel öznitelik seçiciler

Her üye bir yöntem kullanır (ölçütler belgesi §3):
- Ebrar  → filtre      : karşılıklı bilgi (mutual information) ile en iyi k öznitelik
- Sevde  → gömülü      : L1 cezalı doğrusal model (Lasso) katsayısı sıfır olmayan öznitelikler
- Şeyma  → sarmalayıcı : LightGBM ile özyinelemeli öznitelik eleme (RFE)

Seçiciler `src.protokol.boru_hatti` içindeki "secici" adımına girer; bu yüzden her ÇD katında
yalnızca o katın eğitim verisiyle (log ölçeğindeki hedefle) öğrenilir.
"""
from __future__ import annotations

import time
import warnings
from contextlib import contextmanager

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.base import clone
from sklearn.feature_selection import RFE, SelectFromModel, SelectKBest
from sklearn.metrics import mutual_info_score
from sklearn.linear_model import Lasso
from sklearn.model_selection import cross_validate

from src import protokol as P

MI_ORNEK = 300_000      # karşılıklı bilgi her katta en fazla bu kadar satırdan hesaplanır (hız için)
MI_KUTU = 20            # karşılıklı bilgi için öznitelik ve hedef en fazla 20 eşit frekanslı aralığa bölünür
RFE_ADIM = 5            # RFE her turda 5 öznitelik eler


# --------------------------------------------------------------------------------------
# Seçiciler
# --------------------------------------------------------------------------------------
def _kutula(v, n=MI_KUTU):
    """Değişkeni en fazla n eşit frekanslı aralığa böler; n'den az farklı değer varsa değerleri olduğu gibi kullanır."""
    u = np.unique(v)
    if u.size <= n:
        return np.searchsorted(u, v)
    kenarlar = np.unique(np.quantile(v, np.linspace(0, 1, n + 1)[1:-1]))
    return np.searchsorted(kenarlar, v, side="right")


def mi_ornekli(X, y):
    """Karşılıklı bilgiyi (nat) histogram yöntemiyle hesaplar: her öznitelik ve hedef eşit frekanslı aralıklara
    bölünür. Katın eğitim verisinden sabit tohumla çekilen bir alt örneklem kullanılır.

    Not: scikit-learn'ün kNN tabanlı `mutual_info_regression` tahmincisi denendi; hedefte çok sayıda tekrarlanan
    değer (sıfırlar, sabit okumalar) olduğu için tek-sıcak ve ikili sütunların hepsine hatalı biçimde 0 verdi.
    Histogram yöntemi tüm öznitelik türlerinde tutarlı ve hızlıdır."""
    rng = np.random.default_rng(P.SEED)
    idx = rng.choice(len(y), size=min(MI_ORNEK, len(y)), replace=False)
    Xs = np.asarray(X)[idx]
    yb = _kutula(np.asarray(y)[idx])
    return np.array([mutual_info_score(_kutula(Xs[:, j]), yb) for j in range(Xs.shape[1])])


def secici_filtre(k: int):
    return SelectKBest(score_func=mi_ornekli, k=k)


def secici_gomulu(alpha: float):
    return SelectFromModel(Lasso(alpha=alpha, max_iter=5000, random_state=P.SEED))


def _rfe_tahminci():
    return LGBMRegressor(n_estimators=100, num_leaves=63, learning_rate=0.1, importance_type="gain",
                         subsample=0.8, subsample_freq=1, n_jobs=-1, random_state=P.SEED, verbose=-1)


def secici_sarmalayici(k: int):
    return RFE(_rfe_tahminci(), n_features_to_select=k, step=RFE_ADIM)


# Sıralama fonksiyonları: yüksek puan = daha önemli öznitelik (ayar çalışmasında kullanılır)
def siralama_mi(X, y):
    return mi_ornekli(X, y)


def siralama_rfe(X, y):
    rfe = RFE(_rfe_tahminci(), n_features_to_select=RFE_ADIM, step=RFE_ADIM).fit(X, y)
    return -rfe.ranking_.astype(float)        # ranking_ 1 = en son elenen (en önemli)


# --------------------------------------------------------------------------------------
# Seçicinin ayarını belirleme (herkes aynı sonda modelini ve aynı katları kullanır)
# --------------------------------------------------------------------------------------
def sonda_modeli():
    """Seçicinin ayarını (k ya da alpha) belirlemek için herkesin kullandığı sabit, hızlı model."""
    return LGBMRegressor(n_estimators=200, num_leaves=127, learning_rate=0.1, min_child_samples=50,
                         subsample=0.8, subsample_freq=1, colsample_bytree=0.8, n_jobs=-1,
                         random_state=P.SEED, verbose=-1)


@contextmanager
def _sessiz():
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="X does not have valid feature names")
        warnings.filterwarnings("ignore", message="Objective did not converge")
        yield


def sirali_ayar_calismasi(X_train, y_train, ts_train, roller, siralama, k_degerleri):
    """Sıralamaya dayalı seçiciler (filtre, RFE) için: her katta ön işleme ve sıralama yalnızca o katın
    eğitim verisinden bir kez hesaplanır; ardından her k için en iyi k öznitelikle sonda modeli eğitilip
    doğrulanır. Döndürür: (k tablosu, katlara göre öznitelik puanları)."""
    folds = P.cv_katlari(ts_train)
    skor = {k: [] for k in k_degerleri}
    puanlar = []
    with _sessiz():
        for f, (tr, va) in enumerate(folds, 1):
            t0 = time.time()
            prep = P.on_isleme(roller).fit(X_train.iloc[tr])
            Xtr, Xva = prep.transform(X_train.iloc[tr]), prep.transform(X_train.iloc[va])
            ytr_log = np.log1p(y_train[tr])
            s = siralama(Xtr, ytr_log)
            puanlar.append(pd.Series(s, index=prep.get_feature_names_out()))
            order = np.argsort(-s, kind="stable")
            for k in k_degerleri:
                cols = order[:k]
                model = clone(sonda_modeli()).fit(Xtr[:, cols], ytr_log)
                pred = P._expm1_kirp(model.predict(Xva[:, cols]))
                skor[k].append(P.rmsle(y_train[va], pred))
            print(f"Kat {f}: sıralama ve {len(k_degerleri)} k değeri {time.time() - t0:.0f} sn")
    tablo = pd.DataFrame({"k": k_degerleri, "oznitelik_sayisi": k_degerleri,
                          "rmsle_cv_ort": [np.mean(skor[k]) for k in k_degerleri],
                          "rmsle_cv_ss": [np.std(skor[k]) for k in k_degerleri]})
    return tablo, pd.concat(puanlar, axis=1, keys=[f"kat_{i}" for i in range(1, len(folds) + 1)])


def ayar_calismasi(X_train, y_train, ts_train, roller, secici_uret, degerler, ad="alpha"):
    """Genel ayar çalışması (gömülü yöntemin alpha'sı gibi): her değer için seçici + sonda modeli aynı 3 katta.
    Döndürür: değer, ortalama öznitelik sayısı, RMSLE ÇD ortalama ± ss, süre."""
    folds = P.cv_katlari(ts_train)
    rows = []
    with _sessiz():
        for v in degerler:
            t0 = time.time()
            est = P.boru_hatti(sonda_modeli(), roller, secici_uret(v))
            cvr = cross_validate(est, X_train, y_train, cv=folds, scoring={"rmsle": P.SCORERS["rmsle"]},
                                 return_estimator=True, n_jobs=1, error_score="raise")
            n_feat = np.mean([len(P.secilen_oznitelikler(e)) for e in cvr["estimator"]])
            rows.append({ad: v, "oznitelik_sayisi": n_feat, "rmsle_cv_ort": -cvr["test_rmsle"].mean(),
                         "rmsle_cv_ss": cvr["test_rmsle"].std(), "sure_sn": time.time() - t0})
            print(f"{ad} = {v:<8} → {n_feat:5.1f} öznitelik · RMSLE ÇD {rows[-1]['rmsle_cv_ort']:.4f} ± "
                  f"{rows[-1]['rmsle_cv_ss']:.4f} · {rows[-1]['sure_sn']:.0f} sn")
    return pd.DataFrame(rows)


def en_iyi_deger(calisma: pd.DataFrame, ad="k"):
    """Tek-standart-hata kuralı: en düşük RMSLE'nin bir standart hata içinde kalan en az öznitelikli ayar."""
    best = calisma.loc[calisma["rmsle_cv_ort"].idxmin()]
    se = best["rmsle_cv_ss"] / np.sqrt(len(P.CV_FOLDS))
    adaylar = calisma[calisma["rmsle_cv_ort"] <= best["rmsle_cv_ort"] + se]
    return adaylar.sort_values(["oznitelik_sayisi", "rmsle_cv_ort"]).iloc[0][ad]


def referansla_karsilastir(sonuc: pd.DataFrame, referans: pd.DataFrame) -> pd.DataFrame:
    """Her model için RMSLE'nin tüm öznitelikli referansa göre değişimi (negatif = iyileşme)."""
    r = referans.set_index("model")
    s = sonuc.set_index("model")
    return pd.DataFrame({
        "öznitelik sayısı": s["oznitelik_sayisi"].astype(int),
        "RMSLE ÇD (referans)": r["rmsle_cv_ort"].round(3),
        "RMSLE ÇD (seçim)": s["rmsle_cv_ort"].round(3),
        "Δ ÇD": (s["rmsle_cv_ort"] - r["rmsle_cv_ort"]).round(3),
        "RMSLE test (referans)": r["rmsle_test"].round(3),
        "RMSLE test (seçim)": s["rmsle_test"].round(3),
        "Δ test": (s["rmsle_test"] - r["rmsle_test"]).round(3),
        "süre (referans, sn)": r["egitim_suresi_sn"].round(1),
        "süre (seçim, sn)": s["egitim_suresi_sn"].round(1),
    })
