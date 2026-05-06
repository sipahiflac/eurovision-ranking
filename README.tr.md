# Eurovision’un tahmin edilebilirliği: bir learning-to-rank deneyi

## Getting Started

Gerekli paketler:

```bash
pip install -r requirements.txt
```

Temel akış:

```bash
python scripts/build_derived_song_features.py
python scripts/build_ranking_ml_dataset.py
python scripts/train_ranking_ml.py --target-year 2025
```

Bu akış sırasıyla ham veriden derived tabloyu üretir, derived tablodan ML veri setini çıkarır ve modeli eğitip tahmin dosyasını yazar.

Eurovision, veri bilimi açısından çok cazip bir alan değildir, esas aktörler insanlar olduğu için tamamen rasyonel bir zemine indirgenmesi imkansızdır. Bu sene 70. yılını kutlayan Eurovision oldukça anti-determinist dinamikleri olan bir platform. Politik altyapısı yüzünden saf bir müzik/yetenek yarışması olduğunu söyleyemeyiz. Hatta çoğu durumda bir şarkının müzikalitesi, sonucu belirleyen faktörlerin ilk sırasında bile yer almaz.

Coğrafi kayırmacılığı jüri oylarında ve diasporanın köken ülkelerine verdikleri televote oylarında bariz bir şekilde görebiliyoruz. Moldova ve Romanya’nın diğer ülkelerden ortalama 2 puan alırken, birbirlerine 11.38 puan vermesi ya da Baltık, Balkan, İskandinav veya Eski Sovyet Cumhuriyeti ülkelerinin birbirlerine verdikleri daimi blok oylardan bahsedebiliriz. [^1] Politik gündemin etkisini ise yakın zamanda İsrail örneğinde veya Kıbrıs Barış Harekatı dönemine denk gelen 1974-1976 yılları arasında Türkiye-Yunanistan geriliminde gözlemlemek mümkündür. Bu örnekler çoğaltılabilir.

Bu projenin başlangıcı da aslında sadece bu oy alışverişini gözlemleme isteğimdi Hangi ülkeler sistematik olarak birbirlerine yüksek puan veriyor? Bu ilişki ne kadar stabil. Ancak verilerle uğraşmaya başlayınca Eurovision büyüsüne kapıldım diyebilirim. Bu basit veri analizi isteğim ne kadar az özellik ile Eurovision tahmin modeli yapabileceğimi merak etmeme dönüştü.

## Veri Toplama

### 1. Standart Veriler

https://eurovisionworld.com/eurovision/2006#points-to sayfasındaki sıralanmış sistematik verileri 2004 - 2025 tarihleri arasında çekerek raw_esc_votes.csv dosyasını oluşturdum.

- `Year` : oyun verildiği yıl
- `From_Country`: oyu veren ülke
- `To_Country`: oyu alan ülke
- `Points`: verilen puan
- `Vote_Type`: verilen oyun tipi (`Combined`, `Jury`, `Televote`)

2016 yılında ise kural değişikliğe ile jüri oyları ile televote oylarının ayrılmasına karar verildi. O yüzden elimde bölünmüş bilgiler vardı. Bunu veri setine verilen oy tipi “Vote_Type” sütunu ekleyerek çözmeye çalıştım.

### 2. Youtube Trends

Modele şarkıların erken dönem popülaritesinin sıralamaya olan katkısını öğretmek için Pytrends aracılığıyla çektiğim ve o yıl yarı finallerden önceki Nisan ayındaki arama ilgisine ait bilgileri içeren veri. Sorgular “Şarkı Adı – Şarkıcı ve Ülke” şeklinde yapıldı. Google her sorgu kendi içinde 0-100 arasında normalize ettiği için karşılaştırabilir mutlak bilgiler içermiyordu. Tüm istekleri aynı referans çizgisine çekmek için her aramaya bir ülke kanca olarak eklenmiştir.

Özellikleri elde ettiğim ham verilerin detayları data_dictionary.md dosyasında yazıyor.

## Özellikler

14 adet özellikten birkaçı;

### 1. Blok Oylar

Burada kullanmak istediğim özellik bir ülkenin yarıştığı yıldan önceki 6 yıl içinde kendisine düzenli olarak yüksek puan veren ülkelerin sayısıydı.

`Feature_Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted`

Katıldığı son 6 yılda hedef ülkeye en az 4 sene olacak şekilde yüksek puan (8,10,12) veren ülkelerin, yakın geçmişe eksponansiyel olarak daha fazla ağırlık verilerek hesaplanan sayısı. Eğer veri 2016 sonrasına aitse Jury veya Televote oylarından herhangi birisinin yüksek olması anlamlı sayılıyor. Yine burada dikkat edilen veri sızıntısı olmamasıydı. Veriler o yıla ait bilgileri içermiyor.

`Feature_Stable_High_Point_Givers_Previous_6_Contests`

Aynı verinin doğrusal olarak hesaplandığı hali. Geçmiş verilere bir cezalandırma yok. Pearson korelasyonunda ikisinin benzer bilgileri taşıdığını görsem de iki veriyi de tutmanın modele momentum’u öğrettiğini düşünüyorum.

### 2. Geçmiş Performans Verileri

Tabii ki blok oylardan daha güçlü sinyallere ihtiyacım vardı. Bunun için ülkelerin geçmişte yarıştıkları yarışmalardan performansı temsil eden veriler kullanmak istedim. En çok sinyal taşıyanlarından biri ülkenin son 10 ve 5 senede ilk 10’da yer alma oranı oldu. Model, beklendiği üzere yüksek sıralarda istikrarlı bir şekilde yer alan ülkenin yarıştığı sene de yüksek sıralarda yer alma eğilimini öğrenebildi. Benzer şekilde, son 5 ve son 10 yıldaki medyan sıralamaları da tarihsel performansı temsil edebilen etkili özelliklerdendi. Finale katılım oranı ve son senelerdeki en kötü sıralama ise daha minimal de olsa modele katkı sağlayan diğer özellikler oldu. 

### 3. Yapısal Veriler

Tarihsel performans özelliklerinin yanı sıra model tahminlerinde en belirleyici değişkenlerden ikisi de yarışmanın yapısal koşullarını temsil eden değişkenlerdi. Bunlardan ilki `Feature_Is_Automatic_Finalist` değişkeni; Eurovision’da ev sahibi ülke ve yarışmaya finansal açıdan en büyük katkıyı sağlayan beş ülke yarı finallere katılmadan doğrudan finallere kalırlar. Bu nedenle ülkenin otomatik finalist olup olmadığını modele ekledim.

Bu özelliklerden ikincisi, finaldeki sahneye çıkış sıralaması: `Running_Order`. Burası Eurovision kurallarının en karmaşıklaştığı yer. Çünkü 2013 öncesi rastgele belirlenen bu sıralama 2013’ten beri kısmen yapımcının kararı ile belirlenmeye başlamış. Kısmen diyorum çünkü, final ve yarı finalde yapılan basın toplantılarında ülkeler en azından kura ile gecenin ilk yarısında mı yoksa ikinci yarısında mı çıkacağını belirliyorlar. Kuralar çekildikten sonra bazı kriterlerle nihai sıralama belirleniyor. Müzikal çeşitlilik, şovun akışı ve 40-50 saniyede sahneye gelmesi ve kurulması gereken devasa dekorlar bile bu sıralamayı etkiliyor.

Ayrıca bizim hedeflediğimiz sıralamayı final belirlediği için, sadece finaldeki sahneye çıkış sıralamasını kullandım. Fark edebileceğiniz gibi bir ülkenin sahneye çıkış sıralamasının olması aynı zamanda o ülkenin finale kalmasıyla ilgili bilgiyi içermektedir.

Bu noktada modelin kapsamıyla ilgili bir noktaya değinmek istiyorum. Bu modelin, finalistlerin ve sahne çıkış sıralamasının belirlenmesinden önce kullanılması tahmin sırasında mevcut olmayan bilgileri içerdiğinden, gerçek hayat kullanımda beklentilerin altında performans göstermesine yol açacaktır.

Bu veri sızıntısı içeren tek özellik olduğundan, daha genellenebilir bir performans için modelden çıkarılabilir.

### 4. Trendler

_Google Trends_ verisini, ülkelerin yarışma öncesi popülerliğini ve izleyici ilgisini temsil etmesi için kullandım. Bunun yanında bu verinin yapısı gereği oldukça gürültülü olabilme ihtimalinin gözden kaçmasını istemiyorum. Genel şarkı adları, sanatçının yarışma dışı popülerliği veya ülke adının farklı bağlamlarda aranması trend değerlerinde sapmalara neden olmuş olabilir.

### veri kapsamı ve dahil edilmeyen kaynaklar

Bahis oranları modele dahil edilmedi.[^odds] 

Bazı potansiyel veri kaynakları teknik kısıtlar, veri sızıntısı riski veya deneysel nedenlerle ana veri setine dahil edilmedi. Ayrıntılı açıklama için: [`docs/unused_data.md`](docs/unused_data.md)


## Model Seçimi

Eurovision’da her yıl görelidir. Bir şarkının başarısı; o yıl aldığı puana değil, diğerlerine göre olan konumuna bağlıdır. Ayrıca puan ölçeği, yıllar içerisinde kural değişikliği yüzünden değişmiştir. Bu yüzden doğrusal regresyon veya benzeri bir model ana hedefimiz için en uygun seçim değildir. Ranking modelleri puan tahmini yerine “bir grup içerisinde hangi öğe hangisinin üstünde olmalı” sorusunu öğrenir. Bu yarışmada her yıl kendi içerisinde bir gruptur ve model her yıl içindeki sıralamayı iyileştiren bölünmeleri öğrenir.

Varsayılan model olarak gradient boosting tabanlı learning-to-rank modeli, XGBRanker kullanılmıştır. Üst sıraları target olarak aldığımdan, hedef fonksiyonu olarak rank:ndcg seçilmiştir.

## Walk Forward Sistemi

Elimizde bir zaman serisi olduğu için model, yalnızca geçmiş yıllardan öğrenebileceği walk-forward validation sistemini kullanır. Örneğin 2016 yılı değerlendirilirken model sadece 2004–2015 arasındaki verilerle eğitilir. Bu yüzden modelin ilerleyen yıllarda performansının yükselmesinde artan örneklem sayısı etkili olabilir.

## Değerlendirme Odağı

Modelin başarısını değerlendirirken iki metrik kullanıldı.

Precision@10, modelin en yüksek sıraya yerleştirdiği 10 ülke içerisinde o sene gerçekten ilk 10’a giren ülkelerin oranını verir. Bu sayede ilk 10 tahminlerimizde ne kadar başarılı olduğumuzu görebiliriz.

NDCG@10 ise yalnızca ilk 10 girenlere değil aynı zamanda ilk 10’daki ülkelerin kendi içerisinde ne kadar doğru sıralandığını da bakar.

## Sonuçlar ve Değerlendirme

### 1. Model neyi başardı.

Bu projeyi oluştururken kazananı kesin olarak tahmin eden bir model kurmaya çalışmanın gerçekçi olmadığını biliyordum. Bu yüzden her yılda üst sıralarda yer alma ihtimali daha yüksek olan ülkeleri yakalayan bir model kurmaya çalıştım. Modelin başarısı ilk 10 tahminleri üzerinden değerlendirildi.

Model, 2016-2025 arasındaki dönemde ortalama 0.6778 Precision@10 değerine ulaştı. Bu, modelin tahmin ettiği ilk 10’un ortalama 6.8’inin gerçekten ilk 10’da yer alması anlamına geliyor. Aynı yıllarda tüm yarışmacılar arasından rastgele seçim yapan baseline’ın Precision@10 değeri 0.2530 seviyesindeydi. Model’in, rastgele seçime kıyasla ilk 10’da yer alanları yakalama konusunda yaklaşık 2.7 kat daha başarılı olduğunu söyleyebiliriz.

Ancak burada daha adil ikinci bir baseline’dan bahsetmek gerek. Model içinde bulunan Running_Order değişkeninin hali hazırda finalde yarışan ülkelerin bilgisini dolaylı yoldan içerdiğinden bahsetmiştim. O yüzden eğer finalistler belli olduktan sonra finalistler arasından rastgele bir ilk 10 seçilseydi, beklenen Precision@10 değeri 0.3880 seviyesinde olurdu. Ortalama mutlak hata modelin tahmin ettiği sıralama ile gerçek sıralama arasındaki ortalama sapmayı ölçer. Güncel pipeline’da modelin ortalama MAE değeri 5.2199’dur. Genel olarak, tek başına modeli domine eden belirgin bir özellik bulunmamaktadır; performans daha çok farklı sinyallerin birlikte kullanılmasından kaynaklanmaktadır.

Yıllar bazında bakıldığında modelin performansının stabil kalmadığını görebiliyoruz. Örneğin 2025 yılında modelin tahmin ettiği ülkelerin 8 tanesi gerçekten ilk 10’da yer almıştır.

### 2. Model neyi başaramadı.

Yıllar bazında bakıldığında modelin performansının stabil kalmadığını görebiliyoruz. Örneğin 2025 yılında modelin tahmin ettiği ülkelerin 8 tanesi gerçekten ilk 10’da yer almıştır. 2021 yılında tahminin yedi tanesi gerçekte ilk onda kalmış ama en üst sıraya koyduğu İsveç gerçek yarışmada 14. sırada bitirmiştir. Bu modelin kapsamını daha net ortaya koyuyor. Modelin ana hedefi kazananı bulmak değil, üst sıralar kümesini doğru yakalamaktır. Bu yüzden birinci tahmininin yanlış olmasını veya benzer sıralama kaymalarını tek başına başarısızlık saymanın adil olduğunu düşünmüyorum. Kazananı bilememek, modelin ana hedefi açısından tek başına başarısızlık değildir; asıl soru, modelin üst sıralarda yer alacak ülkeleri ne kadar iyi kümelendirdiğidir.

Daha anlamlı başarısızlık, modelin tahmin ettiği ilk 10 ülkenin önemli bir kısmının gerçek ilk 10 dışında kalmasıdır. Bu açıdan bakıldığında modelin en zayıf kaldığı yıl, Precision@10 değerinin 0.5 seviyesine düştüğü 2018 yılıdır. Bu seviyede model hâlâ tamamen rastgele bir tahminden daha iyi olabilir; ancak projenin ana hedefi açısından üst sıraları yeterince güvenilir biçimde ayıramadığı kabul edilmelidir.

Bazı yıllarda sonucu belirleyen şey, elimizdeki örüntülerin dışında kalan ve veri setine dahil edilemeyen bağlamsal faktörler oluyor. Canlı performans kalitesi, vokal hataları, yarışma gecesi oluşan kollektif algı ve benzerleri bu faktörleri oluşturuyor.

### 3. Eurovision verisiyle çalışmak

Bu projede Eurovision verisiyle çalışmanın, iyi tanımlanmış bir tahmin problemiyle çalışmaya benzemediğini anladım. Veri seti küçük, kurallar değişken ve her yılın sonucu yalnızca o yılın kendi bağlamı içinde anlam kazanıyor. Bir ülkenin geçmiş performansı veya yarışma öncesi popülerliği belirli sinyaller taşıyabilir, fakat bu sinyaller hiçbir zaman yarışmanın tamamını açıklayamaz.

Eurovision üzerine çalışmak tamamen tahmin edilemediği için başarısız bir veri problemi değildir; aksine, tamamen tahmin edilemediği için anlamlıdır. 

Çünkü Eurovision’da sonuçlar hafızalardan ve milyonlarca insanın aynı gece verdiği duygusal tepkiden oluşur. Bu yüzden Eurovision yalnızca bir şarkı yarışması değildir. Bazen ülkelerin birbirine nasıl baktığını, bazen de Avrupa’nın görmezden gelmek istediği politik gerçekleri sahneye taşır.

Eurovision’un politik şiddetten, savaş suçlarından ve sivillerin acısını görünmez kılan devlet propagandasından uzak tutulması gerekir. Çocukların ölümünü normalleştiren hiçbir ses bu sahnede alkışlanmamalıdır. __Eurovision, soykırıma sebep olanların ihlallerini perdeleyen bir vitrine dönüşmemelidir.__

[^1]: (Yamarik, S., Fidrmuc, J., & Mor, I. (2025). *The impact of cultural diplomacy on the Eurovision Song Contest*. Journal of Cultural Economics)
[^odds]: Bahis oranları, hali hazırda çok güçlü istatistiksel süreçlerden geçen bir veri kaynağı. Dışarıdan gelen hazır bir tahmin kaynağını modele eklemenin üzerimde çalıştığım fikirleri baltalayacağını düşündüm. O yüzden veri setine dahil etmedim.
