# Q63 - Yonetici Ozeti

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Genel karar

**PARTIALLY_CLOSED**

UV yakinsamasi ve mertebe-8 adiyabatik renormalizasyon kapaniyor; ancak (i) psi sektorunun renormalizasyon olcegi kanonik kaynakta tanimli olmadigi icin sonlu degerler ve Phi kaynagi sema-bagimli, (ii) noktasal ayirmada sigma->0 limiti kurulamadi, (iii) korunum residuali bu cozunurlukte olculemedi. Bu nedenle ne CANONICALLY_CLOSED ne de CONDITIONALLY_CLOSED (Q62) ilan edilebilir; sonuc PARTIALLY_CLOSED.

## Kapanis matrisi

| No | Konu | Deger | Gerekce |
|---|---|---|---|
| 1 | kanonik renormalizasyon kosullari | KOSULLU_KAPANDI | Kanonik kaynaklar psi sektorunun mu_R ve ayirma mertebesini sabitlemez (K07 KAPSAM_DISI, K06/K08 TANIMSIZ); Dal B izlendi, R1/R2/R3 aileleri tanimlandi. |
| 2 | tam noktasal ayirma | KISMI | Kosidans noktasi normalizasyonu birebir tutarli ve kosidans Lambda^2 katsayisi kanonik 1/(8 pi^2 a^2) ile uyusuyor. Ancak sigma->0 limiti kurulamadi (Lambda/Hcal=95 oraninda dinamik aralik faktor 0.95; yerel katsayilar kararsiz). T_munu icin tam parametrix (Delta^{1/2}, V) kurulmadi: TAM noktasal ayirma YOK. |
| 3 | adiyabatik / noktasal karsilastirma | KISMI | Kosidans noktasindaki Lambda^2 katsayisi iki yontemde de kanonik 1/(8 pi^2 a^2) degerini veriyor (Hadamard kosulu). Ancak r-uzayinda log katsayi kararsiz oldugu icin adiyabatik cL ile MUTLAK karsilastirma yapilamadi; rho kanalinda yalniz regulator testi var. Iki yontemin mutlak sonlu parcalari karsilastirilmadi. |
| 4 | <psi^2>_ren | KOSULLU_KAPANDI | Deger sonlu ve UV yakinsak, ancak mu_R ailesi arasinda degisim degerin kendisinden buyuk: sayisal deger sema kosuluna bagli. |
| 5 | rho_ren | KOSULLU_KAPANDI | Mertebe ailesi (6 vs 8) yakinsak, mu_R ailesi degil; deger sema kosuluna bagli. |
| 6 | p_ren | KISMI | Adiyabatik mertebe-8 ile hesaplandi ve N'e bagimli bulundu; noktasal ayirma ile bagimsiz dogrulamasi yok (kappa^4 / uzaysal turev kanali kurulmadi). |
| 7 | UV yakinsamasi | KAPANDI | Ciplak us 4.00 (c4 analitik ile uyusur); cikarilmis ussu (mertebe 8, Lambda=8192) 0.0044; mertebe-4 ve mertebe-8 degerleri %2.7 icinde ortusur; Lambda merdiveni 2048/4096/8192 ile yakinsama; Q62 referans degeri bagimsiz yeniden uretildi (rel 1.4e-4). |
| 8 | kovaryant korunum | KISMI | Order-4 truncation baskin (abs(R4)/abs(R6) ~ 175); order-8 residuali bu cozunurlukte FD belirsizliginden ayrilamiyor ve Lambda olceklemesi ayirt edilemiyor: residual OLCULEMEDI. En olasi kaynak sonlu-mertebe kovaryant olmayan cikarmadir (teshis, kanit degil). Korunum KAPANMADI; Phi degisimi terimi hesaplanmadi. |
| 9 | Phi kuantum kaynagi ve yari-klasik geri tepme | KURULMADI | Kaynak <psi^2>_ren ile dogru orantili; sema aileleri arasindaki yayilim kaynagin kendisinden buyuk. Geri tepme kanonik olarak tanimli degil; 'kucuk oldugu icin ihmal' argumani kullanilmadi. |

## En onemli uc bulgu

1. Kanonik kaynaklar psi sektorunun renormalizasyon olcegini (mu_R) ve ayirma
   mertebesini TANIMLAMAZ. Bu nedenle sonlu parcalar sema ailesine baglidir ve
   aile farki (psi^2 icin rel=1628468.7, rho icin rel=1520054.1) as-subtracted degerin
   kendisinden buyuktur.
2. Q61'in 1.79 ussu, motorunun degistirilmemis kopyasi ile birebir yeniden
   uretildi (1.7943307602844807) ancak Q63 motorunda ayni nominal ayarlarla us
   ~0.622509; us ayrim artefaktidir.
3. Noktasal ayirma icin kosidans noktasi ve Lambda^2 katsayisi kanonik degerle
   dogrulandi; ancak sigma->0 limiti bu Lambda/H oraninda KURULAMADI (dinamik
   aralik faktor 0.95). Korunum residuali bu cozunurlukte OLCULEMEDI: order-4
   truncation baskin, order-8 residuali FD belirsizliginden ayrilamiyor.

## Yasak iddialar

Asagidaki iddialar KULLANILMAMISTIR: tam noktasal ayirma yapildi; T_munu
noktasal ayrimi yapildi; korunum dogrulandi; geri tepme kapandi; benchmark
kanonik sayildi; Q62 sonucu zorla korundu; sema-bagimsiz deger iddiasi.
