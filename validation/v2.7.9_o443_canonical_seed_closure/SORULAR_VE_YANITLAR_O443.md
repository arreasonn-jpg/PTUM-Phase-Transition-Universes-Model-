# O4.4.3 — Kapanış Soruları ve Yanıtları

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure` · **7 soru**

---

### 1. 1 canonical transfer

**Etiket:** `NUMERICALLY_REPRODUCED`

Birincil P01 kolunda (psi = 0) enerji aktarimi YOKTUR: Q ≡ 0, D ≡ 0, R_Q = 0/0 tanimsiz. Kontrol kolunun g=1 noktasinda (psi_0/psi_min = 0.1411; O4.4/O4.4.1/O4.4.2'nin kullandigi tohum) R_Q(T_c) = +0.006184, isaret degistiren iki bolgenin farkidir ve |R_Q| < 0.01'dir. Ancak deger pencereye GUCLU baglidir: ayni tohumla pencere %3.6 uzatilirsa R_Q = +0.035418 olur; yakinsamis bir buyukluk degildir. Ayrica R_Q bir LINEER TANI buyuklugudur: pencere sonunda kuvartik/kuadratik orani 70 oldugu icin integraller dogrusal rejimin disindaki gec zamanlarca bastirilir; 'fiziksel enerji aktarimi' olarak okunamaz.

### 2. 2 transfer vs growth

**Etiket:** `ANALYTICALLY_DERIVED`

Aktarim kucuklugu ile genlik buyumesi AYNI SEY DEGILDIR. Ayni T_c penceresinde psi genligi 84 kat artar (ln orani = 4.42) iken net aktarim R_Q = +0.006184; cunku I_Q+ = +2.931e+53 ve I_Q- = -2.363e+53 kismen iptal eder (net, mutlak toplamin %10.7'i). Buyume m_eff^2 < 0 ile Hubble sonumlemesinin dengesinden gelir ve net enerji girisine ihtiyac duymaz; Q'nun isareti yalnizca sign(Phi Phi_dot) ile belirlenir

### 3. 3 which valid rows grow

**Etiket:** `NUMERICALLY_REPRODUCED`

Sekiz VALID satirin SEKIZI de buyur: 0,1,6,7,8,12,13,14 (Sturm alt siniri 15.1-58.0 e-kat, gereksinim+G_nl'in cok uzerinde). Ayrica 7 satir (2,3,4,5,9,10,11) matematiksel olarak buyur ama tohumlari kuantum tabaninin altinda oldugu icin fiziksel yorumu yoktur; 6 satir (15-20) ise Grönwall ust siniri gereksinimin ALTIINDA kaldigi icin buyume KANITLANARAK yoktur (NO_GROWTH).

### 4. 4 rows with enough evidence

**Etiket:** `CONDITIONALLY_SUPPORTED`

Fiziksel yorum icin yeterli kanit: A=VALID ve B=GROWTH olan tam 8 satir (0,1,6,7,8,12,13,14) — hepsi BUYUME icin. Enerji AKTARIM ekseni ise bu 8 satirda bile zayiftir: yalnizca isaret yapisi (sign Q = sign(Phi Phi_dot)) saglamdir; buyukluk yalnizca kanonik tohumun temsilci geometrisinde (satir 6) ve YALNIZCA lineer tani olarak raporlanabilir, cunku pencere sonunda kuvartik/kuadratik orani 70'e cikar.

### 5. 5 virial regimes

**Etiket:** `ANALYTICALLY_DERIVED`

Virial formulu yalnizca su dort kosul birlikte saglandiginda gecerlidir: (a) yavas degisen katsayilar, (b) omega^2 > 0 ve >> H^2, (c) >= 10 tam periyot, (d) gecis rejimi sona ermis. PTUM'un enerji penceresinde omega^2/H^2 < 0'dir (asiri sonumlu), periyot ~ 0'dir; dort kosuldan (b) ve (c) saglanmaz, dolayisiyla formul UYGULANAMAZ. %1-4 uyum sabit katsayili sentetik osilatorde (omega^2/H^2 ~ 1.8e5, 40/80/160 periyot) elde edilmistir; hicbir PTUM satirinda DEGIL. Kanonik arka planda olculen: omega^2/H^2(t=0) = -1.030, T_full icinde 0.00 periyot.

### 6. 6 beyond linear boundary

**Etiket:** `UNRESOLVED`

Bilinmeyenler: (i) |psi| > psi_min(Phi) sonrasi kuvartik doyum ve olceklenme, (ii) A dalinin iki-alan entegrasyonu ve psi'nin H'a geri tepkisi, (iii) kuantum-tohumlu buyume, (iv) dogrusal cozumun gecerlilik sinirini asan buyumenin fiziksel akibeti. G_nl = 1.9585 yalnizca DOGRUSAL asamanin tavana kadar yetecegini soyler; otesi hakkinda hicbir sey soylemez. Olculen: global esikte G = 1.9656 (analitik 1.9585 ile %1 icinde); yerel esikte tohum t=0'da esigin %99.5'inde ve kuvartik/kuadratik orani 0.495.

### 7. 7 open math vs physics

**Etiket:** `ANALYTICALLY_DERIVED`

KAPALI (matematik): donusum, Omega^2, enerji ozdesligi, Q, Wronskian, Grönwall kumeleri, 2525.19 cebiri, G_nl, virial formulunun kendisi. ACIK-MATEMATIK: (i) dogrusal olmayan (kuvartik) evrim, (ii) A dalinin iki-alan entegrasyonu, (iii) on-kayit metni ile kodun V_eff karsilastirmasi. FIZIKSEL DOGRULAMAYA BAGIMLI: (i) kuantum-tohumlu buyume, (ii) enerji aktariminin fiziksel buyuklugu, (iii) gecerli arka plan + tam dogrusal olmayan dinamik gerektiren her sonuc.

## Özet tablo

| # | Soru | Etiket |
|---|---|---|
| 1 | Kanonik tohumun enerji aktarımı | `NUMERICALLY_REPRODUCED` |
| 2 | Aktarım ↔ büyüme ilişkisi | `ANALYTICALLY_DERIVED` |
| 3 | Hangi geçerli satırlar büyür | `NUMERICALLY_REPRODUCED` |
| 4 | Fiziksel yorum için yeterli kanıt | `CONDITIONALLY_SUPPORTED` |
| 5 | Virial geçerlilik rejimleri | `ANALYTICALLY_DERIVED` |
| 6 | Doğrusal sınırın ötesi | `UNRESOLVED` |
| 7 | Açık matematik / fiziğe bağlı | `ANALYTICALLY_DERIVED` |

**Hiçbir yanıt fiziksel doğrulama iddiası taşımaz.**
