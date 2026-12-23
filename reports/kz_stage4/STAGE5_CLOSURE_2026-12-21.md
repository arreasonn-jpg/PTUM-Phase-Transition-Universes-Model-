# PTUM Stage-5 Final Closure — Nihai Bilimsel Rapor (2026-12-21)

Input: `largevol_records.json` (`700c49f0…`) + Stage-1/2/3 kayıtları + Adım-6/7/8 kanıtları; **yeni simülasyon YOK**; tasarım analiz-öncesi dondu: `PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md`.

## 0. Kapanış ilkesi

- PASS yalnız bilimsel olarak karşılanan kapıya verilir; karşılanmayan kapı **gerekçeli** kapatılır (tolerans gevşetilmez).
- Yeni araştırma başlığı açılmadı; Adım-10/11 açılmadı.
- Üç ölçüm ailesi ayrı kaldı; birleşik uzunluk üretilmedi.

## 1. Adım-9A — geometrik + topolojik birleştirme

### T1 — ξ_geom / R_curv / ξ_spec (üçlü karşılaştırma)

| pencere | ξ_geom | R_curv | ξ_spec | sınıf |
|---|---|---|---|---|
| Formation | 0.01513 | 0.6298 | 12.2 | **disjoint_scales** |
| Early coarsening | 0.02441 | 1.099 | 13.58 | **disjoint_scales** |
| Late coarsening | — | — | — | no_data |
| Final | 0.01953 | 0.9589 | 13.58 | **disjoint_scales** |

Kural: consistent_single_scale = all pairs within +25%; ordered_separate = any pair ratio in [1.25,10]; disjoint_scales = any pair >10x. No unified length is produced (design rule 1). Sonuç: ölçüm aileleri ayrı (`disjoint_scales`/`ordered_separate`) — Adım-6 V2 zayıf korelasyonu ile tutarlı; **birleşik uzunluk yok**.

### T2 — coarea/link estimator farkı

| pencere | link/coarea | G-D1 dual | rejim sınıfı |
|---|---|---|---|
| Formation | 2.954 | 1.954 | **unreliable** |
| Early coarsening | 1.743 | 0.743 | **unreliable** |
| Late coarsening | — | — | no_data |
| Final | 1.929 | 0.929 | **unreliable** |

Span (pencereler arası) = 1.694 → sınıf **bounded_systematic**; kapılar değişmedi (G-D1 raporlandı, sensitivity_not_a_gate).

### T3 — topolojik göstergeler envanteri

- neg0: absolute topological extinction on the sigma=2mu coarse grain (f_neg<0.005) — the ONLY topological test; operational in all 45 runs
- f10: sign-fraction ratio to baseline (phase-cut, dx-robust)
- av50/av10/av01: area/volume ratios to baseline — dx-dependent, fixed-dx comparisons only
- f_neg(tau), av(tau) series exist for all 45 stage-3 npz (git-tracked)
- NOT measurable in stage-4 largevol records: no f_neg series (annihilation_tested=false, bias=0 pilot)

| seviye | koşu | f10 | neg0 | av50 | sınıf dağılımı |
|---|---|---|---|---|---|
| B0 | 9 | 0 | 0 | 0 | {'no_annihilation_signal': 9} |
| B1 | 3 | 0 | 0 | 0 | {'no_annihilation_signal': 3} |
| B2 | 9 | 0 | 0 | 0 | {'no_annihilation_signal': 9} |
| B3 | 3 | 0 | 0 | 0 | {'no_annihilation_signal': 3} |
| B4 | 6 | 0 | 0 | 0 | {'no_annihilation_signal': 6} |
| PC17 | 6 | 0 | 0 | 2 | {'no_annihilation_signal': 4, 'volume_ratio_only': 2} |
| PC100 | 9 | 9 | 0 | 9 | {'phase_cut_suppression': 9} |

### T4 — box-lock: spektral ölçek kullanılamayacağı koşullar

Kural: locked = (k_peak/k_min <= 1.05) OR (xi_spec/L > 0.4); usable = locked-frame fraction < 0.5 (Stage-4 constants). L=8 matrixte: **False**.

Değerlenebilir koşul×pencere: 45; **kullanılabilir: 0** → spectral scale unusable for scaling wherever box_locked_spectral_frac >= 0.5; k_peak dx-invariance (Adim-8) shows the lock is finite-volume, not discretization.

### T5 — geometrik uzunluk ↔ topolojik yapı

Sınıf: **not_evaluable** (gerekçe: `no_joint_record`) — kural: evaluable iff ONE record carries both a geometric series (xi_geom/R_curv) and a topological series (f_neg/neg0).

Belgesel not: Stage-3 B0 report quotes xi = 18.81 and k_peak = 0.334 (PTUM_GATE5_STAGE3_2026-12-18.md section 2, human-readable record; summary fields unrecoverable) — same magnitude class as largevol Final xi_spec_mean; documentary only, NOT a computed cross-dataset correlation.

## 2. Adım-9B — doku ve estimator sistematikleri (kapanış)

| pencere | çözünürlük sınıfı |
|---|---|
| Formation | **dx_flat** |
| Early coarsening | **dx_flat** |
| Late coarsening | **no_data** |
| Final | **dx_flat** |

- A/V mutlak dx-bağımlılığı: n48=0.0727 vs n36=0.0964 → relatif %32.7 → **dx_dependent** (sabit-dx kuralı değişmez).
- Profil rejimleri (Adım-5/7 çapaları, donuk): temiz → **reliable**, saf gürültü → **unreliable**; bimodal slab: slab_clean=unreliable, slab_noise=reliable, slab_clean=biased_ordered, slab_noise=reliable.
- Kalibrasyon dışı: {'texture_arm_windows': ['Formation', 'Early coarsening'], 'unreliable_estimator_regimes': ['pure_noise'], 'no_data_windows': ['Late coarsening'], 'rule': 'excluded windows/registers never feed a physical coefficient; Final stays candidate-only (Adim-6 V5)'}
- H1: **diagnostic_only** / kismi_destek_0_of_18 (korundu; H_tex=supported (Adim-7) is a DIFFERENT hypothesis (estimator-definition sensitivity); H1 is not promoted or demoted by it.)

**Kapanış:** Formation/Early texture arm is CLOSED into this Stage-5 report: resolution class = dx_flat (band does not close with dx), texture-dominated, estimator unreliable there, excluded from coefficient calibration. No separate research line remains open.

## 3. Adım-9C — C_wall son denetimi ve kullanım kararı

- **C1 boyut:** [C_wall] = E^4 / (E^3 * E) = 1 (dimensionless) (ptum_domain_wall_bias docstring + test-pinned).
- **C2 a(t):** C_wall istasyonelliği → genel sınıf **drifting** (max cv eşik 0.15); pencere bazında: Formation=stationary(0.051), Early coarsening=drifting(0.177), Final=stationary(0.114).
- **C3 estimator aralığı:** span = 1.929 (calibration_eligible_windows: Final only (B4 exclusions); tüm-pencere tanık span=21.965) — sensitivity_not_a_gate.
- **C4 R_curv sınırı:** R_curv·H_ann(B2) = 3.595e-10 → **scale_separated** (eşik 1e-06); R_curv is NOT a dynamical annihilation radius; the scale separation above is the quantitative bound.
- **C5 ayrıştırma:** three separate fields; never substituted for one another.
- **C6 KARAR: `frozen_uncalibrated`** (kural: justified <= spectral gate closed AND span<=1.2 AND normalization established AND volume_converged; spectral kapalı=False, span_ok=False, V4=cosmological_normalization: OPEN — H is the simulation Hubble parameter read from the archive; mapping C_wall to a cosmological normalization is NOT established by volume stability (user warning: volume stability alone never validates a coefficient), volume=True).
- Yeniden-açma koşulları:
  - spectral correlation length established (finite-volume gate closes: k separation or xi/L physical across larger L)
  - estimator span <= 1.2 (coarea/link systematic brought under 20% by a texture-robust estimator — without changing gates)
  - V4 cosmological normalization closed (H/area identity tied to a physical reference)

## 4. Adım-9D — kozmolojik bias ve annihilation (asıl test)

- **D1 ilişkiler:** tüm çapraz-kontroller anlaşır=True; ΔV=2εv göreli hata=0.00e+00; ε_min=7.8565e+28 GeV³ (yeniden hesap, eşik içinde=True); bound=**wall_domination**.
- **D2 referans büyüklük:** ε_dom,min/μ³=2.8e-8; F(B2)=1.248e-09 vs F_c=0.77 → **kuvvet açığı 6.17e+08×**.
- **D3 C_wall belirsizliğinin aktarımı (ΔV_min ∝ C_wall):**

| C_wall | ε_min (GeV³) | B2/oran | B4/oran |
|---|---|---|---|
| C=1_audit_convention (C=1.000) | 7.857e+28 | 1.000 | **10.000** |
| C_lo_measured_minus15 (C=3.355) | 2.636e+29 | 0.298 | **2.980** |
| C_hi_measured_plus15 (C=8.755) | 6.878e+29 | 0.114 | **1.142** |

B4, ölçüm-aralığı talebini karşılıyor mu: **True** — kuvvet-açığı (D2) değişmez; yayılım hükmü çevirmez.

- **D4 tepki eğrisi:** null(B0–B4, max|R_A-1| = 4.0e-5 (1212 points)) → eşik(PC17) → tam(PC100, τ_f=16.208333333333332); τ_ann ∝ 1/F → τ(B2)=5.79e+10, τ(B4)=5.79e+09 vs pencere 25.0 → **beyond_window** (B2/pencere = 2.32e+09).
- **D5 faz-kesri ≠ topolojik yok oluş:** PC100 ölçüm grupları (A+APC, bağlayıcı ifade): f10 **6/6**, neg0 **0/6**; grup B ayrı (f10 3/3, neg0 0/3, gruplar asla birleştirilmez); B-seviyelerinde hiçbir tanım tetiklenmez (ölçüm zemini ≠ sıfır).
- **D6 BBN/baskınlık:** H_ann(B4)=5288.3 GeV ≫ H_BBN=1.115e-23 GeV (oran 4.74e+26) — analitik tahmin ile lattice tepkisi **yan yana**, uydurulmadan raporlanır:
  - analitik: thin-wall pressure estimate H_ann=DeltaV/sigma gives annihilation far before BBN (xi=1 label)
  - lattice: measured response: force below spinodal by 6.17e+08 -> no wall motion at cosmological levels (B0-B4 null)
  - çatışma: structural: analytic assumes pressure-responsive scaling walls; lattice measures sub-spinodal response. The two are reported side by side, never reconciled by fiat (design rule: birbirine uydurulmaz).
- **D7 yeni simülasyon:** `not_required` — null at all cosmological levels + 1/F extrapolation puts tau_ann ~1e10-1e11 tau (>= 1e9 x the 25-tau window); no accessible-tau run at cosmological F can fire neg0.

### 9D HÜKMÜ: **NOT_MET**

no cosmological-level run annihilates (neg0 never fires; max|R_A-1| = 4.0e-5 over 1212 points, two resolutions, three seeds) and the 1/F extrapolation exceeds the accessible window by ~9 orders — the network does not die in a physically acceptable, resolved time under the cosmological reference bias. Gate 5 durumu: **NOT_MET** (değişmedi).

## 5. Belirsizlik ve bağımsız doğrulama — kapanış tablosu

| sonuç | sınıf | sayısal hata | çözünürlük | hacim | seed | estimator | box-lock | kanıt statüsü |
|---|---|---|---|---|---|---|---|---|
| ξ_geom/R_curv/ξ_spec ayrımı | validated | pairwise ratios (T1) | Adım-6 dx-flat | ≤%3.2 endpoint | 3 seed ort. | aileler ayrı | — | computed here |
| coarea/link sistematik | provisional | span=1.69 | dx_flat band | volume_conv. | 3 seed | unreliable regimes (all windows) | — | Adım-7 axis C/D |
| topolojik göstergeler | validated | neg0 operasyonel 45/45 | 2 res (B0/B2) | — | 3 seed | 5 tanım değişmez | — | stage3 npz+summaries |
| spektral kullanılabilirlik | validated | k/kmin=1.276, ξ/L=0.784 | dx_invariant | L12-24 flat | 3 seed | — | finite_volume_limited | Adım-8 (frozen) |
| geometri↔topoloji | not_evaluable | — | — | — | — | — | — | no_joint_record |
| C_wall kararı | validated | span=1.93 | stationary | volume_conv. | 3 seed | sensitivity_not_a_gate | gate open | frozen_uncalibrated |
| kozmolojik bias testi | validated | force deficit 6.2e+08 | 2 res | — | 3 seed | — | — | recomputed D1-D4 |
| annihilation | unsupported | max|R_A-1|=4e-5; τ_extrap/τ_win=2e+09 | 2 res | — | 3 seed | neg0 only | — | NOT MET (D9) |

## 6. Kanıt defteri (her alt görev)

| görev | sınıf | ana sayı | kaynak |
|---|---|---|---|
| T1 | disjoint_scales | 3 pairs | largevol |
| T2 | bounded_systematic | span=1.69 | largevol+gd1 |
| T3 | inventory_complete | 45 runs | stage3 |
| T4 | spectral_unusable_where_locked | rule frozen | largevol+boxlock |
| T5 | not_evaluable | no_joint_record | cross-record scan |
| B1 | dx_flat_texture_arm | gd1 axis A | gd1 |
| B2 | regime_classes | anchors | gd1 axis C+texture |
| B3 | reliable_rule | abs(r-1)<=0.10 | frozen |
| B4 | exclusions_list | Formation/Early+Late | frozen |
| B5 | H1_diagnostic_preserved | 0/18 | Adım-5 |
| C1 | dimensionless | E^4/(E^3 E)=1 | code |
| C2 | drifting | max cv | largevol |
| C3 | sensitivity_not_a_gate | span=1.93 | largevol+gd1 |
| C4 | scale_separated | 3.6e-10 | largevol+levels |
| C5 | three_fields_separate | xi_eff absent | protocol |
| C6 | frozen_uncalibrated | rule frozen | boxlock+finalv |
| D1 | relations_recomputed | all_agree | audit |
| D2 | force_deficit | 6.2e+08 | levels |
| D3 | propagated | B4_covers_hi=True | C span |
| D4 | beyond_window | 5.8e+10 | matrix |
| D5 | phase_ne_topology | PC100 6/6 f10, 0/6 neg0 | stage3 |
| D6 | structural_conflict_documented | 4.7e+26 | audit+matrix |
| D7 | new_simulation_not_required | frozen rule | design §6 |
| 9D | NOT_MET | cosmological null | all above |

## 7. Envanter (RAW / DERIVED / TRANSIENT)

- **RAW:** 79 git-track’li npz — stage-1 7 + stage-2 21 + stage-3 51 (git-tracked); stage-4 pilot_npz local-only ABSENT (0 files) — no CI verification claim for absent npz
- **DERIVED:** manifest girdileri 208 (JSON/MD 112).
- **TRANSIENT:** absent_local_only (documented loss, Tier-2 record from Adim-6 kept as its own evidence).

## 8. Stage-5 kapanış hedef tablosu (kapı hükümleri)

| araştırma alanı | kapanış hedefi | HÜKÜM | dayanak |
|---|---|---|---|
| Geometrik ölçüm | Sonuçlandır | **PASS** | volume_converged + curvature_unlocked (Adim-6 V1-V6, Adim-8 A3); validated with stated limits |
| Spektral box-lock | Sonuçlandır | **NOT MET** | A4 = finite_volume_limited: k tracks k_min, xi/L flat 0.784 across L=12->24 — spectral length NOT established (explicit finite-volume limitation, not a failure) |
| Doku/estimator sistematiği | Sonuçlandır | **PASS** | H_tex supported / H_res, H_def unsupported (Adim-7); regime classes bounded; Formation/Early arm closed |
| Topolojik ağ yapısı | Sonuçlandır | **PASS** | indicator inventory complete (5 definitions, neg0 = only topological test, operational in all 45 runs); geometry-topology joint = not_evaluable (no_joint_record) |
| C_wall normalizasyonu | Kullanım kararını ver | **PASS** | DECISION = frozen_uncalibrated (C6 rule: spectral gate open, span>1.2, V4 OPEN); reactivation conditions written; third option (continuously open) not used |
| Kozmolojik bias | Fiziksel testi tamamla | **PASS** | relations recomputed (D1 all agree), reference magnitude and 6e8 force deficit recomputed (D2), C_wall propagation applied (D3), response curve quantified (D4) |
| Annihilation | PASS veya NOT MET | **NOT MET** | no cosmological-level run annihilates (neg0 never fires; max|R_A-1| = 4.0e-5 over 1212 points, two resolutions, three seeds) and the 1/F extrapolation exceeds the accessible window by ~9 orders — the network does not die in a physically acceptable, resolved time under the cosmological reference bias |
| Kanıt paketi | CI ve manifest ile kapat | **PASS** | manifest v12 + kz SHA + full suite + CI verified via gh run list (Tier-2 npz claim kept separate) |

**Genel Gate 5: NOT MET** (değişmedi) — bu, Stage-5'in uzatılması değil, mevcut modelin desteklenmeyen fiziksel iddiasının tamamlanmış bir araştırma sonucudur.

PR #36: **OPEN / MERGEABLE** (head = bu dal; Review-Changes durumu korunur — bu sprintte birleştirilmez). CI checks: son doğrulanan koşuda tüm zorunlu job'lar pass (`gh pr checks`).

## 9. Tamamlananlar vs açık kalanlar (kesin ayrım)

**Tamamlanan (kapatıldı):** geometrik ölçüm; spektral box-lock sonucu (finite-volume limitation); doku/estimator sistematiği + Formation/Early kolu; topolojik gösterge envanteri; C_wall kullanım kararı (frozen_uncalibrated); kozmolojik bias fiziksel testi; annihilation hükmü (NOT MET); kanıt paketi.

**Açık kalan (yeni sprint açılmaz, yalnız yeniden-açma koşullarıyla):** C_wall kalibrasyonu (3 koşul, §3); kozmolojik normalizasyon V4 (OPEN); spektral korelasyon uzunluğu (daha büyük L gerektirir — erişilebilir değil, yapısal); H1 (diagnostic_only); estimator-definition sistematiği (Adım-7, kazanan yok).

## 10. Non-claims

- k_peak=k_min / on-fundamental asla ölçek kanıtı değil; ayrışmama = sonlu-hacim sınırlaması, başarısızlık değil.
- Yeni fiziksel katsayı üretilmedi; C_wall donduruldu; birleşik uzunluk üretilmedi.
- CI yeşilliği ham npz'yi yeniden doğrulamaz (Tier-2 ayrı, Adım-6 15/15 kendi statüsünde).
- R_curv annihilation yarıçapı değil; H1 tanısal; doku kolu ayrı; dört-şey ayrımı korunur; A ve B asla birleşmez.
- Sentetik veri (sentetik çapalar) yalnız estimator karakterizasyonu için; fiziksel kanıt sayılmaz.
