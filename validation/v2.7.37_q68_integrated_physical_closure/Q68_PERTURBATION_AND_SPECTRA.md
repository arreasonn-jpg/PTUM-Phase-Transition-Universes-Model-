# Q68 — Pertürbasyonlar ve Spektrumlar (S3)

Yöntem: pivot-normalize N̄=ln(a/a_*) değişkeninde MS denklemleri
u_N̄N̄+(1−ε)u_N̄+[(k̂/ãH̃)²−F̄_z]u=0 (skaler), tensörde F̄_a=2−ε.
Başlangıç koşulları: (0) ani Ω=k̂, (1) 1. mertebe WKB, (2) 2. mertebe WKB
(Ω₂²=Ω²−Ω″/2Ω+3Ω′²/4Ω²), (3) de Sitter-formu BD. Düzeltme notu: ilk sürümdeki
türev dönüşüm hatası (u_N̄ = u_τ/ãH̃ yerine çarpma) de Sitter testinde yakalandı ve
düzeltildi; düzeltilmiş motor dS'de 0.70711'i 5 hanede veriyor.

## Sonuçlar (λ=0.02/0.1/0.5/2.0, WKB2, q0=200)
| λ | n_s(pivot) | n_s^HF | fark | α_s | r | P_R/A_s |
|---|---|---|---|---|---|---|
| 0.02 | 0.958496 | 0.958086 | +4.1×10⁻⁴ | −7.0×10⁻⁴ | 0.0213 | 1.030 |
| 0.10 | 0.957034 | 0.956443 | +5.9×10⁻⁴ | −7.8×10⁻⁴ | 0.00267 | 1.033 |
| 0.50 | 0.958537 | 0.957941 | +6.0×10⁻⁴ | −7.7×10⁻⁴ | 0.000323 | 1.032 |
| 2.00 | 0.959706 | 0.959129 | +5.8×10⁻⁴ | −7.5×10⁻⁴ | 5.9×10⁻⁵ | 1.031 |

Q67'nin fark aralığı (3.5–5.7×10⁻⁴) ile uyumlu; bizim aralığımız 4.1–6.0×10⁻⁴.

## Hata bütçesi ayrışımı (λ=0.1) — Q67 ERR-07/08 revizyonu
- IC sırası: ord0 −2.6×10⁻⁵, ord1 +2.5×10⁻⁸, ord3 (dS-formu) −7.5×10⁻⁷ (WKB2'ye göre).
  **Q67'nin "1. mertebe IC n_s'i 1.6×10⁻³ kaydırır" bulgusu bu üç bağımsız IC ile
  yeniden üretilemedi.** Q67'nin ptum_ms_modes.py'deki özgül 1. mertebe tarifi
  (q0=500, τ̂ tabanlı) farkı üretiyor görünüyor; Q68'in q0 taraması (50–5000) ile
  birlikte kanıt, IC etkisinin ≤3×10⁻⁵ olduğunu gösterir.
- Sonlu başlangıç zamanı: q0=50/1000/5000 kaymaları ≤3.5×10⁻⁷ — ihmal edilebilir.
- Pivot konvansiyonu: pencere-fiti (k̂∈[2×10⁻³,20]) pivottan +5.9…+6.5×10⁻⁴ kayar.
  Bu, baskın konvansiyon etkisidir; fiziksel değildir, makalede pivot tanımı yazılmalı.
- Çözünürlük/tolerans: rtol 10⁻⁸–10⁻¹² kayması ≤4×10⁻⁸.

Sonuç: MS bloğu VERIFIED (pivot konvansiyonu açıkça yazılmak koşuluyla).
Tensör tutarlılığı: r ≈ 16ε_H (HF) ile uyumlu; n_t pivotta r=−8n_t'den küçük sapma
(bilinen ikinci-mertebe düzeltme mertebesi) — ayrıntı S3 JSON'da.
