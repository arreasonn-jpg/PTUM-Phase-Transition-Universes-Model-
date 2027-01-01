# TR-07 Noktasal Ayirma Penceresi (Bolum VI)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Gereksinim yeniden turetildi

Nokta-ayirma icin iki kosul ayni anda saglanmalidir:

    Lambda r >= 20      (UV ayrimasi cozulebilsin)
    Hcal r <= 0.2       (nokta ufuk icinde kalsin)

Ortak cozum ancak Lambda/Hcal >= 20/0.2 = **100** ise vardir. Pencere orani:

    r_max/r_min = Lambda / (100 Hcal)

## 2. Olculen deger

Q63 olcumu: Lambda/Hcal = 94.6 (Q64'te yeniden uretildi, TR-10).

    pencere orani = 94.6/100 = **0.9460** < 1  ->  PENCERE YOK
    eksik oran = 0.0540

## 3. Q63'un "0.95 dinamik aralik" degeri neydi?

Uc yorum test edildi:

| Yorum | Sonuc |
|---|---|
| Pencere genisligi | YOK: r_max < r_min, ln genislik negatif |
| Sinir orani | **DOGRU**: 0.95 = Lambda/(100 Hcal) = r_max/r_min |
| Marj | Degil: 1-0.946 = 0.054 ayni sayisal degere karsilik gelir ama anlami pencerenin YOKLUGUDUR |

## 4. Tablo

| Lambda/Hcal | r_min | r_max | pencere orani |
|---|---|---|---|
| 50.0 | 0.400000 | 0.200000 | 0.5000 |
| 94.6 | 0.211416 | 0.200000 | 0.9460 |
| 99.0 | 0.202020 | 0.200000 | 0.9900 |
| 100.0 | 0.200000 | 0.200000 | 1.0000 |
| 200.0 | 0.100000 | 0.200000 | 2.0000 |
| 1000.0 | 0.020000 | 0.200000 | 10.0000 |

## 5. Dal G ve oneri

Dal G (0.95 = sinir orani) secildi. Pencereyi ACmak icin iki yol vardir:
H1) analitik parametriks Delta^{1/2} ile UV ayrimasini buyutmek,
H2) Lambda/Hcal >= 1e3 hedefi (pencere 10x genis olur).
Bu kampanyada nokta-ayirma YAPILMAMISTIR ve "yapildi" olarak raporlanmaz.
