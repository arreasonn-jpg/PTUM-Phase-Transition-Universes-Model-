# TR-15 Kalanlar ve Q65 (Bolum XIV)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Kalan isler

| # | Kalan | Neden kapanmadi | Q65 icin gerekli |
|---|---|---|---|
| 1 | b_alpha (Phi-psi katsayisinin calismasi) | Kanonik metin karsi-terim tanimlamiyor | Karisik 4-nokta diverjansi veya esdeger sembolik turetme |
| 2 | Vakum karsi-terimi beta_V0 | psi sektorunde V0 kosulu yok | Kanonik sonlu kosul / Phi sektoru ile iliski |
| 3 | Nokta-ayirma penceresi | Lambda/Hcal = 94.6 < 100 | H1 analitik parametriks veya H2 Lambda/Hcal >= 1e3 |
| 4 | psi <T_munu> kovaryant kapanis | Hadamard durumu kanitlanmadi | Nokta-ayirma ile <T_munu> |
| 5 | Geri-tetikleme zinciri | Halka 1 kopuk | 3 ve 4 birlikte |
| 6 | 2-loop potansiyel | Hesaplanmadi | Mertebe bagimliligi olcumu |
| 7 | Karisik sektor kesin kapanis | 2 parametre de yetmiyor | Operator bazisi + karisim matrisi |

## 2. Q65 tek darhogaz

**b_alpha'nin kanonik olarak belirlenememesi.** Bu tek buyukluk kapandiginda
karisik sektorun olcek bagimsizligi kapanir, psi <T_munu> ile Phi kaynagi
arasindaki baglanti kurulabilir hale gelir ve geri-tetikleme zincirinin
halka 1'i baglanabilir. Vakum karsi-terimi ikinci darhogazdir, ancak tek
basina sektorun alan-bagimli gozlenebilirlerini etkilemez.

## 3. Kural hatirlatmasi

- Nokta-ayirma YAPILMADI; "yapildi" denmeyecek.
- Kucuk enerji orani ihmal kaniti degildir.
- Kapanmamis korunum icin geri-tetikleme ilan edilmez.
- Hesaplanamayan katsayi sifirla doldurulmaz.
- Iki yontem celistiginde ortalama ALINMAZ; celiski raporlanir.
