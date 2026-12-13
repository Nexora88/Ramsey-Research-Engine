# TÜBİTAK 2204-A Sunum Planı ve Jüri Hazırlığı

**Proje:** R(5,5) Ramsey Sayısının Yapısal Çizge Arama Yöntemleriyle İncelenmesi  
**Hedef:** 8–10 dakikalık anlaşılır sunum + matematiksel çapraz sorguya hazırlık  
**Not:** Bu metin sunum taslağıdır. Son K43 iş akışları ve dış uzman incelemesi tamamlandığında sayısal sonuçlar güncellenmelidir.

## Sunumun ana mesajı

“R(5,5)'i çözdüm” değil; “43 düğümlü bir tanık aramak için yapısal olarak daraltılmış, bağımsız doğrulamalı bir araştırma yöntemi geliştirdim; belirli çekirdekleri ve yerel arama komşuluklarını kanıtlı biçimde eledim; katalog dışı çekirdekler hâlâ açık.”

## Slayt akışı

### 1. Başlık ve araştırma sorusu
- R(5,5) Ramsey Sayısının Yapısal Çizge Arama Yöntemleriyle İncelenmesi
- Soru: 43 düğümde kırmızı veya mavi tek renkli K5 içermeyen bir çizge bulunabilir mi?
- Kesin değer bilinmiyor; bilinen sınırlar 43 ≤ R(5,5) ≤ 46.

**Konuşma notu:** “Amacım R(5,5)'i çözdüğümü iddia etmek değil; 43 düğümlü bir örneğin bulunması için matematiksel yapıyı kullanan bir arama ve doğrulama yöntemi geliştirmek.”

### 2. Ramsey problemi nedir?
- Altı kişilik parti probleminde her ikili ya tanışır ya tanışmaz.
- Altı kişide mutlaka üç kişinin birbirini tanıdığı veya üç kişinin birbirini tanımadığı bir üçlü vardır: R(3,3)=6.
- R(5,5) aynı soruyu beş kişilik gruplar için sorar.

**Konuşma notu:** “K5, beş düğümün her çiftinin birbirine bağlı olduğu tam çizgedir. Kırmızı K5 veya mavi K5 oluşmasını istemiyoruz.”

### 3. Çizge modeli
- 43 düğüm.
- Her düğüm çifti arasında bir kenar: 903 kenar.
- Her kenar kırmızı veya mavi.
- Geçerli tanıkta ne kırmızı çizge ne de tümleyeni K5 içermeli.

**Görsel önerisi:** 5 düğümlü bir K5 ve 43 düğümlü soyut ağ çizimi. Kenar renkleri örnek amaçlı olsun; gerçek bir K43 tanığı gibi sunulmasın.

### 4. Neden bütün 903 kenarı aramadım?
- Gelişigüzel tam arama çok büyük.
- Bilinen 42 düğümlü geçerli çekirdek sabitlenir.
- Yeni düğümün çekirdeğe bağlandığı yalnızca 42 kenar değişkendir.
- Çekirdekteki her kırmızı/mavi K4, yeni düğümün aynı renkle dördüne bağlanmasını yasaklayan bir SAT maddesi üretir.

**Tahtada anlat:** Yeni düğüm x, çekirdekteki a,b,c,d düğümleri kırmızı K4 ise x'in bu dördüne de kırmızı bağlanması yasaktır. Böylece kırmızı K5 oluşur.

### 5. Doğrulama zinciri
- SAT: geçerli bir bağlantı modeli bulunabilir.
- UNSAT: yazılan formülün çözümü yoktur.
- Ancak UNSAT sonucunu tek başına kabul etmiyoruz.
- DRAT-trim, çözücünün verdiği kanıtı aynı CNF'ye karşı bağımsız kontrol eder.
- SAT modeli çıkarsa tüm 43 düğümlü çizge ayrıca RRE doğrulayıcısından geçirilir.
- UNKNOWN/zaman aşımı sonuç değildir.

**Konuşma notu:** “Çözücüye güvenmek yerine, çözücünün iddiasını kontrol eden ayrı bir kanıt denetleyicisi kullanıyorum.”

### 6. 328 çekirdek deneyinin sonucu
- 328 temsilci çekirdek.
- Temel kodlama: 328 UNSAT / 328 DRAT doğrulaması.
- Güçlendirilmiş komşuluk aralığı kodlaması: 328 UNSAT / 328 DRAT doğrulaması.
- Bağımsız yeniden kurulum: 328/328 formül ve kanıt denetimi.
- Sonuç yalnızca bu çekirdeklerin bir düğümlü uzatmalarına aittir.

**Konuşma notu:** “Bu güçlü ama sınırlı bir sonuç. 328 kayıt bütün 42 düğümlü çizgelerin tam listesi olarak kanıtlanmış değil.”

### 7. Diğer deneyler ve ne anlama geldikleri
- Tek-köşe kesiti dönüşümleri: 13.776 deneme, yeni geçerli çekirdek yok.
- 12 benzersiz K43 adayı: 8 yerel onarım denemesi; 6 kanıtlı yerel UNSAT, 2 UNKNOWN, 4 bütçe nedeniyle denenmedi.
- Altı UNSAT sonucu yalnızca altı belirli onarım komşuluğunu eler.
- Cube-and-Conquer/LRAT zinciri 3 değişkenli, 8 maddeli küçük testte çalıştı; K43 ölçeğinde kanıt hazır değildir.

### 8. Ge et al. (2022) Example 6.2 denetimi
- Makale Example 6.2 için 1 kırmızı ve 8 mavi K5 bildiriyor.
- İki ayrı RRE uygulaması 962.598 beşli altkümeyi taradı.
- İki uygulama da 1 kırmızı ve 11 mavi K5 buldu.
- Fazladan iki mavi K5: (13,16,17,21,22) ve (16,17,21,22,25).
- Bunlar maviye çevrilen (21,22) kenarını içeriyor.

**Konuşma notu:** “Bu, örnek düzeyinde bir sayım uyuşmazlığıdır. Makalenin ana teoreminin yanlış olduğunu kanıtlamaz. Dış uzman incelemesi henüz alınmadı.”

### 9. Sonuç, sınırlar ve sonraki adım
- RRE belirli 328 çekirdeği ve belirli yerel arama komşuluklarını eledi.
- Henüz doğrulanmış K43 tanığı yok.
- 328 çekirdek kataloğunun eksiksizliği kanıtlanmadı.
- Öncelik: katalog dışı çekirdeklerin kapsanması ve bilinen 656 çekirdeğin iki-kenar-değişimi komşuluklarının bağımsız yeniden üretimi. Circulant aile tam taramayla elenmiştir.

### 10. Öğrencinin katkısı ve yapay zekâ kullanımı
- Öğrenci araştırma sorusunu, ana stratejiyi, hangi yapısal ailelerin önceliklendirileceğini ve hangi kanıt standardının aranacağını belirledi.
- Kod taslağı, hata ayıklama ve dokümantasyonda yapay zekâ destekli geliştirme asistanı kullanıldı.
- Kodun tamamının öğrenci tarafından tek başına yazıldığı iddia edilmiyor.
- Öğrenci, sunduğu her matematiksel ve teknik iddiayı açıklayabilmeli; üçüncü taraf yazılımları ve yapay zekâ yardımını açıkça belirtmeli.

## Jürinin sorabileceği sorular

### 1. “Bu projede matematiksel katkın ne?”
**Yanıt çerçevesi:** “Hazır çözücüleri çalıştırmak tek başına araştırma katkısı değildir. Ben araştırma sorusunu 42 düğümlü çekirdeklerin 43 düğüme uzatılması biçiminde daraltmayı, K4 kümelerinden SAT kısıtları çıkarmayı, hangi yapısal ailelerin deneneceğini ve hangi kanıt standardının kabul edileceğini belirledim. Uygulama kodunda yapay zekâ destekli yardım kullandım; bunu gizlemiyorum.”

### 2. “Neden Glucose4, Z3 veya cvc5 değil?”
**Yanıt çerçevesi:** “Uzatma problemi Boolean değişkenlerden ve CNF maddelerinden oluştuğu için Glucose4 gibi doğrudan SAT çözücüleri bu alt problem için uygundur. Z3 ve cvc5 daha genel SMT sistemleridir; farklı gösterimler ve karşılaştırmalı kontroller için değerlidir. Seçim, hangi formülün ve hangi kanıt çıktısının gerektiğine göre yapılır. Hiçbir çözücünün UNKNOWN sonucu UNSAT sayılmaz.”

### 3. “UNSAT ne demek?”
**Yanıt çerçevesi:** “Yalnızca kurduğum tam formülün çözümü olmadığını söyler. Formülün doğru kurulduğunu ve kapsamının ne olduğunu ayrıca kanıtlamam gerekir. Bu yüzden CNF hash'i, DRAT kanıtı ve bağımsız DRAT-trim denetimi saklanır.”

### 4. “Derece sınırı 18–24 nereden geliyor?”
**Yanıt çerçevesi:** “R(4,5)=25 bilinen sonucunu kullanıyorum. Bir düğümün 25 veya daha fazla kırmızı komşusu olsaydı, bu 25 komşu içinde ya kırmızı K4 ya da mavi K5 bulunurdu. Kırmızı K4, merkez düğümle birleşince kırmızı K5 oluşturur; mavi K5 ise zaten yasaktır. Bu nedenle kırmızı derece en fazla 24'tür. Aynı argüman mavi için de geçerlidir. İki derece toplamı 42 olduğundan her biri en az 18 olmalıdır.”

### 5. “DRAT-trim neyi doğruluyor?”
**Yanıt çerçevesi:** “SAT çözücüsünün ürettiği DRAT kanıtının, belirtilen CNF formülünün UNSAT olduğunu gerçekten gösterip göstermediğini denetler. Çekirdek kataloğunun eksiksizliğini veya matematiksel modelin yanlışsız kurulduğunu tek başına doğrulamaz.”

### 6. “Neden yalnızca 328 çekirdek?”
**Yanıt çerçevesi:** “Kullandığım McKay veri kümesinde 328 temsilci bulunuyor. Her çekirdeğin renk tümleyeni de geçerli olduğundan renk değiştirme simetrisiyle 656 renkli kayıt temsil ediliyor. Fakat kaynak, başka 42 düğümlü çizgelerin bulunmadığının kanıtı değil. Katalog tamlığı ayrı bir araştırma sorusu.”

### 7. “Ge et al. makalesini çürüttün mü?”
**Yanıt çerçevesi:** “Hayır. Yalnızca Example 6.2'deki K5 sayımını iki ayrı uygulamayla yeniden taradım ve makalenin bildirdiği sayıdan farklı bir sonuç aldım. Ham listeler ve hash'ler saklandı. Makalenin ana teoremi hakkında olumsuz bir iddia kurmuyorum; dış uzman incelemesi bekliyorum.”

### 8. “Circulant grafiği nasıl tanımlarsın?”
**Yanıt çerçevesi:** “43 köşeyi bir çember üzerinde 0–42 diye numaralandırıyorum. İki köşe arasındaki en kısa döngüsel uzaklık 1–21 arasındadır. Kenarın rengi yalnızca bu uzaklığa bağlıysa çizge circulanttır. Renkleri ters çevirme simetrisiyle bir uzaklık sınıfını sabitleyip tüm temsilcileri sayabiliyorum.”

### 9. “Circulant aileyi elemek ne demek?”
**Yanıt çerçevesi:** “Renk tümleyeni simetrisiyle 1.048.576 temsilciyi taradım. Derece sınırını sağlayan 646.646 temsilcinin her birinde bağımsız doğrulanan tek renkli K5 tanığı buldum. Bu yalnızca circulant aileyi eler; circulant olmayan K43 grafiklerini değil.”

### 10. “Neden 328 UNSAT sonucu R(5,5)'i çözmüyor?”
**Yanıt çerçevesi:** “Çünkü yalnızca bilinen 328 temsilci 42 düğümlü çekirdeğin bir düğümle uzatılmasını eledim. 328 çekirdeğin bütün olası 42 düğümlü çizgeleri kapsadığı kanıtlanmadı. Katalog dışında bir çekirdekten gelen K43 olasılığı açık.”

### 11. “UNKNOWN ne anlama gelir?”
**Yanıt çerçevesi:** “Çözücü verilen zaman veya kaynak bütçesinde karar veremedi. Ne SAT ne UNSAT sonucudur; matematiksel eleme olarak kullanılamaz.”

### 12. “Yapay zekâ tam olarak ne yaptı?”
**Yanıt çerçevesi:** “Kod taslağı, sözdizimi, hata ayıklama ve dokümantasyonda geliştirme asistanı olarak kullanıldı. Araştırma sorusu ve stratejik yönlendirme bana aitti. Yapay zekâ yardımını saklamıyorum; kullandığım üçüncü taraf araçları ve doğrulama zincirini de raporda belirtiyorum.”

### 13. “Bir K43 tanığı bulsaydın ne değişirdi?”
**Yanıt çerçevesi:** “43 düğümlü, iki renkte de K5 içermeyen bir çizge R(5,5) için alt sınırı 44'e çıkarırdı. Böyle bir tanık henüz bulunmadı.”

## Çalışma planı: jüriye gerçekten hâkim olmak için

| Gün | Konu | Kendini sınama |
|---|---|---|
| 1 | Ramsey sayıları, R(3,3)=6, tam çizge | R(3,3)=6 örneğini kâğıtta çizerek açıkla. |
| 2 | K5, tümleyen çizge, derece ve komşuluk | Bir 6 düğümlü kırmızı/mavi örnekte tümleyen çizgeyi çiz. |
| 3 | K4'ten K5'e uzatma mantığı | Bir kırmızı K4 için yeni düğümün neden dört kırmızı kenarla bağlanamayacağını anlat. |
| 4 | SAT, CNF, değişken ve madde | K4 yasaklama kuralını dört değişkenli madde olarak yaz. |
| 5 | CDCL, Glucose4, Z3/cvc5, UNKNOWN | SAT/UNSAT/UNKNOWN farkını örnekle anlat. |
| 6 | DRAT-trim, hash, bağımsız doğrulama | Bir CNF hash'i ile proof hash'inin neden ayrı olduğunu açıkla. |
| 7 | Ge Example 6.2 ve rapor sınırları | İki ek K5'i ve bunun neden ana teoremi çürütmediğini anlat. |

**Belgesel/izleme önerisi:** *N Is a Number: A Portrait of Paul Erdős* (1993), matematik araştırmasının kültürünü ve Erdős'ün çalışma tarzını anlamak için izlenebilir; Ramsey probleminin teknik öğretimi yerine geçmez. Teknik hazırlık için Ramsey kuramı, çizge kuramı, SAT/CNF ve DRAT/LRAT konularında üniversite ders anlatımlarını tercih et. İzlediğin her kaynak için öğrendiğin üç kavramı kendi cümlelerinle yaz.

## Jüri önünde kullanılabilecek dürüst açıklama

“Bu çalışmada araştırma sorusunu, ana yapısal stratejileri, deney önceliklerini ve doğrulama gereksinimlerini ben belirledim. Kod taslağı, hata ayıklama ve dokümantasyon aşamalarında yapay zekâ destekli araçlardan geliştirme asistanı olarak yararlandım. Kodun tamamının tek başıma yazıldığını iddia etmiyorum. Üretilen bileşenleri testler, farklı uygulamalar ve bağımsız kanıt denetleyicileriyle kontrol ettim; kullandığım araçları ve katkılarını raporda açıkça belirttim.”

**Bu ifadeyi ancak her cümlesini kendi deneyiminle doğrulayabiliyorsan kullan.** Jüriye ezberlenmiş metin değil, gerçekten anlayıp açıklayabildiğin yöntem ve sonuçlar güven verir.
