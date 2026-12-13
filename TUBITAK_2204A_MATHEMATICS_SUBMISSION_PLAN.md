# TÜBİTAK 2204-A (2026–2027) — Matematik Alanı Başvuru Planı

**Öğrenci / tek proje sahibi:** Ahmet Eymen Bakraç  
**Proje ekibi:** Tek öğrenci  
**Ana alan:** Matematik  
**Önerilen tematik alan:** Algoritma Tasarımı ve Uygulamaları  
**Çalışma konusu:** Ramsey teorisi, ekstremal çizge kuramı ve iki renkli tam çizge boyamaları  
**Önerilen proje adı:** R(5,5) Ramsey Sayısının Yapısal Grafik Arama Yöntemleriyle İncelenmesi

> Bu belge bir hazırlık planıdır; başvuru formu değildir. Proje sahibi, rapordaki her matematiksel iddiayı, kodu ve sonucu anlayıp savunabilmelidir. Bilinmeyen okul/danışman/tarih bilgileri uydurulmayacaktır.

## 1. Resmî takvim ve uygunluk

- TÜBİTAK'ın 2026–2027 çağrı sayfasında başvuru dönemi 23 Eylül 2026–4 Ocak 2027 olarak ilan edilmiştir.
- Son başvuru: **4 Ocak 2027, saat 17.30** (TYBS üzerinden).
- Türkiye ve KKTC'de öğrenim gören lise öğrencileri başvurabilir; son başvuru günü itibarıyla 20 yaşından gün almamış olma koşulu vardır.
- Bir proje en çok üç öğrenciyle hazırlanabilir; bu proje tek öğrenciyle, Ahmet Eymen Bakraç tarafından yürütülecektir.
- Danışman zorunlu değildir. Varsa danışman ve öğrenci ARBİS kayıtları güncel olmalıdır.
- Proje fikir aşamasında veya devam eden çalışma olarak değil, başvuru tarihinde tamamlanmış araştırma olarak sunulmalıdır.

Resmî başvuru sayfası: https://tubitak.gov.tr/tr/yarismalar/2204-lise-ogrencileri-arastirma-projeleri-yarismasi  
TYBS: https://tybs.tubitak.gov.tr/

## 2. Alan ve tema seçiminin gerekçesi

**Ana alan Matematik** olmalıdır. Çünkü projenin esas araştırma nesnesi bir yazılım ürünü değil; iki renkli tam çizgelerde tek renkli K5 bulunmaması, Ramsey sayısı, çizge değişmezleri, komşuluk yapıları ve matematiksel olarak tanımlanmış aday ailelerdir. SAT çözücüleri ve C++/Python kodu, bu matematiksel soruyu incelemek ve sonlu örnekleri denetlemek için kullanılan araçlardır.

**Önerilen tematik alan: Algoritma Tasarımı ve Uygulamaları.** 2027 proje rehberi bu tematik alan kapsamında ayrık matematik algoritmalarının tasarlanması ve analiz edilmesine açıkça örnek vermektedir. Başvuruda algoritma yazılımının kendisini amaç gibi değil, çizge kuramındaki araştırma sorusunu sınamak için kullanılan yöntem olarak anlat.

Tematik alan seçimi başvuru sonrasında değiştirilemediği için TYBS'ye girmeden önce güncel tematik alan listesini danışmanla birlikte son kez kontrol et.

## 3. Proje başlığı ve araştırma sorusu

**Başlık (15 kelime sınırının altında):**  
R(5,5) Ramsey Sayısının Yapısal Grafik Arama Yöntemleriyle İncelenmesi

**Araştırma sorusu:**  
İki renkli tam çizgelerde tek renkli K5 oluşmasını engelleyen yapısal özellikler ve doğrulanabilir sonlu arama yöntemleri, R(5,5) için 43 düğümlü adayların araştırılmasını nasıl daraltabilir?

**Ölçülebilir alt hedefler:**
1. Kırmızı/mavi kenar boyamasını çizge ve tümleyeni üzerinden matematiksel olarak tanımlamak.
2. Her çizgede ve tümleyeninde K5 bulunmadığını bağımsız kontrol eden doğrulayıcıyı test etmek.
3. McKay tarafından yayımlanmış 328 adet 42 düğümlü referans çizgenin kimliğini, kaynağını ve bütünlüğünü doğrulamak.
4. Bu 328 referansın her birine bir düğüm eklenmesi için oluşturulan iki SAT kodlamasını karşılaştırmak.
5. Her UNSAT sonucunu tam CNF formülüne bağlı bağımsız DRAT-trim kanıt denetimiyle kontrol etmek.
6. Katalog dışı 42 düğümlü çekirdekler için yapısal arama yöntemleri geliştirmek; katalog tamlığının kanıtlanmadığını açıkça belirtmek.

## 4. Raporun TÜBİTAK 2027 rehberine göre yapısı

Resmî rehberin 3.3 bölümündeki sırayı kullan:

1. Proje adı — en fazla 15 kelime.
2. Proje özeti — 150–250 kelime; amaç, yöntem, temel bulgu ve sonuç. En fazla 5 anahtar kelime.
3. Proje amacı — somut, ölçülebilir hedefler.
4. Giriş — literatür, bilinen sonuçlar, açık araştırma boşluğu, araştırma sorusu ve hipotez.
5. Yöntem — çizge tanımı, CNF formülünün kurulması, SAT kodlamaları, deney bütçeleri, bağımsız K5 doğrulaması, kanıt denetimi.
6. İş-zaman çizelgesi — yalnızca gerçekten yapılan ve kalan işler, gerçek tarihlerle.
7. Bulgular — ölçümler, tablolar, grafikler, formül boyutları, süreler, bellek ve doğrulama sonuçları.
8. Sonuç ve tartışma — bulguların araştırma sorusuna cevabı; sınırlılıklar.
9. Öneriler — sonraki araştırma adımları.
10. Kaynaklar — metin içi atıflarla tutarlı APA biçimi.
11. Ekler — gerekli formüller, kanıt özetleri, manifestler ve yeniden üretim talimatları.

Rehberde rapor için 20 sayfalık sınır belirtilmiştir; uzun teknik ekleri başvuru sistemindeki ek belgeler bölümüne koyma şartlarını güncel kılavuzdan kontrol et.

## 5. Matematik alanına uygun değerlendirme odağı

TÜBİTAK 2027 rehberinin Matematik projeleri bölümü, sonuçların ilginçliğini/alan katkısını, yöntemin doğruluğunu ve anlatımın açıklığını vurgular. Ayrıca lise projesinin mutlaka uzman düzeyinde yeni bir teorem üretmesi gerekmediğini; daha büyük bir problemin özel durumlarının, kısmi çözümlerinin veya genel çözüme yönelik adımların araştırılabileceğini açıklar.

TÜBİTAK sayfasının bağlantı verdiği ön değerlendirme formundaki ağırlıklar:
- Problem tanımı ve araştırma sorusu: 20
- Yöntem: 20
- Yaratıcılık ve etki: 30
- Sonuçlar ve tartışma: 30

Bu nedenle raporun en güçlü kısmı, yalnızca RRE yazılımını anlatmak değil; matematiksel modelin neden doğru olduğunu, hangi sınıfı kapsadığını, deneylerin hangi kesin sonucu verdiğini ve neyi kanıtlamadığını göstermektir. Formun çağrı sayfasındaki güncel sürümünü başvuru öncesinde yeniden kontrol et.

## 6. Şu an raporda kullanılabilecek doğrulanmış bulgular

- McKay kaynağından alınan 328 adet 42 düğümlü referans kayıt için veri dosyası kimliği ve SHA-256 sabitlenmiştir. Kaynağın kendisi listenin tam olduğunu garanti etmez.
- İki ayrı sabit-çekirdek uzantı kolu 328/328 kaydı işlemiştir. Her kolda 328 UNSAT, 0 SAT ve 0 inconclusive kaydı raporlanmış; her çekirdeğe ait DRAT-trim denetimleri başarılı olarak kaydedilmiştir.
- Aynı formüller/kanıtlar için bağımsız yeniden kurma ve yeni DRAT-trim denetimi de başarılı olmuştur.
- Bu bulgu yalnızca verilen 328 çekirdeğin tanımlanmış bir düğüm-ekleme uzantı formüllerini dışlar. 328 kayıtlı listenin tam olduğunu göstermez; bütün 43 düğümlü çizgelerin imkânsızlığını kanıtlamaz.
- Uygulanan excess identity, 1–6 düğüm arasındaki 33.867 etiketli basit çizgede sonlu olarak denetlenmiş ve bu aralıkta karşı örnek bulunmamıştır. Bu, 2026 makalesinin tam ispatının yeniden üretildiği anlamına gelmez.
- K24 graph6 üretim/çözümleme sorunu henüz kök neden düzeyinde çözülmemiştir.
- Önceki K43–K45 denemelerindeki UNKNOWN çıktıları ne SAT ne UNSAT kanıtıdır. Yeni K43 kampanyası tamamlanmadan nihai durum yazılmamalıdır.

Her sayı, raporun son sürümünde ilgili Actions run kimliği, artifact, commit, formül/kanıt hash'i ve bağımsız doğrulama çıktısıyla ilişkilendirilmelidir.

## 7. Bilimsel iddia sınırları

Kullanılabilecek ifade:  
“Belirtilen 328 adet yayımlanmış 42 düğümlü referans çizgenin tanımlanan bir düğüm-ekleme uzantıları, oluşturulan iki SAT kodlamasında UNSAT bulunmuş ve ilgili kanıt dosyaları bağımsız DRAT-trim denetiminden geçmiştir.”

Kullanılmayacak ifadeler:
- “R(5,5) çözüldü.”
- “43 düğümlü çizge yoktur.”
- “McKay kataloğu bütün 42 düğümlü çekirdekleri içerir.”
- “UNKNOWN sonucu UNSAT demektir.”
- “Bir yazılım testi matematiksel teoremi kanıtladı.”

## 8. Tek öğrenci projesi ve akademik dürüstlük

- Başvuru sahibi ve öğrenci araştırmacı yalnızca Ahmet Eymen Bakraç olarak yazılacaktır.
- Başka kişilere öğrenci katkısı, ortak yazarlık veya deney yürütücülüğü atfedilmeyecektir.
- Danışman varsa yalnızca gerçekten yaptığı rehberlik belirtilmelidir.
- Açık kaynak çözücüler, yayımlanmış grafikler, algoritmalar ve kanıt denetleyicileri kaynaklarıyla tanıtılmalıdır; bunlar öğrenci tarafından geliştirilmiş gibi gösterilmemelidir.
- Öğrenci, rapordaki matematiksel tanımları, formülleri, kod akışını, deney tasarımını ve sonuçların kapsamını kendi sözleriyle açıklayabilecek durumda olmalıdır.
- Yapay zekâ veya diğer dijital yardımcıların kullanımı varsa, başvuru rehberinin etik hükümleri ve başvuru ekranındaki beyanlar kontrol edilerek kullanım kapsamı şeffaf biçimde kaydedilmelidir. Öğrencinin yapmadığı bir çalışma kendisine mal edilmemelidir.

## 9. Başvuru öncesi tamamlanacaklar

- [ ] 2027 rehberini ve TYBS başvuru kılavuzunu baştan sona kontrol et.
- [ ] Öğrencinin sınıfı, okulu, ili ve iletişim bilgilerini doğru gir.
- [ ] Varsa danışman bilgilerini ve ARBİS kayıtlarını güncelle.
- [ ] Proje zaman çizelgesini gerçek tarihler ve gerçek öğrenci katkısıyla tamamla.
- [ ] K43 kampanyasının son durumunu, ham loglarını ve kanıtlarını incele.
- [ ] PR #78 ve PR #84'ün durumlarını kontrol et; açık PR'ları birleşmiş gibi sunma.
- [ ] Kaynakların tam bibliyografik künyelerini ve erişim tarihlerini tamamla.
- [ ] 150–250 kelimelik son özeti gerçek nihai bulgulara göre yaz.
- [ ] 20 sayfa sınırına ve güncel yükleme şablonuna göre PDF hazırla.
- [ ] Poster ve sözlü sunum için öğrenci tarafından anlaşılmış matematiksel açıklamalar hazırla.
- [ ] Başvuruyu 4 Ocak 2027 17.30'dan önce TYBS'de tamamla ve onay kaydını sakla.

## 10. Resmî kaynaklar

1. TÜBİTAK 2204-A 2026–2027 çağrı ve başvuru sayfası: https://tubitak.gov.tr/tr/yarismalar/2204-lise-ogrencileri-arastirma-projeleri-yarismasi
2. 2027 Proje Rehberi (resmî PDF): https://tubitak.gov.tr/sites/default/files/2026-10/2204A_proje_rehberi_2027.pdf
3. Ön değerlendirme kriterleri (TÜBİTAK çağrı sayfasının bağlantısı): https://tubitak.gov.tr/sites/default/files/2025-11/on_degerlendirme_kriterleri_2025_web.pdf
4. TYBS: https://tybs.tubitak.gov.tr/
