# TR-12 Karar Matrisi ve Kontroller (Bolum XII)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. 12 satirlik karar matrisi

| No | Baslik | Durum | Gerekce |
|---|---|---|---|
| M01 | Kaynak denetimi (10 girdi, main.tex) | KAPANDI | 10/10 girdi konumlandi; 4 TANIMSIZ, 1 KAPSAM_DISI |
| M02 | psi icin kanonik mu_R | EKSIK | Kanonik metin psi sektorune olcek atasamaz (R01) |
| M03 | Dallanma karari (A3 + B) | KAPANDI | Dal A3 (olcek yalnizca Phi'de) + Dal B (R1/R2/R3, CONDITIONAL_SCHEME) |
| M04 | beta-fonksiyonlari: tek-skaler sektor | KOSULLU_KAPANDI | Naif yol (beta'lar tam V'ye) mu_R'ye bagimli gorunur calisma verir -> Dal C->D; dogru kuantum sayimi ile MS-bar betalari CW RG denklemini makine hassasiyetinde dogrular (sema varsayimi altinda) |
| M05 | beta-fonksiyonlari: Phi-psi karisik sektor | KISMI | Yalniz alpha*m_psi^2 kombinasyonu; tek parametreli RG degismezligi tutmuyor |
| M06 | Olcek bagimsizligi: tek-skaler sektor | KOSULLU_KAPANDI | 5 olcekte kayma < 1e-2 (b_m2,b_lam calistirilmis) |
| M07 | Olcek bagimsizligi: karisik sektor | KAPANMADI | Ayni olcek ailesinde gozlenebilirler birlikte sabitlenemiyor |
| M08 | Dal E/F karari | E | >=3 olcek, calistirilmis baglasimlar, kalinti, mertebe, gecerlilik penceresi |
| M09 | Nokta-ayirma penceresi Lambda/Hcal >= 100 | YENIDEN_TURETILDI_YOK | 94.6 < 100 -> pencere YOK; 0.95 sinir oranidir |
| M10 | Korunum ozdesligi (w=1/3 -> Q=0) | KAPANDI | Kimlik gecerli; sektor korunumu sonlu kosullara bagli |
| M11 | Phi geri-tetikleme zinciri | KURULMADI | Halka 1 (psi <T_munu>) kapali degil; kucuk oran kanit sayilmadi |
| M12 | Q63 bagimsiz yeniden uretim | KISMI | Ayni sayisal sema; sayisal degerler korundu, bagimsiz sema degil |

Kapanan satir: 7/12 ; genel karar: **RG_CONDITIONALLY_CLOSED**.

## 2. Kontrol tablosu (56 kontrol)

| No | Durum | Aciklama |
|---|---|---|
| Q64_C01 | GECTI | Provenance kaydi (git head + dal) |
| Q64_C02 | GECTI | main.tex degismedi (0d326d5ed388a3bd) |
| Q64_C03 | GECTI | Q63 paketi manifesti tam dogrulandi |
| Q64_C04 | GECTI | Onceki 6 pakette uyusmazlik/eksik yok |
| Q64_C05 | GECTI | Motor onceki hicbir motoru import etmiyor |
| Q64_C06 | GECTI | Q63 sozlesmesi donduruldu (19 anahtar) |
| Q64_C07 | GECTI | Kaynak denetimi 10 girdiyi kapsiyor |
| Q64_C08 | GECTI | psi icin mu_R kanonik kaynakta yok (KAPSAM_DISI) |
| Q64_C09 | GECTI | lambda_psi operatoru var, degeri benchmark |
| Q64_C10 | GECTI | Sonlu kosullar icin kanonik girdi eksik (>=2 tanimsiz) |
| Q64_C11 | GECTI | Kesikli 1-loop RG denklemi TAM cozulebilir -> GORUNUR calisma |
| Q64_C12 | GECTI | Gorunur calisma mu_R'ye SIDDETLE bagimli (isaret+genlik) -> beta degil |
| Q64_C13 | GECTI | Kapali form dogrulandi: b_m2^app = m^2/(ln(m^2/mu_R^2) - 1) |
| Q64_C14 | GECTI | Gorunur ve MS-bar beta'lar arasinda isaret celiskisi |
| Q64_C15 | GECTI | Leading-log ozdesligi d/dm2[cL(V)] = -M^2/(16 pi^2) (rel < 1e-8) |
| Q64_C16 | GECTI | Dis MS-bar girdileri boyut/isaret/perturbatif gecerlilik testini geciyor |
| Q64_C17 | GECTI | Dal C -> Dal D gecisi gerekceli: gorunur cozum kanoniklestirilmedi |
| Q64_C18 | GECTI | Dal D tablosu 7 eksik girdiyi siniflandiriyor (sifir doldurma yok) |
| Q64_K01 | GECTI | Karisik sektorde TEK calisma parametresi yetmiyor (artik > kesme duzeyi) |
| Q64_K02 | GECTI | Karisik sektor 2 parametre ile 5x iyilesiyor ama TAM kapanmiyor |
| Q64_C20 | GECTI | Uc olcek ailesi (R1,R2,R3) tanimli ve CONDITIONAL_SCHEME etiketli |
| Q64_C21 | GECTI | Gozlenebilirler mu_R'ye bagimli (yayilim > 1e-3) |
| Q64_C22 | GECTI | mu_R secimi sonlu karsi-terimleri BELIRLEMEZ (ayni mu_R, farkli O) |
| Q64_C23 | GECTI | R3 grid'i R1/R2'yi kapsiyor |
| Q64_C24 | GECTI | F(phi) ALANDAN BAGIMSIZ (rel < 1e-12) -> MS-bar betalari CW RG denklemin |
| Q64_C25 | GECTI | Kalan terim tam olarak -m^4/(32 pi^2) SABITI (vakum karsi-terimi) |
| Q64_C26 | GECTI | Alan-bagimli gozlenebilirler (d/dm2, d/dphi) icin olcek bagimsizligi TAM |
| Q64_C27 | GECTI | Vakum enerjisi icin sonlu kosul kanonik metinde YOK -> sektor KOSULLU |
| Q64_C28 | GECTI | Mertebe bagimliligi: alan-bagimli kalinti makine hassasiyetinde (lambda' |
| Q64_C29 | GECTI | Gecerlilik penceresi hesaplandi (>= 8 dekad) |
| Q64_C30 | GECTI | Gereksinim Lambda/Hcal >= 100 yeniden turetildi |
| Q64_C31 | GECTI | Olculen Lambda/Hcal = 94.6 < 100 -> pencere YOK |
| Q64_C32 | GECTI | Q63'un 0.95 degeri pencere ORANIDIR (sinir orani), marj degil |
| Q64_C33 | GECTI | Eksik oran nicelendi (5.40%) |
| Q64_C34 | GECTI | H2 hedefi Lambda/Hcal >= 1e3 -> pencere 10x genis |
| Q64_C35 | GECTI | Iz kimligi: w=1/3 icin eps-3p=0 -> Q=0 (K_'den bagimsiz) |
| Q64_C36 | GECTI | Kalinti serisi sinirli azaliyor (oran > 1) |
| Q64_C37 | GECTI | Ampirik yakinsama mertebesi pozitif ve O(1-4) (duzenli yakinsama) |
| Q64_C38 | GECTI | Richardson siniri sifirla TUTARLI ancak hata cubugu degerden buyuk |
| Q64_C39 | GECTI | Q62 kalinti degeri (-0.095) yeniden uretilmedi |
| Q64_C40 | GECTI | Geri-tetikleme zinciri 5 halka olarak belgelendi |
| Q64_C41 | GECTI | Kucuk oran kanit olarak KULLANILMADI (beyan edildi) |
| Q64_C42 | GECTI | Zincir halka 1 (psi <T_munu>) kapali degil -> zincir TAM degil |
| Q64_C53 | GECTI | Bolum VII tablosu 24 satir ve yalnizca izinli etiketler |
| Q64_C54 | GECTI | Beta'lar AILE-BAGIMSIZ (RG_DERIVED); sonlu parcalar aile-bagimli |
| Q64_C55 | GECTI | Vakum ve b_alpha hicbir ailede kanonik girdilerle hesaplanamaz |
| Q64_C43 | GECTI | Arka plan Q63 ile ayni (a_ref=2.718273, Hcal_ref=43.30180) |
| Q64_C44 | GECTI | ren8(rho) Q63 degeri yeniden uretildi (rel < 1e-6) |
| Q64_C45 | GECTI | UV katsayilari c4, c2(psi2) analitik ongoruyle uyumlu (rel < 5e-3) |
| Q64_C46 | GECTI | Log katsayisi cL(psi2) analitikten 3.21% sapmis (Q63 ile ayni) |
| Q64_C47 | GECTI | ren8 ussu (Lambda ladder) kucuk |
| Q64_C48 | GECTI | Sembolik: d/dm2[cL(V)] = -M^2/(16 pi^2) kesin dogrulandi |
| Q64_C49 | GECTI | Sembolik: b_m2^app kapali formu ve mu_R bagimliligi (beta degil) |
| Q64_C50 | GECTI | Karar matrisi 12 satir |
| Q64_C51 | GECTI | Genel karar kanonik kapanis DEGIL (kosullu) |
| Q64_C52 | GECTI | Karisik sektor + geri-tetikleme acik -> tam kapanis iddia edilmedi |
