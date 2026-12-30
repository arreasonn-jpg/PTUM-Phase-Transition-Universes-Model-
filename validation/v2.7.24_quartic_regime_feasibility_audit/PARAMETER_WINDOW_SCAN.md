# Parametre Penceresi Taraması

## 1. Tasarım

| öğe | değer |
|---|---|
| `V₀` ızgarası (GeV⁴) | `1e56, 1e58, 1e59, 1e60, 1e62, 1e63, 1e64` |
| `x₀ = ψ(t_c)/ψ₀` | `0, 0.01, 0.5, 1, 2, 3, 5` |
| `v₀ = ψ̇(t_c)/(μψ₀)` | `0, 0.5, 1, 2.372, 5, 8` |
| toplam satır | **294** (7 × 7 × 6) |
| integratör | DOP853, `rtol=1e-9`, `atol=1e-12`, `max_step=0.05` |
| çıktı ızgarası | `τ ∈ [0,40]`, 8001 nokta (`Δτ = 0.005`) |
| ek taramalar | Minkowski (`h=0`, 42 satır), azalan-`H` (9), `λ_ψ` ölçekleme (3) |
| başarısız çözüm | **0** (hepsi kaydedildi, hiçbiri gizlenmedi) |

`2.372` değeri analitik olarak `x_max = 1.5√2` veren kick'tir (`v₀ = √((e−1)/2)`, `e = 4`).

## 2. Rejim sayıları (ana tarama)

| `V₀` | QUARTIC | NON_Q | INSUFF_OSC | OVERDAMPED | FIXED_POINT | INVARIANT |
|---|---|---|---|---|---|---|
| `1e56` | **13** | 18 | 9 | 0 | 1 | 1 |
| `1e58` | **8** | 17 | 15 | 0 | 1 | 1 |
| `1e59` | **6** | 20 | 14 | 0 | 1 | 1 |
| `1e60` | **0** | 20 | 20 | 0 | 1 | 1 |
| `1e62` | **0** | 36 | 4 | 0 | 1 | 1 |
| `1e63` | **0** | 0 | 40 | 0 | 1 | 1 |
| `1e64` | **0** | 0 | 0 | **40** | 1 | 1 |

`FIXED_POINT` = `(x₀, v₀) = (1, 0)` (klasik minimumda tam dinlenme); `INVARIANT` = `(0, 0)`
(kararsız tepe). İkisi de salınım üretmez.

## 3. Aktivasyon sınırı (bu taramanın kapsamı içinde)

* Quartik satırların **tamamı** `V₀ ≤ 1e59` bölgesindedir.
* `V₀ = 1e60` ve üzerinde **hiç** quartik satır yoktur; `1e63–1e64` bölgesinde salınım bile
  oluşmaz.
* Bu, `V₀,crit = 5.444×10^62` (analitik salınım sınırı) değerinden **çok daha sıkı** bir
  gereksinimdir: salınım `1e60–1e62`'de teknik olarak vardır, ama **quartik-baskın**
  değildir (`tail_Q ≲ 1`, `w ≈ −0.19`).
* Kabaca: quartik etiket için `h = H_c/μ ≲ 2.8×10⁻²` gerekir (yüksek ölçekte `h = 2.857`,
  yani **~100 kat** fazla).

## 4. Sorulara doğrudan cevaplar

1. **Gereken minimum başlangıç genliği:** `|x| > √2` (yani `|ψ| > 1.414 ψ₀`); pratikte
   sınıflandırıcı `x₀ ≥ 2` veya büyük kick ister.
2. **Gereken başlangıç kinetik enerjisi:** `e = (x₀²−1)² + 2v₀² > 1`; `x₀ = 0` için
   `x_max = 1.5√2` hedefi `v₀ = 2.372`, `x_max = 2√2` için `v₀ = 4.899`.
3. **Threshold matching bu gereksinimle uyumlu mu?** **Hayır.** Eşik-sonrası doğal durum
   `ψ = ψ̇ = 0` → `e = 1`, `x_max = √2`, `R₄ = 1/2` (strict sınır).
4. **Hubble sönümü quartik rejimden önce dinamiği bastırıyor mu?** **Evet.** Yüksek ölçekte
   `3H_c/(2μ) = 4.286 > 1` ve `H/ω ≈ 2.0` (minimum civarı); 41/42 satır
   `OVERDAMPED_NO_OSCILLATION`.
5. **Quartik-dominant dönem sürdürülebiliyor mu?** Yalnızca `V₀ ≲ 1e59` **ve** büyük
   (rejim dışı) seed/kick ile; `τ = 40` boyunca kesintisiz (`quartic_duration_tau ≈ 40`).
6. **Pencere geniş ve kararlı mı, ince ayarlı mı?** **İnce ayarlı:** hem `V₀`'da ~5 mertebe
   aşağı inmek, hem `ψ` için rejim dışı genlik, hem de kick gerekir. Kararlılık, bulunduğu
   yerde yüksektir (solver/tolerans/ızgara/IC pertürbasyonu testleri geçti), ama **varlığı**
   ince ayarlıdır.
7. **Fiziksel olarak izinli bölge ile aktivasyon bölgesi kesişiyor mu?** Kanonik yüksek ölçek
   benchmark'ında **kesişmiyor**. Kesişim yalnızca kozmolojik olarak geçersiz `V₀ ≲ 1e59`
   + elle konan seed bölgesinde görülür.

## 5. Sınırların gerekçesi

* `V₀ ∈ [1e56, 1e64]`: makalede adı geçen iki ölçeğin (kontrol + benchmark) aralığı.
* `x₀ ≤ 5ψ₀`: kanonik 100-satır taramasının en büyük seed'i (`5ψ₀`).
* `v₀ ≤ 8`: `x_max ≈ 3.5√2` verir; daha büyük kick'ler rejim dışı kabul edildi.
* `τ_end = 40 μ⁻¹`: kanonik taramanın `20 μ⁻¹`'sinin iki katı (daha uzun süre → daha
  muhafazakâr).

## 6. Kanonik/benchmark etiketleri

Her satır `label` alanı taşır: `CANONICAL_BENCHMARK_HIGH_SCALE` (yalnızca `1e64`),
`LOW_SCALE_CONTROL` (yalnızca `1e56`), `HYPOTHETICAL_SCAN_POINT` (diğerleri).
Etiketsiz satır yoktur.
