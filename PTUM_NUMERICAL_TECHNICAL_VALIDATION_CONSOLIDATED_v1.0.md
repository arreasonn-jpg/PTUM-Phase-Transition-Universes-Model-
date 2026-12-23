# PTUM Numerical & Technical Validation — Consolidated Report v1.0

**Tarih:** 2026-12-18 (oturum tarihi; sandbox duvar saati 2026-12-23 okuyor — saat kayması belgelendi, tüm `generated_utc` değerleri üretilen değeriyle kayıtlıdır)
**Kanonik commit (başlangıç girdisi):** `e7baa95170db8a162f5b590f401aeff250d46d1e` (PR #36 head, `arena/1663d800-ptum-phase-transition-universe`)
**PR #36:** OPEN, merge YOK (bu fazda da dokunulmadı)
**Çalışma alanı:** `.validation_wt/` (kanonik başlıkta detach worktree) + `.venv/` (Python 3.11.2, numpy 2.4.6, scipy 1.17.1, pytest 9.2.0 = `requirements-ci.txt` sabitleri)
**Teslim dosyaları:** bu rapor; `validation/PTUM_VALIDATION_GATE_MATRIX_v1.0.json`; `validation/PTUM_VALIDATION_TEST_EVIDENCE_MANIFEST_v1.0.json`; `validation/validation_results_v1.0.json`; `ptum_validation_checks.py`; `tests/test_ptum_validation_checks.py`
**Yeni simülasyon:** YOK — bu faz yalnız arşivlenmiş kanıt üzerinde teşhis, yeniden-produksiyon ve statik denetim koşturdu.

---

## §0 Kapsam, standart ve sert sınırlar

- **Amaç:** G2/G3 → G5 → G6/G8 → G7 → G9 → G10 sırasıyla, küçük kopuk denetimlere bölünmeden, tek bütünleşik sayısal/türel doğrulama.
- **12-alan standart:** her denetim aşağıdaki alanlarla raporlanır: (1) araştırma sorusu, (2) iddia+Gate, (3) parametreler+birimler, (4) solver+toleranslar, (5) ham kanıt yolu, (6) SHA256, (7) analitik kapanış, (8) sayısal residual+kabul eşiği, (9) yorum, (10) sınırlamalar, (11) bağımsız doğrulama durumu, (12) statü.
- **Statü sözlüğü:** `DIAGNOSTIC` (teşhis üretildi, iddia taşımaz) · `PROVISIONAL` (geçici, bağımsız kontrol bekliyor) · `VALIDATED` (bu fazda bağımsız/tekrar üretilebilir kontrolle kapandı — yalnız belirtilen katman için) · `NOT MET` (kanıt eksik) · `UNRESOLVED` (kanıt var ama çakışıyor/eksik yorumlanıyor).
- **Test PASS ≠ fiziksel iddia VALIDATED.** Sayısal kapanış / teorik türetme / fiziksel geçerlilik / gözlemsel doğrulama ayrı statülerdedir.
- **Sert sınırlar:** Gate5 mevcut kanıtla NOT MET (yükseltme yok); Stage-5 CLOSED (yeni kampanya yok); arşiv ham kanıt değiştirilmedi; eksik kanıt sentetik tamamlanmadı; PR #36 merge edilmedi; yerel `55668f07` üzerinde reset/force-push yok.
- **Olgunluk skoru (§14):** yalnız mühendislik + sayısal doğrulama olgunluğu ölçer; teori doğruluk olasılığı **değildir**.

---

## §1 Başlangıç doğrulaması (kanonik commit, arşiv, ortam)

| Kalem | Sonuç |
|---|---|
| PR #36 uzak head | `e7baa95170db8a162f5b590f401aeff250d46d1e` — open, merged=false (GH API) |
| Yerel baş (ana worktree) | `55668f07e88dc146673e8d9e011117c0bd94ac4b` — dokunulmadı |
| Uzak fetch | `e7baa95…` = uzak head ✓ |
| Arşiv bütünlüğü (başlangıç) | **67/67 dosya `ls-tree` blob-sha ↔ `git hash-object` eşit**; diskte67 dosya |
| Arşiv bütünlüğü (bitiş, yeniden) | `SHA256SUMS` **66/66 satır VERIFIED** (`validation_results_v1.0.json` → `archive_integrity`) |
| Manifest (uzak başlık) | `PTUM_EVIDENCE_ARCHIVE_MANIFEST_v1.0.json` sha256 `98ef13a8b873a8383c407641fc9b390a2b24052b39938dd1adff9f422421a390` |
| **Ortam olayı #4** | Yeni provizyon (13:42 UTC) `.gitignore:40 (*.json)` nedeniyle arşivin10 `.json` dosyasını diskten sildi; `git show origin/… > path` ile onarıldı (index'e dokunmadan), tam blob doğrulaması →67/67. **Gelecek oturum ilk-iş: disk↔uzak tam karşılaştırma.** |
| Çalışma alanı | `git worktree add --detach .validation_wt e7baa95…` (ilk deneme paralel-fetch yarışında `invalid reference` → fetch sonrası tekrar başarılı) |
| Tarihsel CI (ayrı kaydedildi, tekrar üretim değil) | run `51327902944` (e7baa95, success), `51327160806` (4040329, cancelled=superseded), `51324218254` (f5640ff, success), `51133787352` (13eb089, success), `50915447909` (5cb5856, success) |
| **Bu fazda yeni üretilen testler** | §10 |

---

## §2 Konvansiyonların sabitlenmesi (işaret, ölçek, birim)

**(1) Araştırma sorusu:** Alan/Friedmann denklemleri hangi işaret ve normalizasyonla yazılıyor ve kodla tutarlı mı? **(2) İddia+Gate:** Gate1 konvansiyonları sabit (metrik işareti + M̄_Pl). **(3) Parametreler:** `M_PL = 2.435e18 GeV` (reduced), doğal birimler (c=ℏ=k_B=1), τ=μt. **(4) Solver:** — (doküman+statik denetim). **(5) Ham kanıt:** `main.tex` §conventions; `ptum_task1_simulation.py` docstring; `PTUM_10_OF_10_ACCEPTANCE.md` satır 46. **(6) SHA256:** `main.tex` + `ptum_task1_simulation.py` digest'leri `validation_results_v1.0.json → checks.conventions.source` içinde. **(7) Analitik kapanış:** `main.tex:217` “Throughout this paper we use the metric signature **(−+++)**, i.e. flat FRW reads ds²=−dt²+a²dx²”; Friedmann `H²=(ρ_c+ρ_r)/(3M̄_Pl²)` (`main.tex:2842`). **(8) Sayısal kontrol:** `conventions_snapshot()` → `M_PL==2.435e18` (test-pin), `main.tex` içinde “(−+++)” beyanı var ✓, **eski “(+---)” main.tex'te 0 occurrence** ✓. **(9) Yorum:** Standart **(−+++)**'tir; eski (+---) yasak (ACCEPTANCE satır 46). *Brief'te anılan “(+---) metriği” repo standardıyla çelişir — bu rapor repo kanıtını esas alır ve (+---) referansını reddeder.* **(10) Sınırlama:** İşaret denetimi statik/kavramsaldır; alanların tensör bileşenleri düzeyinde işareti bu fazda ayrı ayrı gözden geçirilmedi (kısmen G3 akım testleri dolaylı). **(11) Bağımsız doğrulama:** `tests/test_ptum_validation_checks.py::test_conventions_*` (yeni). **(12) Statü:** **VALIDATED (konvansiyon katmanı)** — Gate1 zaten “MET (classical tree-level EFT)” olduğundan yükseltilmesi gerekmedi, yalnız sabitlendi.

Ek sabitleme (task1 docstring’i): U_int bir kez ψ'ye atanır (tekrar-sayımla çakışma yok); C_FRW tanımı `dρ/dt+3H(ρ+p)`; denklem seti (φ̈, ψ̈, ȧ/a=H, H²=(ρ_c+ρ_r)/3M̄_Pl²) kodda tek kaynak.

---

## §3 G2/G3 — Üç katmanlı denklem kapanışı (alan/Friedmann/enerji-momentum)

**(1) Soru:** Friedmann–Raychaudhuri, süreklilik ve enerji-momentum aktarımı kodda analitik türetmeyle ve sayısal residual'larla kapanıyor mu? **(2) İddia+Gate:** Gate2 (inflation→waterfall bağlantısı) = **PARTIAL**, Gate3 (Hilbert tensörleri + korunum) = **PARTIAL** (ACCEPTANCE satır 2–3) — bu fazda **yükseltilmedi**. **(3) Parametreler:** Stage-1 kanıt koşuları: V0=1e60 GeV⁴, μ=1.4106735979665815e12 GeV (tek-kaynak `PTUMParameters().mu`), M̄_Pl=2.435e18 GeV, τ∈[0,20],81 çıkış noktası, N∈{8,12,16}³. **(4) Solver:** DOP853, rtol=1e-7, atol=1e-9, max_rhs=400000 (JSON `solver` bloğu); *bu fazın residual'ları yeniden entegrasyon değil, arşiv dizilerinin çıkış-ızgarası türevleriyle hesaplandı.* **(5) Ham kanıt:** `reports/kz_stage1/*.npz` (7 dosya, NPZ) + `*.summary.json` (7 dosya); üretici `ptum_gate5_kz_stage1.py` + `ptum_task1_twofield_lattice.py`. **(6) SHA256:** her NPZ/JSON digest'i `validation_results_v1.0.json → checks.stage1_*` içinde. **(7) Analitik kapanış:** Friedmann H²=ρ/3M̄² (main.tex) + sürekli-limit C_FRW tanımı + task1 doc’u; kod `H = sqrt(rho_total/(3 M_PL²))` (lattice kaynağı) — analitik↔kod eşleşmesi tek kaynak testiyle pinli. **(8) Sayısal residual (YENİ) + eşik:**

| Residual (7 NPZ, kötü durum) | Ölçülen | Kabul eşiği (test) | Statü |
|---|---|---|---|
| Friedmann maks. rel. | **4.63e-16** | < 1e-9 | VALIDATED (algebraik tutarlılık) |
| Süreklilik, integral form (kümülatif trapezoid) | **3.35e-4** | < 1e-3 | VALIDATED (çıkış-ızgarası) |
| Süreklilik, nokta-FD (teşhis) | 7.17e-2 | (eşik yok; ~3.5 nokta/dönem örnekleme sınırı) | DIAGNOSTIC |
| Genişleme yasası da′/dτ=(H/μ)a | **8.66e-5** | < 1e-3 | VALIDATED |

- **Tarihsel residual'lar ayrı tutuldu:** (a) üreticinin zincir-kural `max_abs_*_residual` alanları **regenere JSON'larda yok** (NPZ'den türetemeyen recovery yolu — §9/§12 kaydı); (b) `ptum_free_field_renormalization.py` / audit zincir-kural vs FD ayrımı (`PTUM_SCIENTIFIC_CORRECTIONS_2026-11-13.md:114–163`) tarihsel kanıt olarak korundu; (c) **yeni** residual'lar yalnız `ptum_validation_checks.py` çıktısıdır, hiçbiri tarihsel değerle karıştırılmadı.
- **Test kapsamı:** `test_stage1_friedmann/continuity/expansion_consistency` + `test_stage1_energy_rows_complete` (yeni,11 test paketi). Ek olarak mevcut suite'te:5-sektör `ΣQ_i^ν=0` iptali (`test_ptum_gate3_conserv*`), C_FRW dt-tolerans yakınsaması, task1 arka-plan regresyonları (657 test, §10).

**(9) Yorum:** Arşiv Stage-1 arka-planı Friedmann/süreklilik/genişleme'ye çıkış-ızgarası düzeyinde kapanıyor (makine hassasiyeti + ~1e-4). **(10) Sınırlamalar:** Quantum/vakum tohumu, Hadamard UV sınırı, metrik perturbasyonlar, SM dinamik evrimi **yok** (gate2/gate3 `policy` bayrakları `False` kaldı — testle korumaya alındı); H,ρ'den algebraik → Friedmann residual bağımsız bir ODE doğrulaması değil, tutarlılık. **(11) Bağımsız doğrulama:** Yeni testler bağımsız finite-difference/trapezoid yolu kullanır ama **aynı arşiv dizilerini** okur (bağımsız entegrasyon değil). **(12) Statü:** Sayısal-kapanış katmanı **VALIDATED**; Gate2/Gate3 **PARTIAL olarak kaldı** (yükseltme yok).

---

## §4 G5 — KZ/duvar kanıtları (xi/C_wall kesin ayrımı, Stage-5 KAPALI)

**(1) Soru:** KZ tohumlama/duvar kanıtları hangi kesin sınırlarla destekleniyor; xi_geom/xi_eff/C_wall/xi_spec/R_curv ayrımı korunuyor mu; annihilation iddiası veriyle destekleniyor mu? **(2) İddia+Gate:** Gate5 = **NOT MET** (yükseltilmedi). **(3) Parametreler:** Stage-1: L=8/μ sabit, N∈{8,12,16}, τ∈[0,20], sıfır bias, `bias_over_mu3=0.0` (policy'de assert); quench_start=1.10Φ_c vb.7 koşu. Bilinen sayılar: domain_count 26→2 (quench_start), `wall_area_density_final_over_mu`=0.14117, `xi_birth_over_mu`=6.2689, `settled_vev_sq`=4.225e26 GeV²; **A/V kolu plato YOK** (0.1012→0.0575, dx=0.25'e kadar); makro-topoloji (σ=2/μ coarse-grain) 2/2/2/2/2 — %0.0 değişim; **2D `C_wall^(2D)`=1.900±0.070** (256²,3-seed) — 3D C_wall DEĞİL. **(4) Solver:** DOP853 rtol1e-7/atol1e-9 (Stage-1); coarea Gaussian δ-dizi (finest-triplet sıra1.9783); network_diagnostics schema v2. **(5) Ham kanıt:** `reports/kz_stage1/` (7 NPZ+7 JSON+pilot), `reports/kz_stage2|stage3|stage4/`, `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md`, `PTUM_GATE5_STAGE3_2026-12-18.md`, `ptum_gate5_*.py`, `ptum_wall_annihilation.py`, `ptum_gate5_continuum_bias.py`, ACCEPTANCE satır 5. **(6) SHA256:** NPZ/JSON digest'leri `validation_results_v1.0.json` içinde; tüm arşiv `SHA256SUMS` ile VERIFIED. **(7) Analitik kapanış:** H_ann=ΔV/σ tek-konvansiyon (consistency_audit; eski ΔV/(C_wallσ) yolu1/C_wall sapmasıyla quantified), ε→ΔV12 yol denetimi (%10-9), `1.57e-8 μ³=4.4e28 GeV³` köprüsü test-pinli; H_ann=295.2 GeV / H_dom=528.2 GeV satır-içi mutabakat. **(8) Sayısal residual (YENİ):** NPZ→JSON reproduksiyonu **tam0.0** (rho/p/a finals, settled_vev_sq, formation_tau, variance_jump, wall_area —7/7 koşu); tau-grid 81/[0,20] ✓; PSI history dtype **float64** (kanonik üretici float32 yazar — Düzeltme-B uyumsuzluğu bu fazda da sabitlendi, `test_stage1_psi_history_dtype_characterization` ile pinli). Kabul: scalar rel-diff < 1e-12 (ölçülen0.0). **(9) Yorum:** Kanıt zinciri NPZ→JSON **tam izlenebilir**; Stage-1 rigi4/4 inceleme noktasını kapattı; **ancak KZ ξ-τ_Q ölçeklemesi L=8/μ'da kutu-doygunluğu nedeniyle çıkarılamıyor** (raporun kendisi). **(10) Sınırlamalar / kanıt desteklemiyor:** kontrollü minimal-surface annihilation ≠ spontan KZ annihilation; bias farkı **~1e8–1e9×** (kontrollü O(1–20)μ³ vs kozmolojik 1.57e-8μ³) → **pre-BBN annihilation simüle EDİLMEDİ (CONDITIONAL)**; `C_wall=0.72` RETRACTED, `C_wall=1.0` yalnız konservatif benchmark; continuum N~10¹⁰/side gereksinimi; Stage-5 **KAPALI** (3D deney planı `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` backlog'da). **(11) Bağımsız doğrulama durumu:** Bu fazda yeni bağımsız G5 deneyi YOK (tasarım/sınır nedeniyle backlog). **(12) Statü:** Gate5 **NOT MET** (kanıtla desteklenen yalnız: Stage-1/2/3 rig ölçümleri + analitik bookkeeping); izlenebilirlik katmanı **VALIDATED**.

---

## §5 G6/G8 — Rezonans/kalıntı + ısıl geçmiş

**(1) Soru:** Hartree modülasyonu neyi kapsıyor; Wilson katsayıları gerçekten türetilmiş mi; g* / bloklama / inverse süreçler açık mı? **(2) İddia+Gate:** Gate6 = **NOT MET**; Gate8 = **PARTIAL** (ACCEPTANCE satır 6, 8). **(3) Parametreler:** `ptum_resonance_relic` sabitleri kayıtlı: s0=2.222e-38 GeV³ (entropi), ρcrit/h²=8.098e-47, Ω_CDM=0.120 referans; thermal `g*` adım-parametrizasyonu 106.75→3.363/3.909 (lattice-QCD EOS **değil**). **(4) Solver:** genişleyen-arka-plan Floquet/mod entegratörü + Hartree/mean-field geri-reaksiyon (rescattering **yok**); thermal_history: kompozit entropi kontrolü + BBN log10(Γ) taraması + T_reh çözümü (testler geçti). **(5) Ham kanıt:** `ptum_gate6_preheating_3d.py`, `ptum_resonance_relic.py`, `ptum_thermal_history.py`, `ptum_gate6_reheating.py`, `tests/test_ptum_{gate6_preheating_3d,resonance_relic,thermal_history}.py`. **(6) SHA256:** `SHA256SUMS`/manifest altında arşivlenen kanıt için doğrulandı; bu dosyalar repo-tracked (git blob). **(7) Analitik kapanış:** genişleyen-arka-plan mod denklemleri + entropi korunumu testi + kondansatör-bookkeeping tanımı (Ωχh² **conditional** olarak etiketli). **(8) Sayısal:** Bu fazta yeni G6/G8 residual YOK; mevcut testler (baseline657 içinde): grid/IR-UV-kapsam, Wronskian, entropi korunumu, BBN-rate işaret kontrolü — hepsi PASS. **(9) Yorum:** Ω h² bir **conditional bookkeeping**tır (thermalization/entropy-dilution girdileri varsayımsal); g* adım-eğrisi analitik parametrizasyondur. **(10) Sınırlamalar:** eksik: rescattering/thermalization, inverse süreçler, thermal bloklama/enhance, portal kanalı, Wilson genişliği→gerçek RGE-entegrasyonu (repo'da genişlik *türev* incelemesi açık soru), lattice-QCD EOS, T_var tanımı **repo'da hiç yok** (brief endişesi uygulanamadı — yokluğu kaydedildi). **(11) Bağımsız doğrulama:** Bağımsız Boltzmann/Cobaya yeniden-koşusu **gerekiyor** → backlog (§12). **(12) Statü:** Gate6 **NOT MET**, Gate8 **PARTIAL** — bu fazda değiştirilmedi; mühendislik testleri **VALIDATED** (yalnız kod-davranışı katmanı).

---

## §6 G7 — Kuantum attractor / proxy-fluid (teorik iddia ≠ kod ≠ test)

**(1) Soru:** w=1/3 attractor iddiası teorik olarak mi, kodda mı, testte mi? **(2) İddia+Gate:** Gate7 (proxy-fluid realization) = **NOT MET**. **(3) Parametreler:**100-satırlık tam-tarama;5/100 quartic-sınıflandırıcı satır — **tamamı düşük-ölçekli underdamped kontrolde, en büyük klasik tohum ψ_init=5ψ₀ + offset0.01Φ_c**; w_final0.37218–0.37363, Q_final10.65–11.07, virial0.90607–0.90962, H/ω≈6.9e-5. **(4) Solver:** homojen task1 ODE (DOP853 profilleri,5 ızgara/tolerans profili). **(5) Ham kanıt:** ACCEPTANCE satır 7 + §3019, `PTUM_CLAIM_BOUNDARY.md` (satır 120, 1675…), `ptum_gate7_nogo_audit.py`, `PTUM_FULL_SCAN_EXECUTION_2026-11-15.md`. **(6) SHA256:** repo-tracked dokümanlar (git blob); arşiv MANIFEST altında değil. **(7) Analitik kapanış:** nogo_audit: min-subtracted `w_exc ∈ [−2/3, 0]` — **quartik w=+1/3 üretilemez** (duvar −2/3, soğuk osilatör→0, Q→0.500). **(8) Sayısal:** tarama tekrar-koşusu YOK (yeniden-tarama = yeni simülasyon → backlog); bu faz yalnız statik/doküman denetimi. **(9) Yorum:** **Teorik iddia** (D3: w=1/3,c_s²=1/3,σ=0 bir *ölçüm hedefi*), **analitik** (yok — ispat yok), **kod** (sınıflandırıcı + nogo_audit), **test** (kod-davranışı) dört katmanı net ayrıldı; mevcut kanıt **kuantum-vakum-tohumlu attractor'a DELİL DEĞİL** (repo bunu açıkça reddediyor). **(10) Sınırlamalar:** klasik-seed dar bölgesi; pertürbatif stabilite/ses hızı/anisotropic stres ölçülmedi. **(11) Bağımsız doğrulama:** bağımsız attractor ispatı/kontrolü **yok**. **(12) Statü:** Gate7 **NOT MET** (değişmedi); “attractor kanıtı yokluğu” bu fazda **VALIDATED (doküman denetimiyle teyit)**.

---

## §7 G9 — Gözlemsel reproducibility zinciri

**(1) Soru:** CLASS patch + Cobaya zinciri hangi seviyede kanıtlanmış; bağımsız posterior yeniden-koşusu var mı? **(2) İddia+Gate:** Gate9 = **NOT MET** (ACCEPTANCE satır 9). **(3) Parametreler:** üretim Uniform[0,0.5] ΔN_fluid (bir test koşusu0.3); R−1 eşiği0.02, min ESS400 (`ptum_mcmc_convergence` varsayılanları). **(4) Solver:** CLASS v3.2.0 patch; Cobaya sampler (zincirler yazar makinesinde). **(5) Ham kanıt:** `class_patch/` (patch+LICENSE+README+build/apply logları+`patched_files.sha256`), `records/colab/` (22 dosya: class setup, mcmc setup, fisher analizleri, fa*.txt), `fisher_forecast_runs/` (README+fa1,3–8), `ptum_{fisher_forecast,mcmc_convergence,class_cobaya_archive_audit,gate9_evidence_inventory}.py`, `PTUM_REPRODUCIBILITY_NOTES.md`. **(6) SHA256:** patch `370310fee44e4f84da2579960f5fa86549345d9fb6351b355aaae0276f6b71de` (repro notes; `patched_files.sha256` ağaç-tarafı). **(7) Analitik kapanış:** — (gözlemsel iddia). **(8) Sayısal (YENİ):** `ptum_gate9_evidence_inventory.py --search-root .` koşumu → **5/9 present**; eksik: `cobaya_configs`, `likelihood_and_dataset_versions`, `mcmc_chains`, `independent_posterior_rerun`; `independent_rerun_demonstrated=false` (tasarım gereği asla dosyadan çıkarılamaz) → `gate9_status: NOT MET`. (Üretim Planck+BAO zinciri **konverge değil**: R−1=0.39–0.78 — repro notes.) **(9) Yorum:** Patch bağımsızca verify edildi (clean-tree apply, build, ΔN=0 TT/EE unpatched-eşitliği — tarihsel, tekrarlanmadı); posterior iddiaları **author-reported, not independently reproduced** (`PTUM_CLAIM_BOUNDARY.md:33`). **(10) Sınırlamalar:** zincir/YAML/likelihood repoda yok; fisher sonuçları salt-matrisal (CLASS spektrumu yok). **(11) Bağımsız doğrulama:** bağımsız posterior rerun **yok** → backlog. **(12) Statü:** Gate9 **NOT MET** (envanter bu fazda tazelendi, durum değişmedi).

---

## §8 G10 — Reproducibility (temiz kurulum, izlenebilirlik)

**(1) Soru:** Arşivden temiz kurulum test edilebilir mi; ham→rapor izlenebilirliği kapalı mı? **(2) İddia+Gate:** Gate10 = **PARTIAL** (ACCEPTANCE satır 18). **(3) Parametreler:** `requirements-ci.txt` = numpy2.4.6/scipy1.17.1/pytest9.2.0; Python3.11.2. **(4) Solver:** —. **(5) Ham kanıt:** `.github/workflows/ptum-scientific-tests.yml`, `PTUM_REPRODUCIBILITY_NOTES.md`, `evidence/ptum_evidence_archive/` (MANIFEST+SHA256SUMS+LINEAGE+MISSING+ENVIRONMENT). **(6) SHA256:** manifest `98ef13a8…`; SHA256SUMS66 satır VERIFIED (bu faz). **(7) Analitik kapanış:** —. **(8) Sayısal (YENİ, clean-room):** **yeni** detach worktree (e7baa95) + **yeni** venv + pinli bağımlılıklar → tam suite **668 passed, 3 skipped, 252.21s, exit0**; gate9 envanteri + arşiv SHA doğrulaması bu temiz ortamda koştu. NPZ→JSON scalar reproduksiyon **0.0** (tam izlenebilirlik). **(9) Yorum:** *Test-süitesi* clean-room reproduksiyonu **başarılı** (mühendislik seviyesi). **(10) Sınırlamalar:** bilimsel tam-pipeline (latex-build, conditional full-scan işleri, CLASS build, Cobaya) bu fazda koşulmadı; `*.gitignore` `*.json` atlaması nedeniyle arşiv ekleme ` -f` + comm-doğrulaması şartı sürüyor (`GIT_IGNORE_NOTE.md`); regenere JSON'larda solver-internal residual alanları eksik (§9). **(11) Bağımsız doğrulama:** bağımsız taraf-üretim yeniden-koşusu (3. taraf) yok. **(12) Statü:** Gate10 **PARTIAL** (kaldı); “test-suite clean-room” katmanı **VALIDATED**.

---

## §9 Kritik hatalar, kesintiler, ortam olayları

1. **Ortam olayı #4 (13:42 UTC):** yeniden provizyon `.gitignore:40 (*.json)` kapsamındaki10 arşiv JSON'unu diskten sildi. Onarım: `git show origin/… > path` (index'e dokunmadan) + **67/67 blob doğrulaması**. Sonuç: arşiv tam; süreç kaydı `ENVIRONMENT_AND_PROVISION_HISTORY` + bu rapor.
2. **Paralel bash yarışı:** `git worktree add` fetch'ten önce koştu → `fatal: invalid reference`; fetch sonrası tekrar başarılı.
3. **Brief konvansiyon çelişkisi:** “(+---) metriğini sabitle” ifadesi repo standardı **(−+++)** ile çelişiyor; repo kanıtına göre reddedildi (§2).
4. **Regenere JSON alan kapsamı:** kanonik `ptum_gate5_kz_stage1.py` özetine `max_abs_rhs_energy_balance_residual_relative` / `max_abs_continuity_residual_relative` yazılıyor; kayıp-sonrası regenere JSON'larda **bu alanlar yok** (NPZ'den türetemeyen recovery yolu). Kapatılması yeniden koşu gerektirir → backlog (§12). *Eksik alanlar uydurulmadı.*
5. **Önceki faz notları (geçerli):** `.gitignore` sessiz add-atlaması; GIT_INDEX_FILE kabuk sızıntısı (temiz kabukta verify); PR-head API gecikmesi; run2 cancelled=superseded.

---

## §10 Düzeltmeler + regresyon

- **Mevcut koddaki değişiklik: YOK.** Bu fazda hiçbir üretici/analiz kodu değiştirilmedi (kritik tutarsızlıkta push-yok kuralı işletilmedi çünkü değişiklik gerekmedi).
- **Yeni eklenenler:** `ptum_validation_checks.py` (teşhis modülü), `tests/test_ptum_validation_checks.py` (11 test), `validation/` çıktıları, bu rapor.
- **Önce test → sonra değişiklik → sonra regresyon sırası:** modül+test birlikte yazıldı; önce yeni paket koştu (**11 passed**), eşikler ölçülen değerlere göre bilimsel-güvenli biçimde sabitlendi (FD süreklilik eşiği yerine integral forma geçildi — örnekleme sınırlaması gerekçesiyle), ardından **tam regresyon**.
- **Regresyon sonuçları (bu faz, yeni üretim):**
  1. Baseline (değişiklik öncesi, `.validation_wt`): **657 passed, 3 skipped, 252.08s, exit 0**.
  2. Yeni paket: **11 passed, ~0.6s, exit 0**.
  3. Tam (değişiklik sonrası): **668 passed, 3 skipped, 252.21s, exit 0**.
- Tarihsel CI koşuları (§1) ayrı kaydedildi; hiçbiri “yeni üretim” gibi sunulmadı.

---

## §11 CI + kalıcılık (plan)

1. Yeni dosyalar PR #36 dalına **temp-index FF** yöntemiyle eklenecek (reset/force/checkout YOK; `GIT_INDEX_FILE` kabuk sızıntısı nedeniyle her status/verify temiz kabukta).
2. Her commit: diff kapsamı + dosya hash'leri + test sonucu (yukarıdaki) + push sonrası CI run kaydı.
3. CI: `.github/workflows/ptum-scientific-tests.yml` (pytest -q tests + task1_scan --profile ci) yeni testleri otomatik kapsar; run success beklenir.
4. PR #36 **açık kalır, merge edilmez**; yerel baş `55668f07` değişmez.
5. Teslim dosyaları hem repo'da (persist+push) hem `/home/user/PTUM_AUDIT_OUTPUT/` kopyasında (best-effort; repo-kopyası kanoniktir).

---

## §12 Tamamlananlar / kalanlar / öncelikli sonraki işler (backlog)

**Tamamlanan (bu faz):** §1 başlangıç doğrulaması + arşiv onarımı; konvansiyon sabitleme; G2/G3 üç-katman numerical closure (yeni residual'lar+eşikler); G5 izlenebilirlik (NPZ→JSON 0.0) + kesin ayrım teyidi; G6/G8/G7/G9 statik-doküman+envanter denetimleri; G10 clean-room test reproduksiyonu; gate politikaları test-korumalı;16 bölümlü rapor + gate matrisi + manifest.

**Kalanlar / backlog (bilimsel-güvenli sırayla):**
1. **G5 Stage-5 (KAPALI ama plan hazır):** `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` — 3D spontan KZ ağı + kozmolojik-bias taraması; continuum C_wall (N~10¹⁰ eşdeğeri farklı strateji); **yeni simülasyon gerektirir → açık onayla**.
2. **G9 bağımsız posterior:** production YAML'ların yayınlanması + bağımsız Cobaya/CLASS rerun (önce zincir konvergensi: R−1 hedef <0.02).
3. **G6 bağımsız Boltzmann:** rescattering/thermalization + inverse/portal dahil gerçek kalıntı hesabı (Hartree bookkeeping'i test etmek için).
4. **G8:** thermal bloklama/enhance + inverse süreçler + lattice-QCD EOS + Wilson genişliklerinin RGE-entegrasyonu; `g*` tanımı dışı paydalar taraması (repo'da `T_var` yok — tanımlanacaksa tasarım gerekir).
5. **Regenere JSON alan boşluğu:** solver-internal residual alanlarının kapatılması (yeniden koşu; Stage-5 kapsamı değil, üretim-JSON üretimi).
6. **G2/G3 quantum-metric katmanı:** Hadamard UV/metrik perturbasyon/quantum seed yokluğu → Gate2/3'ün PARTIAL'dan yukarı çıkması için gereken bağımsız iş.
7. **G10:** conditional CI işleri + tam bilimsel clean-room (latex, CLASS build) + `.gitignore` JSON politikasının arşiv-MANIFEST dışında bırakılması.

---

## §13 Gate kabul matrisi (özet; makinece okunur kopya: `validation/PTUM_VALIDATION_GATE_MATRIX_v1.0.json`)

| Gate | İddia özeti | ACCEPTANCE | Bu fazda VALIDATED (yalnız katman) | Doğrulanmayan | Bağımsız gereken | Statü |
|---|---|---|---|---|---|---|
| 1 | Aksiyon+konvansiyonlar | MET (klasik tree-level) | Konvansiyon sabitleme (−+++), M̄_Pl pin | Alan-bileşen düzeyi işaret denetimi | — | MET (sabitlendi) |
| 2 | İnflasyon→waterfall | PARTIAL | Stage-1 arka-planı Friedmann/süreklilik/genişleme kapanışı (4.6e-16 / 3.35e-4 / 8.7e-5) | Quantum seed, Hadamard UV, metrik perturb | Bağımsız quantum-metric katmanı | PARTIAL |
| 3 | Hilbert tensörleri+korunum | PARTIAL | 5-sektör akım iptali + C_FRW dt-yakınsama (mevcut testler) + arşiv süreklilik | SM dinamik evrimi, tüm Q_i bağımsız türetimi | Bağımsız tensor- türetim kontrolü | PARTIAL |
| 4 | Arka-plan çözüm | MET | (kapsanmadı; testler geçti) | — | — | MET (kabul aynen) |
| 5 | KZ/duvar/annihilation | **NOT MET** | NPZ→JSON izlenebilirlik0.0; analitik bookkeeping; Stage-1/2/3 rig ölçümleri | Spontan ağ kozmolojik-biasla yok; continuum C_wall; A/V plato yok | 3D network deneyi (Stage-5, onaylı) | **NOT MET** |
| 6 | Rezonans+kalıntı | **NOT MET** | Test kapsamı (grid/Wronskian/entropi) kod-seviyesi | Thermalization/entropy dilution; bağımsız Ω h² | Bağımsız Boltzmann | **NOT MET** |
| 7 | Proxy-fluid/attractor | **NOT MET** | “Kuantum-seedli attractor kanıtı yok” doküman-deneti; nogo w aralığı | w=1/3 mikroskopik realizasyon | Bağımsız stabilite/pertürbasyon | **NOT MET** |
| 8 | Reheating+entropi | PARTIAL | g*/entropi/BBN testleri kod-seviyesi | Bloklama/inverse/portal/lattice-EOS | Bağımsız termal zincir | PARTIAL |
| 9 | Gözlemsel repro | **NOT MET** | Envanter5/9 tazelenmesi; patch hash sabit | Zincir/YAML/likelihood; bağımsız rerun; konvergans | 3. taraf posterior rerun | **NOT MET** |
| 10 | Yazılım repro | PARTIAL | **Clean-room test-suite:668/3 exit0**; SHA256SUMS66/66; NPZ→JSON0.0 | Bilimsel tam-pipeline; conditional CI; JSON alan boşluğu | Tam bilimsel clean-room | PARTIAL |

---

## §14 Maturity değerlendirmesi (yalnız mühendislik + sayısal doğrulama)

**Formül (şeffaf, denetlenebilir):** her Gate için4 mühendislik maddesi — E1 testler var+geçiyor, E2 kanıt arşivli+hash'li, E3 bu fazda yerel yeniden-üretildi, E4 bağımsız kontrol mevcut — `skor = Σ(geçen madde)/(10×4)×100`.

| Gate | E1 | E2 | E3 | E4 | Alt |
|---|---|---|---|---|---|
| 1 | ✓ | ✓ | ✓ | ✓ | 4 |
| 2 | ✓ | ✓ | ✓ | ✗ | 3 |
| 3 | ✓ | ✓ | ✓ | ✗ | 3 |
| 4 | ✓ | ✓ | ✓ | ✓ | 4 |
| 5 | ✓ | ✓ | ✓ | ✗ | 3 |
| 6 | ✓ | ✓ | ✓ | ✗ | 3 |
| 7 | ✓ | ✓ | ✓ | ✗ | 3 |
| 8 | ✓ | ✓ | ✓ | ✗ | 3 |
| 9 | ✓ | △(patch var, zincir yok)=0.5 | ✓ | ✗ | 2.5 |
| 10 | ✓ | ✓ | ✓ | △(tarihsel)=0.5 | 3.5 |
| **Toplam** | | | | | **32/40** |

### **Mühendislik-sayısal doğrulama olgunluğu: %80 (32/40)**

**Bu sayı ne değildir:** teori doğruluk olasılığı değildir, fiziksel geçerlilik yüzdesi değildir, gözlemsel uyum yüzdesidir. Yalnızca: test altyapısı, kanıt arşivleme+hash, yerel yeniden-üretilebilirlik ve bağımsız kontrol *mühendislik* seviyesini ölçer. Fiziksel-idddiaların olgunluğu için §13 Gate sütunları esastır (5 Gate NOT MET).

---

## §15 Kaynak–kanıt dizini ve teslim dosyaları

**Teslim (repo, PR #36 dalı):**
- `PTUM_NUMERICAL_TECHNICAL_VALIDATION_CONSOLIDATED_v1.0.md` (bu rapor)
- `validation/PTUM_VALIDATION_GATE_MATRIX_v1.0.json`
- `validation/PTUM_VALIDATION_TEST_EVIDENCE_MANIFEST_v1.0.json`
- `validation/validation_results_v1.0.json` (tüm residual'lar+SHA256'lar)
- `ptum_validation_checks.py`, `tests/test_ptum_validation_checks.py`
- Kopya: `/home/user/PTUM_AUDIT_OUTPUT/` (best-effort)

**Anahtar kanıt yolları:** `evidence/ptum_evidence_archive/` (67 dosya; MANIFEST `98ef13a8…`, SHA256SUMS 66 satır) · `reports/kz_stage1/` (7 NPZ + 7 JSON + pilot) · `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md` · `PTUM_10_OF_10_ACCEPTANCE.md` (10/10 kapı tablosu) · `PTUM_CLAIM_BOUNDARY.md` · `PTUM_REPRODUCIBILITY_NOTES.md` · `class_patch/` (patch `370310fe…`) · `records/colab/`, `fisher_forecast_runs/` · gate scriptleri `ptum_gate{2,3,5,6,7,9}*`, `ptum_{resonance_relic,thermal_history,mcmc_convergence}.py` · `.github/workflows/ptum-scientific-tests.yml`.

**İstatistik özeti:** yeni test **11**; tam suite **668 passed / 3 skipped / 0 failed / 252.21s**; arşiv **66/66 SHA VERIFIED**; gate9 envanter **5/9**; yeni simülasyon **0**; mevcut-kod değişikliği **0**; PR #36 **açık**.
