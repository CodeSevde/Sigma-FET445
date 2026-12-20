"""
Sigma · FET445 · ASHRAE — ortak değerlendirme protokolü

Tüm ekip üyeleri bu modülü kullanır; böylece herkes aynı veriyi, aynı bölmeyi,
aynı çapraz doğrulama katlarını, aynı ön işlemeyi, aynı modelleri, aynı ayar
bütçesini ve aynı ölçütleri kullanır. Bireysel notebook'larda değişen tek şey
öznitelik seçicidir (`secici` parametresi).
"""
from __future__ import annotations

import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import LinAlgWarning
from scipy.stats import loguniform, randint, uniform
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import make_scorer, mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor
from lightgbm import LGBMRegressor

# --------------------------------------------------------------------------------------
# Sabitler
# --------------------------------------------------------------------------------------
SEED = 42
TEST_START = pd.Timestamp("2016-10-01")
N_ITER = 8                       # her model için rastgele aramada denenecek ayar sayısı (herkes için aynı)

# Zamana göre ileriye doğru genişleyen 3 kat: (eğitim bitişi, doğrulama bitişi) — bitişler hariç
CV_FOLDS = [
    ("2016-04-01", "2016-06-01"),   # Kat 1: Oca–Mar eğitim  → Nis–May doğrulama
    ("2016-06-01", "2016-08-01"),   # Kat 2: Oca–May eğitim  → Haz–Tem doğrulama
    ("2016-08-01", "2016-10-01"),   # Kat 3: Oca–Tem eğitim  → Ağu–Eyl doğrulama
]

METRIC_NAMES = {"rmsle": "RMSLE", "mae": "MAE (kWh)", "rmse": "RMSE (kWh)", "r2": "R² (log)"}
PRIMARY = "rmsle"


# --------------------------------------------------------------------------------------
# Proje kökü ve veri
# --------------------------------------------------------------------------------------
def proje_koku() -> Path:
    """Notebook hangi klasörden açılırsa açılsın proje kökünü (data/ klasörünün olduğu yer) bulur."""
    root = Path.cwd().resolve()
    while not (root / "data").exists() and root != root.parent:
        root = root.parent
    return root


def veriyi_yukle(root: Path | None = None):
    """01 notebook'unun ürettiği örneklemi ve sütun rollerini okur; eğitim ve test dönemlerini ayırır.

    Döndürür: X_train, y_train, ts_train, X_test, y_test, roller
    """
    root = root or proje_koku()
    df = pd.read_parquet(root / "data" / "processed" / "ashrae_ornek.parquet")
    roller = json.loads((root / "data" / "processed" / "sutun_rolleri.json").read_text(encoding="utf-8"))
    features = roller["kategorik"] + roller["sayisal"] + roller["ikili"]

    df = df.sort_values(["timestamp", "building_id", "meter"], ignore_index=True)   # zamana göre sıralı
    is_train = df["timestamp"] < TEST_START
    tr, te = df[is_train].reset_index(drop=True), df[~is_train].reset_index(drop=True)
    return (tr[features], tr[roller["hedef"]].to_numpy(), tr["timestamp"],
            te[features], te[roller["hedef"]].to_numpy(), roller)


def cv_katlari(ts_train: pd.Series):
    """CV_FOLDS tanımından (eğitim_indeksleri, doğrulama_indeksleri) listesi üretir."""
    ts = ts_train.to_numpy()
    folds = []
    for tr_end, va_end in CV_FOLDS:
        tr_idx = np.flatnonzero(ts < np.datetime64(tr_end))
        va_idx = np.flatnonzero((ts >= np.datetime64(tr_end)) & (ts < np.datetime64(va_end)))
        folds.append((tr_idx, va_idx))
    return folds


def kat_tablosu(ts_train: pd.Series) -> pd.DataFrame:
    rows = []
    for i, (tr_idx, va_idx) in enumerate(cv_katlari(ts_train), 1):
        rows.append({"kat": i,
                     "egitim": f"{ts_train.iloc[tr_idx].min():%d.%m} – {ts_train.iloc[tr_idx].max():%d.%m}",
                     "egitim_satiri": len(tr_idx),
                     "dogrulama": f"{ts_train.iloc[va_idx].min():%d.%m} – {ts_train.iloc[va_idx].max():%d.%m}",
                     "dogrulama_satiri": len(va_idx)})
    return pd.DataFrame(rows).set_index("kat")


# --------------------------------------------------------------------------------------
# Ölçütler (hepsi kWh ölçeğindeki gerçek değer ve tahmin üzerinden)
# --------------------------------------------------------------------------------------
def rmsle(y, p):
    return float(np.sqrt(np.mean((np.log1p(p) - np.log1p(y)) ** 2)))


def mae(y, p):
    return float(mean_absolute_error(y, p))


def rmse(y, p):
    return float(np.sqrt(mean_squared_error(y, p)))


def r2_log(y, p):
    return float(r2_score(np.log1p(y), np.log1p(p)))


METRIC_FUNCS = {"rmsle": rmsle, "mae": mae, "rmse": rmse, "r2": r2_log}
SCORERS = {"rmsle": make_scorer(rmsle, greater_is_better=False),
           "mae": make_scorer(mae, greater_is_better=False),
           "rmse": make_scorer(rmse, greater_is_better=False),
           "r2": make_scorer(r2_log)}


# Hedef dönüşümü: model log(1 + y) üzerinde öğrenir, tahminler kWh'e geri çevrilir ve 0'ın altı kırpılır
def _log1p(y):
    return np.log1p(y)


def _expm1_kirp(z):
    return np.expm1(np.clip(z, 0, None))


# --------------------------------------------------------------------------------------
# Ön işleme: veriden öğrenilen her şey burada, her katta yalnızca o katın eğitim verisiyle
# --------------------------------------------------------------------------------------
def on_isleme(roller) -> ColumnTransformer:
    sayisal = Pipeline([("doldur", SimpleImputer(strategy="median")), ("olcekle", StandardScaler())])
    kategorik = OneHotEncoder(handle_unknown="ignore", sparse_output=False, dtype=np.float32)
    return ColumnTransformer(
        [("sayisal", sayisal, roller["sayisal"]),
         ("kategorik", kategorik, roller["kategorik"]),
         ("ikili", "passthrough", roller["ikili"])],
        verbose_feature_names_out=False)


# --------------------------------------------------------------------------------------
# Modeller: kukla → 2 temel → 2 topluluk; arama aralıkları herkes için aynı
# --------------------------------------------------------------------------------------
def modeller():
    return {
        "Kukla (ortalama)": (DummyRegressor(strategy="mean"), {}),
        "Ridge": (Ridge(), {"alpha": loguniform(1e-2, 1e4)}),
        "Regresyon ağacı": (DecisionTreeRegressor(random_state=SEED),
                            {"max_depth": randint(6, 31), "min_samples_leaf": randint(20, 501)}),
        "Random Forest": (RandomForestRegressor(n_estimators=60, max_samples=0.1, n_jobs=-1, random_state=SEED),
                          {"max_depth": randint(10, 31), "min_samples_leaf": randint(5, 101),
                           "max_features": uniform(0.3, 0.5)}),
        "LightGBM": (LGBMRegressor(n_estimators=200, subsample=0.8, subsample_freq=1, n_jobs=-1,
                                   random_state=SEED, verbose=-1),
                     {"num_leaves": randint(31, 128), "learning_rate": loguniform(0.05, 0.3),
                      "min_child_samples": randint(20, 201), "colsample_bytree": uniform(0.5, 0.5)}),
    }


def boru_hatti(model, roller, secici="passthrough", bellek=None) -> TransformedTargetRegressor:
    """ön işleme → öznitelik seçici → model; hedef log(1 + y) dönüşümüyle."""
    pipe = Pipeline([("on_isleme", on_isleme(roller)), ("secici", secici), ("model", model)], memory=bellek)
    return TransformedTargetRegressor(regressor=pipe, func=_log1p, inverse_func=_expm1_kirp, check_inverse=False)


def secilen_oznitelikler(fitted: TransformedTargetRegressor) -> list[str]:
    pipe = fitted.regressor_
    names = np.asarray(pipe.named_steps["on_isleme"].get_feature_names_out())
    sec = pipe.named_steps["secici"]
    if sec == "passthrough" or sec is None:
        return names.tolist()
    if hasattr(sec, "get_support"):
        return names[sec.get_support()].tolist()
    if hasattr(sec, "get_feature_names_out"):
        return list(sec.get_feature_names_out(names))
    return names.tolist()


# --------------------------------------------------------------------------------------
# Değerlendirme
# --------------------------------------------------------------------------------------
def degerlendir(X_train, y_train, ts_train, X_test, y_test, roller, secici="passthrough",
                kume_adi="Tüm öznitelikler", sadece=None, bellek=None, n_iter=N_ITER, ayrinti=True):
    """Her model için: aynı katlarda rastgele ayar araması (birincil ölçüt RMSLE), en iyi ayarların
    ÇD ortalama ± ss skorları, tüm eğitim döneminde yeniden eğitim, bu modelin eğitim verisindeki
    (örneklem içi) skoru — aşırı öğrenme farkı için — ve test kümesinde tek değerlendirme.
    Sonuç tablosu ve eğitilmiş modelleri döndürür."""
    folds = cv_katlari(ts_train)
    rows, fitted = [], {}
    for name, (model, space) in modeller().items():
        if sadece and name not in sadece:
            continue
        t0 = time.time()
        est = boru_hatti(model, roller, secici, bellek)
        space = {f"regressor__model__{k}": v for k, v in space.items()}
        common = dict(scoring=SCORERS, refit=PRIMARY, cv=folds, n_jobs=1, error_score="raise")
        search = (RandomizedSearchCV(est, space, n_iter=n_iter, random_state=SEED, **common) if space
                  else GridSearchCV(est, [{}], **common))
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="X does not have valid feature names")
            warnings.filterwarnings("ignore", category=LinAlgWarning)   # one-hot sütunlarının doğrusal bağımlılığı; Ridge cezası bunu çözer
            search.fit(X_train, y_train)
            pred = search.best_estimator_.predict(X_test)
            pred_tr = search.best_estimator_.predict(X_train)
        cvr, i = search.cv_results_, search.best_index_
        row = {"model": name, "oznitelik_kumesi": kume_adi,
               "oznitelik_sayisi": len(secilen_oznitelikler(search.best_estimator_))}
        for k in METRIC_FUNCS:
            sign = -1 if k != "r2" else 1
            row[f"{k}_cv_ort"] = sign * cvr[f"mean_test_{k}"][i]
            row[f"{k}_cv_ss"] = cvr[f"std_test_{k}"][i]
            row[f"{k}_egitim"] = METRIC_FUNCS[k](y_train, pred_tr)
            row[f"{k}_test"] = METRIC_FUNCS[k](y_test, pred)
        row["egitim_suresi_sn"] = search.refit_time_
        row["toplam_sure_sn"] = time.time() - t0
        row["en_iyi_ayarlar"] = json.dumps({k.split("__")[-1]: (round(float(v), 4) if isinstance(v, float) else int(v))
                                            for k, v in search.best_params_.items()})
        rows.append(row)
        fitted[name] = search.best_estimator_
        if ayrinti:
            print(f"{name:18s} RMSLE ÇD {row['rmsle_cv_ort']:.3f} ± {row['rmsle_cv_ss']:.3f} · "
                  f"test {row['rmsle_test']:.3f} · {row['oznitelik_sayisi']} öznitelik · {row['toplam_sure_sn']:.0f} sn")
    return pd.DataFrame(rows), fitted


def karsilastirma_tablosu(sonuc: pd.DataFrame) -> pd.DataFrame:
    """Kriterlerin istediği tablo: ÇD ortalama ± ss, test skoru, eğitim süresi; her ölçütte en iyi ★ ile işaretli."""
    out = pd.DataFrame({"Model": sonuc["model"],
                        "Öznitelik kümesi": sonuc["oznitelik_kumesi"] + " (" + sonuc["oznitelik_sayisi"].astype(str) + ")"})
    for k, label in METRIC_NAMES.items():
        best_cv = sonuc[f"{k}_cv_ort"].max() if k == "r2" else sonuc[f"{k}_cv_ort"].min()
        best_te = sonuc[f"{k}_test"].max() if k == "r2" else sonuc[f"{k}_test"].min()
        fmt = "{:.3f}" if k in ("rmsle", "r2") else "{:.1f}"
        out[f"{label} ÇD"] = [(fmt + " ± " + fmt).format(m, s) + (" ★" if m == best_cv else "")
                             for m, s in zip(sonuc[f"{k}_cv_ort"], sonuc[f"{k}_cv_ss"])]
        out[f"{label} test"] = [fmt.format(v) + (" ★" if v == best_te else "") for v in sonuc[f"{k}_test"]]
    out["RMSLE eğitim–ÇD farkı"] = (sonuc["rmsle_cv_ort"] - sonuc["rmsle_egitim"]).round(3).to_numpy()
    out["Eğitim süresi (sn)"] = sonuc["egitim_suresi_sn"].round(1).to_numpy()
    return out.set_index("Model")
