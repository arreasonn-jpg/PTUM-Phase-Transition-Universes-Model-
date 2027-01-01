# Q69 — BBN Eşiği (düzeltildi), Reheating Operatörleri, ΔN Dili

## BBN eşiği: g_*(4 MeV) düzeltmesi
H(T) = √(π²g_*/90) T²/M_Pl. T=4 MeV'de g_* ≈ 10.75 (γ, e±, 3 ν):
Γ_BBN = H(4 MeV) = **7.13e-24 GeV**.
Q68'in kullandığı g_*=106.75 (yüksek-T değeri) Γ'yı 2.25e-23 GeV verdi; oran
√(106.75/10.75) = 3.151. **Aynı g_* tüm sıcaklıklara uygulanmaz**: T_rh dönüşümlerinde
sıcaklığa uygun g_*(T) tablosu kullanıldı (Q69_T7).

## Boyut-5 operatör (Ext-A): genişlik türetme
Operatör −(ψ/Λ)·Σ_f C_f Ō_SM,f; EWSB sonrası y_f = C_f v/(√2 Λ) (main.tex).
Tek-parçacık genişliği (m_osc = √2 m_ψ, massless fermiyonlar):
Γ(ψ→ff̄) = N_c(f)·(|c_S|²+|c_P|²)·v²m_osc/(16πΛ²) ⇒ Γ = Σ·v²m_osc/(16πΛ²),
Σ ≡ Σ_f N_c(f)(|c_Sf|²+|c_Pf|²).
- BBN koşulu Γ ≥ Γ_BBN ⇒ Λ ≥ 4.89e19 GeV (Σ=1) — **M_Pl'in üstünde**:
  Λ ≤ M_Pl ve Σ≲24 ise boyut-5 kanalı BBN'i kendiliğinden sağlar.
- Örnek: Λ=1e14 GeV, Σ=1 ⇒ Γ=8.3e-20 GeV ⇒ T_rh ≈ 1.10e3 GeV (g_*=106.75 rejimi);
  Λ=1e15 ⇒ T_rh ≈ 110 GeV. (Bunlar uzantı örnekleri; kanonik değerler değildir.)

## Higgs portalı (Ext-B): tek-parçacık ≠ koherent ≠ saçılma
Operatör −(g_ψH/2)ψ²H†H, Z2-çift: **tek ψ → HH yasaktır** (tek-parçacık decay yok).
1. Koherent salınım (minimum civarı ψ=ψ0+η, ψ0=m_ψ/√λ_ψ): doğrusal terim
   −g_ψH ψ0 η H†H ⇒ 4 gerçek skaler bileşene Γ = (g_ψH ψ0)²/(8π m_η).
   BBN eşiği: g_ψH ≥ 1.59e-18 (Q68: 8.9e-19; Γ_BBN düzeltmesiyle ×1.78).
2. Saçılma (ψψ→HH): plazma/yoğunluk bağımlı ayrı hesap; decay width değildir.
Λ/g_ψH/C_f kanonik sayısal değeri olmadığından **T_rh kanonik girdiden NOT COMPUTABLE**
(Q68 hükmü korunur; eşik değerleri düzeltildi).

## ΔN katsayı dili (üç sayı, üç anlam; karıştırılmayacak)
N_eff^std = 3.046; f_ν = (7/8)(4/11)^{4/3} = 0.22711.
- Eski makale/implicit katsayı: 1/N_eff^std = **0.32830** (ΔN_em/ΔN_ν karşılığı DEĞİL,
  toplam N_eff birim değişimine duyarlılık).
- Fotona göre: ΔN_γ bozunumu başına **0.22711** (= f_ν).
- Toplam radyasyona göre: **0.13424** (= f_ν/(1+f_νN_eff)).
Oranlar: 0.32830/0.13424 = **2.446** (eski makale vs toplam-radyasyon katsayısı);
0.188/0.13424 = **1.400** (Q67 TR-09'daki 0.188 ifadesiyle ayrı karşılaştırma;
Q67 metni kendi içinde tutarsızdı: 0.33/0.134=2.46 iken 1.75 yazıyordu).
Kanıtlar: `evidence/Q69_T7_BBN.json`, `evidence/Q69_T8_DELTAN.json`.
