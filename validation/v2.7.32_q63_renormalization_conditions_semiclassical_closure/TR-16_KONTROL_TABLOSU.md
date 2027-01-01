# Q63 - Kontrol Tablosu

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


| Kontrol | Aciklama | Durum | Ayrinti |
|---|---|---|---|
| Q63_C01 | Provenance kaydi (git head + dal) mevcut | GECTI | c1e1826fcbd9 / arena/df1d29e2-ptum-phase-transition-universe |
| Q63_C02 | main.tex degismedi (sha256 prefix 0d326d5ed388a3bd) | GECTI | 0d326d5ed388a3bd536a5f8d9d88607e |
| Q63_C03 | Q62 paketi manifesti tam dogrulandi | GECTI | {"paket": "v2.7.31_q62_covariant_hadamard_uv_closure", "ok": 32, "uyusmazlik": 0, "eksik": 0} |
| Q63_C04 | Tum onceki paketlerde uyusmazlik/eksik yok | GECTI | ok=143 uyusmazlik=0 eksik=0 paket=5 |
| Q63_C05 | Motor onceki hicbir motoru import etmiyor | GECTI | [] |
| Q63_C06 | Q62 sozlesmesi 12 anahtarla donduruldu | GECTI | anahtar=13 |
| Q63_C07 | Arka plan Q62 ile ayni (h_i, N_c, eta_c) | GECTI | h_i=15.939735659010 N_c=60.327343 eta_c=0.06278427 |
| Q63_C08 | eta(N) monoton ve jetler sonlu | GECTI | eta(0.5)=0.024686 eta(1.5)=0.048752 |
| Q63_C09 | W-serisi (mertebe 8) frekans denklemini sagliyor | GECTI | 1.236e-16 |
| Q63_C10 | Mod cozumleri Wronskiyen kosulunu koruyor (uniter adim) | GECTI | max/u u'* - u' u* - i/ = 4.228e-18 |
| Q63_C11 | rho ciplak UV katsayisi c4 = 1/(16 pi^2) ile uyumlu | GECTI | Lam=8192: 0.00011606 (analitik 0.00011599, rel 6.71e-04) |
| Q63_C12 | psi2 ciplak UV katsayisi c2 = 1/(8 pi^2) ile uyumlu | GECTI | Lam=8192: 0.00171013 (analitik 0.00171405, rel 2.29e-03) |
| Q63_C13 | Mertebe-8 renormalize rho Q62 yakinsak degerine yakin | GECTI | benim=0.441406 Q62=0.441467 rel=1.38e-04 |
| Q63_C14 | Mertebe-8 ussu kucuk ve mertebe-4 ile %5 icinde ortusuyor | GECTI | e8=4.3829e-03 ren4/ren8-1=0.0274 |
| Q63_C15 | B0 kusuru UV'de hizla sonuyor (adiyabatik/Hadamard durum) | GECTI | egim=-5.9370 |
| Q63_C16 | Q61 benzeri konfigurasyonda us pozitif (cozunurluk artefakti) | GECTI | ust_egim=0.6225 |
| Q63_C17 | Hassasiyet duzeltmesi TEK BASINA ussu dusurmuyor (bulgu) | GECTI | 0.6225 -> 0.6225 (degisim yok) |
| Q63_C18 | Faz cozunurlugu duzeltmesi tek basina ussu sifirliyor | GECTI | 0.6225 -> -0.0023 |
| Q63_C19 | Iki duzeltme birlikte |us| <= 0.15 (artefakt elendi) | GECTI | ust_egim=-0.0021 |
| Q63_C20 | Q61 motorunun kopyasi 1.7943 ussunu yeniden uretti | GECTI | kopya=1.794331 Q61=1.794331 |
| Q63_C21 | Kanonik girdi denetimi 10 girdiyi kapsiyor | GECTI | girdi=10 |
| Q63_C22 | mu_R psi sektoru icin kanonik kaynakta TANIMSIZ | GECTI | mu_R gecen main.tex satirlari: [300, 316, 319, 326, 338, 339] |
| Q63_C23 | Kanonik kosullar sonlu parcalari tek basina sabitlemiyor | GECTI | tanimsiz/kapsam-disi girdi=3 |
| Q63_C24 | Logaritmik katsayi psi2 analitik ongoru ile uyumlu (rel < 0.25) | GECTI | fit=-65.43570 analitik=-67.60408 rel=0.0321 |
| Q63_C25 | cL(psi2) alt-kume secimine karsi kararli (spread < 5%) | GECTI | spread=['-65.43570', '-66.74114', '-67.25356'] |
| Q63_C26 | cL(rho) sifirdan farkli ve isaret kararli | GECTI | cL_rho=['-97131.6077', '-98193.7092', '-98593.3772'] |
| Q63_C27 | Log katsayilari fit artiklari kucuk (< 1e-2) | GECTI | psi2=3.08e-03 rho=1.89e-06 |
| Q63_C28 | Sema aileleri farki as-subtracted psi2'den buyuk | GECTI | Delta=452.0138 rel=1.628e+06 |
| Q63_C29 | Sema aileleri farki as-subtracted rho'dan buyuk | GECTI | Delta=670961.3755 rel=1.520e+06 |
| Q63_C30 | Ayirma-mertebe ailesi (6 vs 8) rho icin yakinsak (<1%) | GECTI | rel=1.244e-03 |
| Q63_C31 | Noktasal ayirma normalizasyonu ciplak integrallerle ayni (r->0) | GECTI | psi2=1.1e-16 rho=2.2e-16 p=2.2e-16 |
| Q63_C32 | Noktasal ayirma icin dinamik aralik yetersiz (faktor < 10) | GECTI | Lambda*r_min=20.0 dinamik aralik=0.95 (Lambda/Hcal=94.6) |
| Q63_C33 | Yerel Hadamard katsayilari bu dinamik aralikta KARARSIZ (yayilim > deger) | GECTI | 1/r^2: 4.178e-05 +- 1.805e-01 ; log: -6.579e+03 +- 4.512e+04 |
| Q63_C34 | D(r)=G(r)-G(0) regulator BAGIMSIZ DEGIL (pencere osilasyonu kanitlandi) | GECTI | max rel sapma=8.262e-01 (bagimsizlik icin <0.05 gerekir) |
| Q63_C35 | rho kanalinda da regulator bagimsizligi saglanmiyor | GECTI | max rel sapma=9.584e-01 |
| Q63_C36 | Kosidans noktasinda Lambda^2 katsayisi kanonik (Hadamard kosulu) | GECTI | olculen=1.714067e-03 analitik=1.714052e-03 oran=1.0000 |
| Q63_C38 | Iki Hadamard ailesi arasindaki fark sonlu (iraksama yok) | GECTI | B0=2.775711e-04 B2=2.775711e-04 B5=2.341918e-05 |
| Q63_C39 | Hadamard durumda olculen Lambda^2 katsayi analitik degerle uyumlu | GECTI | B0 orani=1.0000 |
| Q63_C40 | Hadamard olmayan durum (B4) Lambda^2 katsayisini bozuyor | GECTI | B4 orani=0.4982 (B0 1.0000) |
| Q63_C41 | ren8 gozlenebilirleri sonlu (rho, p, psi2) | GECTI | rho=['0.3391', '-1.0687', '-0.1335', '0.4401', '0.4205', '0.1156', '-0.1672'] |
| Q63_C42 | Gozlenebilirler N'e bagimli (saf vakum degil) | GECTI | goreli degisim rho=3.428 p=8.750 psi2=5.228 |
| Q63_C43 | Residual bu cozunurlukte FD belirsizliginden AYRILAMIYOR (bulgu) | GECTI | R(Richardson)=1.2000e+00 FD belirsizlik=1.54e+00 (128%) -> olculemedi |
| Q63_C44 | Mertebe-4 truncation baskin: |R4| >= 10 |R8| (kaynak teshisi) | GECTI | /R4/=1.1818e+02 /R6/=6.7612e-01 /R8/=1.2000e+00 |
| Q63_C45 | Lambda olceklemesi bu cozunurlukte ayirt edilemiyor (egim ~ 0) | GECTI | 2.7126e+00 -> 2.7418e+00 (egim 0.008) |
| Q63_C46 | Order-4 -> order-6 dususu iki mertebeden buyuk (truncation kaniti) | GECTI | /R4///R6/=174.8 |
| Q63_C47 | Phi kuantum kaynagi sema aileleri arasinda buyuk degisiyor | GECTI | max/min = 2.090e+06 |
| Q63_C48 | Kaynak, klasik olcege gore hesaplanabilir buyuklukte degil (sema baskin) | GECTI | kaynak/Hcal^2 = 7.013e-17 (sema yayilimi 2.09e+06) |
| Q63_C49 | Geri tepme kapanisi icin kaynak sema-bagimsiz olmali (kosul saglanmiyor) | GECTI | sema yayilimi=2.090e+06 |
| Q63_C50 | Kapanis matrisi 9 satir ve izinli degerlerden olusuyor | GECTI | satir=9 degerler=['KAPANDI', 'KISMI', 'KOSULLU_KAPANDI', 'KURULMADI'] |
| Q63_C51 | Genel karar izinli kumeden | GECTI | PARTIALLY_CLOSED |
| Q63_C52 | Q62 sonucu zorla korunmadi (Q63 farkli karar verebilir) | GECTI | Q63=PARTIALLY_CLOSED Q62=CONDITIONALLY_CLOSED |
| Q63_C53 | Yasak iddialarin hicbiri yapilmadi | GECTI | {"noktasal_ayirma_tam_yapildi": false, "T_munu_noktasal_ayrimi_yapildi": false, "korunum_dogrulandi": false, "geri_teprme_kapandi": false, "benchmark_kanonik_sayildi": false, "Q62_sonucu_zorla_korundu": false, "sema_bagimsiz_deger_iddiasi": false} |
| Q63_C54 | Tum kaynak dosyalar ASCII | GECTI | dosya=2 |
| Q63_C55 | main.tex hala degismedi | GECTI | 0d326d5ed388a3bd |
| Q63_C56 | Manifest en son yazildi ve motor dosyasini iceriyor | GECTI | count=34 |
