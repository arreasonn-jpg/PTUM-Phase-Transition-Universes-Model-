# PTUM — G6/G8 INDEPENDENT PHYSICAL CHAIN VALIDATION v1.0

Tarih: 2026-12-18 · Worktree `.conv_wt` (PR #36 tabanı `8fffd03` → bu faz
push'ı `7f69a9e`) · Kanonik işaret (−+++) · Önceki raporlara DOKUNULMADI ·
yeni işler `validation/` + `validation/g6_g8_chain/` altında.

**Değişmezler (korundu):** Gate 5 NOT MET · Stage-5 CLOSED · PR #36 OPEN
(merge/kapama YOK) · fiziksel kanıt olmadan hiçbir Gate yükseltmesi ·
önceki ham kanıtlar değişmez · arşiv üstüne yazılmadı.

---

## 0. Teslimat envanteri (sha256 özet; tam liste `SHA256_MANIFEST_G6_G8_CHAIN_v1.0.txt`)

| Dosya | sha256 (ilk16) |
|---|---|
| `ptum_g6_input_provenance.py` | `7f1b6fe0dc5d2a6e` |
| `ptum_g6_independent_validation.py` | `e0a46cbd6a4b9656` |
| `ptum_g6_g8_transfer_audit.py` | `7b2604d696c926a3` |
| `ptum_g8_thermal_decay_validation.py` | `32d46d7fa374f40d` |
| `ptum_boltzmann_cross_validation.py` | `931b6bf3e3eb583c` |
| `validation/G6_INPUT_PROVENANCE_v1.0.json` | `f27b93517a293b37` |
| `validation/G6_INDEPENDENT_VALIDATION_v1.0.json` | `70a6bb6f2ac64de8` |
| `validation/G6_G8_TRANSFER_AUDIT_v1.0.json` | `9b0dac2fe9dd27ee` |
| `validation/G8_THERMAL_DECAY_VALIDATION_v1.0.json` | `5f545e8064cd1a78` |
| `validation/BOLTZMANN_CROSS_VALIDATION_v1.0.json` | `6eb0a25616d4ec33` |
| `validation/MATURITY_REASSESSMENT_v1.1.md` | `7663be60350e93d9` |
| `validation/MATURITY_REASSESSMENT_v1.1.json` | `5d6ca99bc727b1ba` |
| `validation/g6_g8_chain/g6_runs.json` (ham) | `a5f929651410d49e` |
| `validation/g6_g8_chain/g8_runs.json` (ham) | `01584afab8ef6e6a` |
| `validation/g6_g8_chain/boltzmann_runs.json` (ham) | `af118c995da3a0df` |

Rapor: `PTUM_G6_G8_INDEPENDENT_PHYSICAL_CHAIN_AUDIT_v1.0.md` (bu dosya) ·
manifest: `SHA256_MANIFEST_G6_G8_CHAIN_v1.0.txt` · CI kaydı:
`CI_RECORD_G6_G8_CHAIN_v1.0.txt`.

---

## §1 Güvenli başlangıç (tamamlandı)

- **Araştırma sorusu:** Bu faz, PR #36 head'i üzerinde ve önceki paketlerin
  hash'leri doğrulanmış şekilde mi başladı?
- **Parametre:** `gh api pulls/36` → `state=open, merged=false,
  head=8fffd03c974a13a5af6972b9db4cc8bf9e241ca2`; worktree `git checkout -f
  --detach 8fffd03`.
- **Ham kanıt:** CONVERGENCE 20/20; AUDIT 9/9 + inputs (stage1 npz 7/7,
  evidence_manifest `98ef13a8…`, class_patch `370310fe…`, main.tex
  `09ff87cc…`); VALIDATION 7/7 + npz 7/7 + summary 7/7 (`.summary.json`);
  `sha256sums_entries_ok=66,0,0`; AUDIT_OUTPUT=13 kopya;
  `reports/SHA256SUMS_2026-12-18.txt` 220 satır (PRE_LOSS `8c4c6266…`
  dokunulmaz).
- **Sayısal kapanış:** tümü HEAD ile eşit; yeni iş `validation/g6_g8_chain/`
  altında; önceki raporlara yazma YOK.
- **Yorum/sınır:** HEAD taşıması içerik değişikliği değildir; bu faz push'ları
  yalnız PR dalına (`arena/1663d800-…`) FF olarak yapıldı.
- **Statü:** ✓ TAMAM.

## §2 Maturity (E1–E4) uzlaştırması → `MATURITY_REASSESSMENT_v1.1.md` + JSON ✓

- **Araştırma sorusu:** %80 (matris) ve %87.5 (audit iddiası) yeniden
  değerlendirilebilir mi; her E4 artışı kanıtlanabilir mi?
- **Kararlar (kanıt alanları JSON'da tam alanlarla):**
  - **G6 +1 DOĞRULANIR — ama taban değişir:** eski taban
    `test_expanding_resonance_grid_convergence_and_relic_budget`
    (dilution linearity + k-grid) **RED — SAME_IMPL** (üretici
    `run_backreacting_resonance` üzerinden kendi-kendine süzülme; dış
    referans yok). **İkame KABUL:**
    `tests/test_ptum_consistency.py::test_finite_band_momentum_convergence_matches_minkowski_squeezed_state_reference` (satır5697) +
    `::test_finite_band_minkowski_audit_keeps_the_exact_particle_spectrum`
    (satır5716); oracle `ptum_adiabatic_band_audit.py`;
    sınıf **INDEPENDENT_ANALYTIC**; kapsam **free_field_only**
    (`physical_PTUM_prediction=False`); G6 üreticileri oracle/test tarafından
    import edilmiyor; referans: analitik sıkıştırılmış Minkowski Bogoliubov
    kimlikleri + `scipy.quad` adaptif referans. Kontrol edilen büyüklük:
    finite-band momentum ızgarası enerji/moment integralleri (finest rel
    <2e-7, Wronskian <1e-12, vakum çıkarımı parçacık spektrumunu korur).
  - **G2 AYAKTA (4):** `tests/test_ptum_independent_convergence.py::test_checker_matches_closed_form_radiation_solution` (satır31, üç denklem <1e-12) +
    negatif kontrol (satır41, +100% sıçrama tespiti).
  - **G5 AYAKTA (4):** `TestDualCoareaCrossValidation` (satır98–123) —
    kapalı-geometri analitik kalibrasyon; `dual_coarea_cross_validation_v1.0.json`
    `dec08e54…` (analytic_truth independent / estimator_pair INDEPENDENT
    yollar SAME_IMPL alan kaynağı — beyan edilmiş).
  - G3 RED (algebraic-by-construction/same-impl), G1/G4 max, G7/G8/G9/G10
    değişmedi.
- **Sayısal kapanış:** **v1.1 = 4+4+3+4+4+4+3+3+2.5+3.5 = 35.0/40 = %87.5**
  — v1.0 başlığı aynı, **G6 tabanı düzeltilmiş**; eski taban RED olarak
  kayda geçti.
- **Sınır:** bu sayı kanıt-olgunluğudur; **G5/G6/G7/G9 NOT MET**, gate
  advancement `[]`.
- **Statü:** ✓ TAMAM.

## §3 G6 girdi provenansı → `G6_INPUT_PROVENANCE_v1.0.json` ✓

- **Araştırma sorusu:** g_dm, m_chi, N_k, k_min, k_max, IC/vakum,
  Wronskian/mod-normalizasyon, Hartree+enerji aktarımı, n_chi/ρ_relic,
  momentum integrali+cutoff nereden geliyor; eksikler gizleniyor mu?
- **Parametre/ham kanıt:** 17 girdi; sınıf dağılımı **EXTERNAL=8,
  DERIVED=5, MISSING=4**; tüm `source_line` çözüldü (NONE yok); sha
  `f27b93517a293b37…`.
- **raw_gap_statement (açık):** (i) k_min sweep'i yalnız denetim-kayıtlı,
  test-pin'i YOK → MISSING; (ii) k_max=2 penceresi test-pin'li ama
  test-pin'i sınırı dar (UV yakınsaması ayrıca §4'te); (iii) üretim
  çalıştırmasının ham log/NPZ çıktısı arşivde YOK → MISSING; (iv)
  thermalization varsayımı (tüm transferin banyoya termalleşmesi) belge
  düzeyinde, doğrulama YOK → MISSING; (v) G6→G8 otomatik transfer zinciri
  YOK (§5).
- **Yorum:** eksik kanıt uydurulmadı; Gate6 "yok" denmedi — eksikler
  listeledi.
- **Statü:** ✓ TAMAM (eksikler açık).

## §4 Bağımsız parçacık üretimi/enerji → `G6_INDEPENDENT_VALIDATION_v1.0.json` ✓

- **Araştırma sorusu:** G6'nın Wronskian/enerji/momentum/hız-süzülme
  zinciri bağımsız yöntemle doğrulanabilir mi; yeni simülasyon gerekir mi?
- **Kapsam kararı:** yeni simülasyon YOK (Stage-5 kampanyası YOK); tümü
  ODE/ızgara süzülmeleri, CPU-dakika; kapsam T1–T8.
- **Ham kanıt:** `validation/g6_g8_chain/g6_runs.json` `a5f92965…`;
  motor `ptum_g6_independent_validation.py` (bağımsız RK4; üretici
  scipy DOP853/BDF).
- **Sayısal kapanış (T1–T8 HEPSİ PASS):**
  - T1 Wronskian bağımsız RK4: Mink **~1e-13**, üretici **7.2e-8/5.3e-8** (<1e-6 ✓).
  - T2 enerji sürüklenmesi: Mink RK4 **6.4e-14**, üretici **3.86e-8** (<1e-6 ✓).
  - T3 dt-halving: her iki durumda yakınsıyor.
  - T4 n_chi RK4↔DOP853: Mink **4.62e-8**, expanding **1.71e-7**; n_k max rel **1.52e-6**.
  - T5 N_k(16→128): n_chi 0.0138164/0.0138413/0.0138469/**0.0138483**,
    finest-pair **9.65e-5** (<1e-3 ✓).
  - T6 **k_min sweep (yeni):** rel {0.0009, 0.0007, 0, 0.0039} → IR-duyarsız ✓.
  - T7 **k_max sweep (yeni):** k_max=1→**0.4824**, 4→0.0927, 8→0.0875 →
    **k_max=2 penceresi UV-yakınsak DEĞİL (~%9)** — N_k yakınsaması cutoff
    yakınsaması DEĞİL (bulgu, kayıtlı).
  - T8 tol ızgarası (rtol1e-6…1e-10 × n_out101/401): worst n_chi rel
    **5.15e-6**, worst Wronskian **6.76e-6**.
  - Ek (E4'e sayılmaz, iç-üretici): Hartree↔lattice aynı-koşul
    (g_dm=0.80, n_grid=16, t_end=40, dt=0.04): lattice f_chi=
    **0.28178653012582916**, Hartree=**0.6656206983930933**, oran
    **2.362145195853991**, frag=0.10957, drift=−5.71e-4.
- **Yorum/sınır:** evrensel iddiaya DÖNÜŞTÜRME YOK (yalnız aynı-koşul
  karşılaştırma); k_max=2 UV açığı üretim penceresini etkiler mi — açık
  soru (kalan iş).
- **Statü:** ✓ TAMAM (T1–T8); k_max bulgusu kayıtlı.

## §5 G6→G8 transfer denetimi → `G6_G8_TRANSFER_AUDIT_v1.0.json` ✓

- **Araştırma sorusu:** G6 çıktıları G8'e gerçekten otomatik mi aktarılıyor;
  her aktarımın kaynak dosya+hash'i, birim/zaman ölçeği, Gate8'in okuduğu
  değeri var mı?
- **Ham kanıt:** `ptum_g6_g8_transfer_audit.py` → sha `9b0dac2fe9dd27ee…`.
- **Sayısal kapanış:** **7 MISSING link** (6 G6 çıktısı → Gate8 girdisi
  yok + ters bağlantı G8 T_reh→G6 relic bütçesi de EXTERNAL caller arg →
  MANUAL/MISSING); `ptum_gate6_reheating.py` → **STALE_DOC_REFERENCE**
  (hiç var olmamış; `git log`/`cat-file` + origin/main taramasıyla doğrulandı,
  belgede adı geçen ama repoda olmayan dosya); intra-G8: analitik f_r-inv
  vs üretici t_at_H=Γ rel {−22: **0.0221**, −16: **4.26e-4**, −8: **0.0428**};
  implied |C| rel = **0.0**.
- **Yorum/sınır:** **manuel kopya = otomatik transfer DEĞİL**; G6→G8 zinciri
  kurulmadan Gate8 tam zincir iddiası yapılamaz — Gate8 bu yüzden yalnız
  kendi-özelikleri üzerinden denetlendi (§6).
- **Statü:** ✓ TAMAM (7 link eksik, açıkça kayıtlı).

## §6 Gate8 termal/bozunum → `G8_THERMAL_DECAY_VALIDATION_v1.0.json` ✓

- **Araştırma sorusu:** Wilson katsayıları fiziksel mi türetilmiş; genişlik,
  termal kütle/eşikler, g*(T), süreklilik/entropi, T_var vs sabit-g*,
  ters süreçler bağımsız doğrulanabilir mi?
- **Ham kanıt:** `ptum_g8_thermal_decay_validation.py` (exit0) → sha
  `5f545e8064cd1a78…`; hammadde `g8_runs.json` `01584afab8ef6e6a…`.
- **Sayısal kapanış (T1–T9 HEPSİ PASS):**
  - T1 kiral genişlik bağımsız eşleşme **worst rel 0.0**; T2 par genişlik
    **0.0** (girdi C=0.1, Λ=1e15, M=1e12,3 kanal).
  - T3 kinematik shutoff tam½: yP=0.5 → **0.0** (kapatma koşulu).
  - T4 kabul shutoff tablosu yS=0.01,yP=0 ile yeniden-üretildi
    **worst rel 3.18e-5** (β³ ölçeğiyle doğrulandı).
  - T5 Wilson eşlemesi **worst rel 0.0**; sınıflandırma: C **EXTERNAL**,
    v/Λ **EXTERNAL**, eşleme **DERIVED (tree-level)**, PTUM eyleminden
    türetme **MISSING**.
  - T6 g* çapa {1e-3:10.75, 1e-1:10.75, 1e2:106.75, 1e12:106.75} ✓;
    ters açımlar tutuyor; sınıf **CALIBRATED (tanh adım; lattice-QCD
    denklemi DEĞİL)**.
  - T7 bağımsız ters açımlar ✓.
  - T8 T_var benchmarkları {−22:**1.1598e-2** (g*=10.75), −16:**6.8924**,
    −8:**6.3956e4**, −2:**6.5397e7**, +2:**1.4230e9**} — worst rel
    **3.55e-5**.
  - T9 oran: T_var/T_const(100) = **1.7077944690906348** vs kayıt
    **1.7078** (T_const(100)=T_sudden(Γ,g*=100)·(1−e^{−1/2})^{1/4}
    bağımsız aritmetikle; g* çözülüşü100.001 ✓); ölçek
    (100/10.75)^{¼}=**1.7464167** vs1.746 ✓.
  - **Erratum 0.9779:** bu faz YENİDEN TÜRETMEDİ/YENİDEN DOĞRULAMADI
    (bağlayıcı: kaynak/test'te referans yok). Kayıt olarak: g*(T_var)
    varyantlı ani-decay×f_r^¼ oranı **0.97788485** (0.9779'ya rel 1.5e-5)
    — **OBSERVATION ONLY** (JSON'da erratum_binding metniyle).
  - **Bulgu (sınırlama):** sabit-g*=100 BDF yolu Γ/H₀≈4e-28, ρ_r0=0'da
    atol=1e-12 tabanına çarpıyor: H=Γ event'i hiç oluşmuyor, ρ_r ~1.25e-12
    (bağımsız RK4 referansı: **5.27e-29** →2.4e16× şişme), overflow
    uyarısı; kabulun T_const(100) sayısı analitik kimlikten geliyor —
    bu yolun kullanımı kayıtlı (`constant_gstar_bdf_path`).
- **Eksikler (kayda, gizlenmedi):** QCD denklemi/EOS tabanı YOK (tanh
  parametrizasyon), RGE running Γ(T)/Wilson matrisleri YOK, termal
  bloklama/ters bozunum YOK, Higgs-portal çift üretim YOK, G6→G8 otomatik
  transfer YOK (§5), nonpertürbatif preheating YOK.
- **Yorum/sınır:** dış katsayılar türetilmiş GİBİ gösterilmedi; Gate8
  **PARTIAL (status change yok)**.
- **Statü:** ✓ TAMAM (T1–T9).

## §7 Bağımsız Boltzmann çapraz doğrulama → `BOLTZMANN_CROSS_VALIDATION_v1.0.json` ✓

- **Araştırma sorusu:** aynı-üretici-2× olmadan, ayrı integratör/denklemle
  sabit+değişken g* doğrulanabilir mi; yakınsama + enerji/entropi kapanışı
  var mı?
- **Bağımsızlık (beyan):** benim integratörüm: **implicit midpoint (2-stage
  Gauss-Legendre) + kendi 2×2 Newton'um** (scipy solve_ivp DEĞİL);
  değişkenlerim: sabit g* → (ρ_c, ρ_r); değişken g* → (ρ_c, V) V=(a³s)^{4/3}
  (üretici: (z_c, u)); T ters açımlarım: kendi biseksiyonum; paylaşılan
  yalnız: CALIBRATED g*/g*_s tablosu + sabitler + metrik tanımları (hepsi
  beyanlı SAME_IMPL/paylaşılan).
- **Ham kanıt:** `boltzmann_runs.json` `af118c995da3a0df…`; motor
  `ptum_boltzmann_cross_validation.py`.
- **Sayısal kapanış (B1/B2/B3/B5/B6 HEPSİ PASS):**
  - B1 (log10Γ=−6, değişken g*): grid-eşleşmiş olaylar energy-mod —
    T_at_H=Γ rel **2.59e-4**, N_at_H=Γ **0.0**, T_at_RD **2.85e-4**;
    entropy-mod: T_final rel **4.51e-4**, entropy drift
    **2.00e-7** (üretici 2.06e-7 ✓), S-monotone ✓.
  - B2 (log10Γ=−22): energy-mod olaylar — T_at_H=Γ rel **6.51e-4**,
    N_at_H=Γ **0.0**, T_at_RD **6.92e-4**; entropy-mod S-drift
    **1.60e-14** ✓ monotone ✓.
  - B3 (sabit g*=100, Γ=1e4, ρ_r0=0.01ρ_c0): overlap penceresi
    (üretici completion event'inde N=3.49'da duruyor) T(N) max rel
    **2.10e-5**, T_max rel **6.61e-7**, h-yarıya yakınsama
    **1.38e-5**, first-law kapanışı **3.11e-14**.
  - B5 ledgers: sabit-g* enerji kapanışı **3.11e-14**; değişken-g*
    entropy defteri S=V^{3/4} monotone + post-decay sabit (drift
    1.6e-14/2.0e-7).
  - B6 kontrol: iki×benim integratörüm = yakınsama kontrolü, BAĞIMSIZLIK
    SAYILMADI (kayıtta).
- **Üretici sınırlamaları (bulgu, gate dışı bırakılma gerekçeleriyle
  kayıtlı):**
  1. **erken-u atol tabanı:** log10Γ=−22'de üretici t_max (N=2.45,
     u~1e-18 ≪ atol=1e-12; FD≫RHS teşhisi) gürültü kaynaklı → T_max
     gate dışı (B1'de u~1e-11 ~10×atol, ~%3 T hatası gözlenen3.17% ile
     tutarlı); benim iki формulasyonum tepeyi ~1e-5 ile aynı veriyor.
  2. **sabit-yol atol tabanı** (§6 ile aynı kök).
  3. **üretici iç dS formu:**4 durum örneklemi (N=5,15,25,31) — üretici
     dS/dN ÷ benim denge dS=a³Q·g_s/(gT) = **{0.0945, 0.136, 0.419,
     0.851}** (tabloda g_s==g) → duruma-bağlı, sadeli değil; üretici
     kabul olay skalerlerini (ve benim energy-modum) ≤1e-3 ile
     üretiyor, ama iç S-üretim formu **producer-side açıklığa işaretli**;
     kabul-kritik değil (Gate8 skalerleri T_at_H=Γ tipi olaylar).
  4. T_final: energy (ρ_r a^{-4}) vs entropy (S sabit) formulasyonları
     eşiklerde yapısal ayrışıyor (üreticinin kendi docstring'i ~%50
     ihlali belgeler) → üç değer de kayıtlı, gate değil.
- **Yorum/sınır:** aynı-üretici-2× BAĞIMSIZ SAYILMADI; eşdeğer-düzlem
  (olaylar) ≤7e-4, kapanışlar1e-14 mertebesi; iç dS formu bulgusu raporlandı.
- **Statü:** ✓ TAMAM.

## §8 Bağımsızlık sınıfları, test, push, CI ✓

- **Sınıf ayrımı (özet):**
  - **IN:** kendi RK4/imlicit-midpoint+Newton integratörlerim (§4/§7),
    analitik oracle (finite-band, §2 G6-ikame), kapalı-geometri
    dual↔coarea gerçeği (§5 v1.0 kanıtı), kapalı-form radiation checker (G2).
  - **SIMC (yeniden-üretim, bağımsız değil):** shutoff tablosu, T_var
    benchmarkları, |C| inversionsi.
  - **SAME_IMPL (E4'e sayılmaz):** dilution+k-grid (RED), Hartree↔lattice
    (iç-üretici), üretici süreklilik skalerleri, g* tablosu (paylaşılan,
    beyanlı).
- **Test:** tam regresyon `pytest -q tests/` → **687 passed, 3 skipped,
  0 failed, 209.47s** (önceki faz tabanıyla aynı; skip'ler ayrı raporlandı).
  Test koşusunun `validation/*.json` dosyalarını yalnız
  `generated_utc`/`wall_seconds`/`repo_head` ile yeniden ürettiği görülüp
  kanonik HEAD sürümlerine geri yüklendi (cited sha'lar korundu:
  dual `dec08e54…`).
- **Push:** `8fffd03..7f69a9e` → `origin/arena/1663d800-…` (FF; force/reset/
  checkout YASAK ihlalı YOK). **Kritik tutarsızlık: YOK** (bulgular
  sınırlama/belge düzeyinde; kabul skalerleri üreticiyle ≤1e-3-7e-4
  eşleşiyor) → push yapıldı.
- **CI:** run **`51437567290`** head `7f69a9e5` → **completed/success**
  (başarı ilanı CI sonrasında).
- **PR:** #36 **OPEN**, merged=false; bu fazda merge/kapama YOK.

---

## G6 ve G8 — AYRI KABUL/RET (validation iddiası düzeyinde; gate durumu değişmez)

### G6 (preheating/rezonans zinciri): **KABUL (sınırlı, method+numerical katman)**
- Kabul kanıtı: §4 T1–T8 (bağımsız RK4, Wronskian/enerji/N_k/k_min/tol
  zinciri) + §2 G6-ikame E4 (finite-band oracle, INDEPENDENT_ANALYTIC).
- **Sınırlar (ret kapsamı değil, kapsam dışı):** k_max=2 penceresi
  UV-yakınsak değil (~%9); üretim çalıştırmasının ham log/NPZ'si MISSING;
  k_min sweep test-pin'i MISSING; thermalization doğrulaması MISSING;
  Hartree↔lattice yalnız iç-üretici; Stage-5 YOK; free-field-only E4.
- **Gate6 durumu: NOT MET** (değişmedi).

### G8 (termal/bozunum zinciri): **KABUL (şartlı; kendi-özellikleri üzerinden)**
- Kabul kanıtı: §6 T1–T9 (shutoff, Wilson eşlemesi, g* çapaları/ters
  açımlar, T_var benchmarkları,1.7078 oranı) + §7 olay-skaler çapraz
  doğrulama ≤7e-4.
- **Şartlar/ret kapsamı:** Wilson C/Λ/v EXTERNAL (türetme MISSING); g*
  CALIBRATED (lattice-QCD YOK); QCD denklemi YOK; termal bloklama/ters
  bozunum YOK; G6→G8 transfer link'i YOK (§5,7 MISSING); sabit-g* BDF
  aşırı-Γ/H₀ yolu atol-limitli; üretici iç dS formu açıklanacak.
- **Gate8 durumu: PARTIAL (status change yok).**

## Maturity + her puanın kanıtı

`MATURITY_REASSESSMENT_v1.1.md` + `.json` (bu rapor §2) — **35/40 = %87.5**;
her gate için puan, E4 kararı, nodeid, kontrol edilen büyüklük, bağımsızlık
sınıfı, ortak bağımlılıklar, referans kaynağı, kabul/red gerekçesi JSON'da
alan-alan. Sınır: kanıt-olgunluğu; **G5/G6/G7/G9 NOT MET; gate advancement
[].**

## Tamamlananlar / Kalanlar

**Tamamlananlar:** §1–§8 bu raporun üstünde;5 JSON + maturity md/json +
5 yeniden-üretim scripti + ham çıktı3'lüsü + manifest + CI kaydı;
regresyon 687/3/0; push `7f69a9e`; CI success.

**Kalanlar (backlog; tasarım-belirsiz/kanıt-eksik):**
1. G6 üretim çalıştırması için ham log/NPZ arşivi + k_min test-pin'i
   (§3 MISSING) — kanıt toplama işi.
2. k_max UV-yakınsama: üretim penceresi k_max≥8'e taşınmalı mı (§4 T7 ~%9) —
   bilimsel karar + olası yeniden koşu.
3. G6→G8 otomatik transfer zinciri (§5,7 link) — Gate8 tam zincir için
   gerekli.
4. Üretici iç dS formunun kaynağı (§7 bulgu3) — producer-side açıklama.
5. Wilson C'nin PTUM eyleminden türetilmesi + lattice-QCD EOS (§6 MISSING).
6. T_max/atol-floor sınırlamalarının üretici tarafında düzeltilmesi
   (§6/§7) — kod değişikliği, gerekçe+diff ayrıca raporlanır.
7. Figure reproducibility 0/18 ve solver-family NOT_SUPPORTED (önceki faz
   açık kalemleri).

## CI + PR durumu

- **CI:** `51437567290` (head `7f69a9e5`) → **success**.
- **PR #36:** **OPEN**, head `7f69a9e…` (bu faz sonunda), merged=false;
  merge/kapama YOK.
- **Push yetkisi kullanımı:** yalnız mevcut PR dalına FF; force/reset YOK.
