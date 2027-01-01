# TR-05 IKI MOTORUN KARSILASTIRMASI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 5.1 Bagimsizlik beyani

- Motor A: mod-mod adiyabatik (W-serisi) cikarma. Motor B: mod-mod WKB KULLANMAZ; ciplak mod toplamlarindan yalnizca YEREL (polinom + log) terimleri fit ile ayirir.
- Ortak olan: arka plan, mod fonksiyonlari (ciplak toplamlar) ve kappa izgarasi - bunlar FIZIKSEL GIRDI'dir. Iki motor birbirinin fonksiyonunu, JSON'unu veya sonucunu IMPORT ETMEZ (kod duzeyinde ayri bolumler; test `test_engines_do_not_import_each_other` bunu denetler).

## 5.2 Mutlak degerler: sema farki (uyusma iddia EDILMEZ)

| buyukluk | Motor A (8. mertebe, Lambda=2048) | Motor B (c0) | bagil fark |
|---|---|---|---|
| rho | 0.440000 | 3.232540e+05 | 1.000 |

Mutlak degerler UYUSMAZ ve uyusmasi BEKLENMEZ: Motor B'nin c0'i ln Lambda ile dejeneredir (TR-08). Bu fark, iki semanin sonlu yerel terim farkidir.

## 5.3 Sema-bagimsiz kanal: durum farki

Yerel terimler iki durumda AYNI oldugu icin rho(B0) - rho(B5) sema-bagimsiz ve Lambda'dan bagimsiz olmalidir. Bu, iki motorun karsilastirilabildigi tek temiz kanaldir:

| buyukluk | deger | birim |
|---|---|---|
| Delta rho (Motor A, 8. mertebe) | 0.449607 | mu^4 |
| Delta rho (Motor A, 4. mertebe) | 0.449607 | mu^4 |
| Delta rho (Motor B, c0 farki) | 0.184242 | mu^4 |
| oran B/A | 0.4098 | - |
| Delta rho kesme yayilimi (Motor B, ham) | 0.008 | - |

Yorum: iki yol ayni isareti ve ayni mertebeyi veriyor (oran ~0.4), ancak Motor B'nin c0 uzerinden cikarilan fark, c0'in dejenereligi nedeniyle A'ya gore daha az guvenilirdir. Bu yuzden Q62, sayisal anlasma iddiasini YALNIZCA Delta rho kanalinda ve O(1) oraninda tutuyor; mutlak degerde anlasma iddia edilmiyor.

## 5.4 Ortak gecerlilik bolgesi

- Motor A: Lambda >= 512 (adiyabatik), yeterli adim sayisi.
- Motor B: Lambda >= 1024 (yerel fit icin 9 nokta; alt ucta adiyabatik olmayan bolge fiti bozuyor).
- Kesisim: Lambda in [1024, 2048]. Bu bolge disinda karsilastirma YAPILMADI ve rapor edilmedi.

Kanit: evidence/Q62_ENGINE_COMPARISON.json (sha256 6c0ed0cb0bed3811...) ; evidence/Q62_ENGINE_B_LOCAL_FIT.json (sha256 09720caadf18bdad...)
