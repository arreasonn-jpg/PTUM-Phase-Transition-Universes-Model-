# O4.4.3 — Virial Yaklaşımının Geçerlilik Sınırı

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure`

---

## 1. Formül ve türetimi

`R_Q = ṁ² / (6 H ω²)`, `ω² = m_eff² − (9/4)H²`.

Türetim (üç satır):

1. `Q = ½ ṁ² ψ²`, `D = 3H ψ̇²`.
2. `ψ = A e^{−3Ht/2} cos(ωt + φ)` ⇒ `⟨ψ²⟩ = A²/4`, `⟨ψ̇²⟩ = A²ω²/4` (tam periyot ortalaması).
3. `R_Q = ⟨Q⟩/⟨D⟩ = ṁ²/(6Hω²)`.

## 2. Dört geçerlilik koşulu

| # | Koşul | İfade |
|---|---|---|
| a | katsayılar yavaş değişiyor | `|dω²/dt| ≪ 2ω³` |
| b | osilatör var | `ω² > 0` ve `ω² ≫ H²` |
| c | çok sayıda periyot | `N_per ≥ 10` |
| d | geçiş rejimi bitmiş | genlik ve faz oturmuş |

## 3. PTUM'un kanonik arka planında ölçüm

Temsilci geometri, `T_full` penceresi, `n = 8001` örnek:

| Koşul | Ölçülen | Sonuç |
|---|---|---|
| (a) adyabatik parametre | ω² hiçbir zaman pozitif değil ⇒ tanımsız | **SAĞLANMAZ** |
| (b) `ω²/H²` | `-1.0298` (t=0), pencere boyunca maksimum aynı; `ω² > 0` oranı `0.0%` | **SAĞLANMAZ** |
| (c) periyot sayısı | `T_full` içinde `0.000`, `T_c` içinde `0.000` | **SAĞLANMAZ** |
| (d) sönümleme üssü | `3∫H dt` = `6.382` (T_full), `0.316` (T_c) | sağlanır, ama "sona eren geçiş" bir **osilasyon** geçişi değil, **tepe­lenme** geçişidir |

**Karar: `UYGULANAMAZ`.** Dört koşuldan (a), (b), (c) aynı anda
sağlanmıyor; formül PTUM penceresinde **tanımsızdır** (ω² < 0).

## 4. "%1–4 uyum" nereden geldi?

**Hiçbir PTUM satırında veya penceresinde değil.** Sabit katsayılı sentetik osilatörde:

`H = 0.01`, `m²(t) = 20.0 + 0.01·t`,
`ψ(0) = 1`, `ψ̇(0) = 0`, DOP853, `rtol = 1e−12`.

| Periyot | ω² | ω²/H² | R_sayısal | R_analitik | oran |
|---|---|---|---|---|---|
| 40 | 20.421 | 204213 | 0.008082 | 0.008161 | 0.99024 |
| 80 | 20.843 | 208428 | 0.008061 | 0.007996 | 1.00805 |
| 160 | 21.686 | 216857 | 0.007729 | 0.007686 | 1.00566 |

Maksimum sapma `0.98%`. Bu, formülün **kendi geçerlilik alanındaki**
doğruluğudur; PTUM'a taşınamaz.

## 5. Zorlanmış uyum uyarısı

`gecersiz rejimde sayisal uyum zorlanmadi: PTUM penceresinde formul karsilastirmasi YAPILMADI`

Geçersiz rejimde sayısal uyum aranmadı, üretilmedi ve raporlanmadı.

## 6. Nerede geçerli, nerede değil

| Rejim | Virial formülü |
|---|---|
| Sabit/ya vaş değişen katsayılar, `ω² ≫ H²`, ≥ 10 periyot, geçiş bitmiş | **geçerli** (sentetik test: 0.990–1.008) |
| `ω² ≤ 0` (PTUM'un tüm enerji penceresi), < 1 periyot, geçiş rejimi | **tanımsız** |

## 7. Etiketler

- formülün türetimi: `MATHEMATICALLY_PROVEN`
- PTUM penceresinde uygulanamazlığı: `ANALYTICALLY_DERIVED`
- sentetik doğrulama: `NUMERICALLY_REPRODUCED`
