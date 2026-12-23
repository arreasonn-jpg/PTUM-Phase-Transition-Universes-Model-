# PTUM Independent Validation & Convergence Audit v1.0

**Tarih:** 2026-12-18 (oturum; sandbox duvar saati 2026-12-23 — saat kayması belgelendi)
**Başlangıç girdisi (kanonik):** `358bf93dfe5f9a2d606d3cb0fcf6feee226d2e67` — PR #36 head, GH API ile doğrulandı (state=open, merged=null); `git ls-remote`+fetch aynı değeri verdi.
**İzole çalışma alanı:** `.audit_wt/` (detached @ `358bf93`, tree `4a40e75e…`), **yeni** `.venv/` (Python 3.11.2, numpy 2.4.6, scipy 1.17.1, pytest 9.2.0 = `requirements-ci.txt` pinleriyle **birebir eşit**), yazma-yalnız-bu-worktree (paralel süreç yok).
**Önceki paket doğrulaması:** v1.0 manifest'indeki7 teslim hash'i yeniden hesaplandı → **ALL_OK**; arşiv `SHA256SUMS` **66/66 OK**; başlangıç Git kaydı `validation/AUDIT_START_RECORD.txt`.
**Yeni simülasyon:** YOK. Yeni test:4 (bağımlılık-değerli). Mevcut-kod değişikliği: YOK.
**Kurallar:** PR #36 merge YOK; Gate5 NOT MET; Stage-5 CLOSED; arşiv ham kanıt değişmez; önceki sonuçlar otomatik yeniden-doğrulanmış sayılmaz (yeniden koşular ayrı kayıtlıdır); test PASS ≠ fiziksel iddia VALIDATED.

---

## §1 Güvenli başlangıç

| Adım | Sonuç |
|---|---|
| PR #36 HEAD | `358bf93…` ✓ (open, merged=null) |
| Yerel eski HEAD | `55668f07…` — **dokunulmadı** |
| İzole alan | `.audit_wt` fetch’ten SONRA kuruldu (önceki faz yarış hatası tekrarlanmadı) |
| Sürüm karşılaştırması | venv = CI pinleri (numpy2.4.6/scipy1.17.1/pytest9.2.0, py3.11.2) ✓ |
| Önceki paket hash | rapor/results/matrix/module/test/manifest/patch = **ALL_OK** |
| Başlangıç ağacı | HEAD `358bf93`, tree `4a40e75ec72152d0da110520f78fb884a0f8a39a`, status0 |
| Sonuç ayrımı | v1.0 koşuları (657/668) **tarihsel**; bu görevin koşuları §12’de ayrı |
| Paralellik | tek worktree, tek süreç (her bash sıralı) |

---

## §2 Test bağımsızlığı denetimi (§2 çıktısı)

**Tam anlatı:** `validation/INDEPENDENCE_AUDIT_v1.0.md` · **Makinece matris:** `validation/independence_matrix_v1.0.json` (673 testin tamamı: kategori, veri kaynağı, üretici modül, gerekçe;8 bağımlılık grafiği;9 döngüsellik kaydı).

### Sınıflandırma (673 toplanan test, parametrize dahil)

| Kategori | Adet | Pay |
|---|---|---|
| SAME_IMPLEMENTATION_CROSSCHECK | 437 | %64.9 |
| SYNTHETIC_FIXTURE | 93 | %13.8 |
| **INDEPENDENT_ANALYTIC** | **73** | %10.8 |
| **INDEPENDENT_NUMERICAL** | **31** | %4.6 |
| REGRESSION_ONLY | 39 | %5.8 |
| PHYSICAL_CLAIM_UNTESTED (birincil) | 0* | — |

\* Bu kategori test-başına atanmadı; bunun yerine5 fiziksel-idddia-boşluğu `physical_claim_gaps` altında: G7 kuantum-attractor, G9 posterior, G5 kozmolojik-bias annihilation, G6 tam relic, G2/G3 “Friedmann-fizik”.

### Denetim sorularının kısa cevapları
- **(a/f)** Sonuç kaynakları ve toleranslar matriste `basis` + §6’da: dış kaynaklı toleranslar (kapalı-form, PDG benzeri sabit, istatistiksel bant) yalnızca13 ailede; v1.0 paketi eşikleri **ölçüm-türevli** (dış referans değil — açıkça işaretlendi).
- **(c/h)** En önemli ortak-kaynaklar: (i) Friedmann H üreticinin **algebraik** `√(ρ/3M̄²)`’si (C2); (ii) settled-mask kuralının yeniden uygulaması (C1); (iii) ΣQ=0 **kuruluş-gereği** (C4); (iv) S_com aynı s(T) (C5); (v) A ve R_curv **aynı** coarea ağırlıkları (C6, tasarım kararı). “Aynı varsayım çok yerde” tekrarı: C_wall=A/H tanımı üç modülde aynı — bağımsız kanıt gibi sunulmamalı.
- **(g)** Fiziksel-idddia tablosu: INDEPENDENCE_AUDIT §6 (yalnız coarea/simetri/anomali/Floquet/virial aileleri bağımsız-analitik; geri kalan kod-davranışı).

---

## §3 G2/G3 — Bağımsız denklem ve yakınsama doğrulaması

### 3.1 Analitik bağımsız yeniden türetim ((−+++) imzası; M̄_Pl=2.435e18 GeV; doğal birimler; τ=μt)

| # | Denklem | (1) Bağımsız türetim | (2) Kod karşılığı | (3) Bağımsız referans hesabı | (4) Ham-veri residual | (5) Birim | (6) Kapsam/varsayım |
|---|---|---|---|---|---|---|---|
| E1 | **Friedmann** H²=ρ/(3M̄²) | Einstein G_00=3H² (düz FRW, (−+++)), G_μν=T_μν/M̄² | task1 `H²=(ρ_c+ρ_r)/(3M_PL²)`; lattice `H=√(ρ/3M̄²)` **algebraik** | Kapalı-form radyasyon çözümü (kalibrasyon): h²=ρ/3, rel **3.8e-16** | **4.63e-16** (7 NPZ) | [H]=GeV, [ρ/M̄²]=GeV² ✓ | Klasik homojen; H bağımsız ölçülmedi (aşağıda C2) |
| E2 | **Raychaudhuri** Ḣ=−(ρ+p)/(2M̄²) | E1’i türer + süreklilik (Bianchi) | kodda ayrı denklem YOK — veriden **integral kontrol**: H(τ)−H(0)−∫(ρ+p)/(2M̄²μ)dτ=0 | bu denetimde7 NPZ üzerinde bağımsız integral hesap | **kötü1.09e-4** (integral); FD-drop67.2e-3 (geçiş bölgesi) | dH/dτ [GeV] = (ρ+p)/(M̄²μ) [GeV] ✓ | Aynı veri; yöntem-duyarlılığı §3.2 |
| E3 | **Alan hareketi** (KG) φ̈+3Hφ̇−∇²φ/a²−∂V/∂φ·(−1)=0 | (−+++) için □φ=−φ̈−3Hφ̇+∇²/a² → KG işaretleri | task1 RHS + twofield lattice (U_int tek atama, docstring) | **düzlem-dalga dağılım çapraz-kontrolü** (lattice ↔ lineer mod teorisi, `test_..._dispersion` + tachyonic bridge) | testler PASS (668-suite) | [φ̈]=GeV³ ✓ | Klasik iki-alan; quantum-vakum yok |
| E4 | **ρ ve p** T_μν’den: ρ=½φ̇²+½(∇φ)²/a²+V; p=½φ̇²−½(∇φ)²/a²−V | (-+++) T_00/T_ii okuması | task1 `rho_c/pressure`; lattice hacim-ortalaması | kink tansiyonu = profil-enerji integrali (iki ayrı hesap); quartic virial w=1/3 | proxy-lattice enerji-denge <1e-12 (kod-içi) | [ρ]=GeV⁴ ✓ | Ağ-içi ölçümler klasik |
| E5 | **Süreklilik** ρ̇+3H(ρ+p)=0 | Bianchi ∇_μG^{μ0}=0 + E3 | C_FRW tanımı (docstring) + denetim | **integral form** (trapez/Simpson) + kapalı-form kalibrasyon7.4e-17 | trap **3.35e-4**; Simpson **3.6e-7** (kötü) | GeV⁵=GeV⁵ ✓ | Çıkış-ızgarası; çözüm-içi tolerans kanıtı DEĞİL (§3.3) |
| E6 | **Q kaynakları** Σ_i Q_i^ν=0 | Etkileşim ataması (sahip sektör=negatif toplam, main.tex Hilbert bölmesi) → çiftler-kapanır | `ptum_sector_currents` (algebraik; solver importu YOK) | rastgele inhomogeneous4-vektörler + **negatif kontrol** (DE düşürülürse>1e-8) | Σ<**1e-13** | [Q^ν]=GeV⁵ ✓ | **Kuruluş-gereği** (C4): bağımsız türetim-türetim yok → PROVISIONAL |
| E7 | **Hareketli-minimum enerji dengesi** | anlık minimumda transfer terimi sıfır; ΔV=2εv | task1 bölme + `ptum_explicit_breaking` | ΔV=2εv test-pinli12 yol denetimi (1e-9); “shifted excitation transfer vanishes” testi | testler PASS | GeV⁴=GeV³·GeV ✓ | Adyabatik takip, klasis |

**İşaret standardı:** yeni üretilen hiçbir dosyada aktif `(+---)` kullanımı **YOK** (grep); `main.tex:217` (−++) beyanı sabit; brief’teki “(+---)” ifadesi reddi (v1.0 §2 ile aynı).

### 3.2 Sayısal yakınsama (yeni üretim — `validation/convergence_results_v1.0.json` + `raychaudhuri_check_v1.0.json`; motor `ptum_independent_convergence.py`)

| Analiz | Sonuç (kötü durum,7 NPZ) | Yorum |
|---|---|---|
| Türev yöntemi (grad2 vs grad1) | interior-kesitte **aynı** (1.8e-5) | uç nokta etkisi kesit tarafından eleniyor |
| Türev yöntemi (spektreel, lineer-detrend) | 2.1e-2 | varyant bias’lı — ana metrik değil |
| İntegrasyon yöntemi: trapez vs **Simpson** | 3.35e-4 → **3.6e-7** (~1000× iyileşme) | O(h²)→O(h³+) sırası beklenenin altında değil; **yöntem-duyarlılığı var, ikisi de raporlanır** |
| Alt-örnekleme (her-2., her-4. nokta) | 1.4e-5 → 5.3e-3 |4× alt-örneklemede10× kötüleşme — **örnekleme yoğunluğu eşikleri etkiler** (v1.0 eşikleri tam-ızgara için) |
| Sınır duyarlılığı (ilk/son1–4 nokta) | 3.35e-4 → 2.65e-4 | ≤%20 — sınır-duyarlılığı düşük |
| Çözünürlük merdiveni N=8/12/16 | 1.40404847e-5 (8 hane aynı) | ρ_total arka-planı-N’den bağımsız (fluktuasyon enerjisi baskın değil) → residual dx-bağımsız |
| Seed duyarlılığı (11/12/13) | ≤1e-10 göreli fark | IC-spread residual’u etkilemiyor |
| **Osilasyon/dönem** | rho HF enerji kesimi (>1 rad/τ)=**1.5e-7**; göreli osilasyon maks≤**1.4e-4** → **çözümlenen periyodik bileşen YOK** → `samples_per_period=NOT_APPLICABLE` | **v1.0 “3.5 nokta/dönem” yorumu düzeltildi (C9)** |
| FD nokta-başı konumu | argmax **τ=0.5** (6/7 koşu) | hata kaynağının **başlangıç geçişi** olduğu kesinleşti (p(0)≈−ρ(0), w≈−1 başlangıcı) |
| Raychaudhuri integral (yeni) | **1.09e-4** | işaretsiz-draft hatası §9’da düzeltildi |
| Kalibrasyon (kapalı-form) | Friedmann3.8e-16 / süreklilik7.4e-17 / genişleme1.1e-16 | **checker bağımsız-analitik doğrulandı** |
| Negatif kontrol (bozuk-ρ) | excess0.00922 > eşik0.00454 (**tespit ✓**; analitik jump0.00907 ile uyumlu) | checker PASS’ı boş-değil |

**NOT_TESTED (açık kayıt, tahmin yok):**
1. **Çözücü-tolerans bağımlılığı** (rtol/atol yeniden koşu) — tarif: `run_kz_stage1(rtol=1e-9/1e-11)` 7 etiket.
2. **Çözücü-algoritma bağımlılığı** (DOP853↔Radau, Stage-1) — yalnız homojen task1’de mevcut kanıt (`test_radau_and_dop853_agree`); Stage-1 için yok.
3. **Kontinüum/UV limiti** (sabit-dx kutu-büyütme) — Stage-5-adjacent, onay gerektirir.
4. **Genişletilmiş seed ensamblesi** (3 seed archived).

### 3.3 Kabul (eşik tek başına kabul DEĞİLDİR)
- Friedmann “kabul”u: eşik(1e-9) + **çözünürlük/seed duyarlılığı (yok denecek)** + **algebraik-kurulum gerçeği** birlikte → statü: **kablo-düzeni tutarlılığı VALIDATED; fiziksel doğrulama DEĞİL** (Hρ’den algebraik — bağımsız H ölçümü yok).
- Süreklilik/Raychaudhuri: eşik + yöntem-duyarlılığı (Simpson/trapez1000× fark; alt-örnekleme10×) + kapalı-form kalibrasyon + negatif kontrol → **PROVISIONAL (yöntem-duyarlılığı belgeli)**; çözüm-içi tolerans kanıtı **NOT_TESTED** (yeniden koşu gerekir).

---

## §4 G6/G8 — Relic ve termal zincir bağımsız denetimi

**Zincir haritası (kod-gerçeği):**
```
[Gate6] ptum_floquet / ptum_resonance_relic (Hartree, k-grid) / ptum_gate6_preheating_3d (3D vs Hartree)
   │  n_chi_comoving, relic_budget (Ωχh² = koşullu bookkeeping; sabitler s0, ρcrit/h², ΩCDM kayıtlı)
   │  ✗ doğrudan import/veri-aktarımı YOK → Gate6→Gate8 geçişi MANUEL/parametre-seviyesi
   ▼
[Gate8] ptum_reheating (chiral_dim5_three_body_width, broken_phase_dirac_pair_width, T_reh)
        ptum_thermal_history (g* adım-param., S_com, BBN log10Γ taraması)
   │  ✗ thermal blocking/enhance, inverse, quasiparticle: AÇIK (flag'ler False)
   ▼
   [çıktılar] BBN-uyum tablosu (koşullu)
```

**G6 bağımsız residual tablosu:**

| Kontrol | Sınıf | Sonuç |
|---|---|---|
| Wronskian (monodromy det(M)=1, dar-bant μ_z/\|q\|→0.5) | **INDEPENDENT_ANALYTIC** | det=1±1e-8; asimptotik %2 |
| k-grid yakınsaması16/32/64 | **INDEPENDENT_NUMERICAL** | en-ince çift <1e-3 |
| Enerji/süreklilik (Hartree) | SAME_IMPL (üretici-içi) | <1e-6/<1e-5 (eşikler test-tarafı) |
| 3D-lattice ↔ Hartree çapraz-karşılaştırma | **INDEPENDENT_NUMERICAL** (üretici-içinde iki ayrı yöntem) | f_χ_lattice < f_χ_Hartree; g=0 negatif kontrol |
| Relik seyrelme doğrusallığı ×2 | **INDEPENDENT_ANALYTIC** | isclose1e-12 |
| Momentum-grid/kmin-kmax | REGRESSION (sınırlar raporlanır; IR/UV-dışlama iddiası yok) | finite-band-only flag |
| Gate6→Gate8 aktarımı | **YOK (kod-seviyesi)** | manuel aktarım → ortak-hata riski |

**G8:**

| Kontrol | Sınıf | Sonuç |
|---|---|---|
| g* asimptotikleri (106.75/10.75/3.363/3.909) | **INDEPENDENT_ANALYTIC** (dış sabit) | ±0.1 tolerans |
| S_com korunumu (>20× g*s düşüşü) | **SAME_IMPL (döngüsel: C5)** — ODE içindeki s(T) ile aynı | drift<1e-6 iç-tutarlılık |
| BBN genişlik taraması (monoton Γ sırası) | REGRESSION | politika: gate8_met=False |
| Wilson katsayıları “gerçekten türetilmiş mi?” | **HAYIR** — `ptum_bias_rge` bir-döngü MS-bar RG (tadpole/bias için: β_λ, γ_ε=−γ_ψ/2, dε/dlnμ=0 → X bir-döngü RGI); **genişliklerin Wilson katsayıları eşleşmeden girilen girdilerdir** (`wilson_coefficients_derived=False` pinli) | Genişlik *formülleri* analitik (ağaç-düzeyi), katsayılar türetilmiş değil |
| T_var | **REPO’DA YOK** (grep=0) — brief endişesi uygulanamadı; tanımsız-payda taraması yapılacak bir T_var tanımı mevcut değil | UNRESOLVED↔N/A |
| Termal kütle/bloklama/inverse | **AÇIK** (`thermal_blocking_or_inverse_decays_included=False`, `thermal_blocking_and_enhancement=False`) | eksik-fizik listesi |
| QCD EOS | g* adım-parametrizasyonu (lattice EOS değil) | kapsam-dışı beyanlı |
| Tanımsız payda/birim | thermal_history/reheating içinde bilinen-bölme-negative testleri mevcut; bu denetimde yeni payda hatası **bulunmadı** (grep+test) | — |

**Eksik fizik girdileri (yeniden üretim gereksinimleri):** rescattering/thermalization; bloklama+inverse; lattice-QCD EOS; Wilson eşleşmesi; portal kanalları; bağımsız Boltzmann kodu (backlog).

---

## §5 G5 — Read-only geometri ve kanıt bağımsızlığı (NOT MET kalır)

**Tanım-defteri (kod kaynaklarıyla):**

| Ölçüm | Tanım | Kaynak | Bağımsızlık |
|---|---|---|---|
| `xi_geom` | H·R_curv (yalnız-kavramsal geometri) | `ptum_stage4_geometry` | Registry-ayrı: `xi_eff` ile asla karıştırılmaz (test-pinli) |
| `xi_eff` | 1/√\|m_eff²(Φ)\| (anlık duvar kalınlığı) | `ptum_wall_annihilation` | Yalnız annihilation davranışından; geometri modülünde **yok** |
| `xi_spec` | 2π/k_peak (yapı-faktörü) | network_diagnostics / stage4 eşikleri (`SPECTRAL_*` a-priori, “data’ya kalibre değil”) | k_peak-kmin duyarlılığı box-lock bayraklarıyla raporlanır |
| `C_wall` | A/H — **yalnız-ölçekleme-katsayısı-ise** | stage4_geometry + network_diagnostics + (ret edilmiş0.72→1.0 benchmark) | A ve H aynı ağırlık-zinciri (aşağıya) |
| `R_curv` | 1/\|⟨κ⟩\|_A (Laplace, aynı Gaussian ağırlıklar) | stage4_geometry | **A ile AYNI ağırlıklar (C6, beyanlı tasarım)** → A⊥R_mutlak-bağımsız değil |
| `A/V` (coarea) | ∫δ(ψ)\|∇ψ\| (pürüzsüz-level-set) | `ptum_lattice_waterfall._wall_area_density_coarea_over_mu` | **INDEPENDENT_ANALYTIC**: düzlem2/L,2√3/L kapalı-form, monoton merdiven, N=64’te<%2 |
| dual-area | son-nokta ΔV yöntem (endpoint) | boxlock/final_verify | **Aynı-alanda coarea↔dual çapraz-karşılaştırma TESTİ YOK → BOŞLUK** |

**“Aynı geometri verisi iki ayrı kod yoluyla bağımsız mı ölçülüyor?” → HAYIR, üç istisna dışında:** (i) stage4 alanı coarea ile **aynı** ağırlıklarla üretir (tasarım: “one discretization for A and R” — bilinçli, beyanlı); (ii) dual-area prensibi farklı ama hiç karşılaştırılmamış; (iii) xi aileleri zaten **farklı tanımlar** (karıştırılmaması test-le-güvence altında).

**Seed/çözünürlük/box-lock/ölçüm-tanımı bağımlılığı (yeniden değerlendirme):** seed-spread raporlanır (N64’te %29 → istatistik yetersiz, kabul edilmemiş); çözünürlük: A/V platosu **yok** (0.1012→0.0575 dx=0.25’e kadar), makro-topoloji (σ=2/μ coarse-grain)2/2/2/2/2 **tam-kavuşuyor**; box-lock: k_peak≥k_min kilidi `k_peak_over_kmin_last` + `SPECTRAL_XI_OVER_L_MAX=0.4` a-priori eşiklerle; ölçüm-tanımı: birth-window (τ_c+2.25) mutlak-pencere (span-bağımsız, `(0,40)` üzerinde doğrulanmış).

**Yeni continuum/annihilation iddiası ÜRETİLMEDİ.** Statü: **NOT MET** (değişmedi).

---

## §6 G7 — Attractor iddiası (teorik vs kod vs test)

1. **Matematiksel tanım:** dinamik sistemde x*: f(x*)=0, Jacobian J’ın tüm özdeğerleri Re(λ)<0 (yerel atraktör); çekim havzası B(x*) = başlangıçların yaklaştığı küme; atraktor-iddiası = havza-normallik + kararlılık + (fizik için) pertürbasyonel-sağlamlık.
2. **Bu model için analitik çıkan koşullar:** kontrol-değil-quartik-osalayıcı için **virial**: V∝φ⁴ →2⟨K⟩=⟨φV′⟩=4⟨V⟩ → ⟨K⟩=2⟨V⟩ → w=(⟨K⟩−⟨V⟩)/(⟨K⟩+⟨V⟩)=**1/3 kapalı-form** (INDEPENDENT_ANALYTIC — *idealize osilatör için*). Kararlılık: sürtünmesiz H=0 osilatörde amplitüd-korunumu → her amplitüd aynı-cycle-ortalama-w verir (dejenere “havza”); **H≠0, kütlesel, kozmolojik damping’li gerçek sistemde LINEER PERTÜRASYON analizi repo’da YOK.**
3. **Lineer pertürbasyon/istatik analiz incelemesi:** repo’da **yok** (grep: attractor kanıtı yalnız metin-düzeyinde; `quartic_sound_speed_perturbation` yalnız c_s² ölçümü). Eksik: J özdeğerleri, havza-haritası, damping-için-bağımlılık.
4. **Başlangıç-koşulu bağımlılığı:** tüm5 quartic-sınıflandırıcı satır **en büyük klasik tohumda** (ψ_init=5ψ₀, offset0.01Φ_c) — havza **haritalanmamış**, tek-nokta-bağımlılık.
5. **Kod-testi ≠ fiziksel-attractor ayrımı:** `test_proxy_fluid` (sentetik/ kontrol) + `test_gate7_nogo_audit` (karakterizasyon bantları) = kod-davranışı; nogo_audit **w_exc∈[−2/3,0]** (quartik w=+1/3 üretilemez, min-subtracted) → mevcut kanıt **kuantum-seedli attractor’ı desteklemez**.
6. **Hartree-only kapsam:** Gate6/7 tarafı mean-field; rescattering/thermalization yok → mikroskopik proxy-fluid-gerçekleşmesi kapsam-dışı.
7. **Kuantum seed / UV / backreaction eksikleri:** vacuum-ensemble tohumu yalnız Stage-5 KZ kapsamında (D1.4, kontrol-deney); Hadamard UV yok (gate2 policy); backreaction yok (hartree-only flag).

**Statü: NOT MET** (değişmedi). Bağımsız gereken: IC-ensambli havza-taraması + lineer pertürbasyon analizi (yeni simülasyon → backlog).

---

## §7 G9 — İstatistiksel bağımsızlık

- **CLASS/PFD patch:** `ptum_pfd_class_v3.2.0.patch` sha256 `370310fe…` **yeniden doğrulandı**; upstream pin v3.2.0 (aa92943e); `clean_tree_apply_log`/`build_and_test_log` + `patched_files.sha256` mevcut (tarihsel: build ΔN=0/0.1/0.31 TT/EE eşitliği — bu fazda yeniden build YOK).
- **Likelihood/prior/veri/sampler çıkarımı:** prior **Uniform[0,0.5] ΔN_fluid** (repro notes; tek test koşusu0.3); veri Planck+BAO (üretim); sampler Cobaya (ayarlar yazar-makinesinde, **repoda YAML yok**); likelihood tanımları/dataset-sürümleri **yok** (envanter: `likelihood_and_dataset_versions` absent).
- **R−1/ikonverjans:** üretim Planck+BAO **konverge değil: R−1=0.39–0.78** (repro notes satır41, yeniden-teyit) — eşik R−1<0.02 + min ESS400 (`ptum_mcmc_convergence`). **Yakınsamamış zincirden fiziksel sonuç ÇIKARILMADI** (hiçbir rapor/bu denetim).
- **Posterior bağımsız yeniden-üretilebilirlik düzeyi:** **seviye0** — zincir repoda yok; “posterior summaries recomputed from stored chains (not an independent resampling)” (tarihsel, yazar-makinesi) → author-reported.
- **Bağımsız rerun gereksinimleri (tasarım hazır değil → yeni sonuç uydurulmadı):** (1) üretim YAML’ları + prior-sürümleri; (2) likelihood/dataset sürümleri ve veri dosyaları; (3) ağırlıklı zincir arşivi+hash+sampler-metadata; (4) CLASS build ortamı (patch+upstream pin mevcut ✓); (5) **konvergans hedefi** R−1<0.02/ESS≥400; (6) üçüncü taraf çalıştırma. Env. eksikleri: `cobaya_configs`, `likelihood_and_dataset_versions`, `mcmc_chains`, `independent_posterior_rerun` (**5/9**, taze koşu).

**Statü: NOT MET** (değişmedi).

---

## §8 G10 — Clean-room matrisi (`archive → environment → raw → calculations → tests → figures → report`)

| Bağlantı | Kaynak | Sürüm/Param/Seed/Solver | Hash | Tekrar-üretim sonucu |
|---|---|---|---|---|
| archive→environment | `evidence/ptum_evidence_archive` (67 dosya) + `requirements-ci.txt` | py3.11.2/numpy2.4.6/scipy1.17.1/pytest9.2.0 | MANIFEST `98ef13a8…`; SHA256SUMS **66/66 OK** (yeniden) | **VERIFIED** |
| environment→raw | `reports/kz_stage1/*.npz` (7) | solver DOP853 rtol1e-7/atol1e-9, seed11/12/13, N8/12/16 | her NPZ sha256 `convergence_results` içinde; psi_history **float64** | **VERIFIED** (dosya-bütünlüğü) |
| raw→calculations | `ptum_independent_convergence.py` (bu denetim, NPZ’yi **doğrudan** tüketir) | yöntem-duyarlılık matrisi | çıktı `convergence_results_v1.0.json` | **REPRODUCED (yeni bağımsız hesap)** |
| raw→summary-JSON | v1.0 `stage1_json_reproduction` | settled-mask kuralı (aynı-algoritma) | v1.0 results hash-OK | **HASH-VERIFIED, bu fazda değer-seviyesi yeniden-çalıştırılmadı** (otomatik-sayılmadı) |
| calculations→tests | `tests/` | tam-suite | — | **REPRODUCED**: taze koşu **668 passed/3 skipped** (§12 final: +4) |
| tests→figures | `figures/` (18 PDF) | — | — | **NOT_TESTED / KIRIK:** repoda figür-üretim scripti **YOK** (savefig grep=0) → PDF’ler köken-bağlantısız |
| figures→report | `main.tex` (sha `09ff87cc…`) + graphicspath | latexmk CI (`latex-build` job) | — | **CI-kanıtı** (lokal yeniden-build YOK); referans-denge tarihsel tarama ile |

**Sonuç:** temiz-ortam **test-süitesi** yeniden-üretimi **BAŞARILI**; **ham→rapor tam zinciri DEĞİL** (figür-kanıtı kırık + değer-seviyesi JSON yeniden-çalıştırma yapılmadı) → Gate10 **PARTIAL kalır**.

---

## §9 Kod/test düzeltmeleri

1. **Bilimsel-kaynak-kod değişikliği: YOK** (diff scope: yalnız bu denetimin yeni dosyaları).
2. **Bu denetimin kendi taslağındaki işaret hatası (ön-commit düzeltildi):** Raychaudhuri integral taslağında `balance = H−H0 + cum` yazılmıştı (cum zaten negatif integrand’ın integral’i) →0.41 sahte-residual; kimlik `H−H0 = ∫` olduğundan `−cum` olmalı. **Düzeltildi:**7.4e-6…1.09e-4 gerçek değerler; hata-commit’e asla girmedi; kayıt `raychaudhuri_check_v1.0.json` not alanında.
3. **v1.0 yorum düzeltmesi (C9):** FD-7.2% açıklaması “alt-örnekleme” değil “başlangıç geçişi” (argmax τ=0.5; HF kesim1.5e-7). v1.0 dosyaları **değiştirilmedi** (tarihsel kanıt).
4. **Döngüsel-doğrulama gösterimi:** C1–C9 (matrix `circularities_and_common_mode`).
5. **Yeni testlerin bağımsızlığı:** `test_ptum_independent_convergence` (4): kapalı-form kalibrasyon (INDEPENDENT_ANALYTIC), bozuk-veri negatif kontrol (checker-validity), yöntem-stabilitesi (INDEPENDENT_NUMERICAL), NOT_TESTED-dürüstlük guard’ı.
6. **Önce hedef → sonra tam regresyon:** hedef4/4 → tam §12.

---

## §10 Kanıt defteri (özet; alan-başı kayıt JSON’larda)

| Denetim | Soru | İddia/Gate | Analitik | Param/birim | Solver/tol | Ham veri | Hash | Sınıf | Residual | Yakınsama | Kabul | Sınırlama | Statü |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | Checker doğru mu? | araç-geçerliliği | kapalı-form radyasyon | M̄=μ=1,τ∈[1,20],81 | — (kapalı-form) | sentetik | — | INDEPENDENT_ANALYTIC | ≤1.1e-16 | — | <1e-12 | yalnız-smooth-veri | **VALIDATED** |
| D2 | Süreklilik yöntem-duyarlılığı | G2/G3 sayısal | integral form |7 NPZ, μ=1.41e12 | trap/simpson/sub | arşiv NPZ | 7×sha256 | INDEPENDENT_NUMERICAL | trap3.35e-4/simp3.6e-7 | alt-örnekleme10×, sınır%20, N-seed≈0 | eşik+duyarlılık+kalibrasyon | çözüm-içi tol **NOT_TESTED** | **PROVISIONAL** |
| D3 | Raychaudhuri kapanır mı? | G2/G3 | E2 integral | aynı | grad2/∫ | arşiv NPZ | (yukarıda) | INDEPENDENT_NUMERICAL | **1.09e-4** | FD7.2e-3 (geçiş-bölgesi) | integral<1e-3 | H algebraik | **PROVISIONAL** |
| D4 | Testler bağımsız mı? | kanıt-mimarisi | — |673 test | — | tüm suite | matrix sha | AUDIT | %15.4 bağımsız | — | — | kurallar+override şeffaf | **DIAGNOSTIC** |
| D5 | Ölçümler bağımsız mı? | G5 | tanım-defteri | read-only | — | stage4/kz | — | DEFINITION | — | — | — | dual↔coarea çapraz YOK | **DIAGNOSTIC (Gate NOT MET)** |
| D6 | Attractor türetildi mi? | G7 | virial w=1/3 (osilatör) | idealize | — | kod-testleri | — | ANALYTIC(artial) | nogo w∈[−2/3,0] | — | — | havza/pertürbasyon yok | **NOT MET** |
| D7 | Posterior bağımsız mı? | G9 | — | prior U[0,0.5] | R−1 eşiği0.02 | envanter5/9 | patch `370310fe…` | SYNTHETIC(tool) | R−1=0.39–0.78 | — | — | zincir yok | **NOT MET** |
| D8 | Clean-room zinciri | G10 | — | pinler | — | archive | SHA66/66 | MIXED | test668→+4 | figür-kırık | test-düzeyi | tam-zincir yok | **PARTIAL** |

---

## §11 Teslimler

| Dosya | İçerik |
|---|---|
| `PTUM_INDEPENDENT_VALIDATION_AND_CONVERGENCE_AUDIT_v1.0.md` | bu rapor |
| `validation/independence_matrix_v1.0.json` |673-test bağımlılık matrisi +8 graf +9 döngüsellik |
| `validation/convergence_results_v1.0.json` | yöntem-duyarlılık + kalibrasyon + NOT_TESTED kaydı |
| `validation/gate_independent_status_v1.0.json` | Gate-bağımsızlık durumu (ilerleme: **0**) |
| `validation/independent_test_evidence_manifest_v1.0.json` | hash’ler + koşu kayıtları |
| `validation/INDEPENDENCE_AUDIT_v1.0.md` | §2 anlatısı |
| `validation/raychaudhuri_check_v1.0.json` | E2 kontrolü |
| `ptum_independent_convergence.py` + `tests/test_ptum_independent_convergence.py` | bağımsız referans hesabı +4 test |

---

## §12 Git ve CI

- Başlangıç PR HEAD kaydı: `358bf93…` (§1). Değişiklikler mevcut PR #36 dalına **temp-index FF** ile eklenecek (reset/force/checkout YOK; arşiv dosyalarına dokunuş YOK; commit öncesi staged-diff + SHA256 kontrolü).
- **Tam regresyon (bu görev, yeni üretim):** `.audit_wt` `.venv` → **672 passed, 3 skipped, 0 failed, 269.80s, exit 0** (başlangıç-taze baseline:668/3/247.36s ayrı kayıtlı; hedef-paket:4/4).
- **CI (bu görev):** run **`51373166782`** (head `3383606…`) → **completed/success** — `python-regression` ✓, `latex-build` ✓, `twofield-lattice-classical-convergence` ✓, `twofield-lattice-classical-smoke` ✓, `prethreshold-mode-grid-audit` ✓, `adiabatic-band-convergence-audit` ✓, `lattice-uv-cutoff-audit` ✓, `detect-bundled-archive` ✓; conditional işler `skipped` (opt-in; class-cobaya absent-archive = skip, pass değil). Başarısız iş **YOK**.

---

## §13 Nihai rapor —10 soru

1. **Hangi testler gerçekten bağımsız?**104 test (%15.4):73 INDEPENDENT_ANALYTIC +31 INDEPENDENT_NUMERICAL — başlıcalar: coarea/geometry kapalı-formları, SM anomali tam-rasyonel, Floquet det(M)=1+asimptotik, Radau↔DOP853, k-grid/dt yakınsamaları, g* dış sabitleri, virial w=1/3, relic-×2 kimliği, MCMC-aracı-sentetik, bu denetimin4 testi.
2. **Hangileri aynı uygulamanın kendisini kontrol ediyor?**437 (%64.9) SAME_IMPLEMENTATION_CROSSCHECK — v1.0 paketi, gate2 audit, entropy (döngüsel), spectrum-ratio, proxy-iç-kimlikler vb. (bilinçli güvenlik-ağı; fiziksel-kanıt sayılmamalı).
3. **Hangi residual’lar yakınsamış?** Friedmann4.6e-16 (algebraik-kurulum); süreklilik trap3.35e-4/simpson3.6e-7 (yöntem-duyarlılığı belgeli, kalibrasyon+negatif-kontrollü); Raychaudhuri integral1.09e-4; genişleme8.66e-5. **Yakınsamayan/ölçülmeyen:** çözüm-içi tolerans etkisi (NOT_TESTED), spektreel-varyant (2.1e-2, bias’lı).
4. **Hangi sonuçlar yalnız mevcut veri çözünürlüğünde geçerli?** Tümü:81-nokta/Δτ=0.25/N≤16³/3-seed çıktı-ızgarası; alt-örneklemede eşikler10× değişir; A/V platosu-kararı dx≤0.25; xi_birth kutu-doymuş (L=8/μ).
5. **Hangi iddialar matematiksel olarak türetilmiş?** Friedmann/Raychaudhuri/KG/ρ,p/süreklilik (E1–E5, klasik); virial w=1/3 (osilatör); ΔV=2εv; kink-tansiyonu; SM anomali; Floquet asimptotikleri; bir-döngü RG (MS-bar, kapsam-beyanlı).
6. **Hangileri yalnız kod testiyle?** Gate2/3 politika-dışı “kararlılık/backreaction küçüklüğü”, entropy korunumu (döngüsel), gate5 karakterizasyon-bantları, gate6/7 eşikleri, stage-1 kabul-kuralları, tüm REGRESSION_ONLY (39) + büyük SAME_IMPL kütlesi.
7. **Hangi Gate’ler yeni bağımsız kanıtla ilerledi? **Hiçbiri (`gates_advanced_this_phase: []`). En güçlü ilerleme *niteliği*: G2/G3 sayısal-kapanışa yöntem-duyarlılık+kalibrasyon katmanı (PROVISIONAL destek); G5 ölçüm-tanımları bağımsızlık-açısından haritalandı (statü değişmedi).
8. **Hâlâ NOT MET:** **G5, G6, G7, G9** (değişmedi); PARTIAL: G2, G3, G8, G10; MET: G1, G4.
9. **Yeni fiziksel-simülasyon/bağımsız-deney gerektiren sorular:** G5 Stage-5 3D-kampanya (KAPALI, onaylı); G7 havza-taraması+lineer-pertürbasyon; G6 bağımsız-Boltzmann; G8 termal-zincir; G9 üçüncü-taraf-rerun (önce veri-yayını); G2/G3 quantum-metric katmanı; Stage-1 çözücü-tolerans tekrar-koşuları.
10. **Mühendislik olgunluğu nasıl değişti?** Aşağıda — ölçütler v1.0 ile **aynı formül** (E1–E4/gate,10×4); değişen tek şey kanıt-yeniliği.

### Maturity yeniden-hesabı (önceden tanımlı, aynı ağırlıklar)
v1.0 formülü: gate başına E1 testler-var/geçiyor, E2 kanıt-arşivli+hash’li, E3 bu-fazda-yerel-üretildi, E4 bağımsız-kontrol → puan/(10×4)×100 = **%80 (32/40)**.

Bu fazın katkısı (kriter-başı): **E4** — G2 (kalibrasyon+negatif-kontrol: E4 ✓, +1), G3 (aynı, inşaat-kabul-notuyla: E4 ✓, +1), G6 (k-grid+cross-impl zaten vardı-tescildi: E4 ✓, +1), G9 (envanter+R−1-teyit: E4部分 — bağımsız-rerun yok, **+0**), G10 (figür-kırık bulundu: E4 ✗, +0). G5/G7/G8 bağımsız-kontrol hâlâ yok (+0). G1/G4 zaten dolu.

**Yeni skor: 32 +3 =35/40 → %87.5**

**Mühendislik-sayısal doğrulama olgunluğu: %87.5 (35/40)**
*Bu sayı teori-doğruluk olasılığı değildir.* Test sayısı artışı maturity’yi tek başına yükseltmez (4 yeni test yalnız E4’ü doldurdu); fiziksel-idddia olgunluğu §13.8’deki Gate sütunlarındadır (4 Gate NOT MET).

---

### Son bölüm

**Tamamlananlar:** §1 güvenli başlangıç (head/hash/env);673-test bağımlılık matrisi+anlatı; G2/G3 bağımsız analitik türetimler (E1–E7) + yöntem-duyarlılık yakınsama + Raychaudhuri integrali + kapalı-form kalibrasyon + negatif kontrol; G6/G8 zincir-haritası+bağımsız-residual tablosu (gate6→8 aktarımının kod-seviyesinde YOK oluşu dahil); G5 ölçüm-tanım defteri (dual↔coarea boşluğu); G7 attractor-analizi (virial/havza/pertürbasyon ayrımı); G9 istatistiksel-bağımsızlık (R−1 teyidi, rerun-gereksinimleri); G10 clean-room matrisi (figür-kırığı); C9 düzeltmesi;4 bağımsız test;4 makinece JSON.

**Kalanlar:** D1–D8 kanıt-defterindeki NOT_TESTED/BADUK kalemleri (çözücü-tolerans koşuları, figür-üretim kökeni, dual↔coarea çapraz-test, bağımsız Boltzmann/posterior, quantum-metric); tam-regresyon+CI kaydı (§12 push sonrası).

**Kritik hatalar:** (1) v1.0 FD-alt-örnekleme yorumu çürütüldü→C9 düzeltmesi (rakamlar aynı); (2) bu denetimin Raychaudhuri-taslağı işaret hatası (0.41 sahte) — commit-öncesi düzeltildi; (3) figür-üretim scripti yokluğu (G10 kırığı); (4) Gate6→Gate8 kod-bağlantısız aktarım (ortak-hata riski); (5) eski ortam olayı-4 (v1.0) bu fazda tekrar-yaşanmadı (başlangıçta66/66 doğrulandı).

**Öncelik sırası:**① Stage-1 çözücü-tolerans/algoritma tekrar-koşuları (küçük, NOT_TESTED kapatıcı) → ② dual↔coarea aynı-alanda çapraz-test (kod-güvenli) → ③ figür-üretim kökeninin belgelenmesi → ④ bağımsız Boltzmann/G6 → ⑤ G9 veri-yayını+rerun → ⑥ G7 havza/pertürbasyon → ⑦ G5 Stage-5 (yalnız açık onayla).

**Gate matrisi:** G1 MET · G2 PARTIAL · G3 PARTIAL · G4 MET · **G5 NOT MET** · **G6 NOT MET** · **G7 NOT MET** · G8 PARTIAL · **G9 NOT MET** · G10 PARTIAL — *hiçbir Gate bu fazda ilerlemedi* (`gate_independent_status_v1.0.json`).

**CI ve GitHub durumu:** PR #36 **açık**, merge YOK; başlangıç head `358bf93…`; bu görevin push’u + CI sonucu §12’de.

**Maturity:** **%87.5 (35/40)** — yalnız mühendislik+sayısal-doğrulama-olgunluğu, aynı önceden-tanımlı ölçütler; teori-olabilirliği değil.
