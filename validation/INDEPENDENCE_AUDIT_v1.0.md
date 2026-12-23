# PTUM Independence Audit v1.0 — Test Bağımlılık ve Doğrulama Döngüsü Denetimi

**Başlangıç girdisi:** `358bf93dfe5f9a2d606d3cb0fcf6feee226d2e67` (PR #36 head, doğrulandı — §1)
**Kapsam:** 61 test dosyası, **673 toplanan test** (parametrize dahil), `ptum_validation_checks.py`, ana fizik kodu, NPZ/JSON üreticileri, rapor zinciri.
**Makinece matris:** `validation/independence_matrix_v1.0.json` (her test: kategori, veri kaynağı, üretici modül, sınıflandırma gerekçesi;8 bağımlılık grafiği;9 döngüsellik kaydı).
**Kural:** Test PASS ≠ fiziksel iddia VALIDATED. Bu denetim yeni fiziksel iddia üretmez.

---

## 1. Sınıflandırma sonuçları (673 test)

| Kategori | Adet | Pay |
|---|---|---|
| SAME_IMPLEMENTATION_CROSSCHECK | **437** | %64.9 |
| SYNTHETIC_FIXTURE | 93 | %13.8 |
| INDEPENDENT_ANALYTIC | **73** | %10.8 |
| INDEPENDENT_NUMERICAL | **31** | %4.6 |
| REGRESSION_ONLY | 39 | %5.8 |
| PHYSICAL_CLAIM_UNTESTED (birincil kategori) | 0 | — |
| **Toplam** | **673** | %100 |

**PHYSICAL_CLAIM_UNTESTED notu:** Bu kategori hiçbir testin birincil kategorisi olarak atanmadı — bir test çalışırken aynı anda "test edilmemiş" olamaz. Bunun yerine **fiziksel iddia-boşluk listesi** olarak `independence_matrix_v1.0.json → physical_claim_gaps` altında5 kayıt tutuldu (G7 kuantum attractor, G9 posterior, G5 kozmolojik-bias annihilation, G6 tam relic, G2/G3 Friedmann-fizik).

**Sınıflandırma yöntem şeffaflığı:** kritik60 dosyanın tamamı için **elle denetlenmiş override** (gerekçe test-başına kayıtlı), kalan testler için **anahtar-kural** sınıflandırma (JSON `classification_rules` içinde belgelendi); her testin `basis` alanı gerekçesini taşır.

---

## 2. Denetim sorularının cevapları

**(a) Test edilen sonuç hangi fonksiyondan geliyor?**
Üretici modül haritası `files[] → producer_modules` altında. Örnek: gate3 testi → `ptum_gate3_conservation_audit` + `ptum_sector_currents`; entropy testi → `ptum_thermal_history`; v1.0 paketi → `ptum_validation_checks` (+ okuyucu: `reports/kz_stage1/*.npz`).

**(b) Beklenti bağımsız analitik ifadeden mi, aynı fonksiyonun tekrar çağrısından mı?**
73 test bağımsız analitik/gerçek-kapalı-form bekler (§3 tablosu); 437 test aynı fonksiyonun çıktısını kendi eşikleriyle doğrular (§4 tablosu).

**(c) Test ile kanıt üreticisi aynı yardımcı fonksiyonu kullanıyor mu?**
Evet — en kritik durumlar §5 döngüsellik listesinde (C1–C8). Örnek: `stage1_json_reproduction` settled-mask kuralını üreticiyle **aynı algoritmayla** yeniden uygular (aynı kural, bağımsız spesifikasyon değil).

**(d) Veri gerçek simülasyon mu, sentetik fixture mı?**
`tests[] → data_source`: SYNTHETIC (93), ARCHIVED (kz_stage1 paketi vb.), PRODUCED_IN_TEST (içinde mini-koşu yapan testler: gate63D, gate7 nogo, proxy-fluid lattice, resonance), IN_MEMORY_PRODUCER_CALL (çoğu).

**(e) Fixture'ın fiziksel kapsamı nedir?**
Öne çıkanlar: düzlem/silindir/küre (coarea/geometry — kapalı-form geometri), doğrusal rampa (quench), bilinen-gerçeklikli MCMC zincirleri (araç doğrulaması), yapılandırılmış coarsening/çeviri senaryoları (sınıflandırıcı). **Hiçbiri kozmolojik koşu değil** — kapsam test docstring'lerinde beyan edilmiş.

**(f) Tolerans nereden?**
Dış kaynak: kapalı-form (coarea <%2, det=1±1e-8), PDG benzeri sabitler (g* ±0.1), istatistiksel bant (4/√N+5%), üretim-içi-öngörülen ölçek (DOP853 rtol=1e-7 ile uyumlu1e-6/1e-9 eşikleri), doğrulama-paketi eşikleri (`test_ptum_validation_checks` docstring'inde ölçülerek sabitlendi — **dış referans değil, ölçüm-türevli** kabul edilmeli).

**(g) Fiziksel iddia mı, kod davranışı mı?**
§6 fiziksel-idddia tablosu: yalnız coarea/simetri/anomali/Floquet-asimptotik gibi13 aile **bağımsız-analitik** olarak fiziksel-formüle dayanır; geri kalan büyük kısım kod-davranışı/regresyondur.

**(h) Aynı varsayım farklı dosyalarda tekrar edilip bağımsız kanıt gibi sunuluyor mu?**
**Evet, iki yerde:** (i) A/H (C_wall) varsayımı stage4_geometry + network_diagnostics + bias_scan'te aynı tanımla tekrar ediyor — bağımsız doğrulama DEĞİL, tek tanımın çok-yerde kullanımı (tanım tek, kaynak çoğalması yanlış-bağımsızlık yaratmaz ama dikkat ister); (ii) Friedmann H=√(ρ/3M̄²) hem üretici hem v1.0 testinin kaynağı — "bağımsız" gibi görünen iki kontrol aynı algebraik kerevede. Kayıt: C2.

---

## 3. Bağımsız kanıt zincirleri (INDEPENDENT_ANALYTIC / INDEPENDENT_NUMERICAL)

| # | Zincir | Bağımsız beklenen kaynak | Test |
|---|---|---|---|
| I1 | Coarea duvar-alanı | kapalı-form düzlem alanları 2/L, 2√3/L + monoton merdiven | `test_ptum_wall_area_coarea` (SYNTHETIC veri, ANALITIK beklenen) |
| I2 | Geometri T1–T4 | küre R/2, silindir R, genlik-değişmezliği, 1/a seyrelmesi | `test_ptum_stage4_geometry` |
| I3 | SM anomali/şarj | tam rasyonel aritmetik | `test_ptum_sm_charge_check`, consistency anomali testleri |
| I4 | Floquet | simplektik det(M)=1; dar-bant μ_z/\|q\|→0.5 | `test_ptum_resonance_relic` + consistency Mathieu |
| I5 | Çözücü-köprüsü | **Radau ↔ DOP853** aynı homojen çözümde | `test_ptum_consistency::test_radau_and_dop853_agree...` (tek bağımsız-çözücü kanıtı) |
| I6 | Izgara yakınsaması | k-grid16/32/64 en-ince çift <1e-3 | `test_ptum_resonance_relic` |
| I7 | dt/tolerans yakınsaması | sıra>1.3 + monotoniklik + çift-sayım negatif kontrol | gate3 audit testi |
| I8 | Relik seyrelme kimliği | ×2 doğrusallık (kapalı-form) | `compute_relic_abundance_budget` testi |
| I9 | g* asimptotikleri |106.75/10.75/3.363/3.909 dış sabitler | `test_ptum_thermal_history` |
| I10 | Kink denklemi/tansiyon | statik KG çözümü ↔ enerji integrali (iki ayrı hesap) | consistency duvar testleri |
| I11 | ΔV=2εv | analitik bölünme | `test_small_explicit_bias...` |
| I12 | MCMC aracı | bilinen-gerçeklik sentetik zincirler (R-hat/ESS) | `test_ptum_mcmc_convergence` (ARAÇ only) |
| I13 | **Bu denetimin kalibrasyonu** | kapalı-form radyasyon çözümü (a=√τ, ρ=3/4τ², M̄=μ=1) + bozuk-veri negatif kontrol | `test_ptum_independent_convergence` (YENİ,4 test) |

## 4. Döngüsel/aynı-uygulama ana-izgili gruplar (özet — tam liste C1–C9)

- **v1.0 paketi (C1, C2):** reproduksiyon beklenenleri üretici algoritmasının yeniden uygulaması; Friedmann residual üreticinin algebraik H'sini test eder (kablo-düzeni tutarlılığı, fizik değil).
- **Gate2 audit (C3):** beklenenler aynı audit fonksiyonundan; dış çıpa: Wronskian<1e-6 + politika bayrakları.
- **Gate3 akımlar (C4):** ΣQ=0 **kuruluş-gereği** (sahip sektör = negatif toplam); bağımsızlık: negatif kontrol + rastgele inhomogeneous4-vektörler. **Bağımsız türetim-türetim karşılaştırması YOK.**
- **G8 entropi (C5):** S_com tanımı ODE içindeki s(T) ile aynı.
- **G5 geometri (C6):** A ve R_curv **aynı** Gaussian coarea ağırlıklarını paylaşır (tasarım kararı, docstring'de beyanlı) → birbirinden bağımsız DEĞİL; dual-area (son-nokta ΔV) prensibi farklı ama **aynı-alanda coarea↔dual çapraz-karşılaştırma testi YOK** (boşluk).
- **KZ spektrum (C7):** ölçülen/hedef oranı üretici içinde; test yalnız istatistiksel bandı yeniden kurar.
- **Proxy düzlem-dalga (C8):** beklenen aynı snapshot bileşenlerinden.
- **v1.0 yorum hatası (C9):** §5 düzeltmesi.

---

## 5. Kritik düzeltme (Audit bulgusu): v1.0 FD yorumu

v1.0 raporu, süreklilik FD residual'unun (kötü durum ~7.2e-2) **"≈3.5 nokta/dönem osilasyon alt-örnekleme"** ile açıklamıştı. Bu denetim ölçümü çürütüyor:

- `rho_total` gecikme-ayrıştırılmış yüksek frekans enerji kesimi (>1 rad/τ): **1.5e-7**;
- göreli osilasyon maksimumu (7 koşu): **≤1.4e-4 < 1e-3 eşik** → **çözümlenen periyodik bileşen YOK** (`samples_per_period = NOT_APPLICABLE`);
- FD nokta-başı argmax: **τ=0.5** (6/7 koşuda aynı; velocity koşusunda1.3e-3) → hata **başlangıç geçişinin eğrilığınden** (τ≲1.5), alt-örneklemeden değil.

Rakamlar (7.2e-2 FD,3.35e-4 integral) değişmez; **yalnız nedensellik yorumu düzeltilir**. v1.0 dosyası tarihsel kanıt olarak değiştirilmedi (C9).

---

## 6. Fiziksel iddia ↔ kanıt sınıfı (özet)

| Fiziksel iddia | En iyi kanıt sınıfı | Statü |
|---|---|---|
| Coarea alanı ölçer (sentetik geometride) | INDEPENDENT_ANALYTIC | VALIDATED (sentetik kapsam) |
| SM anomali/şarj iptali | INDEPENDENT_ANALYTIC (tam rasyonel) | VALIDATED (klasik aksiyon düzeyi) |
| Floquet dar-bant asimptotiği + det(M)=1 | INDEPENDENT_ANALYTIC | VALIDATED (matematiksel) |
| Homojen arka-plan çözücü-tutarlılığı | INDEPENDENT_NUMERICAL (Radau↔DOP853) | VALIDATED (homojen domen) |
| ΣQ_i^ν=0 (5 sektör) | ALGEBRAIC + negatif kontrol | PROVISIONAL (kuruluş-gereği; bağımsız türetim yok) |
| Friedmann/süreklilik/genişleme (arşiv Stage-1) | SAME_IMPL + bağımsız-ifade (integral) | CODE_LEVEL consistency; **fiziksel doğrulama değil** |
| Entropi korunumu (g* geçişleri) | SAME_IMPL (iç tutarlılık) + dış g* çıpaları | PROVISIONAL |
| w=1/3 proxy/attractor | sentetik kontroller + karakterizasyon bantları | **PHYSICAL_CLAIM_UNTESTED** (kuantum tohumu yok) |
| Ωχh² (PTUM relic) | analitik kimlik + koşullu bookkeeping | **PHYSICAL_CLAIM_UNTESTED** (koşullu) |
| Kozmolojik-bias annihilation | yok (bias boşluğu1e8–1e9×) | **PHYSICAL_CLAIM_UNTESTED** |
| Posterior/observasyon | sentetik-zincir araç testi | **PHYSICAL_CLAIM_UNTESTED** (zincir yok/konverge değil) |

---

## 7. Sonuç

- **Gerçekten bağımsız:**73 analitik +31 sayısal = **104 test (%15.4)** — ve bunların31'i yalnız5 dosyada yoğunlaşıyor.
- **Aynı uygulamanın kendisini kontrol:**437 test (%64.9) — çoğunluk **bilinçli regresyon/güvenlik ağı** (politika bayrakları `gate*_met=False` bunların içinde), ancak fiziksel-iddia kanıtı olarak sunulmamalı.
- **Ortak-hata kaynakları:** C1–C9 kayıtlı; en yüksek önem C2 (Friedmann-physik yanılgısı) ve C9 (yorum hatası, düzeltildi).
- **Boşluklar:** (1) bağımsız SM-Hilbert türetim-türetim karşılaştırması, (2) coarea↔dual-area aynı-alanda çapraz-kontrol, (3) stage1 çözücü-tolerans/algoritma bağımlılığı (NOT_TESTED, tarifi `convergence_results_v1.0.json`), (4) bağımsız Boltzmann/posterior zincirleri, (5) quantum-metric katmanı.
