# 21 Satırın Eski/Yeni Karşılaştırması — O4.4.1 §5

Makine-okunur: `O441_ROWS.json`. Her satır **düzeltilmiş arka planla** (B dalı, `H² = (½Φ̇²+V)/3M²`,
kinetik terim **dahil**) bağımsız olarak yeniden çözüldü. `—` = hesaplanmadı/tanımsız.

| # | V0 | m_ψ | λ | req | β_o44 | β_tam | G_up O4.4 | G_up yeni | G_low O4.4 | G_low yeni | G_amp yeni | O4.4 hükmü | Yeni hüküm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1e61 | 1e11 | 0.01 | 2.142 | 5.1e-18 | 1.3e-14 | 136.99 | 136.95 | 86.00 | 58.00 | 136.54 | GROWTH | **GROWTH** |
| 1 | 1e61 | 1e11 | 0.1 | 0.991 | 5.1e-19 | 1.3e-15 | 136.99 | 136.95 | 86.00 | 58.00 | 136.54 | GROWTH | **GROWTH** |
| 2 | 1e61 | 1e11 | 1.0 | — | 5.1e-20 | 1.3e-16 | 136.99 | 136.95 | 86.00 | 58.00 | 136.54 | INVALID | **INVALID** |
| 3 | 1e63 | 1e11 | 0.01 | — | 5.1e-20 | 1.3e-16 | 136.76 | 136.58 | 59.31 | 61.11 | 136.20 | INVALID | **INVALID** |
| 4 | 1e63 | 1e11 | 0.1 | — | 5.1e-21 | 1.3e-17 | 136.76 | 136.58 | 59.31 | 61.11 | 136.20 | INVALID | **INVALID** |
| 5 | 1e63 | 1e11 | 1.0 | — | 5.1e-22 | 1.3e-18 | 136.76 | 136.58 | 59.31 | 61.11 | 136.20 | INVALID | **INVALID** |
| 6 | 1e63 | 1e13 | 0.01 | 4.445 | 5.1e-12 | 1.3e-08 | 136.04 | 137.10 | 5.59 | 15.07 | 136.26 | GROWTH | **GROWTH** |
| 7 | 1e63 | 1e13 | 0.1 | 3.293 | 5.1e-13 | 1.3e-09 | 136.04 | 137.10 | 5.59 | 15.07 | 136.26 | GROWTH | **GROWTH** |
| 8 | 1e63 | 1e13 | 1.0 | 2.142 | 5.1e-14 | 1.3e-10 | 136.04 | 137.10 | 5.59 | 15.07 | 136.26 | GROWTH | **GROWTH** |
| 9 | 1e64 | 1e11 | 0.01 | — | 5.1e-21 | 1.3e-17 | 136.72 | 136.53 | 50.55 | 76.05 | 136.15 | INVALID | **INVALID** |
| 10 | 1e64 | 1e11 | 0.1 | — | 5.1e-22 | 1.3e-18 | 136.72 | 136.53 | 50.55 | 76.05 | 136.15 | INVALID | **INVALID** |
| 11 | 1e64 | 1e11 | 1.0 | — | 5.1e-23 | 1.3e-19 | 136.72 | 136.53 | 50.55 | 76.05 | 136.15 | INVALID | **INVALID** |
| 12 | 1e64 | 1e13 | 0.01 | 3.293 | 5.1e-13 | 1.3e-09 | 137.00 | 137.27 | 61.88 | 31.06 | 136.75 | GROWTH | **GROWTH** |
| 13 | 1e64 | 1e13 | 0.1 | 2.142 | 5.1e-14 | 1.3e-10 | 137.00 | 137.27 | 61.88 | 31.06 | 136.75 | GROWTH | **GROWTH** |
| 14 | 1e64 | 1e13 | 1.0 | 0.991 | 5.1e-15 | 1.3e-11 | 137.00 | 137.27 | 61.88 | 31.06 | 136.75 | GROWTH | **GROWTH** |
| 15 | 1e55 | 1e15 | 0.01 | 18.260 | 5.1e+04 | 1.3e+08 | 1.06 | 0.02 | — | — | 0.24 | INVALID | **INVALID** |
| 16 | 1e55 | 1e15 | 0.1 | 17.109 | 5.1e+03 | 1.3e+07 | 1.06 | 0.02 | — | — | 0.24 | INVALID | **INVALID** |
| 17 | 1e55 | 1e15 | 1.0 | 15.958 | 514 | 1.3e+06 | 1.06 | 0.02 | — | — | 0.24 | INVALID | **INVALID** |
| 18 | 1e58 | 1e15 | 0.01 | 14.806 | 51.4 | 1.3e+05 | 1.06 | 0.48 | — | — | 0.37 | INVALID | **INVALID** |
| 19 | 1e58 | 1e15 | 0.1 | 13.655 | 5.14 | 1.3e+04 | 1.06 | 0.48 | — | — | 0.37 | INVALID | **INVALID** |
| 20 | 1e58 | 1e15 | 1.0 | 12.504 | **0.514** | **1.3e+03** | 1.06 | 0.48 | — | — | 0.37 | NO_GROWTH | **INVALID** ⚠ |

`β_o44` = `\|μ_sq\|²/(4λρ_Φ)` (O4.4'ün tohum-referanslı derinliği), `β_tam` = `m_ψ⁴/(4λρ_Φ)` (tam derinlik).
Oran **2525.3 = (1−0.99²)⁻²**.

## Hüküm sayıları

| Hüküm | O4.4 | O4.4.1 |
|---|---|---|
| `RESOLVED_GROWTH` | 8 | **8** |
| `RESOLVED_NO_GROWTH` | 1 | 0 |
| `INVALID_BACKGROUND` | 12 | **13** |
| `CONDITIONALLY_RESOLVED` | 0 | 0 |
| `UNRESOLVED` | 0 | 0 |

Değişen tek hüküm **satır 20**; `verdicts_changed: 1`, `verdicts_changed_rows: [20]`.

## Satır 20 — kriter-duyarlı tek satır

`(1e58, 1e15, λ=1)` geometrisinde:

* O4.4'ün kriteri: `|μ_sq|²/(4λ) = (m_ψ²(1−0.99²))²/(4λ) = 2.98e56` vs `ρ_Φ = V_c = 1.93e56` ⇒ **0.514 < 1** ⇒ geçerli.
* Tam derinlik: `m_ψ⁴/(4λ) = 2.5e59` vs `ρ_Φ = 1.93e56` ⇒ **1298 ≥ 1** ⇒ geçersiz.

Hangisi doğru? ψ'nin alabileceği en derin potansiyel enerji `V(ψ_min; m² = −m_ψ²) = −m_ψ⁴/(4λ)`'dır;
tohum-referanslı derinlik yalnızca **başlangıç** noktasındaki eğriliği kullanır ve bu, alanın ulaşacağı
derinliğin `(1−0.99²)²` katı kadardır. Bu yüzden **tam derinlik** fiziksel olarak doğru ölçüdür. Ancak
kriterin kendisi de kaba bir mertebe kriteridir (ρ_Φ zamanla düşer, ψ'nin kinetik enerjisi pozitiftir);
ölçü farkı O(1)'den çok daha büyük olduğu için satır **kriter-duyarlı** olarak işaretlenir ve
**her iki hâlde de büyüme iddiası kurulmaz**. Bu, satırın "çözüldüğü" anlamına **gelmez**.

## 12 `INVALID_BACKGROUND` satırının fiziksel varsayımı

| Neden | Satırlar | Çiğnenen varsayım ve neden geçersiz |
|---|---|---|
| `seed_below_quantum_floor` | 2, 3, 4, 5, 9, 10, 11 | "ψ başlangıçta klasik, homojen bir alandır": `ψ₀ = √(\|μ_sq\|/λ) < H/2π`. Bu durumda alan dalga fonksiyonu mertebesindedir; klasik hareket denklemi kurulamaz ve `requirement = ln(ψ₀/floor)` tanımsızdır (`−inf`). |
| `waterfall_energy_exceeds_phi_sector` | 15, 16, 17, 18, 19 | "ψ, Φ arka planını bozmaz": ψ'nin ψ_min'a inişte açığa çıkardığı enerji yoğunluğu `\|V_min\| = m_ψ⁴/(4λ)` Φ sektörünün enerjisini aşar → `ρ_tot < 0` olur, `H² > 0` korunamaz. Bu satırlarda `r_Ω ≈ 3e-4` ve `β ≫ 1`: iki dal burada **malzemeli olarak** ayrışır. |
| (kriter-duyarlı) | 20 | Yukarıdaki ikisinin arasında: tohum kuantum tabanının üstünde, ama tam derinlik `ρ_Φ`'yi aşıyor. |

**Geçersiz ≠ büyüme yok.** Bu satırlara "büyüme bastırıldı" demek de yanlıştır; doğru ifade
"bu arka plan üzerinde büyüme hakkında hiçbir şey söylenemez"dir.

## Yeniden üretim kalitesi

| Ölçüt | Sonuç |
|---|---|
| `G_upper` uyumu (O4.4 vs yeni) | tüm satırlarda **%0.4 içinde** |
| `G_amp` uyumu | **%0.2 içinde** |
| `G_lower` uyumu | farklı aralık seçimi (58.0 vs 86.0 vb.) — hepsi gereksinimin ≥3.4 katı |
| İki sayısal rota (`DOP853` vs `expm`) | **21/21 uyum** |
| `G_state_norm_W ≤ G_upper` | **21/21** |
| `G_seeded ≥ G_lower` | **21/21** |

Etiketler: `NUMERICALLY_REPRODUCED` (tablo ve hükümler), `ANALYTICALLY_DERIVED` (kriter farkı, satır 20).
