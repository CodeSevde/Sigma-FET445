# Sigma · FET445 Veri Madenciliği · ASHRAE – Binaların Enerji Tüketimi Tahmini

**Ekip Sigma:** Ebrar Çapar (23040301113) · Sevde Nur Yıldız (23040301100) · Şeyma Nur Aydın (23040301070)

Bir binanın saatlik enerji tüketimini (`meter_reading`, kWh) bina özellikleri, sayaç türü, zaman ve hava koşullarından tahmin eden bir **regresyon** projesi. Veri seti: [ASHRAE – Great Energy Predictor III (Kaggle)](https://www.kaggle.com/competitions/ashrae-energy-prediction/data).

Tüm üyeler aynı veri temeli, aynı bölme, aynı çapraz doğrulama katları, aynı 5 model (kukla, Ridge, regresyon ağacı, Random Forest, LightGBM) ve aynı ölçütleri kullanır; üyeler arasındaki tek fark **öznitelik seçim yöntemidir**:

| Üye | Öznitelik seçim yöntemi | Notebook |
|---|---|---|
| Ebrar Çapar | Filtre — karşılıklı bilgi (mutual information) | `EbrarCapar_23040301113_Sigma_FET445_4.ipynb` |
| Sevde Nur Yıldız | Gömülü — L1 cezalı doğrusal model (Lasso) | `SevdeNurYildiz_23040301100_Sigma_FET445_5.ipynb` |
| Şeyma Nur Aydın | Sarmalayıcı — LightGBM ile özyinelemeli öznitelik eleme (RFE) | `SeymaNurAydin_23040301070_Sigma_FET445_6.ipynb` |

## Teslimler

| Teslim | Dosya / bağlantı |
|---|---|
| Proje raporu (PDF) | `Sigma_FET445_ProjectReport.pdf` (üyelerin kendi adlarıyla kopyaları: `<ÖğrenciAdı>_<ÖğrenciNo>_Sigma_FET445_ProjectReport.pdf`) |
| PowerPoint sunumu | `EbrarCapar_23040301113_Sigma_FET445_Presentation.pptx` |
| Sunum videosu (MP4) | `EbrarCapar_23040301113_Sigma_FET445_Presentation.mp4` |
| Sunum videosu (YouTube) | https://youtu.be/1m44vkpTqDM |
| Kullanılan veri seti | `data/` (ayrıntılar: `data/VERI_HAKKINDA.md`) |
| Kodlar | `notebooks/` (7 notebook), `src/` (ortak modüller), `scripts/` |

## Kurulum

Python 3.11 veya üstü gerekir.

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt        # Windows
.venv/bin/python -m pip install -r requirements.txt            # macOS / Linux
```

## Veri

Kaynak: [ASHRAE – Great Energy Predictor III (Kaggle)](https://www.kaggle.com/competitions/ashrae-energy-prediction/data).

Depoda modellerin kullandığı veri vardır: `data/processed/ashrae_ornek.parquet` (temizlenmiş, bina × sayaç türüne göre tabakalı %10 örneklem, 1.889.356 satır) ve küçük ham tablolar (`data/raw/building_metadata.csv`, `data/raw/weather_train.csv`). 2–7 numaralı notebook'lar doğrudan bu örneklemle çalışır.

`train.csv` (≈ 680 MB) GitHub'ın 100 MB'lık dosya sınırını aştığı için depoda yoktur. 1 numaralı notebook'u baştan çalıştırmak için Kaggle'da yarışma kurallarını kabul edip **Data → Download All** ile indirin ve dosyaları `data/raw/` klasörüne koyun:

```
data/raw/train.csv
data/raw/building_metadata.csv
data/raw/weather_train.csv
```

## Çalıştırma sırası

Notebook adları yönergedeki kurala uyar: `<ÖğrenciAdı>_<ÖğrenciNo>_Sigma_FET445_<sıra>.ipynb`; ad, notebook'u yazan üyeninkidir, sondaki numara çalıştırma sırasıdır.

Notebook'lar `notebooks/` klasöründedir ve bu sırayla, baştan sona çalıştırılmalıdır:

| # | Notebook | Ne yapar | Süre* |
|---|---|---|---|
| 1 | `EbrarCapar_23040301113_Sigma_FET445_1.ipynb` | Temizlik (yalnızca eğitim dönemi), tabakalı %10 örneklem, hava durumu saat kayması düzeltmesi, öznitelik türetme | 1–2 dk |
| 2 | `SevdeNurYildiz_23040301100_Sigma_FET445_2.ipynb` | Keşifsel veri analizi, grafikler ve veri sözlüğü | 1–5 dk |
| 3 | `SeymaNurAydin_23040301070_Sigma_FET445_3.ipynb` | Bölme ve ÇD katları, ölçütler, tüm özniteliklerle 5 modelin referans sonuçları | 10–20 dk |
| 4 | `EbrarCapar_23040301113_Sigma_FET445_4.ipynb` | Filtre yöntemiyle seçim + 5 model | 15–30 dk |
| 5 | `SevdeNurYildiz_23040301100_Sigma_FET445_5.ipynb` | Gömülü yöntemle seçim + 5 model | 15–30 dk |
| 6 | `SeymaNurAydin_23040301070_Sigma_FET445_6.ipynb` | Sarmalayıcı yöntemle seçim + 5 model | 15–30 dk |
| 7 | `SeymaNurAydin_23040301070_Sigma_FET445_7.ipynb` | En iyi modelin öznitelik önemleri, gerçek test hata analizi ve grafikler | 5–15 dk |

\* Süreler bilgisayarın çekirdek sayısına göre değişir. `04`–`06` birbirinden bağımsızdır, herhangi bir sırayla çalıştırılabilir.

## Klasör yapısı

```
data/raw/          Kaggle'dan indirilen ham veri (train.csv boyutu nedeniyle depoda yok)
data/processed/    01'in ürettiği örneklem ve sütun rolleri (depoda var; 01 ile yeniden üretilebilir)
notebooks/         01–07: veri hazırlama, EDA, ortak protokol, bireysel seçimler ve en iyi model analizi
src/protokol.py    ortak protokol: veri yükleme, bölme, ÇD katları, ön işleme, modeller, ölçütler, değerlendirme
src/secim.py       üç öznitelik seçici ve seçici ayar çalışması
reports/           temizlik özeti, saat kaymaları, ÇD katları, tüm sonuç tabloları (CSV)
```

## Yeniden üretilebilirlik

- Tüm rastgele işlemler sabit tohumla (`42`) yapılır.
- Bölme kuralı ve ÇD katları `reports/cv_katlari.json` dosyasında saklanır: 1 Ocak – 30 Eylül 2016 eğitim, 1 Ekim – 31 Aralık 2016 test; eğitim içinde zamana göre ileriye doğru genişleyen 3 kat.
- Notebook'lar yalnızca göreli veri yolları kullanır; proje kökünü kendileri bulur.
