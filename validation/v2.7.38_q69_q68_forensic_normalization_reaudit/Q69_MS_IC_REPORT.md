# Q69 — Mukhanov–Sasaki Denetimi ve Başlangıç-Koşulu Adli Çözümlemesi

## MS sonuçları (pivot k̂=1 yerel eğimi; pencere eğiminden AYRI raporlu)
| λ | n_s^MS (pivot lokal) | n_s^HF | fark | r(k_*) | P_R(k_*)/A_s | α_s (lokal) |
|---|---|---|---|---|---|---|
| 0.02 | 0.958496 | 0.958086 | +4.10e-4 | 2.13e-2 | 1.030 | ≈−7e-4 |
| 0.10 | 0.957034 | 0.956443 | +5.91e-4 | 2.67e-3 | 1.033 | ≈−7e-4 |
| 0.50 | 0.958536 | 0.957941 | +5.95e-4 | 3.23e-4 | 1.032 | ≈−7e-4 |
| 2.00 | 0.959706 | 0.959129 | +5.78e-4 | 5.85e-5 | 1.031 | ≈−7e-4 |

- Boyutsuz tayf (n_s, r, α_s) Q68 ile ~1e-6 içinde aynı — bağımsız motor teyidi.
- Mutlak genlik: P_R(k_*)/A_s = 1.03 (kanonik A_s=2.1e-9'a göre). A_s girdisi Φ_*'de
  ε_* üzerinden normalizerken pivot eğim/düzeltmeler %3 artık bırakır; bu, SR
  yaklaşıklığının beklenen mertebesi olup normalizasyon hatası değildir.
- Pencere (k̂∈[2e-3,20], ln k̂∈[−4.61,2.81]) kuadratik regresyon eğimi pivot lokal
  eğimden λ=0.1'de −3.0e-5 ayrılır; iki nicelik **aynı şey değildir** ve öyle raporlanır.
  Q67'nin pencere-merkezli raporlaması bu yüzden pivot değerleriyle karıştırılmamalı.

## IC adli çözümlemesi: 1.6×10⁻³ mü, 2.6×10⁻⁵ mi?
Aynı boyutsuz değişken (N̄=ln(a/a_*), k̂=k/(a_*H_*)) ve frekans konvansiyonunda
(λ=0.1, q0=500, wkb2 referansı n_s=0.957034):

| IC varyantı | Δn_s (pivot lokal) | Δn_s (pencere) |
|---|---|---|
| wkb0 (Q0=500, düz) | <1e-6 | <1e-6 |
| wkb1 (Λ düzeltmeli) | <1e-6 | <1e-6 |
| deSitter-formu | <1e-6 | <1e-6 |
| Q67 order-1 (Nb_i=ln(k̂/q0), u_τ=−i·ã·q0·u) | **−2.78e-4** | −2.72e-4 |
| Q67 türevi + q-tanımlı başlangıç | **+4.95e-3** | −8e-5 (pencere) |
| wkb varyantları vs wkb2 toplam yayılımı | 2.3e-7 | — |

**Çözüm:** Çelişki çözüldü — üç sayı farklı IC bileşen kombinasyonlarının sonuçlarıdır.
- Q68'in ≤2.6×10⁻⁵ bulgusu: deSitter-formu türev + q-tanımlı başlangıç kombinasyonu.
- Q67'nin 1.6×10⁻³ iddiası: Q69'un sadık Nb çevirisinde **yeniden üretilemedi**
  (−2.8×10⁻⁴). Q67 değeri kendi R/τ uygulama konvansiyonuna (R=u/z değişkeni,
  τ-ızgara çıkarımı) bağlıdır; jenerik IC belirsizliği olarak kullanılmamalıdır.
- Baskın belirsizlik kaynağı türev formu değil, **başlangıç-zamanı tanımıdır**
  (ln(k̂/q0) vs ã≥k̂/q0): aynı türevle ±5×10⁻³ mertebesinde kayma üretir (lokal eğimde;
  pencere eğimi bu varyantta −8e-5'e büzülür — pencere/lokal ayrımı burada da önemlidir).

**Kullanılabilir IC bütçesi (Q69):** sadık çeviriyle 2.8×10⁻⁴; temiz konvansiyonlarda
≤2.3×10⁻⁷; konvansiyonlar-arası zarf ≤5×10⁻³ (yalnızca başlangıç-tanımı). MS−HF
sistematik farkı (+4…6×10⁻⁴) bu zarfın içindedir.

Kanıt: `evidence/Q69_T3_MS_IC.json`.
