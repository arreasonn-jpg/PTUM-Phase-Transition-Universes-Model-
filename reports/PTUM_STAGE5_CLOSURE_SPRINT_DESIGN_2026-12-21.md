# PTUM Stage-5 Final Closure Sprint — Donuk Tasarım (2026-12-21)

**Status: FROZEN before analysis.** Bu belge Adım-9 kapsamını, donmuş sınıf
kurallarını ve kapı hükümlerini analizden önce kilitler. Kullanıcı kapsamı:
Adım-9 = Stage-5 kapanış sprinti (9A→9E), yeni araştırma aşaması değil.

## 0. Amaç ve sınır

- **Tek kapanış sprinti:** 9A geometrik/topolojik birleştirme → 9B doku/estimator
  → 9C C_wall kararı → 9D kozmolojik annihilation testi → 9E paketleme.
- **Yeni araştırma başlığı açılmaz; Adım-10/11 açılmaz.** Yeni başlık yalnız
  mevcut bir kapanış hedefini çözdüğünü gösterirse açılabilir (bu sprintte açılmaz).
- **PASS, bilimsel olarak karşılanmayan kapıya sırf kapanış için verilmez.**
  Başarısız/çözülmemiş kapılar gerekçeli biçimde kapatılır.
- **Yeni simülasyon** yalnız9D'de karar-verici en küçük, önceden tanımlanmış
  matris gerekiyorsa (§6 kuralı); keşif matrisi açılmaz.

## 0b. Binding kurallar (önceden bağlayıcı + bu sprintin yeni kuralları)

1. **Yeni birleşik uzunluk tanımı YOK** — ξ_geom, R_curv, ξ_spec üç ayrı
   ölçüm ailesi olarak kalır; birleştirilmez, yerine geçmez.
2. Mevcut veri yeterliyse **yeni simülasyon çalışmaz**.
3. Test/analiz **yalnızca mevcut bir bilimsel belirsizliği kapatıyorsa** eklenir;
   sentetik veri fiziksel kanıt sayılmaz.
4. Bir kapı başarısızsa **tolerans gevşetilerek geçirilmez**.
5. `not_evaluable` bir bulgu **gereksiz yere yeni araştırma serisine dönüştürülmez**.
6. Her alt görev tamamlandığında **kanıt defterine işlenir** (§7 envanteri).
7. Final raporda **tamamlananlarla açık kalanlar kesin biçimde ayrılır**.
8. Önceden bağlı kalanlar: estimator/kapı/eşik değişmez; L=8 asla ölçek kanıtı;
   k_peak=k_min / on-fundamental asla ölçek kanıtı; C_wall, box-lock kapısı
   kapanmadan kozmolojik kesin-kalibre katsayı değil; Gate 5 = NOT MET;
   H1 tanısal; doku kolu ayrı; dört-şey ayrımı; CI ≠ ham-npz doğrulaması;
   PR #36 = Request Changes durumu korunur (kapatılmaz, birleştirilmez);
   A ve B asla birleşmez; paired same-source; σ=2μ topolojiden önce.

## 1. Girdiler (salt-okunur; yeni üretim YOK)

| kaynak | içerik | sprint görevi |
|---|---|---|
| `reports/kz_stage4/largevol_records.json` | 15 koşul, pencere agregatları, `series` (τ, C_wall, xi_geom, R_curv, area, k_peak, xi_spec), frame-bayrakları (`box_locked_spectral/curvature`, `single_phase`) | T1, T2, T4, 9B, 9C |
| `reports/kz_stage4/boxlock_evidence.json` | Adım-8 A1–A4 donmuş sınıfları | T4 (sentez) |
| `reports/kz_stage4/gd1_interpret_evidence.json` | Adım-7 A–E eksenleri (dx band, profil yanıtı, C_wall etkisi, ayrım matrisi) | T2, 9B, 9C |
| `reports/kz_stage4/texture_diagnostics.json` | pencere profilleri + sentetik çapa (temiz/gürültü/bimodal) | 9B |
| `reports/kz_stage4/estimator_diag_evidence.json` | estimator teşhis süpürmeleri | T2 |
| `reports/kz_stage4/final_verify_evidence.json` | Adım-6 V1–V6, R_curv merdivenleri | T1, 9C |
| `reports/kz_stage3/stage3_matrix_summary.json` + 45 `*.summary.json` | B0–B4/PC17/PC100, τ_ann×5, R_A eğrileri, roller | T3, 9D |
| `reports/kz_stage3/*.npz` (45, git-track'li) | `tau, av, f_neg` serileri | T3 |
| `reports/kz_stage3/` raporları (O/R sınıfı) | Gate-5 Stage-3 + ε→ΔV audit | 9D (sabitler, §5 açıklaması) |
| `ptum_domain_wall_bias.py`, `ptum_gate5_consistency_audit.py` | σ, ΔV, H_ann, H_dom, ΔV_min denetimleri | 9D (yeniden hesap) |
| `reports/kz_stage4/pilot_records.json` | Adım-3 geometri serileri (topoloji YOK) | T5 (boşluk kanıtı) |

## 2. Donmuş durum sınıfları (tüm sonuçlar için)

- **`validated`** → bağımsız kontrollerin tümü geçti; kontrol grubu yerinde;
  çözülmemiş sistematik beyan edilen sınırın altında.
- **`provisional`** → ölçüt karşılandı, **beyan edilmiş bir sınır** ile
  (tek veri seti, belgeli sistematik aralık vb.).
- **`diagnostic`** → ölçüm var, **donuk kural gereği kapı/k iddiası değil**
  (H1, doku tanısalı, duvar destek ölçümleri).
- **`unsupported`** → kanıt iddiaya **karşı** (H_res, H_def; bkz. Adım-7).
- **`not_evaluable`** → gerekli ortak veri yok (ayrı veri setlerinde tek aile).

## 3. Adım-9A — geometrik + topolojik birleştirme (T1–T5), yeni simülasyon YOK

**T1 — ξ_geom / R_curv / ξ_spec ortak karşılaştırması**
- Pencere başına (vol merdiveni koşullarının ortalaması) üçlü: `xi_geom_mean`,
  `R_curv` (seri + `frame_indices` ile pencere ortalaması), `xi_spec_mean`.
- Donmuş sınıf (pencere başına üç çift oran üzerinden):
  - üç çift de ±%25 içinde → `consistent_single_scale`;
  - en az bir çift [1.25, 10] bandında → `ordered_separate`;
  - en az bir çift >10× → `disjoint_scales`.
- **Birleşik uzunluk üretilmez**; Adım-6 V2 (zayıf korelasyon) ile çapraz
  not düşülür (aynı kayıt üzerinden hesap, farklı veri seti korelasyonu YOK).

**T2 — coarea/link estimator farkı**
- Pencere başına: `link_over_coarea = area_link_mean/area_coarea_mean`,
  `dual_area_rel_diff` (G-D1, değişmez), gd1 eksen-C çapaları (temiz/gürültü/
  bimodal/saf-gürültü).
- Donmuş rejim sınıfı: `|oran−1| ≤ 0.10 → reliable`; `≤ 0.50 → biased_ordered`;
  `> 0.50 → unreliable`.
- Donmuş genel sınıf: pencere-içi span (max/min link_over_coarea) `> 2.0`
  → `texture_dependent_systematic`, aksi halde `bounded_systematic`.

**T3 — topolojik bileşen zaman evrimi: ölçülebilir göstergeler envanteri**
- Kaynak: stage3 npz (`tau, av, f_neg`) + özetlerdeki 5 tanım
  (`av50, av10, av01, f10, neg0`).
- Donmuş koşul-sınıfı (kayıt başına): `neg0` tetiklendi → `topological_extinction`;
  yalnız `f10` → `phase_cut_suppression`; yalnız `av*` → `volume_ratio_only`;
  hiçbiri → `no_annihilation_signal`.
- `neg0` (σ=2μ, f_neg<0.005, mutlak) **tek topolojik test**; `av*`/`f10`
  hacim-kesir oranlarıdır (dx-bağımlı, sabit-dx). Envanter beyanı: hangi
  gösterge mevcut veride ölçülebilir, hangisi ölçülemez (seri yoksa).

**T4 — box-lock etkisi: spektral ölçeğin kullanılamayacağı koşullar**
- Donmuş kural (Stage-4 tanımı değişmez): koşul = box-locked ⇔
  (`k_peak/k_min ≤ 1.05`) **VEYA** (`ξ_spec/L > 0.4`); pencere kullanım
  (`spectral_usable`) ⇔ kilitli-kare oranı `< 0.5` **VE** iki dal da kilitli değil.
- Girdi: largevol frame-bayrakları + pencere `box_locked_spectral_frac` +
  Adım-8 A1/A2 sınıfları (yeniden hesap değil, sentez).
- Çıktı: koşul×pencere tablosu `usable/unusable(reason)` + L=8 hiçbir yerde yok.

**T5 — geometrik uzunluk ↔ topolojik ağ yapısı ilişkisi**
- Donmuş değerlenebilirlik: **aynı kayıt** hem geometrik seri (ξ_geom/R_curv)
  hem topolojik seri (f_neg/neg0) taşıyorsa `evaluable`; aksi `not_evaluable`
  gerekçe=`no_joint_record`.
- Veri taraması: largevol/pilot serilerinde `f_neg` YOK; stage3 özetlerinde
  `xi_over_mu` vb. `unrecoverable → None`. Beklenen sınıf: `not_evaluable`.
- Belgisel not (hesap değil, korelasyon değil): Stage-3 B0 rapor değeri
  ξ=18.81 vs largevol Final `xi_spec_mean` — aynı büyüklük sınıfı, iki ayrı
  veri setinden, **doküman notu olarak**.

## 4. Adım-9B — doku ve estimator sistematikleri (Adım-5 + Adım-7 kanıtı)

- **B1 çözünürlük sınıfı (Formation/Early):** gd1 eksen-A donmuş çıktısı
  (`dx_flat` / `dx_closing` / `not_evaluable`) aynen taşınır; ayrıca Stage-3
  B0 iki-çözünürlük A/V mutlak farkı (%30) `dx_dependent` notu olarak
  raporlanır (A/V mutlağı sabit-dx kuralı değişmez).
- **B2 profil rejimi karşılaştırması:** `texture_diagnostics` sentetik çapaları
  (temiz, saf gürültü, bimodal slab) + pencere profilleri T2 rejim sınıfı ile
  sınıflandırılır; saf-gürültü/bimodal/doku oranları tek tabloda.
- **B3 güvenilir rejimler:** T2 `reliable` rejimleri = estimator'ın güvenilir
  olduğu ortamlar; `unreliable` rejimler **katsayı kalibrasyonundan çıkarılır**.
- **B4 kalibrasyon dışı pencereler:** donmuş liste =
  {doku kolu (Formation/Early), `unreliable` estimator rejimleri, Late (no_data)}.
  Final, estimator-dışı geometrik nicelikler için aday kalır (Adım-6 V5 dili).
- **B5 H1:** yeni kanıt yok → **statü korunur**: `diagnostic_only`,
  `kismi_destek_0_of_18` (Adım-7 H_tex ≠ H1; hipotezler karıştırılmaz).
- **Kapanış:** Formation/Early ayrı araştırma kolu **açık bırakılmaz**;
  sonuçlar + sınırlamalar Stage-5 raporuna girer.

## 5. Adım-9C — C_wall ve geometrik katsayıların son denetimi

- **C1 boyut analizi:** `ρ_wall = C_wall·σ·H` → `[C_wall] = E⁴/(E³·E) = 1`
  (boyutsuz); kod yolu `ptum_domain_wall_bias` docstring + test-kilitli.
- **C2 dönüşüm zinciri + a(t):** birimler (μ=1.4107e12 GeV, L/μ, τ=μ t,
  H birimleri) koddan belgelenir; **a(t) bağımsızlık kontrolü** = pencere-içi
  `C_wall(τ)` istasyonelliği: `cv = std/mean`; sınıf `stationary`
  ⇔ tüm geçerli pencerelerde `cv ≤ 0.15` (hacim-eşik aynen), aksi `drifting`.
- **C3 estimator belirsizliği:** C_wall aralığı = [coarea, link] pencere
  ortalamaları (Adım-6 V5 + gd1 eksen-D) → çarpan span; kapı değil,
  `sensitivity_not_a_gate` etiketi korunur.
- **C4 R_curv sınırı:** R_curv **dinamik annihilation yarıçapı DEĞİLDİR** —
  ölçek ayrımı sayısal olarak belgelenir: `R_curv·H_ann(B2) ≪ 1`
  (donmuş eşik: `< 1e-6` ise `scale_separated`).
- **C5 ayrıştırma:** ξ_geom (eğri-orta uzunluk), C_wall (yoğunluk katsayısı),
  xi_eff (hiç hesaplanmadı — `xi_eff_computed=false`) üç ayrı alan;
  birbirinin yerine kullanılmaz.
- **C6 KARAR (donuk):** `justified_for_physical_use` ⇔
  (box-lock kapısı kapandı) **VE** (estimator span ≤ 1.2) **VE**
  (kozmolojik normalizasyon kuruldu) **VE** (volume_converged);
  aksi → **`frozen_uncalibrated`** + yeniden-açma koşulları yazılır.
  Üçüncü seçenek (sürekli açık bırakma) **yoktur**.

## 6. Adım-9D — kozmolojik bias ve annihilation (asıl test)

Yeniden hesap `gate5_consistency_audit` + `quartic_wall_bias_audit` ile
(girdiler test-fikstürü: V0=1e64, ε=4.4e28, λ=0.1, H_BBN=1.11474e-23 GeV).

- **D1 ilişkiler denetimi (bağımsız yeniden hesap):** ΔV=2εv (rel 1e-12),
  H_ann=ΔV/σ (C_wall'dan bağımsız), H_dom=C_wall·σ/(3M̄_Pl²),
  ΔV_min=σ·max(H_BBN,H_dom), `which_bound=wall_domination`;
  measured-16³ satırı: ε_min=7.856e28 GeV³, ΔV_min=4.963e42 GeV⁴ (rel 1e-3).
- **D2 kozmolojik referans büyüklüğü:** ε_dom,min/μ³=2.8e-8;
  kuvvet `F = ε/(μ²·v)`: F(B2)=1.25e-9, F_c≈0.77 → **6×10⁸ açığı** (yeniden hesap).
- **D3 C_wall belirsizliğinin aktarımı:** H_dom kontrol ettiğinden
  ΔV_min ∝ C_wall; aralık [coarea, link]×(±%15 hacim) ile ε_min aralığı ve
  B-seviyelerinin aralık içindeki katları raporlanır; **sonuç
  kuvvet-açığı (D2) ile değişmez mi** — donmuş soru: B4 hâlâ aralık-talebinin
  üzerinde mi (evet/hayır + sayı).
- **D4 tepki eğrisi:** null (B0–B4, max|R_A−1|=4.0e-5) → eşiği (PC17) → tam
  (PC100, τ_ann^f≈16.2); `τ_ann ∝ 1/F` dışa-uzatması: τ(B2) = 16.2·F(PC100)/F(B2).
  Donmuş soru: erişilebilir pencere (25 τ) ile oranı (≥100× ise `beyond_window`).
- **D5 faz-kesri ≠ topolojik yok oluş:** PC100 `f10` 6/6 **ama** `neg0` 0/6;
  ölçüm-zemini (f≈0.003) sıfır değil. B-seviyelerinde hiçbiri tetiklenmez.
- **D6 BBN/baskınlık karşılaştırması:** H_ann(B4)=5288 GeV ≫ H_BBN — analitik
  tahmin ile lattice tepkisi (yapısal engel, §5) **ayrı raporlanır**;
  birbirine uydurulmaz.
- **D7 yeni simülasyon kararı (donuk kural):** yeni matris ⇔ mevcut veri
  PASS/NOT_MET arasında belirsiz **VE** erişilebilir maliyetli en küçük matris
  kararı çevirebilir. Mevcut veri NOT_MET'i belirliyor (null + tepki eğrisi +
  6×10⁸ açık; erişilebilir τ'de hiçbir koşul çeviremez) → **`not_required`**.
- **VERDICT (donuk tanım):** `PASS` ⇔ kozmolojik seviyede bir koşulda `neg0`
  tetiklenir + çözünürlük/seed kontrolleri; aksi → **`NOT_MET`**
  (ağ yok olmuyor / zaman sınırı aşıyor / sonuç yetersiz değil — burada ilk ikisi).

## 7. Adım-9E — paketleme, kanıt defteri, kapı hükümleri

- **Kanıt defteri envanteri:** her alt görev (T1–T5, B1–B5, C1–C6, D1–D7)
  satır satır: görev, sınıf, ana sayı, dosya. RAW/DERIVED/TRANSIENT ayrımı:
  RAW = npz (stage1/2/3, git-track'li; stage4 npz yok/local-only),
  DERIVED = özet/evidence/rapor JSON+MD, TRANSIENT = yerel-only (yok → beyan).
- **Paketleme:** manifest **v12** (+5 dosya → 213 giriş, N=48),
  `reports/kz_stage4/SHA256SUMS` +5 → **28/28**, tam test koşusu,
  PR #36 durumu + CI `gh run list` ile doğrulanır (in_progress sayılmaz).
  CI'da bulunmayan NPZ için **yanlış doğrulama iddiası YOK** (Tier-2 ayrı).
- **Kapı hükümleri (donuk tanımlar):**
  - `PASS` = kapanış ölçütü **validated** kanıtla karşılandı.
  - `PARTIAL` = alt küme karşılandı; kalanı provisional/not_evaluable ile
    **gerekçeli** kapandı.
  - `NOT MET` = ölçüt bilimsel olarak karşılanmadı (kanıtlı null/yapısal engel)
    — kapı gerekçeli kapatılır, tolerans gevşetilmez.
  - `FAIL` = yalnız süreç ihlali (kanıt bütünlüğü) için; bilimsel sonuç değil.
- **Kapanış hedef tablosu** (8 satır) final rapora aynen girer; Gate 5
  genel hükmü değişmez: **NOT MET**.

## 8. Artefaktlar (bu sprint)

1. `reports/PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md` (bu belge)
2. `ptum_stage5_closure.py` — 9A–9D ayrıştırıcı (salt-okunur; yeni simülasyon YOK)
3. `tests/test_ptum_stage5_closure.py` — donmuş kurallar + kayıt-entegrasyonu
4. `reports/kz_stage4/stage5_closure_evidence.json` — ham kanıt (envanter dahil)
5. `reports/kz_stage4/STAGE5_CLOSURE_2026-12-21.md` — nihai bilimsel rapor

Manifest hedefi: **v12, 213 giriş (O=86, A=3, R=76, N=48)**;
kz SHA hedefi **28/28**; PRE_LOSS `8c4c6266…` değişmez.
