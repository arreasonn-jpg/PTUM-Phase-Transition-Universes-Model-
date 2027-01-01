# Varsayımlar, Geçerlilik Alanları ve Duyarlılık

**Kaynak JSON:** `O442_INIT_SENSITIVITY.json`, `O442_GRONWALL_SETS.json`, `O442_BACKREACTION.json`,
`O442_ENERGY_TRANSFER.json` · **Etiketler:** `ANALYTICALLY_DERIVED`, `CONDITIONALLY_SUPPORTED`

---

## 1. Varsayım listesi (her biri nerede kullanılıyor, ihlali neyi bozar)

| # | Varsayım | Nerede | İhlal edilirse |
|---|---|---|---|
| **A1** | `ψ = 0` dilimi: arka plan tek alanlı FRW, `H² = ρ_Φ/(3M_Pl²)` | §2 (Set D), §3 (yörünge), §4 (tüm) | `β` tanımı anlamsızlaşır; §3'ün tüm yörünge sayıları düşer |
| **A2** | ψ dinamiği **lineerleştirilmiş**: `ψ̈ + 3Hψ̇ + m_eff²ψ = 0` (kuvartik yok) | §2 (A matrisi), §4 (ψ çözümü) | `R_Q` ve `G` değerleri geçersiz; kuvartik doyum devreye girer |
| **A3** | `m_eff²(Φ) = m_ψ²(Φ²/Φ_c² − 1)`, `Φ_c` **tam olarak** `ε_H = 1` noktası | §3 (tüm derinlikler) | `Φ_ref = ρΦ_c` referansı kayar; `D_ref` değişir |
| **A4** | Sabit ağırlık `W` (Set A/B/D); Set C ayrı ve döngüsel | §2 | "infimum" hangi kümede sorusu yeniden belirsizleşir |
| **A5** | `A(t)` parçalı sürekli, `H > 0` | §2 Grönwall zinciri | zincir kurulamaz |
| **A6** | Tohum `ψ₀ = √(μ²/λ)`, `ψ̇₀ = μψ₀`, `μ² = m_ψ²(1−ρ_norm²)` | §3, §4 | `β_seed` ve `R_Q` değerleri değişir (`R_Q` ölçekten bağımsız, `β` değil) |
| **A7** | Pencere `[0, T]`, `t=0` tohum anı; dışa taşma yok | §4 | "pencere" tanımı kayar (bkz. §4 aşağıdaki duyarlılık) |
| **A8** | `Φ` yörüngesi `Φ_c`'yi ve sıfırı geçebilir (aşırı `ρ_Φ` rejimi modellenmez) | §4 (`T_full`) | `T_full` sonunda `Φ < 0`; "eşik sonrası" fizik kapsam dışı |
| **A9** | Yalnızca `ψ` ve `Φ` sektörleri; radyasyon/başka alan yok | hepsi | enerji bütçesi değişir |

**Kullanılmayan varsayımlar (açıkça):** kuantum döngü düzeltmeleri, gravitasyonel geri tepme
(`β_ρ`, `r_Ω` O4.4.1'de `1e-34` mertebesinde bulundu), ani-osilasyon/reheating, çoklu alan.

---

## 2. Sonuç bazında geçerlilik alanı

| sonuç | geçerli olduğu alan | alan dışında |
|---|---|---|
| Set B: `inf μ_W = α(A)` | **sabit** `A`, her boyut, her rejim | `A(t)` değişkende yalnızca **alt sınır** (`∫μ ≥ ∫α`) |
| Set A: `m²>0 ⇒ 0` | yalnızca `W = diag(κ₀²,1)` ailesi | tüm `W` için yanlış (`α < 0`) |
| `−3H/2` | yalnızca `m² ≥ 9H²/4` **ve** Set B | diğer rejimlerde `γ` veya `α` |
| Set C: `μ ≡ 0` | her zaman (totoloji) | bilgi değeri yok |
| `γ` sınırı (O4.4.1 `G_upper`) | geçerli üst sınır, `m² < 0` bölgesinde | "gerçek büyüme" olarak okunamaz (`e^{136.8}` vs `e^{17.3}`) |
| `2525.19 = D_full/D_ref` | her `ρ_norm ∈ (0,1)`, `m_ψ`, `λ` | "geri tepme oranı" olarak **hiçbir yerde** |
| `β_seed ≥ 1 ⇒ arka plan tutarsız` | **her** pencere, `t=0`'da | `β` tanımı A2'ye bağlı |
| `R_Q = ṁ²/(6Hω²)` | `ω² > 0`, çok periyot, sabit katsayı | `ω² < 0` (PTUM'un penceresi) → tanımsız |
| `R_Q` sayısal değerleri | lineer rejim | kuvartik/kuadratik > 1 → **tanı** |

---

## 3. Tohum duyarlılığı — satır kararları değişiyor mu?

`O442_INIT_SENSITIVITY.json`: 8 büyüme satırı × 3 tohum konvansiyonu,
`G_upper = ∫ max(0, γ(t)) dt` (`T_full` penceresi, `n=801`).

| satır | `rest` | `slowroll` | `attractor` | O4.4.1 (referans) | yayılım |
|---:|---:|---:|---:|---:|---:|
| 0 | 136.78 | 136.94 | 136.94 | 136.955 | 0.16 |
| 1 | 136.78 | 136.94 | 136.94 | 136.955 | 0.16 |
| 6 | 135.21 | 136.86 | 136.77 | 137.101 | 1.65 |
| 7 | 135.21 | 136.86 | 136.77 | 137.101 | 1.65 |
| 8 | 135.21 | 136.86 | 136.77 | 137.101 | 1.65 |
| 12 | 136.68 | 137.21 | 137.19 | 137.268 | 0.53 |
| 13 | 136.68 | 137.21 | 137.19 | 137.268 | 0.53 |
| 14 | 136.68 | 137.21 | 137.19 | 137.268 | 0.53 |

`all_stable = true`, `max_spread = 1.641`. Gerekli eşik satır başına `2–13` mertebesindedir;
`G_upper` üç tohumda da `≥ 135` → **satır kararları tohum konvansiyonundan bağımsızdır**.
`slowroll` sütunu O4.4.1'in değerleriyle `±0.05` içinde örtüşür (O4.4.1 `n=2001` kullanmıştı).
`CONDITIONALLY_SUPPORTED` (koşul: karar `G_upper ≫ gerekli`).

**Not:** `G_upper`'ın kendisi tohumdan `~1.6` değişir; bu, `R_Q`'nun `~%100` değişmesiyle
karşılaştırıldığında küçüktür — yani *büyüme kararları* sağlam, *enerji oranı* sağlam değil.

---

## 4. Pencere duyarlılığı (en zayıf halka)

`R_Q`, `T/T_c ∈ {0.25, 0.5, 1, 2, 4, 8}` için: `−13.32, −4.74, −0.391, +0.074, −0.028, −0.038`.

Bu, `R_Q`'nun **pencere seçimine işaret değiştirecek kadar duyarlı** olduğunu gösterir. Sebep:
ψ aşırı sönümlü (`ω² < 0`), pencere içinde periyot yok, `Q`'nun işareti `Φ`'nin sıfır geçişine
bağlı. **Sonuç:** pencere belirtilmeden `R_Q` raporlanamaz; pencere belirtilse bile lineer
rejim varsayımı (A2) ihlal edildiği için fiziksel büyüklük olarak sunulamaz.

---

## 5. Bu sonuçları ne çürütürdü?

| sonuç | çürütücü gözlem |
|---|---|
| Set B = `α` | `μ_W < α` veren bir `W` (300 rastgele denemede çıkmadı) |
| `2525.19 = (1−ρ²)⁻²` | farklı `ρ_norm`'da oranın `(1−ρ²)⁻²`'den sapması (her `ρ` için kimlik) |
| `β_seed > 1 ⇒ tutarsız` | tohum enerjisinin arka planı bozmadığı bir çözüm (tam sistemin sayısal çözümü) |
| `Φ̇₀` uyuşmazlığın kaynağı | aynı `Φ̇₀` ile iki farklı `R_Q` üretilmesi (altı integratör ayarında üretilmedi) |
| satır kararları tohumdan bağımsız | `G_upper`'ın gerekli eşiğin altına indiği bir tohum (üçünde de inmedi) |

---

## 6. Kapsam sınırları (bilinçli olarak yapılmayanlar)

1. Yeni fiziksel kampanya, tarama, optimizasyon **yok**.
2. Kapı durumları **değiştirilmedi**: Gate 5 NOT MET, Gate 6 NOT MET, Gate 8 PARTIAL,
   Gate 9 NOT MET; Stage-5 CLOSED; P01 NOT STARTED.
3. O4–O4.4.1 dosyaları **değiştirilmedi** (salt-okunur kopyalar, `O442_INVARIANCE.json` ile doğrulandı).
4. Fiziksel doğrulama **ilan edilmedi**.
5. `create_initial_conditions` (L1067–1104) fonksiyonunun `Φ_c − offset` (eşiğin altı) ve
   `ε_V` tabanlı yedek kullanması ile ön-kayıt metninin (`state_at_field_value`, eşiğin üstü)
   arasındaki ayrışma **not edildi**, çözülmedi — bu O4.4.2'nin kapsamı dışındadır ve
   kapı durumunu etkilemez.
