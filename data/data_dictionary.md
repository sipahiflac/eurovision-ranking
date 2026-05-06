Veri seti 2004-2025 aralığında yapılan Eurovision Şarkı Yarışmasına ait verilerden oluşmaktadır.

### Ham Veriler

#### 1. raw_esc_votes.csv

Yarışmacı ülkelerin belirli yıllarda birbirlerine verdikleri oyları içeren csv dosyası.

```
Veri kaynağı: eurovisionworld.com
Toplama yöntemi: Web Scraping
Kapsam yılları: 2004-2025 
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Year| Oyun verildiği yıl|int|2004-2025|
|From_Country| Oyu veren ülke|string|ülke adı|
|To_Country| Oyu alan ülke|string|ülke adı|
|Vote_Type| Verilen oyun tipi|string|Combined,Jury,Televote|
|Points| Veren ülkenin, alan ülkeye kaç puan verdiği.|int|{1...,12}|

**Notlar:**
1. 2016 yılı itibarıyla oylama sistemi değişmiştir.
2016 öncesi, jüri ve televote birleşik (combined) olarak raporlanır.
2016 sonrası, jüri ve televote ayrı ayrı puanlanır ve veri setinde ayrı satırlar olarak bulunabilir.*

2. 2020 yılında Covid-19 pandemisi nedeniyle Eurovision iptal edilmiştir bu yüzden o yıla ait verileri içermez.

3. Veri tasarım gereği seyrektir. Birbirine puan vermeyen ülkeleri içermez.







#### 2. raw_esc_details.csv

2004-2025 yılları arasında Eurovision'a katılan şarkıların bilgilerini içeren veri dosyası.

```
Veri kaynağı: eurovisionworld.com, trends.google.com
Toplama yöntemi: Web Scraping, pytrends
Kapsam yılları: 2004-2025*
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Year| Şarkının yarıştığı yıl|int|[2004-2025]|
|Rank| Ülkenin o sene kaçıncı sırada bitirdiği*|int|[0, 43]|
|Country| Ülkenin adı | string | ülke adı |
|Total_Points| Şarkının o sene topladığı toplam puan| int |[0, 758]|
|Televote_Points| Şarkının o sene Televote oylarından aldığı puan| int | [0, 439], 2016 öncesi eksik |
|Jury_Points| Şarkının o sene Juri oylarından aldığı puan | int |[0, 382]|, 2016 öncesi eksik
|Running_Order| *Büyük finalde* şarkının o sene sahneye hangi sırada çıktığı | int | [-1,43] |
|YouTube_Trend_April| Yarışmadan önceki **nisan** ayında Google Trends'ten elde edilmiş trend skoru | float | [0,+) |

**Notlar:**
1. Yarı finalden elenen ülkelerin sıralaması, yarı final puanlarına göre final sıralamasının altına eklenmiştir. Yarı finalde elenen en yüksek puanlı ülke, finalde en düşük puan alan ülkenin altında olacak şekilde sıralandırıldı.
2. 2016 yılı itibarıyla oylama sistemi değişmiştir.
Bu yüzden 2016 öncesinde Televote_Points ve Jury_Points oyları birleşik olduğundan o sütunlar boş bırakılmıştır. 
3. Google Trendler 2008'den sonra veri sunmaya başladığı için YouTube_Trend_April değişkeninde 2008 tarihinden önceki sütunlar boş bırakılmıştır.
4. Google Trends sorguları "Şarkıcı - Şarkı Adı" şeklinde yapılmıştır.
5. Google Trends skorları platform tarafından sorgu ve zaman aralığı bazında normalize edilmiş göreli ilgi düzeylerini temsil eder. bu nedenle farklı sorgular arasındaki karşılaştırmalarda dikkatli olunmalıdır.

### Türetilmiş Veriler

#### 3. derived_esc_song_features.csv

Puan ve sıralama tahmini için ülke-yıl seviyesinde hazırlanmış ikinci türetilmiş veri seti.

```
veri kaynağı: raw_esc_details.csv, raw_esc_votes.csv
toplama yöntemi: veri birleştirme, feature engineering
kapsam yılları: 2004-2025
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Year| Şarkının yarıştığı yıl|int|[2004-2025]|
|Country| Ülke adı|string|ülke adı|
|Rank| Ülkenin o yılki sıralaması; 1 en iyi derece|int|[1,43]|
|Total_Points| Ülkenin o yıl aldığı toplam puan|int|[0,+)|
|Stable_High_Point_Givers_Previous_6_Contests| İlgili ülkenin son katıldığı 6 yarışmada en az 4 farklı yarışmada 8, 10 veya 12 puan veren ve hedef yılda oy veren stabil destekçi ülke sayısı|int|[0,+)|
|Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted| Stabil destekçilerin son 6 yarışmadaki yüksek puan geçmişine üstel zaman ağırlığı uygulanmış blok oy skoru|float|[0,+)|
|Participation_Count_Previous_5_Years| Ülkenin ilgili yıldan önceki 5 takvim yılındaki katılım sayısı|int|[0,5]|
|Top10_Rate_Previous_5_Years| Ülkenin ilgili yıldan önceki 5 takvim yılında ilk 10'a girme oranı|float|[0,1]|
|Worst_Recent_Finish_Previous_5_Years| Ülkenin ilgili yıldan önceki 5 takvim yılında elde ettiği en kötü sıralama; geçmiş yoksa 50|int|[1,50]|
|Median_Rank_Previous_5_Years| Ülkenin ilgili yıldan önceki 5 takvim yılındaki medyan sıralaması; geçmiş yoksa 50|float|[1,50]|
|Median_Rank_Previous_10_Years| Ülkenin ilgili yıldan önceki 10 takvim yılındaki medyan sıralaması; geçmiş yoksa 50|float|[1,50]|
|Final_Rate_Previous_5_Years| Ülkenin ilgili yıldan önceki 5 takvim yılında finale kalma oranı|float|[0,1]|
|Final_Rate_Previous_10_Years| Ülkenin ilgili yıldan önceki 10 takvim yılında finale kalma oranı|float|[0,1]|
|Running_Order_Bucket| Şarkının finaldeki çıkış sırasının bucket hali; final dışı ülkeler `none` olarak tutulur|string|early,middle,late,none|
|Is_Automatic_Finalist| Ülkenin ilgili yılda host veya Big Four/Big Five otomatik finalisti olup olmadığı|int|0,1|
|YouTube_Trend_April| Yarışma yılının nisan ayına ait Google Trends skoru|float|[0,+)|

**Notlar:**
1. Rank ve Total_Points hedef değişken olarak eklenmiştir; model feature'ı olarak kullanılmamalıdır.
2. Top10 oranları yalnızca ilgili yıldan önceki kayıtlarla hesaplanmıştır; aynı yılın sıralaması ve gelecekteki yıllar kullanılmamıştır.
3. 2008 öncesi eksik Google Trends değerleri, mevcut derived veri setiyle tutarlı olması için 0.0 olarak kodlanmıştır.
4. Top10 ve final oranlarında küçük örneklem etkisini azaltmak için Bayesian shrinkage uygulanmıştır; oranlar global geçmiş ortalamaya doğru yumuşatılmıştır.
5. `Running_Order_Bucket = none`, ülkenin büyük finalde sahne sırası olmadığı, yani finalde yer almadığı durumları temsil eder.

#### 4. ranking_ml_dataset.csv

Ranking ML modelleri için ülke-yıl seviyesinde hazırlanmış modelleme veri seti.

```
veri kaynağı: derived_esc_song_features.csv
toplama yöntemi: hedef/feature ayrımı, yıl bazlı ranking label üretimi
kapsam yılları: 2004-2025
```

|variable_name|description|data_type|allowed_values|
|--------|----------|----|------|
|Group_Year| Ranking problemi için query/group kimliği; aynı yıl içindeki ülkeler birlikte sıralanır|int|[2004-2025]|
|Country| Sıralanacak item kimliği|string|ülke adı|
|Relevance_Label| Ranking algoritmaları için yüksek değer daha iyi olacak şekilde Rank'ten türetilmiş label|int|[1,+)|
|Rank_Target| Orijinal sıralama hedefi; 1 en iyi derece|int|[1,43]|
|Total_Points_Target| Orijinal toplam puan hedefi|int|[0,+)|
|Feature_Stable_High_Point_Givers_Previous_6_Contests| Feature: hedef ülkeye son katıldığı 6 yarışmada en az 4 kez yüksek puan veren ve hedef yılda oy veren stabil destekçi ülke sayısı; geçmiş yıllar doğrusal ağırlıklıdır|int|[0,+)|
|Feature_Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted| Feature: aynı stabil destekçi bilgisinin yakın yıllara daha yüksek eksponansiyel ağırlık verdiği hali; 2016 sonrası jury veya televote kanallarından herhangi birinde yüksek puan yeterlidir|float|[0,+)|
|Feature_Participation_Count_Previous_5_Years| Feature: önceki 5 takvim yılı katılım sayısı|int|[0,5]|
|Feature_Top10_Rate_Previous_5_Years| Feature: önceki 5 takvim yılı ilk 10 oranı|float|[0,1]|
|Feature_Worst_Recent_Finish_Previous_5_Years| Feature: önceki 5 takvim yılı içindeki en kötü sıralama; geçmiş yoksa 50|int|[1,50]|
|Feature_Median_Rank_Previous_5_Years| Feature: önceki 5 takvim yılı medyan sıralaması; geçmiş yoksa 50|float|[1,50]|
|Feature_Median_Rank_Previous_10_Years| Feature: önceki 10 takvim yılı medyan sıralaması; geçmiş yoksa 50|float|[1,50]|
|Feature_Final_Rate_Previous_5_Years| Feature: önceki 5 takvim yılı finale kalma oranı|float|[0,1]|
|Feature_Final_Rate_Previous_10_Years| Feature: önceki 10 takvim yılı finale kalma oranı|float|[0,1]|
|Feature_Is_Automatic_Finalist| Feature: host veya Big Four/Big Five otomatik finalist bayrağı|int|0,1|
|Feature_YouTube_Trend_April| Feature: nisan ayı Google Trends skoru|float|[0,+)|
|Feature_Running_Order_Bucket_Early| Feature: running order bucket olarak erken bölümde yer alma bayrağı|int|0,1|
|Feature_Running_Order_Bucket_Middle| Feature: running order bucket olarak orta bölümde yer alma bayrağı|int|0,1|
|Feature_Running_Order_Bucket_Late| Feature: running order bucket olarak geç bölümde yer alma bayrağı|int|0,1|

**Notlar:**
1. Feature kolonları `Feature_` önekiyle ayrılmıştır; target kolonları `Relevance_Label`, `Rank_Target` ve `Total_Points_Target` alanlarıdır.
2. `Relevance_Label`, yıl içindeki en kötü sıralama 1 olacak ve kazanan en yüksek değeri alacak şekilde hesaplanmıştır.
3. Bu blok oy feature'ları yalnızca hedef yıldan önceki yarışmaları kullanır; aynı yıl oyları feature hesabına girmez.
4. ML veri setinde genre kolonu yoktur.
5. Running order tek bir sürekli kolon yerine `early/middle/late` bucket kolonlarıyla temsil edilir.
6. `Feature_Running_Order_Bucket_Early`, `Feature_Running_Order_Bucket_Middle` ve `Feature_Running_Order_Bucket_Late` kolonlarının üçünün de `0` olduğu satırlar, `Running_Order_Bucket = none` durumuna karşılık gelir.
