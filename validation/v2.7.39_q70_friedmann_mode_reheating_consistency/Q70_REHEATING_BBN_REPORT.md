# Q70 — Boyut-5 Reheating: Sıcaklık Rejimleri, Yukawa Kayması, BBN Cebri

Operatörler (`main.tex`:2140): ℒ_rh=−(ψ/Λ)Ō_SM−½g_ψHψ²H†H,
Ō_SM=Q̄_LC_dHd_R+Q̄_LC_uH̃u_R+L̄_LeHe_R+h.c. (C_f flavour matrisleri).

## Kırılmış EW fazı (T<T_EW≈160 GeV): iki-cisim
Makalenin kendi katsayılarıyla (y^S=c^Sv/(√2Λ), y^P=c^Pv/(√2Λ)):
Γ_f=N_c m_osc/(8π)[|y^S|²(1−4r)^{3/2}+|y^P|²(1−4r)^{1/2}], r=m_f²/m_osc²
⇒ **Γ=Σv²m_osc/(16πΛ²)**, Σ=Σ_fN_c(|c^S|²+|c^P|²) (top düzeltmesi β≈1−10⁻²¹, ihmal).

## Kırılmamış faz (T>T_EW): üç-cisim
⟨H⟩_T=0 iken iki-cisim formülü kullanılamaz. Kanal sayımı (alan yaratma kurallarıyla):
- nötr: ψ→dd̄H̄⁰, dd̄H⁰ (∝|C_d|²), ψ→uūH⁰, uūH̄⁰ (∝|C_u|²) — her biri N_c=3
- yüklü: ψ→ud̄H⁻ (∝|C_d−C_u*|²), ψ→dūH⁺ (∝|C_u−C_d*|²) — **girişimli**, N_c=3
- lepton: ψ→eēH⁰/H̄⁰, νēH⁻, ν̄eH⁺ (∝|C_e|², N_c=1)
Tek-kanal genişlik (iz + Dalitz): Γ₁=|C|²m_osc³/(1536π³Λ²);
Dalitz integrali I_D=1/48 analitik = 0.02083 sayısal ✓.
Toplam: Γ₃=κ₁m³/Λ²·3Σ_gen[2|C_d|²+2|C_u|²+|C_d−C_u*|²+|C_u−C_d*|²]+4Σ_gen|C_e|²]κ₁m³/Λ².
Termal kütleler, Bose/Fermi faktörleri **ihmal** (vakum genişlikleri — KOŞULLU, GAP-04).

Öz-tutarlı rejim (T_rh↔Γ iterasyonu, g_*(T) tablosuyla):
| Benchmark | T_rh (kırık varsayımı) | T_rh (kırılmamış) | Geçerli rejim |
|---|---|---|---|
| Λ=10¹⁴, universal C=1 | 5044 GeV ✗ | 8.22×10¹² GeV | kırılmamış (3-cisim) |
| Λ=10¹⁴, Σ=1 (C_d tek) | 1101 GeV ✗ | 7.12×10¹² GeV | kırılmamış (3-cisim) |
| Λ=10¹⁶, universal | 50 GeV ✓ | 8.22×10¹⁰ GeV | kırık (2-cisim) |
| Λ=M_Pl, universal | 0.24 GeV ✓ | 3.38×10⁸ GeV | kırık (2-cisim) |
Q69'un Λ=10¹⁴ örneğinde verdiği ~1100 GeV, kendi ürettiği sıcaklıkla tutarsızdır
(Q70-ERR-06). EFT: m_osc<Λ ve T_rh<Λ tüm benchmarklarda ✓.

## ψ₀ Yukawa kayması
ψ=ψ₀+η, ψ₀=m_ψ/√λ_ψ=3.162×10¹³ GeV: −(ψ₀/Λ)Ō_SM, SM Yukawalarını δy_f=ψ₀C_f/Λ
kaydırır. İptal varsaymadan |δy_f|≤y_f^ölçülmüş ⇒ |C_f|≤y_fΛ/ψ₀:
Λ=10¹⁴'te |C_e|≤9.2×10⁻⁶, |C_u|≤4.1×10⁻⁵, |C_τ|≤0.032, |C_t|≤3.13.
Universal C=1 deseni hafif fermiyonlarda Λ≲10¹⁹ GeV'de dışlanır.
Σ üst sınırı (Yukawa): Σ_max^Yuk(Λ)=(Λ/ψ₀)²ΣN_cy_f²: 10¹⁴'te 29.4, 10¹⁶'da 2.9×10⁵.
BBN alt sınırıyla pencere açık (Σ_min(10¹⁴)=4.2×10⁻¹²) — ama flavour deseni zorunlu
hiyerarşik. (GAP-05: ayarlı iptal bu sınırları kaldırır.)

## Higgs portalı (doğrulama)
Koherent salınım: −gψHψ₀ηH†H, H†H=½Σ_{a=1..4}φ_a² ⇒ bileşen başı
Γ_a=(gψ₀)²/(32πm_η) (özdeş son durum dahil), toplam **Γ=(gψ₀)²/(8πm_η)** —
Q69 katsayısı doğru. Tek-parçacık ψ→HH yasak (Z₂); ψψ→HH saçılması ayrı kanaldır.
g_min(BBN)=√(8πm_oscΓ_BBN)/ψ₀=**1.59×10⁻¹⁸**. Q68 kaydı 7.995×10⁻¹⁸'dir
(64π mertebe tahmini + eski Γ_BBN); ayrıştırma: √(64/8)·√(Γ_old/Γ_new)=2.828×1.775=5.021;
7.995×10⁻¹⁸/5.021=1.592×10⁻¹⁸ ✓. Q69 raporundaki "8.9×10⁻¹⁹" alıntısı hatadır (ERR-05).

## BBN cebri (kapanış)
Γ_BBN=H(4 MeV)=7.134×10⁻²⁴ GeV (g_*=10.75; yüksek T'de aynı g_* kullanılmaz).
Γ≥Γ_BBN ⇒ **Λ ≤ Λ_max(Σ)=4.885×10¹⁹√Σ GeV** (Q69'un Λ≥ yönü ERR-04).
Σ_min(Λ)=(Λ/4.885×10¹⁹)²; Σ_min(M_Pl)=**2.49×10⁻³** ✓.
"Λ≤M_Pl ∧ Σ≲24 ⇒ otomatik uyum" ifadesi yanlıştır; doğru koşul Σ≥Σ_min(Λ).
Kanonik Λ/g_ψH/C_f yok ⇒ kanonik T_rh **NOT COMPUTABLE** (değişmedi).

Kanıt: `evidence/Q70_T5_REHEATING.json`, `Q70_T6_BBN.json`.
