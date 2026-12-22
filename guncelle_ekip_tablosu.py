from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

KAYNAKLAR = [
    ("Tüm öznitelikler", "sonuclar_tum_oznitelikler.csv"),
    ("Filtre (MI)", "sonuclar_ebrar_filtre.csv"),
    ("Gömülü (Lasso)", "sonuclar_sevde_gomulu.csv"),
    ("Sarmalayıcı (RFE)", "sonuclar_seyma_sarmalayici.csv"),
]

KOLONLAR = [
    "oznitelik_yontemi",
    "model",
    "oznitelik_sayisi",
    "rmsle_cv_ort",
    "rmsle_cv_ss",
    "rmsle_egitim",
    "rmsle_test",
    "mae_test",
    "rmse_test",
    "r2_test",
    "egitim_suresi_sn",
    "toplam_sure_sn",
]

tablolar = []
for yontem, dosya in KAYNAKLAR:
    tablo = pd.read_csv(REPORTS / dosya)
    tablo.insert(0, "oznitelik_yontemi", yontem)
    tablolar.append(tablo[KOLONLAR])

ekip = pd.concat(tablolar, ignore_index=True)
yuvarlama = {
    "rmsle_cv_ort": 4,
    "rmsle_cv_ss": 4,
    "rmsle_egitim": 4,
    "rmsle_test": 4,
    "mae_test": 2,
    "rmse_test": 2,
    "r2_test": 4,
    "egitim_suresi_sn": 2,
    "toplam_sure_sn": 2,
}
ekip = ekip.round(yuvarlama)
ekip.to_csv(REPORTS / "ekip_karsilastirma_tablosu.csv", index=False, encoding="utf-8-sig")
print(ekip.to_string(index=False))
