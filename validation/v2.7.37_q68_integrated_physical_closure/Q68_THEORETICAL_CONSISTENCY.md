# Q68 — Teorik Sağlamlık Testleri (S1/S2/S6)

Yalnızca kanonik eyleme uygulanan testler:

| Test | Sonuç | Nicel sınır |
|---|---|---|
| Ghost (kinetik matris) | YOK | kinetik özdeğerler (+1,+1), kanonik |
| Gradient kararlılığı | SAĞLAM | k² terimi pozitif; tachyonik büyüme gradient değil kütle işaretidir (waterfall) |
| Nedensellik | SAĞLAM | c_s²=1 her iki alanda |
| Tachyonic kararlılık | fiziksel rejim | m_eff²<0 bölgesinde büyüme hızı μ=\|m_eff\|; patoloji değil (Γ∼3H_c/2μ=4.29 benchmarku) |
| Hamiltonyen sınırlılığı | koşullu | λ_ψ>0 ve V_Φ≥0 ile klasik enerji sınırlı; ψ=0 noktası eyer (kararsız maksimum) |
| Pertürbatif unitarite | SAĞLAM | λ_ψ=0.1: a₀=λ/16π≈2×10⁻³≪1/2; h=3.5×10⁻¹¹ ihmal edilebilir |
| EFT/UV ölçeği | **AÇIK** | H_*/M_Pl∼10⁻⁶∼10⁻⁵ küçük ama ΔΦ*=0.99–9.48 M_Pl: süper-Planck gezinti; bilinmeyen UV operatör katkısı hesaplanamaz |
| Gauge bağımlılığı | YOK (gözlenebilirlerde) | MS değişkenleri R,h gauge-invariant; ψ modu arka plan-gauge'unda tanımlı |
| Alan yeniden tanımlama | güvenli | φ→φ(1+cψ²) karışık kinetik üretir ama 1-ilmekte γ⁽¹⁾=0 (S1) |
| Teknik doğallık | SAĞLAM | δm_Φ²/m_Φ²∼10⁻¹¹ (log tahmini); m_ψ hierarchisi RG-kararlı (S1 betalar) |
| Yüksek boyutlu operatörler | **HESAPLANAMAZ** | Φ⁶/M_Pl² vb. katsayıları yok; plato formu EFT varsayımıdır |
| Bilinen limitler | SAĞLAM | λ→0'da V∼V₀λΦ²/M_Pl² (kaotik kuadratik eğrisine gider; n_s^SR formülleri limitte tutarlı); α→0 eşiği sonsuza iter (ψ hep dormant) |

**Nicel rejim notu:** EFT sorunu λ≤0.5 satırlarında (ΔΦ*>2.8 M_Pl) belirginleşir;
λ=5 satırında ΔΦ*≈0.99 M_Pl ile sınırda. Bu, Swampland mesafe taslağıyla gerilim
demektir ancak kanonik modelden bir çelişki türetilemez — UV katsayıları girdisi gerekir.

**Hüküm:** İç tutarlılık testleri (ghost/gradient/nedensellik/unitarite/doğallık) geçti;
EFT-validity tek açık maddedir (NOT COMPUTABLE, MODEL EXTENSION-adjacent UV girdisi gerekir).
