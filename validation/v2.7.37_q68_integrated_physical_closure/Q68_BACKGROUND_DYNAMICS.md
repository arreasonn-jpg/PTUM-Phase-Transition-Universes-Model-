# Q68 — Φ Dinamiği ve Arka Plan Kapanışı (S2)

Yöntem: Hamilton–Jacobi sistemi dx/dN=√6 X, dX/dN=(1−X²)(√(3/2)s−3X), s=−M_PlV′/V;
doğrudan kozmik-zaman formülasyonuyla çapraz kontrol (x_end göreli fark 6.9×10⁻¹¹).

## Ana nicel sonuçlar (evidence/Q68_S2_BACKGROUND.json)
| λ | x_end (ε_H=1) | x_end/X_C−1 | eşik sonrası efold (N_end−N_cross) | ε_H(eşikte) | ΔΦ*/M_Pl |
|---|---|---|---|---|---|
| 0.02 | 0.986228 | +8.4×10⁻⁸ | −5.9×10⁻⁸ | 1.000 | 9.48 |
| 0.05 | 0.955396 | −0.031 | +0.022 | 0.962 | 7.23 |
| 0.10 | 0.911805 | −0.075 | +0.054 | 0.903 | 5.62 |
| 0.20 | 0.844129 | −0.144 | +0.106 | 0.799 | 4.23 |
| 0.50 | 0.717681 | −0.272 | +0.220 | 0.563 | 2.83 |
| 1.00 | 0.604601 | −0.387 | +0.360 | 0.320 | 2.07 |
| 2.00 | 0.490245 | −0.503 | +0.625 | 0.102 | 1.51 |
| 5.00 | 0.354209 | −0.641 | +2.350 | 0.0021 | 0.99 |

**Yeni sonuç 1 (eşik yorumu):** Φ_c ile ε_H=1 bitişinin çakışması genel bir dinamik
özellik değildir. λ=0.02 satırında çakışma 10⁻⁷ düzeyindedir çünkü α, E_th=10¹⁶ GeV
benchmarkuyla tanım gereği bu noktaya ayarlanmıştır. Diğer satırlarda eşik, bitişten
0.02–2.35 efold **önce** geçilir ve eşikte ε_H<1'dir (λ=5'te 0.002). Makaledeki
"Φ_c ≃ ε_H=1 endpoint" ifadesi bu nedenle satır-koşullu yazılmalıdır.

**Yeni sonuç 2 (sabit noktalar/çekici):** Sistemin sonlu sabit noktaları: X=±1 kinasyon
çizgileri, x=0 minimumu (sönümlü salınım), x→∞ platosunda SR çizgisi X*(x)=s(x)/√6.
SR çizgisinin enine özdeğeri tüm test noktalarında <0 (çekici); yeni dal bulunmadı.
IC duyarlılığı (λ=0.02, x_*'dan): SR×{0.5,1,1.5} → N_end 55.16/54.99/54.83 (çekiciye
hızlı yakınsama); fast-roll X₀=−0.5 → 47.49 (7.5 efold kayıp); uphill X₀=+0.3 → 60.35.

**Yavaş yuvarlanma sınırı:** SR yaklaşımı |η_V|≪1 bölgesinde HF ile ≤%1.2 (ε*) düzeyinde
uyumlu; son ∼2 efold içinde ε_H→1 ile SR bozulur (beklenen). Plato potansiyeli için
analitik SR sonuçları tablo ile uyumlu (Q67'de de doğrulanmıştı).

**EFT notu:** ΔΦ* = 0.99–9.48 M_Pl. λ≤0.2 satırlarında alan gezintisi M_Pl'i aşar;
boyut-6+ operatörlerin potansiyele O(1) katkısı bilinemeyen UV katsayılarına bağlıdır —
kanonik EFT bu katkıyı hesaplayamaz (NOT COMPUTABLE; H/M_Pl≪1 tek başına yeterli değildir).

**Sonuç:** Arka plan bloğu ψ=0 kesitinde KAPALI (VERIFIED); eşik-çi̇niş özdeşliği iddiası
koşullu (yalnız λ=0.02). Sonuçlar `Q68_S2_BACKGROUND.json`'dadır.
