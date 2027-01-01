# Q70 — ψ Modları: Kütle-Takyonikliği vs Pump Frekansı (yeniden sınıflandırma)

Kanonik mod: ω_k²=k²+a²m_eff²−a''/a; boyutsuz Nb formu
q̃²=(k̂/ã)²+m_eff²/H²−(2−ε_H) (ũ değişkeni). İki koşul ayrı kaydedildi:
(A) **kütle-takyonikliği** m_eff²(Φ)=m_ψ²(Φ²/Φ_c²−1)<0 (potansiyel işaret değişimi);
(B) **ω_k²<0** — pump terimi −a''/a nedeniyle m_eff²>0 iken de olabilir; waterfall
diye adlandırılmaz.

## λ=0.02 benchmarkında Q69 stop noktası (Nb_end−0.05) adli incelemesi
Doğru H ile: Φ−Φ_c=+0.069 M_Pl (>0, eşik öncesi) — tüm modlarda m_eff²/H²>0
(örnek modda +0.31). Buna karşın 15/25 modda qp²<0 (Q69 yanlış-H ile 17 saymıştı):
farkın tamamı pump teriminden ((2−ε) payı örnekte |qp²|'nin 1.40 katı).
Nb segmenti boyunca: kütle-takyonik süre **her modda 0**; ω²<0 süreleri
0–0.33 efold ve **birebir pump-only** (pumpOnly=pump+mass süreleri eşit).
Yani Q69'un "17/25 tachyonic" sonucu yanlış etikettir; doğru ifade:
"15/25 mod ω²<0 pump rejiminde, hiçbiri kütle-takyonik değil" — ve bu rejim büyümeyi
üretmedi (aşağıda).

## Eşik sonrası devam (deterministik homojen arka plan + lineer modlar)
Φ, ε_H=1'den hemen sonra Φ_c'yi geçiyor (Δτ=3.25×10⁻⁷ H_*⁻¹; x_end−Φ_c=+8.3×10⁻⁸),
τ≈4.40'ta Φ=0'ı kesip −0.33 M_Pl'e salınıyor; salınımlar Φ_c altında sönümleniyor ⇒
m_eff²<0 kalıcı (ψ kondensasyonu geri tepmesi hesaba katılmadan, lineer aşama).
Fiziksel alan modu δψ_k=ũ_k/ã (Nb) → kozmik-zaman δψ denklemi (τ frekansı (k̂h/ã)² —
Q70 debug'ında yakalanan h-faktörü düzeltmesi dahil):
- kc≲0.037: δψ büyümesi ×10⁷–10⁸ (τ≤80; oran ≤0.25/τ < √|m_eff²|/H_*=0.276 sınırı ✓).
  Bu **gerçek kütle-takyonik büyümedir** (eşik sonrası).
- kc≳0.22: büyüme yok (≤1×, adyabatik salınım).
Büyüme lineer teoriyi kendi içinde tüketir (δψ, ψ₀ ölçeğine ulaşır); ötesi bu
kapsamda NOT COMPUTABLE (Stage-5 kapalı; lattice yok).

## n_k / β_k koşulları (tamamı birlikte arandı)
ω²>0 ∧ |ω'/ω²|≪1 ∧ Wronskian korunumu (ölçeklenmiş integrasyonda sürüklenme ~10⁻¹⁰) ∧
out-adyabatik rejim. Sonuç: **yalnız 4/25 mod** (kc=13.0, 20.3, 31.9, 50.1;
β²=8.8×10⁻⁴, 1.8×10⁻⁴, 8.9×10⁻⁵, 2.1×10⁻⁵). Kalanlarda β²=None (tanımsız; sıfır değil).
Yalnız ω²>0 yeterli sayılmadı.

## λ=0.5 spot kontrolü (gerçek kütle-takyonik rejim)
Φ_c bitişten **önce** geçiliyor: m_eff²<0 süresi 0.220–0.233 efold (bitiş öncesi,
inflation içinde) + pump-only ek ~0.07 efold. Post-endpoint lineer büyüme düşük-k'da
devasa (×10⁷⁵ mertebesi 80 τ boyunca) — lineer bozulma erken; nitel sonuç:
takyonik pencere bu satırda gerçektir ama lineer takip süresi kısadır.

## Q69 ile fark özeti
| | Q69 | Q70 |
|---|---|---|
| "tachyonic" sayısı | 17/25 (qp²_final<0, yanlış H) | kütle-takyonik: **0/25** (Nb seg); ω²<0 pump-only: 15/25 (stop) |
| Fiziksel δψ büyümesi | raporlanmadı (yalnız u_k) | raporlu (yukarıda) |
| β tanımlı mod | 8 (yalnız ω²>0 koşulu) | **4** (tam koşullar) |
| Eşik sonrası | yok (Nb_end−0.05'te durdu) | kozmik-zaman devamı, geçiş Δτ=3.3×10⁻⁷ |

Kanıt: `evidence/Q70_T3_MODES.json`.
