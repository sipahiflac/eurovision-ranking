# Model Card

## 1. Model Details

- **Model adı:** Eurovision Ranking Model
- **Model tipi:** Learning-to-rank
- **Varsayılan algoritma:** `XGBRanker`
- **Hedef fonksiyonu:** `rank:ndcg`
- **Kod konumu:** `scripts/train_ranking_ml.py`
- **Veri üretim hattı:** `scripts/build_derived_song_features.py` -> `scripts/build_ranking_ml_dataset.py`
- **Geliştirici:** Proje sahibi
- **Sürüm notu:** Bu kart, `github` klasöründeki mevcut pipeline için hazırlanmıştır.

Bu model bir ülkenin mutlak puanını tahmin etmek için değil, aynı yıl yarışan ülkeler arasındaki göreli sıralamayı öğrenmek için tasarlanmıştır.

## 2. Intended Use

Modelin ana kullanım amacı, Eurovision final sıralamasını yarışma yılı bazında tahmin etmektir. Özellikle ilk 10 içine girme ihtimali yüksek ülkeleri ayıklamak ve ülkelerin birbirlerine göre nerede konumlanacağını görmek için uygundur.

Bu model en çok şu kullanım senaryolarına uygundur:

- deneysel sıralama tahmini
- feature engineering etkisini karşılaştırma
- blok oylar, geçmiş performans ve trend verilerinin göreli katkısını gözlemleme

Uygun olmayan kullanım senaryoları:

- kesin puan tahmini
- bahis, finansal karar veya yüksek riskli otomasyon
- finalistler ve running order belli olmadan gerçek zamanlı erken tahmin

## 3. Factors

Modelin davranışını en çok etkileyen ana faktörler şunlardır:

- tarihsel performans
- running order bucket bilgisi
- otomatik finalist durumu
- Google Trends tabanlı erken popülerlik
- blok oy ilişkileri

Veri yapısı gereği şu dış faktörler model dışında kalmaktadır:

- canlı performans kalitesi
- sahneleme ve kamera rejisi
- güncel politik atmosfer
- bahis oranları
- profesyonel yorumcu ve prova etkileri

## 4. Metrics

Bu projede tek bir metriğe bakılmadı.

- **`NDCG@10`**: modelin üst sıraları ne kadar iyi yerleştirdiğini ölçer.
- **`Precision@10`**: tahmin edilen ilk 10 ülkenin kaç tanesinin gerçekten ilk 10'da olduğunu gösterir.
- **`MAE`**: tahmini sıra ile gerçek sıra arasındaki ortalama mutlak farkı gösterir.

`NDCG@10` eğitim hedefiyle daha uyumludur. `Precision@10` ise yorumlaması kolay olduğu için ayrıca raporlanır.

## 5. Training Data

Model iki ana ham veri kaynağından beslenir:

- `data/raw/raw_esc_details.csv`
- `data/raw/raw_esc_votes.csv`

Bu ham verilerden önce ülke-yıl seviyesinde `derived_esc_song_features.csv`, ardından model giriş tablosu olan `ranking_ml_dataset.csv` üretilir.

Kapsam yılları:

- ham veri: `2004-2025`
- modelleme veri seti: `2004-2025`

Modele verilen başlıca feature'lar:

- stabil yüksek puan veren ülke sayısı
- üstel ağırlıklı blok oy skoru
- son 5 yıl katılım sayısı
- son 5 yıl top10 oranı
- son 5 yıl en kötü sıra
- son 5 ve 10 yıl medyan sıralama
- son 5 ve 10 yıl finale kalma oranı
- otomatik finalist bayrağı
- Nisan ayı trend skoru
- running order bucket'ları

## 6. Evaluation Data

Ayrı bir sabit test seti yerine walk-forward validation kullanılmıştır.

Bu düzende model her hedef yıl için yalnızca kendisinden önceki yıllarla eğitilir. Örneğin 2016 tahmini yapılırken eğitim verisi 2004-2015 aralığıdır. Aynı yılın bilgileri eğitime girmez.

Mevcut scriptin ortalama raporu iptal edilen 2020 yarışması hariç `2016-2025` aralığında oluşur.

## 7. Quantitative Analyses

Mevcut `github/scripts/train_ranking_ml.py` akışına göre ortalama sonuçlar:

- **Mean NDCG@10:** `0.8882`
- **Mean Precision@10:** `0.6778`
- **Mean MAE:** `5.2199`

Bu sonuçlar `data/derived/ranking_ml_walk_forward_metrics.csv` dosyasından üretilmektedir.

Ek karşılaştırmalarda, tam modelin tekil baseline'lardan daha güçlü olduğu görülmüştür. Özellikle yalnızca Google Trends veya yalnızca running order kullanılan modeller tam feature setinin gerisinde kalmıştır. Bu da modelin gücünün tek bir değişkenden değil, birkaç sinyalin birlikte kullanılmasından geldiğini gösterir.

## 8. Ethical Considerations

Bu model saf müzikal kaliteyi ölçen bir sistem değildir. Eurovision zaten yalnızca müzikle açıklanabilen bir yarışma değildir. Coğrafi yakınlık, diaspora etkisi, oylama blokları ve yarışmanın yapısal kuralları sonuçlara doğrudan etki eder.

Bu nedenle modelin öğrendiği ilişkilerden bazıları kültürel yakınlıkları veya tarihsel oy alışkanlıklarını yansıtıyor olabilir. Bu bir hata değil, problemin doğasının bir parçasıdır. Yine de bu ilişkiler normatif doğrular gibi yorumlanmamalıdır.

## 9. Caveats and Recommendations

- Model finalistler ve running order bilgisi varken daha anlamlıdır.
- Running order feature'ı pratikte güçlüdür ama finalist bilgisini dolaylı biçimde taşır.
- Veri seti küçüktür; her yıl sınırlı sayıda ülke vardır.
- Sonuçlar deneysel amaçla değerlendirilmelidir.

Bu modeli kullanırken en doğru yaklaşım, onu kesin karar veren bir araç gibi değil, sıralama sinyallerini özetleyen deneysel bir analiz modeli gibi görmek olur.
