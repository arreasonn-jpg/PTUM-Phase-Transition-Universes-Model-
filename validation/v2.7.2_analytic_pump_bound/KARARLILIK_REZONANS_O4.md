# O4 — Kararlılık ve Rezonans Bölgesi Analizi

Soru: P01 hacminde **parametrik pompa / rezonans** var mı, varsa hangi bantlarda?
Cevap kısa: **Mathieu indirgemesi yazılabiliyor, ama ızgaranın tamamı tachyonik şeritte (`a<0`) düşüyor;
bant yapısı yok.** Aşağıda bunun türetimi, sayıları ve sınırları.

---

## §1 Etkin frekansın zaman bağımlılığı

```
ω_ψ²(t) = m_ψ²(Φ²(t)/Φ_c² − 1)                                                     (D5')
```

- `|Φ| > Φ_c` (geçiş öncesi): `ω_ψ² > 0`, mod osilatör.
- `|Φ| = Φ_c`: `ω_ψ² = 0`, kritik.
- `|Φ| < Φ_c`: `ω_ψ² < 0`, **tachyonik**.

Φ'nin kendi dinamiği: `m_Φ² = 2λ_φV₀/M_Pl²`, sönüm `H_c`, ve **`H_c/m_Φ = 0.4007` her V₀'da sabit** —
yani Φ, V₀ ne olursa olsun **aynı sönüm oranıyla** salınır. Bu, ızgaranın "V₀ merdiveni"nin Φ dinamiğini
tarama değil, yalnızca `m_ψ/H` oranını kaydırma olduğunu gösterir.

## §2 Rezonans parametresi

`Φ = A_Φ sin(m_Φ t)`, `ρ_A ≡ A_Φ/Φ_c`:

```
ω_ψ² = ω̄²(1 + h cos 2m_Φt),   ω̄² = m_ψ²(ρ_A²/2 − 1),   h = −(ρ_A²/2)/(ρ_A²/2 − 1)    (D13)
a = (m_ψ/m_Φ)²(ρ_A²/2 − 1),   q = −(m_ψ/2m_Φ)²ρ_A²                                 (D14)
```

**Pompa frekansı `2m_Φ`.** Asal rezonans koşulu: `a ≈ 1`, yani `m_ψ²(ρ_A²/2−1) ≈ m_Φ²`.

**Genlik nereden geliyor?** Enerji korunumundan (D15): geçişin bıraktığı `V_eff(Φ_c)` Φ salınımına gider ⇒

```
ρ_A = √(2V_eff(Φ_c))/(m_ΦΦ_c) = 0.995156      (45/45 ızgara noktasında AYNI, V₀'dan bağımsız)
```

## §3 Sonuç: `a < 0` her noktada

| Nicelik | Değer | Anlam |
|---|---|---|
| `ρ_A` (var) | `0.9952` | enerji korunumundan |
| `a ≥ 0` için gereken | `√2 = 1.4142` | (D14) |
| açık | **0.419** | %42 daha genlik = **2.02× daha enerji** |
| asal rezonans için gereken | `√(2(1+(m_Φ/m_ψ)²))` = `1.4142 … 116.2` | ızgaranın köşesine göre |
| ölçülen `a` | **−7.48×10¹² … −7.48×10⁻⁵** | **45/45 negatif** |
| ölçülen `q` | `−3.67×10¹² … −0.37` | |

**Yorum.** `a<0` bölgesi Mathieu kararlılık diyagramında **tachyonik şerit**tir: büyüme, bantlar arasındaki
ince dilimlerde değil, **şeridin tamamında** üstel olarak gerçekleşir ve oranı `|ω̄|`'dir. Bu, §3'te
(G=`∫λdt`) sınırladığımız büyümenin ta kendisidir. Yani:

> P01 hacminde "rezonans" diye adlandırılabilecek bir mekanizma **yoktur**; olan şey **negatif kütle
> büyümesidir** ve zaten sınırı türetilmiştir.

## §4 Geniş ve dar rezonans ayrımı

Geniş/dar rezonans ayrımı `a>0` ve `|q|` küçük varsayar; burada:

- `a<0` ⇒ ayrım **konu dışıdır** (çözülmemiş değil, geçersiz).
- `a>0`'a geçmek için gereken ek enerji `2.02×`; bu, model içinde **yoktur** (Φ'ye enerji enjekte eden bir
  mekanizma tanımlı değil).
- Varsayımsal olarak `a≈1` ve `|q|≫1` olsaydı, `|q| = (m_ψ/2m_Φ)²ρ_A²` ızgarada `0.37 … 3.7×10¹²`
  olurdu; bu, Mathieu diyagramının "yarı-klasik" köşesidir ve orada bantlar **üstel dar**dır
  (genişlik ~ `q^{−n}`). Yani varsayımsal durumda bile **dar rezonans** beklenirdi, geniş değil.

## §5 Arka plan genişlemesinin ve genlik sönümünün etkisi

| Etki | Nicelik | Sonuç |
|---|---|---|
| Hubble sönümü | `3Hψ̇` | büyütme üssünü `m − 3H/2`'ye indirir (D6); `m_ψ/H = 0.03 … 10⁷` aralığında **marjinal olabilir** |
| Aşırı sönümlü köşe | `m_ψ/H < 1` | `λ ≈ m²/3H`; ızgarada 7 nokta (`m_ψ=10¹¹`, `V₀ ≥ 10⁶¹`) burada ve bunlarda **klasik kesiklik zaten geçersiz** |
| Φ genliğinin sönümü | `H_c/m_Φ = 0.4` | Φ salınımı sönümlü ama birkaç salınım yapacak kadar uzun ömürlü |
| Kuyunun derinleşmesi | `ψ_min ∝ |Φ|→0` | uyarılmayı `ψ_min^{−3}` ile siler (D19) ⇒ **quartic faz geçicidir** |
| Pencere/ölçek asimetrisi | kampanya / Φ periyodu | `5.9×10⁻⁶ … 1853`; köşeye göre "tek geçiş" ya da "çok geçiş" |

**Kritik:** `Q−1 ∝ ψ_min^{−3}` (D19) olduğu için `Q>2` sağlayan her satır, kuyu derinleşmeye devam ettikçe
`Q→1`'e döner. Yani "quartic bölge" bir **çekici değil, geçici bir uyarılmış hâldir**.

## §6 Lineer yaklaşımın geçerlilik sınırı

| Koşul | İfade | Nerede bozulur |
|---|---|---|
| Lineerlik | `|δψ| ≪ ψ_min` | `ψ ~ ψ_min` olduğunda; yani büyümenin **hemen** başında (bu yüzden `G` sınırı yalnızca "ulaşabilir mi" sorusuna cevap verir) |
| Adyabatiklik | `𝒜 ≪ 1` | geçiş noktasında anlık olarak `𝒜 → ∞` (tek nokta, ölçü sıfır) |
| Yavaş değişen kütle (virial) | `|d ln m_eff²/dt| ≪ ω` | yayımlanmış `w` ölçümünde **~%2 sistematik** (0.3736 vs 0.3810) |
| Homojenlik | `k` modu yok | yapısal: kodda `k` yok (`InflationInitialConditions.psi_k` alanı tanımlı ama Task-1 taraması kullanmıyor) |

## §7 Analitik olarak çözülen özel limitler

| Limit | Çözüm | Beklenen `Q`, `R`, `w` | Kullanım |
|---|---|---|---|
| Sabit negatif kütle, `H=0`, `λ_ψ→0` | `ψ ∝ e^{m_ψt}` | — | (D6) testi |
| `H > 0`, `λ_ψ = 0` | Bessel fonksiyonları (aşırı sönümlü de Sitter tachyonu) | — | `λ` kökü bunun büyüme üssüdür |
| Saf quartic (`m_eff²=0`), `H=0` | `ψ = A cn(Ωt, 1/√2)`, `Ω = A√λ_ψ` | `R=1`, `w=1/3`, `Q→∞` | C4 kontrolü |
| İzleme çözümü `ψ → ψ_min` | statik | **`Q=1`**, `R=0`, `w→?` | S5; yayımlanmış `Q≈1.0000` satırları |
| Kuplaj kapalı (`α→0`) | `m_eff² = −m_ψ²` sabit; pompa yok | `W_pump=0` | C3 kontrolü |
| `H=0`, `Φ` sabit, çift kuyu | enerji korunumu; `A ≤ √2ψ_min` (bariyer üstünden başlama) | `Q ≈ 1.6 < 2` | **T1'in neden zor olduğunun kanıtı** |

Son satır önemlidir: bariyer tepesinden (ψ=0) sıfır hızla bırakılan bir alan `0 … √2ψ_min` arasında salınır
ve `Q ≈ ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩) ≈ 1.6` verir — **`Q>2`'yi geçmez**. Yani *en iyi* durumda bile sıfıra yakın bir
tohum `Q>2` üretmez; `Q>10` üretmek için alanın başlangıçta kuyunun **çok üstünde** olması gerekir. Bu,
yayımlanmış gözlemle (`yalnızca 5ψ₀ tohumu geçiyor`) niceliksel olarak uyuşur.
