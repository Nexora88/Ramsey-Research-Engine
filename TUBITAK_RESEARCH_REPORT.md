# TÜBİTAK 2204-A Araştırma Raporu — Güncel Taslak

**Proje başlığı:** R(5,5) Ramsey Sayısının Yapısal Çizge Arama Yöntemleriyle İncelenmesi  
**Araştırmacı:** Ahmet Eymen Bakraç  
**Proje türü:** Bireysel lise öğrencisi araştırma projesi  
**Ana alan:** Matematik  
**Önerilen tematik alan:** Algoritma Tasarımı ve Uygulamaları (başvuru sistemindeki güncel karşılığı son kontrolde doğrulanmalıdır)  
**Rapor durumu:** 13 Aralık 2026 tarihli kanıtlarla güncellenmiş çalışma taslağı; son K43 iş akışları ve öğrenci bilgileri tamamlanmadan başvuruya hazır değildir.

> **Bilimsel dürüstlük notu:** Bu proje R(5,5)'i çözmüş değildir. Doğrulanmış bir K43 tanığı bulunmamıştır. Sonuçlar yalnızca açıkça belirtilen sonlu çizge aileleri ve kodlanmış uzatma problemleri için geçerlidir.

## Özet

Bu çalışma, iki renkli Ramsey problemi R(5,5) için 43 düğümlü ve tek renkli K5 içermeyen bir çizge bulunup bulunamayacağını yapısal çizge araması ve hesaplamalı doğrulama yoluyla inceler. Ramsey sayısı R(5,5), tam bir çizgenin kenarları kırmızı veya mavi renklendirildiğinde tek renkli beş düğümlü tam çizge oluşmasını zorunlu kılan en küçük düğüm sayısıdır. Araştırmanın amacı, bütün kenar renklemelerini gelişigüzel taramak yerine matematiksel yapıyı kullanarak arama alanını daraltmaktır. 43 düğümlü tam çizgede 903 kenar bulunmasına rağmen, bilinen 42 düğümlü Ramsey çekirdekleri sabitlenerek yeni düğüm için yalnızca 42 kenarlık uzatma problemi SAT biçiminde kurulmuştur. McKay kaynaklı 328 temsilci çekirdek temel ve güçlendirilmiş iki kodlamayla incelenmiş; her iki deney kolunda da 328 UNSAT sonucu elde edilmiş ve DRAT-trim ile doğrulanmıştır. Bağımsız yeniden kurulum da 328 formül ve kanıtı denetlemiştir. Ayrıca Ge ve arkadaşlarının 2022 tarihli çalışmasındaki Example 6.2 iki ayrı sayım uygulamasıyla yeniden incelenmiş ve yayımlanmış mavi K5 sayımıyla uyuşmayan 11 sonuç elde edilmiştir. Ek olarak, 43 düğümlü tüm undirected circulant renklemeler renk tümleyeni simetrisiyle 1.048.576 temsilciye indirgenmiş; derece sınırını sağlayan 646.646 temsilcinin her biri için tek renkli K5 tanığı üretilmiş ve ayrı bir Python denetleyicisi bütün sertifikayı kontrol etmiştir. Bu bulgular belirli çekirdek uzatmalarını ve circulant aileyi eler; 328 çekirdeğin bütün olasılıkları kapsadığını veya R(5,5)'in kesin değerini kanıtlamaz.

**Anahtar kelimeler:** Ramsey kuramı, çizge kuramı, SAT, simetri, hesaplamalı doğrulama.

## 1. Giriş ve problem

Ramsey kuramı, yeterince büyük bir yapıda belirli bir düzenin kaçınılmaz olarak ortaya çıkmasını inceler. Basit bir benzetme olarak altı kişilik parti probleminde, her iki kişi ya tanışık ya da tanışık değildir; altı kişi arasında mutlaka üç kişinin birbirini tanıdığı veya üç kişinin birbirini tanımadığı bir grup bulunur. Bu, R(3,3)=6 sonucudur.

R(5,5) aynı fikrin beş kişilik gruplara genişletilmiş hâlidir. Bir tam çizgenin her kenarı iki renkten biriyle boyanır. R(5,5), her böyle boyamada tek renkli K5 oluşmasını garanti eden en küçük düğüm sayısıdır. Bilinen sınırlar:

\[
43 \leq R(5,5) \leq 46.
\]

Exoo'nun 42 düğümlü bir çizgesi alt sınırı 43'e çıkarır; Angeltveit ve McKay'in 2026 tarihli çalışması üst sınırı 46'ya indirir. Kesin değer hâlâ bilinmemektedir.

Bu projedeki somut arama hedefi, 43 düğümlü bir çizgede hem kırmızı hem mavi K5 bulunmayan bir renklemeyi (K43 tanığını) bulmaktır. Böyle bir tanık bulunması alt sınırı 44'e yükseltir. Tanık bulunamaması ise tek başına R(5,5)=43 sonucunu vermez.

## 2. Amaç, araştırma sorusu ve hipotez

**Amaç:** R(5,5) problemini araştırmak için yapısal özelliklere dayalı, tekrarlanabilir ve bağımsız doğrulamaya açık bir hesaplamalı araştırma motoru geliştirmek.

**Araştırma sorusu:** Bilinen 42 düğümlü Ramsey çizgelerinin bir düğümle uzatılması ve matematiksel olarak tanımlanmış çizge ailelerinin incelenmesi, 43 düğümlü K5 içermeyen bir çizge aramasını nasıl daraltabilir?

**Hipotez:** Derece sınırları, komşuluk yapısı, K4 kümeleri, renk değiştirme simetrisi ve çizge dönüşümleri kullanılarak gelişigüzel aramadan daha küçük ve açıklanabilir alt problemler elde edilebilir. Bu bir araştırma hipotezidir; tek başına matematiksel teorem değildir.

## 3. Matematiksel model

Bir kırmızı/mavi renklendirme, kırmızı kenarların oluşturduğu G çizgesi ve mavi kenarların temsil edildiği tümleyen çizge \(\overline G\) ile modellenir. Geçerli bir (5,5,n) çizgesinde ne G ne de \(\overline G\) bir K5 içerir.

43 düğümlü tam çizgede

\[
\binom{43}{2}=903
\]

kenar vardır. Tüm renklemeleri doğrudan incelemek çok büyük bir arama alanı oluşturur.

RRE'nin temel yapısal hamlesi, bilinen 42 düğümlü bir çekirdeği sabitleyip yeni düğümün çekirdekteki 42 düğüme bağlantı renklerini aramaktır. Böylece her çekirdek için 903 değişkenli genel problem yerine 42 yeni kenar değişkenli bir uzatma problemi incelenir.

Sabit çekirdekteki her kırmızı K4 için yeni düğümün bu dört köşeye tüm bağlantılarının kırmızı olmasını engelleyen bir SAT maddesi; her mavi K4 için de benzer biçimde tüm bağlantıların mavi olmasını engelleyen bir madde eklenir. Böylece yeni düğümün eklenmesiyle tek renkli K5 oluşması engellenir. Derece sınırları gibi ek koşullar yalnızca matematiksel olarak gerekli oldukları gösterildiğinde kullanılır.

Renk değiştirme simetrisi önemlidir: Bir çizgenin tüm renkleri ters çevrildiğinde (kırmızı/mavi yer değiştirdiğinde) K5 içermeme özelliği korunur. Dolayısıyla bir çekirdek ile renk tümleyeni, uzatma sorusu bakımından eşdeğer davranır. RRE'nin 328 kayıtlık veri kümesi 328 temsilci olarak tutulur; tamamlayıcılarıyla birlikte 656 yönlü renkli kayıt elde edilir. Bu simetri, temsilci başına bir uzatma deneyi yapmayı gerekçelendirir; fakat 328 temsilcinin bütün olası 42 düğümlü çizgeleri kapsadığını kanıtlamaz.

## 4. Yöntem ve araştırma motoru

RRE (Ramsey Research Engine) aşağıdaki aşamalardan oluşur:

1. **Kaynak ve veri denetimi:** Dış çizge verileri kaynak, lisans, sürüm ve SHA-256 özetiyle kaydedilir. graph6 kayıtları sessizce düzeltilmez; bozuk veya eksik kayıtlar hata olarak raporlanır.
2. **Kesin K5 doğrulaması:** Hem kırmızı çizge hem de tümleyeni K5 bakımından denetlenir. Bir SAT modeli tanık verdiğinde modelden tam çizge yeniden oluşturulur ve bağımsız doğrulayıcıdan geçirilir.
3. **Yapısal aday üretimi:** Exoo örnekleri, sabit çekirdekler, indüklenmiş alt çizgeler ve belgelenmiş kenar dönüşümleri kullanılır. Dönüşüm sonrası geçerlilik tekrar kontrol edilir.
4. **SAT kodlaması:** Sabit çekirdek için yalnızca yeni düğümün 42 bağlantısı değişkendir. K4 tabanlı maddeler tek renkli K5 oluşmasını engeller.
5. **Simetri ve tekrar denetimi:** Renk tümleyeni, kanonikleştirme ve hash'ler kullanılarak aynı adayların tekrar işlenmesi azaltılır.
6. **Kanıt denetimi:** UNSAT sonucu yalnızca çözücünün metnine dayanarak kabul edilmez. CNF ve DRUP/DRAT kanıtı saklanır; DRAT-trim ile aynı formüle karşı bağımsız olarak kontrol edilir.
7. **Deney kaydı:** Araç sürümü, kaynak commit'i, parametreler, zaman/bellek, formül hash'i, kanıt hash'i, çıktı ve başarısız/UNKNOWN durumları birlikte arşivlenir.

Glucose4, Boolean CNF uzatma formüllerinde SAT çözümü için kullanılır. Z3 ve cvc5 gibi SMT çözücüleri farklı formülasyonları ve karşılaştırmalı deneyleri incelemek için yararlıdır; ancak her çözücünün rolü, çıktı biçimi ve kanıt desteği ayrı kaydedilmelidir. Bir çözücünün UNKNOWN veya zaman aşımı sonucu matematiksel bir eleme değildir.

## 4.1. Çalışma takvimi

Aşağıdaki aşamalar proje kayıtlarıyla eşleştirilmelidir. Kesin başlangıç/bitiş tarihleri GitHub commit geçmişi ve öğrencinin çalışma kayıtlarından alınmalı; tahminî tarih yazılmamalıdır.

| Aşama | Yapılan çalışma | Gerçek tarih aralığı |
|---|---|---|
| Problem ve kaynak incelemesi | Ramsey problemi, Exoo ve Ge et al. çalışmaları, 42 düğümlü kaynak verisinin incelenmesi | [Gerçek tarihler eklenecek] |
| Matematiksel model | K5 doğrulama, 42→43 uzatma, K4 tabanlı SAT maddeleri, renk tümleyeni simetrisi | [Gerçek tarihler eklenecek] |
| Araştırma motoru | Python/C++20 doğrulayıcıları, SAT arayüzleri, deney manifestleri ve testler | [Gerçek tarihler eklenecek] |
| Deney ve kanıt denetimi | 328 çekirdek, yerel onarım, circulant taraması, DRAT ve bağımsız sayım | [Gerçek tarihler eklenecek] |
| Raporlama | Bulguların sınıflandırılması, sınırlılıkların yazılması ve sunum hazırlığı | [Gerçek tarihler eklenecek] |

## 5. Deneyler ve doğrulanmış bulgular

### 5.1. McKay 328 çekirdek uzatma deneyi

McKay kaynaklı 328 adet 42 düğümlü kayıt iki kodlamayla incelenmiştir:

| Deney kolu | Çekirdek | UNSAT | SAT | Belirsiz | DRAT-trim doğrulaması |
|---|---:|---:|---:|---:|---:|
| Temel K4 kodlaması | 328 | 328 | 0 | 0 | 328/328 |
| Güçlendirilmiş R(4,5) komşuluk aralığı | 328 | 328 | 0 | 0 | 328/328 |

Temel kodlama her çekirdek için 42 kenar değişkeni kullanır. Güçlendirilmiş kol her çekirdeğe 84 komşuluk aralığı kısıtı ekler; bu ek kısıtlar gerekli derece/komşuluk sınırlarına dayanır. İki kolun çekirdek hash kümeleri aynıdır.

İndirilen üç arşivdeki 984 manifest kaydında CNF ve DRUP dosyalarının SHA-256 değerleri manifestlerle eşleşmiştir. Bunlar 656 farklı temel/güçlendirilmiş deney kaydıdır; ayrı 328 çekirdek uzatma pilotu temel kolun aynı formül ve kanıtlarını tekrarlar.

Bağımsız yeniden kurulum deneyi, 328 çekirdeğin tamamı için CNF maddelerini yeniden oluşturmuş ve 328/328 DRAT kanıtını yeniden doğrulamıştır. Güncel temel arşivle karşılaştırmada DIMACS yorum satırları değişmiş olsa da yorum dışı madde gövdeleri ve kanıt dosyaları 328/328 eşleşmiştir. Bu, belirli 328 temsilci çekirdeğin bir düğümlü uzatmalarının UNSAT olduğunu destekler; katalog dışındaki çekirdekler hakkında sonuç vermez.

### 5.2. Tek köşe kesiti dönüşüm deneyi

328 kaynak kaydın her birinde her köşe için o köşenin diğer tüm kenarlarını ters çeviren dönüşüm denenmiştir. Toplam 13.776 aday denemesinde geçerli yeni (5,5,42) çizgesi bulunmamıştır. Bu sonuç yalnızca tanımlanan tek-köşe kesiti dönüşüm ailesine aittir.

### 5.3. Çok adaylı K43 onarım deneyi

12 benzersiz aday için sekiz yerel SAT onarım denemesi yapılmıştır:

- 6 adayın kodlanmış onarım komşuluğu UNSAT olmuş ve DRAT-trim ile doğrulanmıştır.
- 2 deneme UNKNOWN ile sonuçlanmıştır.
- 4 aday, deneyin onarım denemesi bütçesi dolduğu için işlenmemiştir.

Doğrulanmış UNSAT sonuçları yalnızca ilgili adayların belirli hitting-set/onarma komşuluklarını eler; tüm K43 olasılıklarını değil. Aynı alt problemler, formül veya matematiksel gerekçe değişmeden tekrar çalıştırılmamalıdır.

### 5.3.1. 43 düğümlü circulant aile tam taraması

13 Aralık 2026'da RRE dışında geliştirilen bağımsız bir C++20 prototipiyle, 43 düğümlü bütün undirected circulant iki-renkli çizgeler incelenmiştir. Her çizge 21 döngüsel uzaklık sınıfıyla belirlenir. Renk tümleyeni simetrisi kullanılarak 21. uzaklık mavi sabitlenmiş ve 2^20 = 1.048.576 temsilci taranmıştır.

R(4,5)=25 ve renk simetrisi, geçerli bir (5,5,43) çizgesinde her rengin derece değerinin 18–24 arasında olmasını gerektirir. Bu gerekli sınırla 401.930 temsilci doğrudan elenmiş; kalan 646.646 temsilcinin her biri için 0 düğümünün kırmızı veya mavi komşuluğunda bir K4 bulunarak tek renkli K5 tanığı üretilmiştir:

| Ölçüm | Sonuç |
|---|---:|
| Renk tümleyeni temsilcisi | 1.048.576 |
| Derece koşuluyla elenen | 401.930 |
| K4 tanığı üretilen derece-uyumlu temsilci | 646.646 |
| Kırmızı K5 tanığı | 551.808 |
| Mavi K5 tanığı | 94.838 |
| Tanıksız temsilci | 0 |

C++20 sayımı yaklaşık 1,45 saniyede tamamlanmıştır. Ayrı Python denetleyicisi 646.646 kaydın tamamında maskelerin eksiksiz ve sıralı olduğunu, her beşli içindeki on kenarın belirtilen renkte bulunduğunu doğrulamıştır. Tanık CSV dosyası 12.066.613 bayttır; SHA-256: `3eb6efb17a964b56cd1a83222bf4ac339ec232b576a0e4c24494f57b8d24a93a`. Kaynak kod ve iş akışı `research/circulant-census-20261213` dalındadır. Bu yerel çalışmanın GitHub Actions tekrarı henüz gözlenmemiştir.

**Yorum:** 43 düğümlü circulant ailede K43 tanığı yoktur. Bu, circulant olmayan çizgeler hakkında sonuç vermez ve genel K43 imkânsızlık kanıtı değildir.

### 5.4. K43 genel araştırma iş akışları

Önceki doğrudan order-43 modelinde 903 kenar değişkeni ve 1.925.196 SAT maddesi bulunuyordu. DFS ve native DFS 50.000.000 düğümlük bütçeyi tüketmiş; Glucose4 3.600 saniyede zaman aşımına uğramış; Z3 ve cvc5 yaklaşık 1.800 saniyede UNKNOWN dönmüştür. Bu deneyde doğrulanmış SAT tanığı veya UNSAT kanıtı oluşmamıştır. Bu sonuç çözüm yokluğunu göstermez; yapısal daraltmanın neden gerekli olduğunu gösterir. 13 Aralık 2026 tarihli ana order-43 araştırma iş akışı (run 49083514969) son denetimde hâlâ çalışıyordu. PR #76, #78 ve #84 üzerindeki bazı K43 iş akışları da beklemede veya kuyruktadır. Bunlar terminal duruma ulaşıp artifact'ları incelenmeden rapora yeni matematiksel sonuç olarak eklenmemelidir.

### 5.5. Ge ve arkadaşlarının (2022) Example 6.2 sayım denetimi

Ge ve arkadaşlarının Example 6.2 açıklaması bir kırmızı ve sekiz mavi K5 bildirmektedir. RRE'de iki farklı uygulama çalıştırılmıştır:

- Tamsayı bitset'leri kullanan sayım.
- Açık Boolean komşuluk matrisiyle her beşli için on kenarı doğrudan kontrol eden sayım.

İki uygulama da \(\binom{43}{5}=962.598\) beşli altkümeyi incelemiş; Example 6.1 için 4 kırmızı ve 9 mavi, Example 6.2 için 1 kırmızı ve 11 mavi K5 bulmuştur. Example 6.2'de önceki dokuz mavi K5 korunur; ayrıca maviye çevrilen (21,22) kenarını içeren şu iki yeni mavi K5 ortaya çıkar:

- (13, 16, 17, 21, 22)
- (16, 17, 21, 22, 25)

Kırmızı K5: (0, 1, 2, 22, 23).

İki uygulamanın ham JSON sonuçları, tam K5 listeleri ve hash'leri artifact 16668282819 içinde saklanmıştır. Artifact SHA-256: `a777afbfecd79e3368f01e99595943ac533f9178c924543308a70aa32065ac5f`. Bitset JSON SHA-256: `ad5ff1382a664b309767d74a695bc2e621b13644ca28137d9267a6f51be5ff02`; matris JSON SHA-256: `1ea71f1a78bf6c64d05b33c10787c84af23238904d6d9a5eb7ecaed751fef229`.

Bu, makalenin Example 6.2 sayımıyla sınırlı ve yeniden üretilebilir bir uyuşmazlıktır. Makalenin ana teoreminin yanlış olduğunu göstermez. Dış bir çizge kuramcısı veya makale yazarları tarafından bağımsız inceleme henüz alınmamıştır.

### 5.6. Angeltveit–McKay (2026) yönteminden küçük yeniden üretim

RRE, makaledeki excess özdeşliğini 1–6 düğümlü 33.867 etiketli basit çizgede sonlu olarak denetlemiş ve karşı örnek bulmamıştır. Ayrıca makalenin 4. bölümündeki dört derece sınıfı için yerel excess alt sınırlarını tam rasyonel aritmetikle yeniden hesaplayan bir betik ve dört bilinmeyen çapraz kenarlı küçük bir pointed-graph gluing örneği hazırlanmıştır.

Bu örnekler yöntemin yerel cebirini ve gluing fikrini açıklar; makalenin tam LP argümanını, büyük R(4,5,n) kataloglarını, bütün gluing hesaplarını veya R(5,5) ≤ 46 teoreminin ispatını yeniden üretmez.

### 5.7. Cube-and-Conquer / LRAT araç zinciri

PR #84'te March_cu, CaDiCaL, Kissat, DRAT-trim, LRAT dönüşümü ve CakeLPR doğrulamasını birleştiren prototipin küçük testi başarılı olmuştur. Test formülü 3 değişken ve 8 maddeden oluşmuş, tek küp sekiz atamanın tamamını kapsamış; CaDiCaL ve Kissat UNSAT bildirmiş, DRAT-trim LRAT üretmiş ve CakeLPR aynı CNF/LRAT çiftini doğrulamıştır. Bu yalnızca araç zinciri duman testidir; K43 ölçeğinde kanıt üretme yeterliliği değildir.

## 6. Tartışma

Araştırmanın temel katkısı R(5,5)'i çözmek değil, belirli matematiksel alt problemleri açık tanımlı, tekrar üretilebilir ve kanıt denetimine açık hâle getirmektir. 328 çekirdek deneyleri, bilinen çekirdeklerin bir düğümle uzatılmasının neden sonuç vermediğini kanıt dosyalarıyla gösterir. Bununla birlikte 42 düğümlü çizgelerin tam kataloğu kanıtlanmadığından, K43 aramasının tamamı kapanmış değildir.

Katalog dışı çekirdekleri kapsamak için iki ayrı mesele çözülmelidir: (i) 328 temsilcinin tamamlayıcılarıyla birlikte bilinen kayıtları temsil ettiğinin sınıf bazında doğrulanması; (ii) bu listenin bütün olası (5,5,42) izomorfizm sınıflarını kapsadığını kanıtlayacak tam üretim veya yapısal indirgeme yöntemi. İkinci mesele çözülmeden 328 UNSAT sonucu genel K43 imkânsızlığına dönüştürülemez.

Circulant aile artık RRE'nin bağımsız C++20 sayımı ve Python tanık denetimiyle kapatılmıştır. Bundan sonraki hedef, bilinen 656 renkli çekirdeğin iki kenar değiştirmelik komşuluklarını inceleyen bağımsız açık kaynak çalışmanın sonuçlarını RRE içinde yeniden üretmektir. Bu çalışma RRE tarafından henüz bağımsız olarak doğrulanmamıştır; yeni bir deney sonucu değil, kaynak kodu ve lisansıyla birlikte incelenmesi gereken bir araştırma ipucudur. Benzer şekilde circulant aile için bildirilen tam tarama RRE tarafından henüz kendi doğrulayıcısıyla tekrar edilmemiştir.

## 7. Sonuç

Bu çalışmada 328 temsilci 42 düğümlü çekirdeğin bir düğümle uzatma formülleri iki kodlamayla UNSAT bulunmuş ve DRAT kanıtları doğrulanmıştır. Ayrıca 43 düğümlü circulant ailedeki 1.048.576 renk-tümleyeni temsilcisinin tamamı kapsanmış, 646.646 derece-uyumlu temsilcinin her biri için bağımsız denetlenen K5 tanığı üretilmiştir. Bağımsız yeniden kurulum da 328 çekirdek için kanıt denetimini tekrarlamıştır. Sınırlı kesit dönüşümü ailesinde 13.776 denemede yeni geçerli çekirdek bulunmamış; çok adaylı onarımda altı yerel komşuluk kanıtlı biçimde elenmiş, iki deneme UNKNOWN kalmış ve dört aday bütçe nedeniyle işlenmemiştir. Ge et al. Example 6.2 sayımı iki farklı uygulamada 1 kırmızı / 11 mavi K5 olarak yeniden üretilmiştir.

**Projenin şu anki bilimsel sonucu:** RRE, belirli çekirdekleri ve belirli aday komşuluklarını kanıt destekli biçimde elemiştir. Henüz K43 tanığı bulunmamış, 328 çekirdeğin tamlığı kanıtlanmamış ve R(5,5)'in kesin değeri belirlenmemiştir.

## 8. Öğrencinin katkısı ve yapay zekâ kullanımı

Öğrenci araştırma sorusunu, ana araştırma yönünü, yapısal arama stratejilerinin önceliklendirilmesini ve deneylerden beklenen doğrulama koşullarını belirlemiştir. Kod taslağı oluşturma, sözdizimi, hata ayıklama ve dokümantasyon süreçlerinde yapay zekâ destekli geliştirme asistanından yararlanılmıştır. Bu nedenle projenin tüm kodlarının öğrenci tarafından tek başına yazıldığı iddia edilmemektedir. Öğrenci, başvuruya koyduğu her matematiksel iddiayı, kod parçasını, deney parametresini ve sonucu anlayabilmeli ve jüriye açıklayabilmelidir. Glucose4, Z3, cvc5, CaDiCaL, Kissat, DRAT-trim, CakeLPR ve nauty gibi üçüncü taraf araçlar kendi lisansları ve katkılarıyla anılmalıdır.

## 8.1. Öneriler

1. 328 temsilcinin dışındaki 42 düğümlü çekirdekleri kapsamak için izomorfizmden arındırılmış tam üretim (canonical augmentation) yöntemi araştırılmalıdır.
2. Bağımsız açık kaynak çalışmada raporlanan iki-kenar-değişimi ailesi RRE içinde yeniden uygulanmalı; her son çizge tam K5 doğrulamasından geçirilmeli ve uzatma UNSAT kapsamı ayrı belgelenmelidir.
3. Ge et al. Example 6.2 sayım farkı, ham sertifika ve iki uygulamayla birlikte bağımsız bir uzman veya makale yazarı tarafından incelenmelidir.
4. Angeltveit–McKay çalışmasının tam LP ve gluing ispatı küçük örnekten büyük ölçeğe doğru yeniden üretilmelidir.
5. Her yeni UNSAT iddiası için formül hash'i, kanıt hash'i ve bağımsız proof-checker çıktısı korunmalı; UNKNOWN veya zaman aşımı sonuç olarak raporlanmamalıdır.

## 9. Sınırlılıklar ve açık işler

1. 328 kayıtlık 42 düğümlü kaynak listesinin eksiksiz olduğu kanıtlanmamıştır.
2. Circulant aile elenmiştir; circulant olmayan K43 adayları açık kalır.
3. Ge et al. Example 6.2 uyuşmazlığı için dış uzman/yazar incelemesi beklenmektedir.
4. K24 graph6 kaydındaki 264/276 bit uyuşmazlığının tarihsel kaynak nedeni bulunmamıştır; bozuk veri sessizce düzeltilmemelidir.
5. 13 Aralık order-43 araştırma kampanyası ve PR #76/#78/#84 üzerindeki bekleyen iş akışları terminal duruma ulaşmalı, artifact'ları denetlenmelidir.
6. Cube-and-Conquer/LRAT zinciri yalnızca küçük bir örnekte denenmiştir.
7. Angeltveit–McKay makalesinin tam LP ve gluing ispatı yeniden üretilmemiştir.
8. Katalog dışı 42 düğümlü çekirdekler için matematiksel kapsama yöntemi geliştirilmelidir.
9. Bilinen 656 renkli çekirdeğin tüm iki-kenar-değişimi komşulukları ve dış otomorfizm sertifikaları bağımsız olarak denetlenmelidir.

## 10. Kaynakça

- Exoo, G. (1989). A lower bound for r(5, 5). *Journal of Graph Theory*, 13, 97–98. https://doi.org/10.1002/jgt.3190130113
- McKay, B. D., & Radziszowski, S. P. (1997). Subgraph counting identities and Ramsey numbers. *Journal of Combinatorial Theory, Series B*, 69, 193–209. https://doi.org/10.1006/jctb.1996.1741
- Ge et al. (2022). *Study of Exoo's Lower Bound for Ramsey number R(5,5)*. arXiv:2212.12630. https://arxiv.org/abs/2212.12630
- Angeltveit, V., & McKay, B. D. (2026). R(5,5) ≤ 46. *Journal of Graph Theory*, 112(3), 198–208. https://doi.org/10.1002/jgt.70029
- Ramsey Graph Repository. R(5,5) data cell. https://www.ramseygraphs.org/cell/5/5
- McKay, B. D. Ramsey graph data. https://users.cecs.anu.edu.au/~bdm/data/ramsey.html
- Heule, M., Järvisalo, M., & Biere, A. DRAT-trim. https://github.com/marijnheule/drat-trim
- CaDiCaL, Kissat, CakeLPR ve nauty/Traces yazılımları: kullanılan sürüm/commit ve lisans bilgileri deney manifestlerinde belirtilmelidir.

## 11. Başvuru öncesi tamamlanacak bilgiler

- [ ] Güncel 2026–2027 TÜBİTAK 2204-A kılavuzundaki rapor şablonu, sayfa sınırı ve biçim kuralları son kez kontrol edilecek.
- [ ] Okul, sınıf, il/bölge ve varsa danışman bilgileri eklenecek.
- [ ] Projenin gerçek çalışma takvimi GitHub commit geçmişi ve öğrenci kayıtlarıyla eşleştirilerek yazılacak; tarih veya görev uydurulmayacak.
- [ ] 49083514969 order-43 kampanyası ve PR #76/#78/#84 bekleyen iş akışlarının son durumları rapora işlenecek.
- [ ] Ge et al. uyuşmazlığı için dış uzman/yazar incelemesi istenecek.
- [ ] Öğrenci rapordaki her formülü, SAT maddesini, doğrulama adımını ve sınırlılığı sözlü olarak açıklayabildiğini kontrol edecek.
- [ ] Nihai PDF, sunum ve seçilmiş kanıt/manifest ekleri hazırlanacak.

**Durum:** Bu metin gerçek bulgularla güncellenmiş rapor taslağıdır; bekleyen deneyler, dış inceleme ve başvuruya ait kişisel/okul bilgileri tamamlanmadan nihai başvuru belgesi olarak sunulmamalıdır.
