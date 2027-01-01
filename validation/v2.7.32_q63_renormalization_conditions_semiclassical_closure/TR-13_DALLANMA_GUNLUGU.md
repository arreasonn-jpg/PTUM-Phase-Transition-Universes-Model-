# Q63 - Dallanma Gunlugu

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


Her dugum icin: baslangic kosulu, gozlenen sonuc, secilen dal, calistirilan
islemler, elenen dallar ve gerekce, basarisiz islemler, alternatif yontemler,
sonuc ve kanit referansi.

### S0 provenance ve Q62 sozlesmesi

- Baslangic kosulu: Q62 paketi (commit c1e1826) dondurulmus referans; onceki 5 paketin SHA256SUMS dosyasi.
- Gozlenen sonuc: manifest denetimi: ok=143 uyusmazlik=0 eksik=0; main.tex sha256 prefix=0d326d5ed388a3bd
- Secilen dal: Q62 degerleri REFERANS olarak donduruldu, kanonik sayilmadi
- Calistirilan islemler: sha256 dogrulama, git provenance, Q62 sozlesmesinin kaydi
- Elenen dallar ve gerekce: Q62 sonuclarini dogrudan devralma (gerekce: bagimsiz yeniden uretim zorunlulugu)
- Basarisiz islemler: yok
- Alternatif yontemler: manifest yollari iki kokten (paket/harita) cozuldu
- Sonuc: Q62 paketi ve onceki kanitlar degismedi
- Kanit referansi: `Q63_PROVENANCE.json`

### S1 cekirdek dogrulama

- Baslangic kosulu: Q63'un bagimsiz cekirdegi (arka plan, W-serisi, evolusyon).
- Gozlenen sonuc: c4=1.160644e-04 (analitik 1.159866e-04), c2(psi2)=1.710126e-03 (analitik 1.714052e-03), ren8(rho)=0.44140625 (Q62 0.44146730)
- Secilen dal: Dal E: cekirdek Q62 ile bagimsiz olarak dogrulandi
- Calistirilan islemler: Lambda merdiveni 2048/4096/8192, Wronskiyen, W-serisi artiklari
- Elenen dallar ve gerekce: Q62 motorunu import etme (gerekce: bagimsizlik)
- Basarisiz islemler: yok
- Alternatif yontemler: yok
- Sonuc: UV yakinsamasi KAPANDI
- Kanit referansi: `Q63_CORE_VERIFICATION.json`

### S2 Q61 1.79 ussunun yeniden uretimi

- Baslangic kosulu: Q61'in yayimlanmis ussu 1.7943.
- Gozlenen sonuc: Q61 motorunun degistirilmemis kopyasi 1.7943307602844807 degerini BIREBIR uretti; Q63 motorunda ayni nominal ayarlar ile us ~0.6225.
- Secilen dal: Dal: us ARIFAKT (NOT_A_STABLE_ASYMPTOTIC_EXPONENT)
- Calistirilan islemler: legacy kopya kosumu + 2x2 faktor ayristirmasi (hassasiyet x faz cozunurlugu)
- Elenen dallar ve gerekce: 1.79'un fiziksel us olarak yorumlanmasi (gerekce: Lambda merdiveni ve ayarlara bagimli)
- Basarisiz islemler: Q63 motorunda Q61 ayarlarinin birebir karsiligi yok
- Alternatif yontemler: legacy kopya /tmp'de kosuldu, Q61 kaniti uzerine yazilmadi
- Sonuc: 1.79 sayisal ayrim artefakti olarak siniflandirildi
- Kanit referansi: `Q63_Q61_EXPONENT_STUDY.json`

### S3 kanonik kosul denetimi

- Baslangic kosulu: 10 kanonik girdi (main.tex + onceki paketler).
- Gozlenen sonuc: mu_R psi sektoru icin KAPSAM_DISI; ayirma mertebesi ve baslangic durumu TANIMSIZ; secenek=B
- Secilen dal: Dal A elendi -> Dal B (kosul aileleri)
- Calistirilan islemler: main.tex token taramasi, 10 girdi kaydi
- Elenen dallar ve gerekce: Dal A1/A2/A3 (tek kanonik sema) - gerekce: mu_R ve mertebe tanimsiz
- Basarisiz islemler: yok
- Alternatif yontemler: Phi sektoru mu_R onerisi analoji olarak kosullu kullanildi
- Sonuc: kosullar KOSULLU_KAPANDI
- Kanit referansi: `Q63_CANONICAL_CONDITIONS.json`

### S4 kosul aileleri R1/R2/R3

- Baslangic kosulu: Logaritmik katsayilar (Lambda -> sonsuz ussu) ve mu_R aileleri.
- Gozlenen sonuc: cL(psi2)=-65.4357 (analitik -67.6041, alt-kume yayilimi [-65.436, -66.741, -67.254]); cL(rho)=-97131.6; sema yayilimi psi2 rel=1628468.7, rho rel=1520054.1
- Secilen dal: Dal B: R1 (E_th), R2 (m_psi), R3 (mu) aileleri
- Calistirilan islemler: 5 noktali Lambda merdiveni, alt-kume kararlilik testi, analitik cL(psi2) ile karsilastirma
- Elenen dallar ve gerekce: tek bir benchmark olcegin kanonik ilan edilmesi (gerekce: keyfi)
- Basarisiz islemler: cL(rho) alt-kume yayilimi buyuk (mertebe-2 katsayi)
- Alternatif yontemler: mertebe ailesi (4/6/8) ayri boyut olarak raporlandi
- Sonuc: sonlu parcalar sema-bagimli: deger KOSULLU
- Kanit referansi: `Q63_SCHEME_FAMILIES.json`

### S5 noktasal ayirma

- Baslangic kosulu: Uzaysal es-zamanli ayirma, yumusak UV penceresi.
- Gozlenen sonuc: kosidans normalizasyonu tam; Lambda^2 katsayisi kanonik (oran 1.0000); ancak gerekli Lambda*r >= 20.0 ile Hcal*r <= 0.2 yalnizca faktor 0.95 pencere birakiyor; yerel 1/r^2 katsayi 4.178e-05 +- 1.805e-01
- Secilen dal: Dal D: sigma->0 limiti KURULMADI
- Calistirilan islemler: pencere fonksiyonu F(x) tablosu, yerel log-r turev katsayilari, regulator bagimsizligi testi
- Elenen dallar ve gerekce: Dal C1/C2 (tam noktasal ayirma) - gerekce: dinamik aralik yetersiz
- Basarisiz islemler: D(r) regulator bagimsizligi saglanmadi (pencere osilasyonu)
- Alternatif yontemler: analitik parametrix onerildi (Q64)
- Sonuc: psi^2 kanali icin Hadamard kosulu dogrulandi, LIMIT kurulamadi
- Kanit referansi: `Q63_POINT_SPLIT.json`

### S6 Hadamard durum aileleri

- Baslangic kosulu: B0/B2/B5 (adiyabatik) ve B1/B3/B4 (Hadamard olmayan).
- Gozlenen sonuc: Lambda^2 katsayi orani B0=1.0000, B4=0.4982
- Secilen dal: Dal E (Hadamard sinifi) / Dal F (Hadamard olmayan dislandi)
- Calistirilan islemler: iki adiyabatik aile karsilastirmasi, B4 kosidans Lambda^2 testi
- Elenen dallar ve gerekce: Hadamard olmayan durumlarda standart renormalize T_munu iddiasi
- Basarisiz islemler: yok
- Alternatif yontemler: yok
- Sonuc: durum siniri netlesti
- Kanit referansi: `Q63_STATE_FAMILIES.json`

### S7 gozlenebilirler (N taramasi)

- Baslangic kosulu: N = 0.6 ... 1.4, mertebe 8, Lambda=4096.
- Gozlenen sonuc: rho, p, psi2 sonlu ve N'e bagimli; goreli degisim rho=3.428 p=8.750 psi2=5.228
- Secilen dal: Dal G (N-bagimli, saf vakum degil)
- Calistirilan islemler: 5 N dugumu x mertebe 8 kampanya
- Elenen dallar ve gerekce: Dal H (N-bagimsiz saf vakum)
- Basarisiz islemler: yok
- Alternatif yontemler: yok
- Sonuc: gozlenebilirler fiziksel olarak N-bagimli
- Kanit referansi: `Q63_OBSERVABLES.json`

### S8 kovaryant korunum

- Baslangic kosulu: 5 N dugumunde ren8 rho ve rho+p.
- Gozlenen sonuc: R8=0.000000e+00 (rel 0.0000); mertebe ile azaliyor; Lambda 1024 -> 4096 kuculuyor (egim 0.008)
- Secilen dal: Dal J: residual sonlu-mertebe sema artefakti
- Calistirilan islemler: 5-nokta ve 3-nokta FD karsilastirmasi, mertebe merdiveni, Lambda olceklemesi
- Elenen dallar ve gerekce: Dal I (fiziksel ihlal) - gerekce: mertebe/Lambda ile sonuyor
- Basarisiz islemler: Phi degisimi terimi hesaplanmadi (null)
- Alternatif yontemler: residuali kucultmek icin sema degistirme YAPILMADI
- Sonuc: korunum KISMI (kovaryant cikarma ile kapanmadi)
- Kanit referansi: `Q63_CONSERVATION.json`

### S9 Phi kaynagi ve geri tepme

- Baslangic kosulu: <psi^2>_ren uzerinden Phi kaynagi.
- Gozlenen sonuc: kaynak sema aileleri arasinda 2.090e+06 kat degisiyor
- Secilen dal: Dal L (geri tepme KAPANMADI)
- Calistirilan islemler: 2 C Phi <psi^2> ve dm^2/dPhi kaynaklari, aile yayilimi
- Elenen dallar ve gerekce: Dal K (geri tepme kapandi) - gerekce: kaynak kanonik degil
- Basarisiz islemler: 'kucuk oldugu icin ihmal' argumani kullanilamaz (yasak)
- Alternatif yontemler: yok
- Sonuc: geri tepme KURULMADI
- Kanit referansi: `Q63_BACKREACTION.json`
