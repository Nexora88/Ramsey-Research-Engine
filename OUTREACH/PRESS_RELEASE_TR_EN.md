# Basın Bilgi Notu — Ramsey Research Engine

**Tarih:** 23 Aralık 2026  
**Konu:** Açık kaynaklı bir hesaplamalı matematik araştırma platformu

## Başlık önerisi

**Bir açık kaynak projesi, Ramsey teorisinin zor problemlerinden R(5,5)'i bilgisayar destekli yöntemlerle inceliyor**

## Haber özeti

Ramsey Research Engine (RRE), klasik iki renkli Ramsey sayısı R(5,5) üzerine çalışan açık kaynaklı bir hesaplamalı matematik araştırma platformudur. Proje; grafik kuramı, SAT/SMT çözücüleri, C++ hızlandırmalı arama, bağımsız grafik doğrulaması ve kanıt sertifikalarının denetlenmesini bir araya getirir.

R(5,5) için bu projede kullanılan yayımlanmış sınırlar 43 ≤ R(5,5) ≤ 46'dır. RRE bu problemi çözmüş değildir; kesin değeri bulduğunu veya yeni bir Ramsey sınırı kanıtladığını iddia etmez. Amaç, 43 düğümlü olası bir iki-renkli grafiği sistematik biçimde aramak ve her adayın iki renginde de tek renkli K5 bulunmadığını bağımsız olarak doğrulamaktır.

Projenin ayırt edici yaklaşımı, bilgisayar çıktısını tek başına matematiksel kanıt saymamasıdır. Bir SAT modeli tam grafa dönüştürülüp bağımsız denetleyiciden geçirilir. UNSAT sonucu ise yalnızca kullanılan formülün kapsamı için, ayrıca bağımsız kanıt denetleyicisi kabul ettiğinde kanıt olarak kayda alınır. Zaman aşımı, UNKNOWN ve kaynak sınırına ulaşılması matematiksel sonuç olarak sunulmaz.

## Doğrulanmış örnek çalışma

RRE'nin raporladığı sabit-çekirdek deneyinde, dış kaynaklı 328 adet 42 düğümlü örnek için bir yeni düğüm ekleme problemi ayrı ayrı kodlanmıştır. 328 formülün tamamı UNSAT olmuş ve 328 kanıtın tamamı DRAT-trim ile doğrulanmıştır. Bu sonuç yalnızca incelenen 328 örneğin sabit-çekirdek uzantılarını dışlar; 42 düğümlü bütün olası çekirdeklerin eksiksiz sınıflandırıldığı anlamına gelmez ve R(5,5) sınırlarını değiştirmez.

## Neden haber değeri taşıyor?

- Matematiksel bir araştırma sorusuna açık kaynaklı yazılım ve yeniden üretilebilir deneylerle yaklaşılması.
- Grafik doğrulaması ile SAT/SMT kanıt denetiminin aynı araştırma akışında birleştirilmesi.
- Başarısız, yarım kalan ve sonuçsuz deneylerin de kaydedilmesi.
- Bilimsel iddiaların kapsamının ve sınırlarının açıkça belirtilmesi.

## Röportaj / uzman görüşü için önerilen konu

“Bilgisayar destekli matematikte bir arama sonucu ne zaman kanıt olur? Ramsey teorisi üzerinden açık kaynak, SAT çözücüleri ve bağımsız doğrulama.”

## Proje bağlantıları

- Kaynak kodu: https://github.com/Nexora88/Ramsey-Research-Engine
- Çalışma makalesi: https://github.com/Nexora88/Ramsey-Research-Engine/blob/main/paper/RRE_COMPUTATIONAL_FRAMEWORK.md
- Araştırmacı profili / ORCID: https://orcid.org/0009-0009-9921-7990

## Editoryal doğruluk notu

Lütfen projeyi “R(5,5)'i çözdü”, “Ramsey sayısının kesin değerini buldu” veya “yayımlanmış bir teoremi çürüttü” şeklinde tanımlamayın. Bu ifadeler mevcut kanıtların ötesine geçer. Makale henüz hakem değerlendirmesinden geçmemiş çalışma taslağıdır; kalıcı veri arşivi ve DOI tamamlanmadan nihai yayın paketi olarak sunulmamalıdır.

---

# English media summary

The Ramsey Research Engine (RRE) is an open-source computational mathematics project investigating the classical two-colour Ramsey number R(5,5). It combines exact graph validation, SAT/SMT solving, native search, independently checked proof certificates, and reproducible experiment records.

The established interval used by the project is 43 ≤ R(5,5) ≤ 46. RRE has not solved the problem and claims no new Ramsey bound. Its contribution at this stage is an auditable software-and-methods workflow. A reported experiment checked one-vertex extensions of 328 supplied 42-vertex cores; all 328 encoded instances were UNSAT and all 328 certificates passed DRAT-trim. This excludes only those specified fixed-core extensions, not every possible core and not every order-43 colouring.

The project is seeking independent technical review and welcomes careful coverage of how computational experiments are distinguished from mathematical proofs.
