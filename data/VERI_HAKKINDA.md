# Veri seti

Kaynak: [ASHRAE – Great Energy Predictor III (Kaggle)](https://www.kaggle.com/competitions/ashrae-energy-prediction/data)

## Bu klasörde olanlar

| Dosya | Açıklama | Boyut |
|---|---|---|
| `processed/ashrae_ornek.parquet` | Tüm modellerin kullandığı veri: temizlenmiş, birleştirilmiş, bina × sayaç türüne göre %10 tabakalı örneklem (1.889.356 satır, 25 sütun; eğitim 1.373.223, test 516.133) | ≈ 24 MB |
| `processed/sutun_rolleri.json` | Sütunların rolleri (sayısal, kategorik, ikili, hedef) | < 1 KB |
| `raw/building_metadata.csv` | Ham bina bilgileri (Kaggle) | ≈ 0,05 MB |
| `raw/weather_train.csv` | Ham hava durumu verisi (Kaggle) | ≈ 7,5 MB |

`ashrae_ornek.parquet`, 1 numaralı notebook'un çıktısıdır. 2–7 numaralı notebook'lar doğrudan bu dosyayla çalışır; ham veriyi indirmeye gerek yoktur.

## Depoda olmayan dosya

`raw/train.csv` (≈ 680 MB, 20,2 milyon saatlik sayaç okuması), GitHub'ın dosya başına 100 MB sınırını aştığı için depoya konamamıştır. 1 numaralı notebook'u baştan çalıştırmak için Kaggle'da yarışma kurallarını kabul edip **Data → Download All** ile indirin ve `data/raw/` klasörüne koyun.
