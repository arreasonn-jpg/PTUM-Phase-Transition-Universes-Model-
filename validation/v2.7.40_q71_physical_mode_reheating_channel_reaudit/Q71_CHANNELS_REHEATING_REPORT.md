# Q71 Kanal/Reheating Raporu — Boyut-5 Operatörün Kanal Açılımı, Aynı-Wilson Γ₂/Γ₃, Yukawa, Termal

Kanıt: `evidence/Q71_T5_CHANNELS.json`, `evidence/Q71_T6_BENCHMARKS.json`,
`evidence/Q71_T7_THERMAL.json`. Operatör (main.tex:2149–2155):
`𝒪_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.`,
`H = (H⁺, H⁰)`, `H̃ = iσ₂H* = (H⁰*, −H⁻)`.

## 1. Kanal matrisi ve kritik girişim testi

Her üç nesil için `C_f` 3×3 kompleks flavor matrisleri. Dış durumlar,
renk, izospin ve helicity tek tek açıldığında (Higgs alanları parçacık/
antiparçacık yaratır: H⁰→H⁰*, H⁺→H⁻ vb.), ψ bozunumu kanalları:

| Kanal | Son durum | Spin/color-toplamlı katsayı (nesil/favor başına) |
|---|---|---|
| Nötr down | ψ→d đ H⁰* (C_d), ψ→d đ H⁰ (C_d h.c.) | N_c·(‖C_d‖²+‖C_d‖²) → 2N_c Tr(C_d†C_d) |
| Nötr up | ψ→u ū H⁰ (C_u), ψ→u ū H⁰* (C_u h.c.) | 2N_c Tr(C_u†C_u) |
| Charged | ψ→u đ H⁻ (C_d'den C_d P_R; C_u h.c.'den −C_u* P_L) | N_c(|C_d|²+|C_u|²) |
| Charged | ψ→d ū H⁺ (C_u'den C_u P_R; C_d h.c.'den C_d* P_L) | N_c(|C_d|²+|C_u|²) |
| Nötr lepton | ψ→e ē H⁰/H⁰* | 2 Tr(C_e†C_e) |
| Charged lepton | ψ→ν ē H⁻, ψ→e ν̄ H⁺ | 2 Tr(C_e†C_e) |

Toplam: **W = 12Tr(C_d†C_d) + 12Tr(C_u†C_u) + 4Tr(C_e†C_e)** — hedef form
(§5) kabul edildi. Kuark başına renk N_c=3 iki cisimde de (§6).

**Girişim testi (kritik).** Charged kanallarda aynı dış durum hem C_d hem
C_u katkısını taşır ama **zıt kiralite** ile (P_R vs P_L). Açık Dirac
trace'leri (Q71_T5, 3 kütlesiz + 3 kütleli rastgele kinematik):

- Kütlesiz: Σ|𝓜|² çapraz terimi = 0 (max 1.8×10⁻¹⁵;
  `Tr[p̸₁P_R p̸₂P_R] = 0` çünkü P_R p̸ P_R = 0).
- Kütleli: çapraz = **+4m₁m₂Re(C_dC_u)** (verteks A = C_dP_R − C_u*P_L
  konvansiyonu); ölçülen 0.09120000000000061, öngörülen 0.0912 — tam uyum.
  SM fermionlarında bastırma m₁m₂/m_osc² ~ 10⁻²¹: fiziksel olarak sıfır.

Dolayısıyla Q70'in `|C_d−C_u*|²`, `|C_u−C_d*|²` koherent toplamları
**yanlış**; olasılıklar dış durumlar aynı olsa bile kütlesiz limitte ayrı
toplanır. Dalitz integrali I_D = 0.02083 ≈ 1/48 (κ₁ = 1/(1536π³)
doğrulaması, Q71_T5c) korundu. Q70'in W=16 (universal) sayısı bu iki
hatadan (girişim + skaler-C ile tek-nesil sayımı yerine geçme) geliyor.

## 2. Aynı Wilson kümesi: Γ₂, Γ₃, BBN cebri

Aynı {C_d, C_u, C_e} matrislerinden:

- Kırılmış faz (iki-cisim): `Γ₂ = Σ v² m_osc/(16πΛ²)`,
  `Σ = Σ_f N_c Tr(C_f†C_f)` kuarklarda N_c=3 ile.
- Kırılmamış faz (üç-cisim): `Γ₃ = W m_osc³/(1536π³Λ²)`, W yukarıda.

| Benchmark (Λ=10¹⁴) | Σ | W | T_rh(2-cisim) | T_rh(3-cisim) | Rejim | Yukawa |
|---|---|---|---|---|---|---|
| identity C=1 | 21 | 84 | 5.04×10³ | 1.88×10¹³ | unbroken | ✗ (1.09×10⁵) |
| all-ones J | 63 | 252 | 8.74×10³ | 3.26×10¹³ | unbroken | ✗ |
| tek down (C_d=1) | **3** | 12 | 1.91×10³ | 7.12×10¹² | unbroken | ✗ (1.17×10⁴) |
| tek up/top | 3 | 12 | 1.91×10³ | 7.12×10¹² | unbroken | ✓ (0.319) |
| tek lepton e | 1 | 4 | 1.10×10³ | 4.11×10¹² | unbroken | ✗ |
| tek lepton τ | 1 | 4 | 1.10×10³ | 4.11×10¹² | unbroken | ✗ (31) |
| hiyerarşik saturating | 23.83 | 95.33 | 5.37×10³ | 2.01×10¹³ | unbroken | ✓ (0.900) |

Q70 karşılaştırması:
- Universal: Γ₂ aynı (Σ=21 her iki tarafta da doğruydu), T_broken 5044 GeV
  aynı; Γ₃ Q70 W=16 ile T=8.22×10¹² → Q71 W=84 ile **1.88×10¹³ GeV**.
- Tek down: Q70 Σ=1 kullandı (Γ₂ 3× küçük, T_broken 1101 GeV) → doğru
  Σ=3, T_broken **1910 GeV**; W=12 tesadüfen aynı.
- BBN: Λ ≤ Λ_max(Σ) = 4.885×10¹⁹·√Σ GeV (Σ=1; bağımsız yeniden hesaplandı,
  Q71 testi). Σ_min(M_Pl) = 2.49×10⁻³ (Q70 ile aynı cebir).

Öz-tutarlılık: Λ=10¹⁴'te tüm desenler T_rh > T_EW ile **kırılmamış** fazda
(üç-cisim Γ₃ geçerli); Λ=10¹⁶'da identity/all-ones/tek türler kırılmış
fazla öz-tutarlı (T_b ) ≈ 11–87 GeV < T_EW), hiyerarşik desen her Λ'de
unbroken (C∝Λ kurulduğundan Γ'lar Λ-bağımsız — bu desenin kurulum
artifaktı, raporda işaretli). EFT: m_osc < Λ tüm benchmarklarda ✓.

## 3. Yukawa ortak kabulü (§7)

ψ arka plan değeri ψ₀ = mψ/√λ_ψ = 3.162×10¹³ GeV, boyut-5 operatör
fermion kütlelerine `δY_f = (ψ₀/Λ)C_f` katkısı verir. İptal **yoksa**
(layout: SM Yukawa ile aynı işaretli toplama) izinli bölge:
`|C^f_ij| ≤ √(y_i y_j)·Λ/ψ₀` (geometrik flavor sınırı). Sonuçlar:

- Universal C=1: hafif fermiyonları ~10⁵ kat ihlal → **fiziksel benchmark
  değil** (bu senaryoda). Q70'in universal benchmarkı bu anlamda geçersiz.
- Tek down d, tek e, tek τ (Λ=10¹⁴): ihlal. Tek top (0.319) ve hiyerarşik
  saturating (0.900, tanım gereği kurulan desen) geçiyor.
- Λ büyüdıkçe sınırlar gevşiyor (örn. tek-down Λ=M_Pl'de geçiyor);
  desen tablosunun tamamı JSON'da.

İptal senaryosu (δY_f'nin SM Yukawa ile bilinçli dengelenmesi) bu denetimin
**dışındadır** ve ayrıca etiketlenmelidir; iptal varsayılmadı. Yukawa-uyumlu
desenler (tek-top, hiyerarşik) için Γ₂/Γ₃ aynı matristen hesaplandı —
MODEL EXTENSION gerekmedi çünkü en azından bu desenler kanonik operatör
içinde kalıyor. Kanonik {C_f} değerleri hâlâ yok → kanonik T_rh hâlâ
**NOT COMPUTABLE**.

## 4. g_*(T) ve termalizasyon (§8)

T_rh(Γ) çözümlerinde g_*(T) basamak tablosu kullanıldı (4 MeV: 10.75,
100 MeV: 17.25, ~0.3 GeV: ~30 [pion+muon], 1 GeV: 61.75, 5 GeV: 86.25,
50 GeV: ~96.5, ≥160 GeV: 106.75); aynı g_* her sıcaklığa uygulanmadı.
Kırılmamış fazda Γ₃ **vakum** genişliğidir: termal kütle düzeltmeleri,
Bose/Pauli faktörleri ve sonlu-T kesitleri hesaplanmadı — bunlar eksik
olarak işaretlendi, sıfır varsayılmadı.

**Termalizasyon: NOT COMPUTABLE.** Γ=H(T_rh) reheating sıcaklığının
tanımıdır, kinetik/kimyasal dengenin kanıtı değildir. Portal saçılma
Γ_scat için kanonik g_ψH değeri olmadığından ne analitik sınır ne sayısal
değer üretildi. BBN Γ ≥ Γ_BBN cebri ayrıca doğrulandı (Λ_max yukarıda).
