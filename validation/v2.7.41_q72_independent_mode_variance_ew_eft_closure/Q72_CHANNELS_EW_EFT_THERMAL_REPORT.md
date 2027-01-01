# Q72 Kanal/EW/Yukawa/EFT/Termal Raporu

## 1. Kanal türetimi — açık spinor yöntemi (Q71 trace'inden bağımsız)

Operatör: `𝒪_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.`,
H̃=(H⁰*,−H⁻). Alanların parçacık/antiparçacık yaratma atamalarıyla kanallar:

- Nötr down: ψ→dđH⁰* (Q̄_L∋d̄_L, H⁰ yaratır H⁰*), ψ→dđH⁰ (h.c.) → 2N_c·Tr
- Nötr up: ψ→uūH⁰, ψ→uūH⁰* → 2N_c·Tr
- Charged uđH⁻: d-direct ū_LH⁺d_R → C_dP_R; u-h.c. −ū_RH⁺d_L → −C_u*P_L
  (zıt kiralite, **aynı dış durum**)
- Charged důH⁺: u-direct −d̄_LH⁻u_R → C_uP_R; d-h.c. d̄_RH⁻u_L → C_d*P_L
- Leptonlar: nötr 2Tr + charged 2Tr = 4Tr(C_e†C_e)

Toplam W = 12Tr(C_d†C_d)+12Tr(C_u†C_u)+4Tr(C_e†C_e). Düzey ayrımı:
amplitude (P_R/P_L verteksleri) → spin/helicity toplamı (aşağıda spinorla)
→ faz uzayı (Dalitz) → kanal sayımı → toplam genişlik.

**Bağımsız spinor hesabı:** Q72, Σ|𝓜|²'yi completeness trace'i yerine
helicity-spinorlarını açıkça toplayarak hesapladı (farklı C değerleri:
C_d=0.3−0.6i, C_u=−0.5+0.1i; farklı kinematik tohumu):

- Kütlesiz çapraz terim: max 2.2×10⁻¹⁶. Analitik neden:
  P_R p̸₂ P_R = p̸₂P_LP_R = 0 olduğundan trace/helicity toplamında
  chirality-flip terimi kalmaz.
- Kütleli toplam: `2(p₁·p₂)(|C_d|²+|C_u|²) + 4m₁m₂Re(C_dC_u)` formülüne
  <%10⁻⁹ uyum (kütlesiz+kütleli). Çapraz işaret **+** ve
  formüldeki C_dC_u (eşleniksiz) yapısı iki yöntemde de aynı.
- Dalitz: x₁+x₂+x₃=1 (x_i=E_i/m), cosθ kısıtı 0≤2(x₁+x₂)−1≤4x₁x₂ verir.
  x₂=(1/2−x₁)+t·x₁ dönüşümüyle bölge dikdörtgene açılır; integrand
  (x₁+x₂−1/2)=tx₁, Jacobian x₁:
  I_D = ∫₀^0.5 x₁²dx₁ · ∫₀¹ t dt = (1/24)(1/2) = **1/48** (analitik).
  Gauss-Legendre (240×240) sayısalı: 0.02083333 ✓.

Hüküm: W formülü **VERIFIED** (iki bağımsız yöntem). SM fermion
kütleleriyle girişim ~10⁻²¹ bastırılmış olduğundan incoherent toplam
fiziksel olarak doğrudur.

## 2. EW rejim seçimi — Q71 karar ağacının kusuru ve 4'lü sınıflandırma

Q71 `pattern_eval` mantığı: "broken if T2<160 else unbroken if T3>160
else MIXED". Bu, **iki adayın da tutarlı** olduğu durumu yapısal olarak
göremez (T2<160 ise unbroken aday hiç sorulmaz) ve "MIXED" etiketi iki
farklı durumu (hiçbiri / ikisi) ayırt etmez. Q72 her benchmark için
adayları ayrı tanımladı: broken-tutarlı ⇔ T2<T_EW; unbroken-tutarlı ⇔
T3>T_EW (T_EW=160 GeV nominal; crossover belirsizliği ±20 GeV ayrıca
etiketlendi).

Sonuç (6 desen × 6 Λ = 36): **15 UNBROKEN_ONLY, 21 AMBIGUOUS_BRANCH,
0 BROKEN_ONLY, 0 NEITHER**. Neden BROKEN_ONLY yok: Γ₃/Γ₂ ~ (W/Σ)·3.5×10²¹
olduğundan T3/T2 ~ 6×10¹⁰√(W/Σ) ≫ 1; T2<160 olan her desen aynı zamanda
T3>160 koşulunu sağlar. Λ=10¹⁴'teki tüm desenler UNBROKEN_ONLY (Q71'in
bu Λ'deki etiketleriyle aynı); Λ≥10¹⁵ desenlerinin çoğu AMBIGUOUS —
Q71 bunları "broken" diye etiketlemişti (**ERR-Q72-01**).

**AMBIGUOUS_BRANCH dinamik yorumu:** Adaylar öz-tutarlılık koşullarıdır;
fiziksel tarih sıralıdır: evren T>T_EW'den soğurken Γ₃ baskınsa ψ
crossover'dan *önce* (unbroken fazda) boşalır — T3>T_EW ise "kırılmış
aday" tarihsel olarak önce devre dışı kalır. Ancak bu argüman keskin
crossover, termal kütle ihmal edilmiş Γ₃ ve anlık v(T) geçişi varsayar.
Dürüst etiket AMBIGUOUS_BRANCH'tir; çözüm v(T) ve termal genişlik
geçişini modellemeyi gerektirir (**MODEL EXTENSION girdisi gerekli** —
bu pakette uydurulmadı). Desen bazlı T_rh bu yüzden koşulludur.

## 3. Yukawa/flavor kabul matrisi

ΔY_f = (ψ₀/Λ)C_f, ψ₀=mψ/√λ_ψ=3.162×10¹³ GeV. İki kabul kriteri uygulandı
(ikisi de **ansatz**, türetilmiş sınır değil):

- **Geometrik ansatz:** |C_ij| ≤ √(y_iy_j)·Λ/ψ₀ (Q71 kriteri). Flavor
  basisinde eleman-eleman kısıt; CKM rotasyonu ve deneysel FCNC
  sınırlarını içermez.
- **Singular-value testi:** s_i(Y_f+ΔY_f) değerlerinin gözlenen y_i'lere
  (sıralı eşleşme) oranlarının [1/3,3] bandında kalması (etiketli tolerans).

Sonuçlar (Λ=10¹⁴): identity C=1 her iki kriterde de **reddediliyor**
(geometrik oran 1.09×10⁵; tek-top geçiyor (0.319 / SV-pass), tek-e ve
tek-d reddediliyor, hiyerarşik saturating geometrikte tanım gereği
0.900 ile geçiyor ve SV testinde de geçiyor; offdiag kontrol deseni
Λ≥10¹⁵'te SV-pass kolayca sağlıyor — SV testi tek başına flavor
kısıtlarını temsil etmez, geometrik ansatz da etmez).

**Dürüst çerçeve:** gerçek kabul, kütle-basis rotasyonları (CKM),
ΔY'nin diagonal kütle düzeltmeleri vs off-diagonal FCNC katkıları
deneysel sınırlarıyla birlikte değerlendirilmelidir. Bu paket sınırları
uydurmadı; iki ansatz'ın da universal desende aynı reddi verdiği
gösterildi (koşullu sonuç: **CONDITIONALLY VERIFIED**). Hiyerarşik
desenin geçmesi kurulum gereğidir, genel fiziksel kabul kanıtı değildir.

## 4. EFT geçerliliği ve perturbatif unitarite

Her desen için spektral normlar ‖C_f‖₂, Λ_eff=Λ/max‖C_f‖, ve mertebe
tahmini unitarite ölçeği E_uni≈8πΛ/max‖C_f‖ hesaplandı (boyut-5 temas
operatörünün kısmi-dalga büyümesinden, belirtilen konvansiyon).

- Belirtilen kriterler (Λ_eff>m_osc=1.41×10¹³ GeV ve E_uni>max(T2,T3))
  **tüm 36 benchmarkta geçiyor** (EFT failures: []).
- Ancak hiyerarşik desen her Λ'de Λ_eff=3.55×10¹³ GeV sabitine sahip
  (C∝Λ kurulumu): Λ_eff/m_osc = 2.5 — ince marj. ‖C‖ Λ=M_Pl'de 6.86×10⁴:
  operatör katsayıları perturbatif olmaktan çok uzaktır; EFT kesme
  ölçeği fiilen m_osc'un yalnızca 2.5 katıdır. Bu desen "geçiyor" ama
  güvenilir marjla değil: **CONDITIONALLY VERIFIED (ince marj)**.
- m_osc<Λ ve T_rh<Λ tek başına yeterli değildir — Q72 norm tabanlı
  kontrolleri ayrıca uyguladı; sonuç yukarıdaki gibi.

## 5. Termal tarih

g_*(T) çapaları aralıklarla (SM serbestlik sayımı): 4 MeV: 10.75,
~100 MeV: 17.25 (QCD crossover, ~15–19), ~0.3 GeV: ~30 (20–40),
1 GeV: 61.75, 5 GeV: 86.25, 50 GeV: ~96.5, ≥160 GeV: 106.75.
Aynı g_* tüm sıcaklıklara uygulanmadı (T(Γ) iterasyonu epoch-duyarlı).

**Termalizasyon: NOT COMPUTABLE.** Nedenler: (i) Γ=H yalnızca T_rh
tanımıdır; (ii) kanonik g_ψH yok → portal saçılma hızı değerlendirilemez;
(iii) unbroken Γ₃ vakum genişliğidir — termal kütleler, Bose enhancement,
Pauli blocking ve finite-T kesitler eksik girdilerdir (sıfır varsayılmadı);
(iv) g_*s(T)≠g_*(T) farkı entropi hesabında ayrıca gereklidir.
Kinetik/kimyasal denge kanıtı üretilmedi.
