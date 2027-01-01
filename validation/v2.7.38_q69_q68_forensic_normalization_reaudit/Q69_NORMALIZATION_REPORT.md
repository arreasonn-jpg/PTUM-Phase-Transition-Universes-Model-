# Q69 — Kanonik Normalizasyon Tablosu (A_s = 2.1×10⁻⁹)

Kanonik değer `main.tex`:1456'dan sabitlendi (1456 ve 1671'de `A_s≃2.1×10^-9`;
Q67 motoru `A_S_OBS=2.1e-9`; repo `ptum_ms_modes.py` `A_S=2.1e-9`).
Q68 motoru `AS_OBS=2.10e-10` (10 kat küçük) kullandı — merkezî Q69 düzeltmesi budur.

Formül zinciri (her satır bağımsız hesaplandı):
V0 = 24π² M_Pl⁴ ε_* A_s / F(Φ_*), F(x)=1−e^{−λx²}, ε_* = 3X_*² (55 e-fold kaldığında),
H_*² = V0 F(Φ_*)/(3M_Pl²(1−3X_*²)), m_Φ² = 2λV0/M_Pl²,
m_eff²(Φ_*) = m_ψ²(Φ_*²/Φ_c² − 1), M_Pl=2.435e18 GeV, m_ψ=10¹³ GeV, Φ_c=0.986228 M_Pl.

| λ | V0 [GeV⁴] | V0^{1/4} [GeV] | H_* [GeV] | H_*/m_ψ | m_Φ/m_ψ | m_eff/H_* | x_end [M_Pl] | N_after_cross |
|---|---|---|---|---|---|---|---|---|
| 0.020 | 2.702e64 | 1.282e16 | 3.675e13 | 3.675 | 1.350 | 2.874 | 0.9862 | ≈0 |
| 0.050 | 7.913e63 | 9.432e15 | 2.072e13 | 2.072 | 1.155 | 3.976 | 0.9554 | 0.022 |
| 0.100 | 3.057e63 | 7.436e15 | 1.302e13 | 1.302 | 1.015 | 5.026 | 0.9118 | 0.054 |
| 0.200 | 1.200e63 | 5.886e15 | 8.191e12 | 0.819 | 0.900 | 6.166 | 0.8441 | 0.106 |
| 0.500 | 3.647e62 | 4.370e15 | 4.524e12 | 0.452 | 0.784 | 7.646 | 0.7177 | 0.220 |
| 1.000 | 1.532e62 | 3.518e15 | 2.934e12 | 0.293 | 0.719 | 8.588 | 0.6046 | 0.360 |
| 2.000 | 6.597e61 | 2.850e15 | 1.925e12 | 0.193 | 0.667 | 9.139 | 0.4902 | 0.625 |
| 5.000 | 2.230e61 | 2.173e15 | 1.120e12 | 0.112 | 0.613 | 8.268 | 0.3542 | 2.350 |

Kanıt: `evidence/Q69_T1_T2_NORMALIZATION_PHASESPACE.json` (rows_As2.1e-9).

## Teşhis oranları (yalnızca tanı; nihai değerler yukarıdadır)
λ=0.02 için Q69/Q68: V0 oranı 10.000, H_* oranı 3.1623 (√10), V0^{1/4} oranı 1.7781 (10^{1/4}),
m_Φ/m_ψ oranı 3.162. Boyutsuz arka plan (x_end, N_after_cross) iki ölçekte de aynı —
beklendiği gibi, çünkü HJ sistemi A_s normalizasyonundan bağımsızdır.

## Fiziksel sonuçları değişen hiyerarşi çıkarımları
1. **m_Φ ≳ m_ψ (λ ≲ 0.1):** Düzeltilmiş ölçekte m_Φ/m_ψ = 1.350 (λ=0.02), 1.155 (0.05),
   1.015 (0.10); λ≥0.2 için <1. Q68'in "m_Φ < m_ψ her satırda" tablosu geçersizdir.
   m_Φ² = 2λV0/M_Pl² ölçeklemesi (∝A_s) nedeniyle küçük λ satırları büyük V0 taşır.
2. **H_*/m_ψ > 1 (λ ≤ 0.1):** Pivotta Hubble, ψ kütlesinden büyük; ψ modları başlangıçta
   görece hafif/orta, m_eff/H_* ise tüm satırlarda 2.9–9.1 (eşik üstü alan nedeniyle ağır).
3. **λ=0.02 çakışması:** x_end = 0.98623 ≈ Φ_c yalnızca α'nın bu satır için ayarlı
   olmasından; N_after_cross ≈ 0. Diğer satırlarda eşik sonrası süre 0.02–2.35 e-fold.
4. **Doğal-olma:** δm_Φ²/m_Φ² (CW log terimi) = 1.66e-12 (λ=0.02; Q68: 1.7e-11, /10.2).

Q69 testleri (`tests/test_ptum_q69_forensic_normalization.py`) V0'ı kanıt JSON'undaki
x_*, X_* değerlerinden ve kanonik A_s=2.1e-9'dan bağımsız formülle yeniden hesaplar;
motorun kendi sabiti beklenen değer olarak kullanılmaz.
