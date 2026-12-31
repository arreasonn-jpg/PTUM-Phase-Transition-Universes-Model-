# Q63 - Fiziksel Renormalizasyon Kosullari, Noktasal Ayirma ve Yari-Klasik Geri Tepme Kapanis Kampanyasi

Surum: v2.7.32 | Sem a: `ptum.q63/v1.0`

Arastirma sorusu: psi sektorunun renormalize gozlenebilirleri, fiziksel
renormalizasyon kosullari altinda kovaryant korunum ve Phi geri tepmesi ile
tutarli bir yari-klasik sistem olusturuyor mu?

Genel karar: **PARTIALLY_CLOSED** (Q62: CONDITIONALLY_CLOSED; Q62 sonucu zorla
korunmadi).

## Yapi

```
code/
  ptum_q63_semiclassical_closure.py   motor (S0..S10, 55 kontrol)
  make_reports.py                     TR rapor ureteci + manifest (EN SON)
evidence/                             14 kanit JSON
TR-01..TR-16_*.md                     Turkce raporlar (ASCII)
SHA256SUMS / Q63_MANIFEST.json        manifest (kendisini icermez)
```

## Bolumler

| Bolum | Icerik |
|---|---|
| S0 | provenance, Q62 sozlesmesi (dondurulmus), 5 onceki paketin hash denetimi |
| S1 | cekirdek dogrulama: c4 = 1/(16 pi^2 a^4), c2(psi^2) = 1/(8 pi^2 a^2), ren8(rho) |
| S2 | Q61'in 1.7943 ussunun yeniden uretimi + 2x2 faktor ayristirmasi |
| S3 | kanonik renormalizasyon kosulu denetimi (10 girdi, main.tex satirlari) |
| S4 | kosul aileleri R1/R2/R3, logaritmik katsayilar cL(psi^2), cL(rho) |
| S5 | noktasal ayirma motoru (uzaysal ayirma, yumusak UV penceresi) |
| S6 | Hadamard durum aileleri; Hadamard olmayan durumda Lambda^2 katsayisi testi |
| S7 | renormalize gozlenebilirler (N taramasi, mertebe 8) |
| S8 | kovaryant korunum residualinin bilesenlerine ayristirilmasi |
| S9 | Phi kuantum kaynagi ve yari-klasik geri tepme |
| S10 | 9 satirli kapanis matrisi + genel karar + ozet + manifest |

## Kapanis matrisi (ozet)

| No | Konu | Deger |
|---|---|---|
| 1 | kanonik renormalizasyon kosullari | KOSULLU_KAPANDI |
| 2 | tam noktasal ayirma | KISMI |
| 3 | adiyabatik / noktasal karsilastirma | KISMI |
| 4 | <psi^2>_ren | KOSULLU_KAPANDI |
| 5 | rho_ren | KOSULLU_KAPANDI |
| 6 | p_ren | KISMI |
| 7 | UV yakinsamasi | KAPANDI |
| 8 | kovaryant korunum | KISMI |
| 9 | Phi kaynagi + yari-klasik geri tepme | KURULMADI |

## Temel sonuclar

- Q62'nin ren8(rho) = 0.4414673 degeri bagimsiz olarak 0.44140625 olarak
  yeniden uretildi (rel 1.4e-4).
- Q61'in 1.7943 ussu, Q61 motorunun degistirilmemis kopyasi ile BIREBIR
  yeniden uretildi; Q63 motorunda ayni nominal ayarlarda us 0.6225 ve faz
  cozunurlugu duzeltmesi tek basina ussu -0.0023'e indirir (hassasiyet tek
  basina yetmez).
- psi sektoru icin mu_R kanonik kaynakta TANIMSIZ (main.tex yalnizca Phi
  sektorunun CW potansiyelinde mu_R ~ E_th der). Sema aileleri arasindaki fark
  as-subtracted degerin kendisinden buyuktur.
- Noktasal ayirmada kosidans normalizasyonu ve Lambda^2 katsayisi kanonik
  degerle uyusur; ancak Lambda/Hcal = 95 oraninda sigma->0 limiti
  KURULAMAMISTIR (dinamik aralik faktor 0.95).
- Korunum residuali sonlu-mertebe adiyabatik cikarmanin kovaryant olmamasi
  (sema artefakti) olarak teshis edildi; kovaryant cikarma ile kapatilmadi,
  Phi degisimi terimi hesaplanmadi.
- Geri tepme KURULMADI: kaynak <psi^2>_ren sema aileleri arasinda cok degisiyor.

## Yasak iddialar

Tam noktasal ayirma yapildi; T_munu noktasal ayrimi yapildi; korunum
dogrulandi; geri tepme kapandi; benchmark kanonik sayildi; Q62 sonucu zorla
korundu; sema-bagimsiz deger iddiasi -- HICBIRI KULLANILMAMISTIR.

## Calistirma

```
python3 code/ptum_q63_semiclassical_closure.py   # ~5-6 dakika
python3 code/make_reports.py                     # raporlar + manifest (EN SON)
python3 -m pytest tests/test_ptum_q63_semiclassical_closure.py -q
```
