# Ekip Karşılaştırması, En İyi Model Analizi ve Sonuç

**Hazırlayan:** Şeyma Nur Aydın (23040301070)  
**Ekip:** Sigma  
**Proje:** ASHRAE - Binaların Saatlik Enerji Tüketimi Tahmini

## 1. Karşılaştırma yaklaşımı

Ekip üyelerinin kullandığı öznitelik seçme yöntemlerinin adil biçimde karşılaştırılabilmesi için veri örneklemi, eğitim-test dönemleri, üç zaman serisi çapraz doğrulama katı, ön işleme hattı, model aileleri, hiperparametre arama bütçesi ve değerlendirme ölçütleri sabit tutulmuştur. Üyeler arasında değişen tek unsur öznitelik seçme yöntemidir. Ebrar Çapar karşılıklı bilgiye dayalı filtre yöntemini, Sevde Nur Yıldız Lasso tabanlı gömülü yöntemi, Şeyma Nur Aydın ise LightGBM tabanlı RFE sarmalayıcı yöntemini uygulamıştır. Referans olarak öznitelik seçimi yapılmadan kullanılan 55 öznitelikli sonuçlar da karşılaştırmaya eklenmiştir.

Birincil değerlendirme ölçütü RMSLE'dir. Bunun yanında MAE, RMSE, R², çapraz doğrulama standart sapması, eğitim süresi ve toplam çalışma süresi raporlanmıştır. RMSLE, yüksek tüketimli binaların mutlak hatalarının değerlendirmeyi tek başına belirlemesini engellediği ve farklı ölçeklerdeki binaları göreli olarak daha dengeli karşılaştırdığı için birincil ölçüt seçilmiştir.

## 2. Yöntemlerin en başarılı modelleri

| Öznitelik yöntemi | En başarılı model | Özellik sayısı | CV RMSLE (ortalama ± ss) | Test RMSLE | Test MAE | Test RMSE | Test R² | Eğitim süresi (sn) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Tüm öznitelikler | Random Forest | 55 | 0,9671 ± 0,0916 | 1,2028 | 208,75 | **3594,86** | 0,6682 | **14,84** |
| Filtre - MI | Random Forest | 40 | 0,9829 ± 0,0942 | **1,1996** | **192,62** | 3619,81 | **0,6700** | 19,73 |
| Gömülü - Lasso | Random Forest | 39 | 0,9687 ± 0,0927 | 1,2251 | 222,97 | 3628,70 | 0,6558 | 29,79 |
| Sarmalayıcı - RFE | Random Forest | 25 | **0,9521 ± 0,0919** | 1,2012 | 210,55 | 3619,24 | 0,6691 | **16,51** |

Model seçimi yalnızca çapraz doğrulama sonucuna göre yapılırsa en başarılı kombinasyon RFE + LightGBM'dir (CV RMSLE = 0,9292 ± 0,0653). Bağımsız test dönemindeki gözlenen en düşük hata ise Filtre + Random Forest tarafından elde edilmiştir (test RMSLE = 1,1996). Test kümesi hiperparametre veya model seçimi için yeniden kullanılmadığından, bu iki bulgu ayrı olarak raporlanmıştır. CV lideri, geliştirme sürecindeki aday modeldir; test lideri ise görülmemiş son üç aylık dönemde en iyi gözlenen genelleme sonucudur.

## 3. Şeyma Nur Aydın'ın RFE çalışmasının analizi

RFE yöntemi, 55 özniteliği LightGBM kazanç önemine göre yinelemeli biçimde eleyerek tek-standart-hata kuralıyla 25 öznitelik seçmiştir. Böylece öznitelik sayısı %54,5 azaltılmıştır. Seçilen özniteliklerin 22'sinin üç çapraz doğrulama katının tamamında yer alması, seçimin zamansal katlar arasında kararlı olduğunu göstermektedir. Bina büyüklüğü, yapım yılı, kat sayısı, sayaç türü, kullanım amacı, sıcaklık, çiy noktası, saat ve ay değişkenleri korunmuştur. Bulutluluk, yağış, basınç, rüzgâr değişkenleri ile bazı takvim göstergeleri elenmiştir.

RFE sonrasında Random Forest'ın CV RMSLE değeri 0,9671'den 0,9521'e iyileşmiş; test RMSLE değeri 1,2028'den 1,2012'ye değişerek pratik olarak aynı kalmıştır. Öznitelik sayısı belirgin biçimde azalmasına rağmen bu çalıştırmada eğitim süresi 14,84 saniyeden 16,51 saniyeye çıkarak yaklaşık %11,3 artmıştır; bu nedenle RFE'nin bu deneyde hız kazandırdığı ileri sürülmemektedir. LightGBM'nin CV RMSLE değeri 0,9316'dan 0,9292'ye iyileşmiştir. Sonuç olarak RFE, tahmin gücünü koruyup modeli sadeleştirmiş; ancak eğitim süresinde avantaj sağlamamıştır.

RFE + Random Forest, kukla modele göre test RMSLE'yi 2,1117'den 1,2012'ye düşürmüş ve yaklaşık %43,1 iyileşme sağlamıştır. Test R² değerinin -0,0226'dan 0,6691'e yükselmesi, modelin test dönemindeki tüketim değişkenliğinin yaklaşık %66,9'unu açıkladığını göstermektedir. Bununla birlikte eğitim RMSLE'sinin 0,7228, test RMSLE'sinin 1,2012 olması belirgin bir zaman/genelleme farkına işaret etmektedir. Model güçlü olmakla birlikte dönemler arası dağılım değişimine tamamen dayanıklı değildir.

## 4. En iyi test sonucunun analizi

Bağımsız test dönemindeki en düşük RMSLE, 40 öznitelik kullanan Filtre + Random Forest modelinde 1,1996 olarak elde edilmiştir. Aynı model 192,62 MAE ve 0,6700 R² ile yöntemler arasındaki en iyi test MAE ve R² değerlerini de vermiştir. Kukla modelin 2,1117 olan test RMSLE değerine göre yaklaşık %43,2 iyileşme sağlanmıştır. Modelin hiperparametreleri `max_depth=21`, `max_features=0.7693` ve `min_samples_leaf=6` olarak belirlenmiştir.

Filtre yönteminin test döneminde başarılı olması, karşılıklı bilginin hedefle güçlü tekil ilişkisi bulunan değişkenleri koruduğunu düşündürmektedir. Bununla birlikte CV RMSLE değeri 0,9829 ile RFE ve tüm-öznitelikler yaklaşımlarından biraz daha yüksektir. Bu nedenle test üstünlüğü sınırlıdır ve farklı bir zaman döneminde aynı sıralamanın kesin olarak korunacağı ileri sürülmemelidir.

En iyi model yeniden eğitilerek yapılan ayrıntılı analizde test RMSLE 1,1996, MAE 192,62, RMSE 3619,81 ve log-ölçekte R² 0,6700 bulunmuştur. Random Forest önemlerine göre en belirleyici öznitelik açık ara `log_square_feet` (%48,95) olmuş; bunu `air_temperature` (%7,67), `year_built` (%4,83), elektrik sayacı göstergesi `meter_0` (%2,93) ve `dew_temperature` (%2,88) izlemiştir. Bu sıralama, enerji tüketiminin öncelikle bina ölçeğiyle; ardından hava, bina yaşı ve sayaç türü değişkenleriyle ilişkili olduğunu göstermektedir. Ayrıntılı önem tablosu `reports/en_iyi_model_oznitelik_onemleri.csv`, grafik ise `reports/figures/en_iyi_model_oznitelik_onemleri.png` dosyasındadır.

## 5. Modeller arası genel değerlendirme

- Kukla model bütün öznitelik kümelerinde aynı sonucu vererek alt sınırı oluşturmuştur. Negatif test R² değeri, yalnızca ortalamayı tahmin etmenin yetersiz olduğunu göstermektedir.
- Ridge, kukla modele göre iyileşme sağlamış ancak doğrusal yapı; sayaç türü, bina kullanımı, zaman ve hava koşulları arasındaki karmaşık etkileşimleri yeterince yakalayamamıştır.
- Tek regresyon ağacı doğrusal modele göre belirgin biçimde daha başarılı olmuş, ancak Random Forest ve LightGBM kadar kararlı sonuç vermemiştir.
- Random Forest dört öznitelik kümesinin tamamında en düşük test RMSLE'yi veren modeldir. Son üç aylık döneme genelleme açısından en güvenilir model ailesi olmuştur.
- LightGBM bütün yaklaşımlarda en düşük veya en düşük değere yakın CV RMSLE üretmiş, fakat test döneminde Random Forest'ın gerisinde kalmıştır. Bu durum CV dönemleri ile Ekim-Aralık test döneminin dağılımlarının tam olarak aynı olmadığını düşündürmektedir.

## 6. Aşırı öğrenme ve genelleme

Topluluk modellerinde eğitim hataları test hatalarından belirgin biçimde düşüktür. Örneğin RFE + Random Forest için eğitim RMSLE 0,7228, CV RMSLE 0,9521 ve test RMSLE 1,2012'dir. Hatanın eğitimden CV'ye, CV'den teste düzenli biçimde artması yalnızca model karmaşıklığıyla değil, zamansal dağılım değişimiyle de ilişkilidir. Test kümesi yılın son üç ayını içerdiğinden sıcaklık, ısıtma gereksinimi, tatil düzeni ve bina kullanım yoğunluğu eğitim döneminden farklı olabilir. Bu nedenle sonuçlar rastgele bölünmüş bir test kümesine göre daha gerçekçi fakat daha zorlu bir ileri-zaman değerlendirmesidir.

## 7. Tipik hata kaynakları

Gerçek test tahminleri sayaç türüne göre incelendiğinde en yüksek RMSLE sıcak su sayacında (meter=3; 1,8957), ardından soğutulmuş su (meter=1; 1,6672) ve buhar (meter=2; 1,5473) kayıtlarında görülmüştür. Elektrik sayacı (meter=0) 0,7214 RMSLE ile daha düşük hata vermiştir. Buna karşılık mutlak hata bakımından buhar kayıtlarının MAE değeri 659,78 ile en yüksektir. Bu sonuç, farklı sayaç türlerinin ölçek ve dağılımlarının hata ölçütlerini farklı biçimde etkilediğini göstermektedir. Sayaç ve kullanım amacı kırılımları sırasıyla `reports/hata_sayac_turune_gore.csv` ve `reports/hata_kullanim_amacina_gore.csv` dosyalarında verilmiştir.

Model hataları özellikle aşağıdaki gözlem türlerinde artmıştır veya artma riski taşımaktadır:

1. Çok yüksek ve ani tüketim sıçramaları bulunan sayaçlar,
2. Eksik hava ölçümlerinin enterpolasyonla doldurulduğu saatler,
3. Yapım yılı ve kat sayısı eksik olan binalar,
4. Eğitim döneminde az temsil edilen bina kullanım amaçları ve sayaç türleri,
5. Mevsim geçişleri, tatiller ve olağandışı çalışma saatleri,
6. Ölçüm birimi veya sayaç davranışı saha bazında farklılaşan kayıtlar.

RMSLE yüksek tüketim uçlarının etkisini azaltmaktadır; bu nedenle mutlak enerji hatasının önemli olduğu operasyonel uygulamalarda MAE ve RMSE de RMSLE ile birlikte değerlendirilmelidir.

## 8. İşe yaramayan veya sınırlı kalan yaklaşımlar

- Ridge regresyon, düzenlileştirmeye rağmen doğrusal olmayan ilişkileri yeterince temsil edememiştir.
- Gömülü Lasso yöntemi 39 öznitelik seçmesine rağmen test döneminde tüm öznitelikler ve RFE yaklaşımlarının gerisinde kalmıştır.
- LightGBM CV'de en iyi sonuçları üretmiş, ancak bağımsız test döneminde aynı üstünlüğü koruyamamıştır.
- Daha fazla öznitelik her zaman daha iyi sonuç vermemiştir; RFE 25 öznitelikle 55 öznitelikli Random Forest performansını korumuştur.
- PCA kullanılmamıştır. PCA özgün değişkenlerin yorumlanabilirliğini azaltacağı, tek-sıcak kodlanmış kategoriler üzerinde anlamlı bileşenler üretmeyebileceği ve proje hedefindeki özellik önem analizini zorlaştıracağı için tercih edilmemiştir.

## 9. Sınırlılıklar

Çalışma, hesaplama kaynakları nedeniyle bina ve sayaç türüne göre tabakalı yaklaşık %10'luk bir örneklem üzerinde yürütülmüştür; tam veri üzerindeki sonuçlar farklılaşabilir. Verilerin büyük bölümü üniversite kampüslerinden geldiği için sonuçlar konut ve sanayi binalarına doğrudan genellenemez. `floor_count` ve `year_built` değişkenlerinde yüksek eksiklik bulunmaktadır. Hava verileri binaya değil saha düzeyindeki istasyonlara aittir. Eğitim verisi yalnızca 2016 yılını kapsadığı için yıllar arası değişim ölçülememiştir. Ayrıca geçmiş tüketim gecikmeleri veri sızıntısını önleme ve sade bir ortak protokol oluşturma amacıyla modele eklenmemiştir; bu durum kısa dönemli tahmin başarısını sınırlandırmış olabilir.

## 10. Sonuç

Bu çalışmada bina özellikleri, sayaç türü, zaman ve hava koşulları kullanılarak saatlik enerji tüketiminin tahmin edilebildiği gösterilmiştir. Bütün öğrenen modeller kukla modele göre belirgin iyileşme sağlamış, doğrusal olmayan topluluk modelleri en başarılı sonuçları üretmiştir. Bağımsız test dönemindeki en iyi gözlenen sonuç Filtre + Random Forest kombinasyonunda elde edilmiştir. Son ayrıntılı çalıştırmada RMSLE 1,1996, MAE 192,62, RMSE 3619,81 ve log-ölçekte R² 0,6700 bulunmuştur.

Şeyma Nur Aydın'ın uyguladığı RFE yöntemi, öznitelik sayısını 55'ten 25'e indirerek %54,5 sadeleşme sağlamış ve Random Forest test RMSLE değerini pratik olarak korumuştur. RFE + LightGBM ayrıca bütün deneyler arasındaki en düşük CV RMSLE değerini (0,9292 ± 0,0653) üretmiştir. Bu çalıştırmada Random Forest eğitim süresi azalmadığından RFE'nin temel kazanımı hız değil, daha az öznitelikle benzer test performansı ve daha iyi çapraz doğrulama performansıdır.

Gelecek çalışmalarda tam veri üzerinde eğitim yapılması, bina ve sayaç bazlı gecikmeli tüketim özelliklerinin yalnızca geçmiş bilgilerden üretilmesi, tatil/takvim verilerinin eklenmesi ve farklı yıllarda ileri-zaman doğrulaması uygulanması önerilmektedir.

## 11. Katkı beyanı

**Şeyma Nur Aydın:** Ortak eğitim-test ayrımı, zaman serisi çapraz doğrulama protokolü ve değerlendirme ölçütlerinin kontrolünü gerçekleştirmiştir. LightGBM tabanlı RFE sarmalayıcı öznitelik seçimi çalışmasını, seçilen özniteliklerin kararlılık değerlendirmesini ve aynı beş modelle karşılaştırmalı deneyleri hazırlamıştır. Ekip üyelerinin deney sonuçlarını tek karşılaştırma tablosunda birleştirmiş; en iyi model analizi, aşırı öğrenme değerlendirmesi, tipik hata kaynakları, sınırlılıklar, sonuç ve tartışma bölümlerini hazırlamıştır.

**Ebrar Çapar:** Veri indirme/birleştirme, temizleme, örnekleme, ortak veri hazırlama altyapısı ve karşılıklı bilgi tabanlı filtre öznitelik seçimi çalışmasını hazırlamıştır.

**Sevde Nur Yıldız:** Keşifsel veri analizi, görselleştirmeler, veri sözlüğü ve Lasso tabanlı gömülü öznitelik seçimi çalışmasından sorumludur.
