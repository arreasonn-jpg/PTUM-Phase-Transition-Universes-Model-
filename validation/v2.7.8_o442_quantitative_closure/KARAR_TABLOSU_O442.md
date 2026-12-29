# Nihai Karar Tablosu ve Yedi Yanıt

**Kaynak JSON:** `O442_CLAIMS.json`, `O442_ANSWERS.json` · **Zorunlu etiket sözlüğü:**
`MATHEMATICALLY_PROVEN` / `ANALYTICALLY_DERIVED` / `NUMERICALLY_REPRODUCED` /
`CONDITIONALLY_SUPPORTED` / `UNRESOLVED` / `RETRACTED`

---

## 1. Yedi soruya doğrudan yanıt

| # | soru | yanıt | etiket |
|---|---|---|---|
| 1 | Grönwall infimumu hangi kümede sıfırdır? | **Yalnızca Set A** (diyagonal aile). Set B'de noktasal infimum `α(A) < 0`; Set C döngüsel | `MATHEMATICALLY_PROVEN` |
| 2 | `−3H/2` neden geçersiz? | Set A'da geçersiz; **Set B'de `m² ≥ 9H²/4` için tam doğru**. Sorun değerin kendisi değil, **küme atfı** | `MATHEMATICALLY_PROVEN` |
| 3 | 2525.19 gerçek oranı mı değiştirir? | **Yalnızca derinlik oranını.** `β = ρ_ψ/ρ_Φ` 2525 ile çarpılmaz; faktör `D_full/D_ref`'tir | `MATHEMATICALLY_PROVEN` |
| 4 | Satır 20 gerçekten geçersiz mi? | **Evet** — `β_seed = 2.529 > 1`, daha `t=0`'da; 2525.19 gerekli değil | `NUMERICALLY_REPRODUCED` |
| 5 | `−0.394` / `+0.0485` kaynağı? | **`Φ̇₀`**: 0 vs `−V'/(3H)`. `−0.391370` (fark %0.78) ve `+0.048510` (fark 1.4e-6) yeniden üretildi | `NUMERICALLY_REPRODUCED` |
| 6 | Aynı pencerede net aktarım? | `−2.286e53` (rest) / `+5.553e53` (slowroll) / `+5.685e52` (P01) — **işaret tohuma bağlı** | `CONDITIONALLY_SUPPORTED` |
| 7 | Hangi iddialar korunur/koşullu/geri çekilir? | §3 ve §4 aşağıda | `ANALYTICALLY_DERIVED` |

---

## 2. O4.4.2 iddiaları — her biri tek etiketle

| ID | iddia | etiket | doğrulama yolları |
|---|---|---|---|
| **O442-1** | Sabit `A` için `inf_{W>0} μ_W = α(A)` (tam) | `MATHEMATICALLY_PROVEN` | alt sınır (spektral yarıçap) + erişilebilirlik (Jordan/özvektör) + 3 rejimde kör optimizasyon |
| **O442-2** | O441-6'nın "0 (`m²>0`)" sonucu yalnızca Set A için doğru | `MATHEMATICALLY_PROVEN` | `κ₀=√m²` kapalı form + `α<0` |
| **O442-3** | `−3H/2`, Set B'de `m² ≥ 9H²/4` için **tam** doğru | `MATHEMATICALLY_PROVEN` | Jordan tabanı + sayısal (`μ*−α ≈ 0`) |
| **O442-4** | Set C döngüseldir: `D=Φ⁻¹ ⇒ μ ≡ 0` | `MATHEMATICALLY_PROVEN` | cebir + sayısal (`max|μ_C| = 0`) |
| **O442-5** | Set D: en iyi sabit `W`, `∫α` tabanına inemez | `ANALYTICALLY_DERIVED` | koni optimizasyonu + ızgara taraması |
| **O442-6** | `2525.19 = D_full/D_ref = (1−ρ²)⁻²` (derinlik oranı) | `MATHEMATICALLY_PROVEN` | sembolik + sayısal (satır 20) |
| **O442-7** | 2525.19 ancak `ρ_Φ` sabitken orana uygulanır; fiziksel geri tepme büyüklüğü değil | `MATHEMATICALLY_PROVEN` | `ρ_Φ` sadeleşmesi + tutarsız eşleştirme analizi |
| **O442-8** | Satır 20 gerçekten geçersiz (`β_seed > 1`) | `NUMERICALLY_REPRODUCED` | yörünge enerjisi + `D_full/ρ_Φ` kriteri |
| **O442-9** | `−0.394` ↔ `+0.0485` farkı ilk hızdan | `NUMERICALLY_REPRODUCED` | iki tohum iki sayıyı üretir + `Φ̇₀` taraması |
| **O442-10** | `≤0.015` farklı pencerede (`20.23 T_c`) | `NUMERICALLY_REPRODUCED` | `T_full/T_c` + `T_full` değeri `0.014995` |
| **O442-11** | `R_Q = ṁ²/(6Hω²)` (adiyabatik) | `MATHEMATICALLY_PROVEN` | türetim + sentetik osilatör (%1) |
| **O442-12** | PTUM penceresinde `R_Q` virial oranı değil | `ANALYTICALLY_DERIVED` | `ω²<0` tanısı + tohum/pencere duyarlılığı |
| **O442-13** | O4.4 ve O4.4.1'in tohumları P01 ön-kayıtlı tohum değil | `ANALYTICALLY_DERIVED` | P01 metni (`state_at_field_value`) + kanonik tohumun kurulması |
| **O442-14** | Kanonik P01 tohumu iyi koşullu (`ε_H = 0.988`) | `NUMERICALLY_REPRODUCED` | 60 e-kat + olay çözümü |
| **O442-15** | Satır kararları tohumdan bağımsız | `CONDITIONALLY_SUPPORTED` | 8 satır × 3 tohum, `max_spread = 1.641` |
| **O442-16** | "Net enerji aktarımı küçüktür" fiziksel sonuç **değildir** | `RETRACTED` | aynı pencerede işaret değişimi + pencere taraması |

**Etiket dağılımı:** `MATHEMATICALLY_PROVEN 7` · `ANALYTICALLY_DERIVED 3` ·
`NUMERICALLY_REPRODUCED 4` · `CONDITIONALLY_SUPPORTED 1` · `RETRACTED 1` · `UNRESOLVED 0`.

---

## 3. O4.4.1 iddialarına düzeltmeler

| O4.4.1 | eski ifade | yeni ifade | etki | etiket |
|---|---|---|---|---|
| **O441-6** | noktasal infimum `γ` (`m²<0`), `0` (`m²>0`) | Set A için doğru; Set B'de `α(A)`; Set C döngüsel | **kapsam düzeltmesi** (iddia korunur) | `MATHEMATICALLY_PROVEN` |
| **O441-7** | O4.4'ün `−3H/2`'si geri çekildi | Set A'da yanlış, **Set B'de osilatris rejimde tam doğru** → "yanlış atıf" | **kısmi geri alma** | `MATHEMATICALLY_PROVEN` |
| **O441-18 / 2525.3** | "derinlik oranı 2525.3, satır 20'yi geçersiz kılar" | Sayı `2525.18876` doğru, **ama** `ρ_Φ`'yi `Φ_c`'de sabitlemek oranı *üst sınır* yapar; satır 20 zaten `t=0`'da geçersiz | **ifade düzeltmesi** (sonuç korunur, gerekçe değişir) | `MATHEMATICALLY_PROVEN` |
| **enerji** | "net enerji aktarımı küçük (`≤0.015`)" | Pencere ve tohuma bağlı; `T_c`'de işaret değiştirir; `ω²<0` olduğundan virial oranı değil | **koşullu hale getirme** | `CONDITIONALLY_SUPPORTED` |

---

## 4. O4.4'ün 16 iddiasının durumu (değişmedi)

O4.4.1'de verilen dağılım **korunur**: **11 KEPT**, **4 KEPT_WITH_CORRECTED_SCOPE**
(O44-2, O44-3, O44-9, O44-14), **1 RETRACTED** (O44-6). O4.4.2 bu dağılımı değiştirmez;
yalnızca `O44-13`'ün (satır 20) gerekçesini netleştirir.

---

## 5. Satır kararları — bağımsız yeniden üretim

| sınıf | satırlar | sayı |
|---|---|---|
| `RESOLVED_GROWTH` | 0,1,6,7,8,12,13,14 | **8** |
| `INVALID_BACKGROUND` — tohum kuantum tabanı altı | 2,3,4,5,9,10,11 | **7** |
| `INVALID_BACKGROUND` — tohum enerjisi Φ sektörünü aşıyor | 15,16,17,18,19,20 | **6** |
| **toplam geçersiz** | | **13** |

O4.4.1: `{INVALID_BACKGROUND: 13, RESOLVED_GROWTH: 8}` → **birebir aynı**
(`combined_reproduces_o441_counts = true`). Ancak gerekçe ayrıştırması **yenidir**:
geçersizliğin 6/13'ü derinlikten değil, **tohumun kendi enerjisinden** gelir.

---

## 6. Sabit sınırlar (değişmedi)

| kalem | durum |
|---|---|
| PR #36 | **OPEN** |
| PR #37 | **DRAFT** |
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Gate 9 | **NOT MET** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED** (v1.0 hash korunmuş, v1.1 açılmadı) |
| O4–O4.4.1 | **salt-okunur** |
| Fiziksel doğrulama | **ilan edilmedi** |

---

## 7. Başarı ölçütü

Bu paketin başarı ölçütü **pozitif bir sonuç üretmek değil**, hesaplamaların **aynı fiziksel
tanımlar altında yeniden üretilebilir** olmasıdır. Sonuç:

* üç kritik sayının üçü de bağımsız olarak yeniden üretildi (`−0.3914`, `+0.048510`, `+0.014995`);
* ikisinin kaynağı **düzeltildi** (O4.4'ün tohumu; O4.4.1'in 2525 yorumu);
* bir iddia **geri çekildi** (`O442-16`);
* hiçbir kapı durumu değişmedi, hiçbir yeni fizik ilan edilmedi.
