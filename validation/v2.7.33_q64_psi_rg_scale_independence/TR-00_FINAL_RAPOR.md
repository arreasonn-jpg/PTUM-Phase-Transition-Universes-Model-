# Q64 Nihai Rapor: psi Sektoru Renormalizasyon Grubu, Olcek Bagimsizligi ve Kovaryant Kapanis

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 0. Kisa sonuc

Genel karar: **RG_CONDITIONALLY_CLOSED**

Q64 kampanyasinin sorusu su idi: psi sektorunun renormalizasyon yapisi,
kanonik bir sema olmadan tutarli bir RG cercevesinde orgutlenebilir mi ve
fiziksel gozlenebilirler uygun kosullar altinda olcekten bagimsiz kilinabilir
mi? Yanit, ayrimli bir EVET'tir: alan-bagimli tum gozlenebilirler icin olcek
bagimsizligi 1-loop'da TAM olarak saglanir; ancak (a) psi sektorune kanonik
bir mu_R atanamaz, (b) enerjinin KENDISI yalnizca psi sektorunde tanimli
olmayan bir vakum karsi-terimi verilirse bagimsizdir. Bu nedenle kapanis
KOSULLUDUR; kanonik kapanis degildir.

Kanonik bir mu_R ZORLANMAMISTIR (kampanya kurali). "mu_R secmek" ile "sonlu
karsi-terimleri belirlemek" ayrimi Bolum 6'da tablo halinde korunmustur.

## I. BILIMSEL SONUCLAR

1. **Kanonik kaynak psi sektorune olcek atamaz.** main.tex'te mu_R yalnizca
   Phi sektorunun Coleman-Weinberg potansiyelinde gecer (S1/R01, KAPSAM_DISI).
   On girdinin dordu TANIMSIZ, biri KAPSAM_DISI, biri benchmark'tir.
2. **Beta-fonksiyonlari kanonik sektorden dogrudan turetilemez, ancak dogru
   kuantum sayimi ile MS-bar degerleri CW yapisindan DOGRULANIR.** Naif yol
   (beta'lari 1-loop potansiyeline de uygulamak) mu_R'ye siddetle bagimli,
   isaret degistiren bir "gorunur calisma" verir; kapali formu
   b_m2 = m^2/(ln(m^2/mu_R^2) - 1) olup bir beta-fonksiyonu OLAMAZ. Dogru
   sayimda (betalar TREE potansiyeline) F(phi;mu_R) = mu_R dV/dmu_R alandan
   BAGIMSIZ hale gelir: 1.99572e-13 duzeyinde. Bu, MS-bar betalarini bagimsiz olarak
   dogrular.
3. **Geriye kalan tek terim alan-bagimsiz bir sabittir:** F = -m^4/(32 pi^2).
   Bu, vakum enerjisi karsi-terimidir (beta_V0 = m^4/(32 pi^2)). Alan
   turevleri olan gozlenebilirlerde (psi^2, rho - rho_vac, p) bu sabit duser;
   enerjinin kendisinde dUSmez. Bu, psi sektorunun ongoru gucunun neden
   "kosullu" oldugunun TAM aciklamasidir ve Q63'un sema yayilimini niteliksel
   olarak aciklar.
4. **Karisik Phi-psi sektoru tek calisma parametresi ile kapanmaz:** artik
   0.029801 (kesme duzeyinin cok uzerinde). Iki parametre (b_m2, b_alpha) ile
   0.003670'ye iner; tam kapanmaz. Gerekli b_alpha ~ 6.11298e-06 KOSULDUR, kanonik
   sektorden turetme DEGILDIR.
5. **Nokta-ayirma penceresi YOKTUR ve bu yeniden turetildi.** Lambda r >= 20
   ve Hcal r <= 0.2 ortak cozumu Lambda/Hcal >= 100 gerektirir; olculen 94.6
   degerdir. Q63'un 0.95 "dinamik aralik" degeri bir MARJ degil, iki sinirin
   ORANIDIR: r_max/r_min = Lambda/(100 Hcal) = 0.9460 < 1. Eksik oran yuzde 5.40.
6. **Iz (trace) kimligi:** radyasyon caginda eps - 3p = 0 oldugu icin iz
   baglasimli her kaynak Q = K_ (eps - 3p) tanim geregi sifirdir. Toplam
   korunum ozdesligi gecerlidir; psi sektorunun TEK BASINA korunumu sonlu
   kosullara baglidir (KISMI).
7. **Q63 bagimsiz bir calistirmayla bit-bit yeniden uretildi** (ren8, c4,
   c2(psi2), cL fit ve analitik). Ancak motor Q63 cekirdeginin yeniden
   turetilmis halidir: AYNI sayisal sema kullanilir. Bagimsiz sayisal sema
   degildir; bu sinirlama raporlarda korunmustur.
8. **Geri-tetikleme zinciri kurulmamistir:** halka 1 (psi <T_munu>) sonlu
   kosullara bagli oldugu icin zincir kopar. Kucuk enerji orani
   (rho_psi/rho_Phi = 1.58314e-15) ihmal kaniti SAYILMAMISTIR.

## II. DALLANMA GUNLUGU (ozet)

| Bolum | Karar | Gerekce |
|---|---|---|
| III | Dal A3 + Dal B | Kanonik mu_R yok; olcek yalnizca Phi sektorunde |
| IV | Dal C -> Dal D | Naif turetme mu_R'ye bagimli; beta'lar DIS_GIRDI |
| V | Dal E | Alan-bagimli kalinti makine hassasiyetinde sifir |
| VI | Dal G | 0.95 = sinir orani; pencere yok |
| VII | Tablo (24 satir) | Beta'lar RG_DERIVED, sonlu parcalar aile-bagimli |
| VIII | Dal I (KISMI) | Iz kimligi tam; sektor korunumu kosullu |
| IX | Dal L | Zincir halka 1'de kopuk |
| Ayrintili gunluk: TR-14_DALLANMA_GUNLUGU.md | | |

## III. MUHENDISLIK VE PROVENANCE

- Depo: arrearonn-jpg/PTUM-Phase-Transition-Universes-Model-, dal
  arena/df1d29e2-ptum-phase-transition-universe, taban 45562b7 (Q63 final).
- main.tex sha256 oneki: 0d326d5ed388a3bd (beklenen 0d326d5ed388a3bd) -> DEGISMEDI.
- Onceki 6 paket (Q58-Q63) manifest denetimi: ok=179, uyusmazlik=0, eksik=0.
- Motor: code/ptum_q64_psi_rg.py (56 kontrol, hepsi gecti). Onceki hicbir
  motor import edilmez (kontrol C05).
- Kanit: 16 JSON. Rapor: 16 TR-*.md. Test: tests/test_ptum_q64_psi_rg_scale_
  independence.py (depo kokunde).
- Manifest EN SON yazilir ve kendisini/SHA256SUMS'i icermez.

## IV. TAMAMLANANLAR

- 10 kalemlik kaynak denetimi (konum + matematik tanim + kanit duzeyi + eksik bilgi).
- Beta-fonksiyonu turetme denemesi ve basarisizlik kanitinin KAPALI FORMU.
- Dogru kuantum sayimi ile MS-bar betalarinin CW RG denklemi uzerinden dogrulanmasi.
- Vakum karsi-teriminin degerinin tespiti (beta_V0 = m^4/(32 pi^2)).
- Olcek aileleri R1/R2/R3 (CONDITIONAL_SCHEME) ve gozlenebilir yayilimlari.
- Karisik sektor icin minimum calisma parametresi sayisi ve gerekli b_alpha.
- Nokta-ayirma penceresinin yeniden turetimi ve 0.95'in anlami.
- Iz kimligi, kalinti serisi analizi, Q62 uyusmazliginin korunmasi.
- Phi geri-tetikleme zincirinin 5 halka olarak belgelenmesi ve kopuk halka.
- Q63'un bit-bit yeniden uretimi + 12 satirlik karar matrisi + 56 kontrol + 25 test.

## V. KALANLAR

- Karisik sektorun b_alpha'sinin gercek degeri (kanonik girdilerle hesaplanamaz).
- Vakum enerjisi icin kanonik sonlu kosul.
- Nokta-ayirma: pencere yok; H1 (analitik parametriks) veya H2 (Lambda/Hcal >= 1e3).
- psi sektorunun <T_munu> ile tam kovaryant kapanis (nokta-ayirma olmadan iddia edilmedi).
- 2-loop potansiyel / 2-loop beta'lar (mertebe bagimliligi olcumu icin).

## VI. Q65 TEK DARBOGAZ

Q65'in tek darhogazi: **karisik Phi-psi sektorunun Psi(Phi) katsayisinin
calismasinin (b_alpha) kanonik olarak belirlenememesi**. Bu belirlenmeden
(i) karisik sektorun olcek bagimsizligi kapanmaz, (ii) psi <T_munu> ile
Phi kaynagi arasindaki kovaryant baglanti kurulamaz, (iii) geri-tetikleme
zinciri halka 1'de kopuk kalir. Vakum karsi-terimi ikinci, fakat bagimsiz
bir darhogazdir; tek basina sektor gozlenebilirlerini etkilemez.

## VII. KARAR MATRISI (12 satir)

| No | Baslik | Durum |
|---|---|---|
| M01 | Kaynak denetimi (10 girdi, main.tex) | KAPANDI |
| M02 | psi icin kanonik mu_R | EKSIK |
| M03 | Dallanma karari (A3 + B) | KAPANDI |
| M04 | beta-fonksiyonlari: tek-skaler sektor | KOSULLU_KAPANDI |
| M05 | beta-fonksiyonlari: Phi-psi karisik sektor | KISMI |
| M06 | Olcek bagimsizligi: tek-skaler sektor | KOSULLU_KAPANDI |
| M07 | Olcek bagimsizligi: karisik sektor | KAPANMADI |
| M08 | Dal E/F karari | E |
| M09 | Nokta-ayirma penceresi Lambda/Hcal >= 100 | YENIDEN_TURETILDI_YOK |
| M10 | Korunum ozdesligi (w=1/3 -> Q=0) | KAPANDI |
| M11 | Phi geri-tetikleme zinciri | KURULMADI |
| M12 | Q63 bagimsiz yeniden uretim | KISMI |

Gerekce:
- Alan-bagimli gozlenebilirler icin olcek bagimsizligi 1-loop'da TAM (C24/C26)
- Kalan tek terim alan-bagimsiz vakum sabiti; beta_V0 kanonik metinde YOK (C27)
- psi sektorune kanonik mu_R atanamiyor -> R1/R2/R3 kosullu aileler (C08/C20)
- Karisik sektor tek parametre ile kapanmiyor; b_alpha KOSUL olarak nicelendi (K01/K02)

## VIII. KONTROL VE TEST SAYILARI

- Kontroller: 56/56 basarili (kanit: Q64_CHECKS.json).
- Testler: 27 adlandirilmis test (tests/test_ptum_q64_psi_rg_scale_independence.py).
- Kanit dosyasi: 16.

## IX. YONTEMSEL NOT

Kampanya boyunca hicbir katsayi "sayiyi tutturmak" icin secilmedi; hesaplanamayan
buyuklukler sifirla doldurulmadi (Q64_DAL_D.json: 7 girdi, hicbiri EVET degil).
Iki yontem celistiginde (S2 naif vs S4 dogru sayim) ortalama ALINMADI; celiski
bir bulgu olarak raporlandi (TR-03).
