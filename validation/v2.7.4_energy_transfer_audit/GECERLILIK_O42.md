# O4.2 — Geçerlilik, Yanlışlanabilirlik ve Her Sonuç İçin Sınırlar

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 6 (her sonuç için parametre bölgesi, zaman aralığı, hata sınırı, gerekli başlangıç
koşulları, sonlu hacim bağımlılığı, lineer yaklaşımın kırılma koşulu, enerji-aktarımı yorumunun sınırı)
**Etiket:** `DERIVED_WITH_APPROXIMATIONS`
**Kaynak JSON:** `O42_VALIDITY.json`

## 1. Neden ayrı bir belge

Bir sonuç "doğru" olduğu için değil, **hangi bölgede** doğru olduğu yazıldığı için kullanılabilir. O4.2'nin
her alt sonucu için yedi alan ayrı ayrı doldurulmuştur; boş alan bırakılmamıştır. Aşağıdaki tablo JSON'un
birebir dökümüdür.

## 2. Sonuç × yedi sınır alanı

### ψ = 0 invariance  ·  `MATHEMATICALLY_PROVEN`

- **Bölge:** all (Φ, Φ̇) and all parameter points of the model
- **Zaman aralığı:** all t
- **Hata sınırı:** none — exact identity
- **Başlangıç koşulları:** none; the statement is about the vector field
- **Sonlu hacim:** none — no spatial dependence at all
- **Lineerliğin kırılması:** not applicable
- **Yorum sınırı:** a statement about the classical homogeneous truncation, not about the universe

### linearised perturbation equation  ·  `MATHEMATICALLY_PROVEN`

- **Bölge:** |δψ| ≪ ψ_min and |δρ_ψ| ≪ ρ_Φ
- **Zaman aralığı:** until |δψ| reaches the well bottom or ρ_ψ reaches ρ_Φ
- **Hata sınırı:** O(δψ²/ψ_min²) in the potential, O(δρ/ρ) in H
- **Başlangıç koşulları:** any (δψ, δψ̇); the exponent does not depend on them, the amplitude does
- **Sonlu hacim:** k = 0 only; a lattice would add gradients and mode coupling
- **Lineerliğin kırılması:** when |δψ| ~ ψ_min, i.e. after Δρ ≈ |V_min|/2
- **Yorum sınırı:** an amplifier statement, not a transfer statement

### growth bracket G_lower ≤ G ≤ G_upper  ·  `ANALYTICALLY_DERIVED`

- **Bölge:** all rows with |Φ| ≤ A_Φ (energy conservation) and m_eff² < 0 throughout
- **Zaman aralığı:** t ∈ [0, 20/μ]
- **Hata sınırı:** rigorous bounds; the gap between them is the analytic ignorance
- **Başlangıç koşulları:** |Φ(0)| ≤ 0.99Φ_c and Φ̇ small enough that the turning point is A_Φ
- **Sonlu hacim:** none
- **Lineerliğin kırılması:** the bracket is about the exponent, not the amplitude
- **Yorum sınırı:** a bracket on an exponent; it cannot certify a final field value

### exchange term Q = ½(dm_eff²/dt)ψ²  ·  `MATHEMATICALLY_PROVEN`

- **Bölge:** all of the truncation
- **Zaman aralığı:** all t
- **Hata sınırı:** exact up to the truncation
- **Başlangıç koşulları:** ψ ≠ 0 is required; Q ∝ ψ²
- **Sonlu hacim:** none at k = 0
- **Lineerliğin kırılması:** the term is already quadratic in ψ, so it is the leading transfer
- **Yorum sınırı:** an energy exchange between two fluids, not a particle production rate

### parametric correction μ ⊃ −q²/(4A(1+A²))  ·  `ANALYTICALLY_DERIVED`

- **Bölge:** q/A ≤ 0.5 (measured error < 0.3 %)
- **Zaman aralığı:** one modulation period, |a| constant
- **Hata sınırı:** O(q⁴)
- **Başlangıç koşulları:** none; a property of the equation
- **Sonlu hacim:** none
- **Lineerliğin kırılması:** not applicable
- **Yorum sınırı:** modulation reduces the growth; it never pumps

### w = (Qy−1)/(3Qy−4y+1) and the thresholds  ·  `MATHEMATICALLY_PROVEN`

- **Bölge:** m_eff² < 0, one complete half-cycle, λ_ψ-free
- **Zaman aralığı:** one half-cycle (the averages are per half-cycle)
- **Hata sınırı:** exact given Q and y; y is not reported
- **Başlangıç koşulları:** a bounded orbit in the well
- **Sonlu hacim:** none
- **Lineerliğin kırılması:** the identities are non-linear statements about the orbit
- **Yorum sınırı:** a diagnostic of the excitation, not a cosmological equation of state

### quantum-seeded growth  ·  `UNRESOLVED`

- **Bölge:** unknown
- **Zaman aralığı:** unknown
- **Hata sınırı:** unbounded — no quantum seed exists in the code
- **Başlangıç koşulları:** absent
- **Sonlu hacim:** would dominate the answer
- **Lineerliğin kırılması:** would occur immediately
- **Yorum sınırı:** no statement is possible from this code

## 3. Yanlışlanabilirlik: her sonucu ne çürütür

Bir sonuç ancak çürütülebilir bir gözlemi varsa bilimseldir. O4.2'nin sonuçları için çürütücüler:

| sonuç | onu çürütecek gözlem |
|---|---|
| ψ = 0 değişmezliği | `ψ = 0`, `ψ̇ = 0` iken `ψ̈ ≠ 0` veren bir parametre seti: `m_eff²·0 + λ·0 ≠ 0` cebirsel olarak imkânsız |
| lineer pertürbasyon denklemi | `ψ_b = 0`'da `J[3,2] ≠ −m_eff²` çıkması; kaynak kodun Jacobian'ı ile uyuşmazlık (test edilir) |
| büyüme çemberi `G_alt ≤ G ≤ G_üst` | `|Φ| ≤ A_Φ` ihlali (enerji korunumu dışı yörünge) ya da γ'nın `|m_eff²|`'de monoton olmaması |
| değiş tokuş terimi `Q = ½(dm_eff²/dt)ψ²` | ψ sektörü sürekliliğinde sıfırdan farklı artık; kaynak kodun `waterfall_transfer_rate` ile uyuşmazlık (test edilir: 0.0) |
| parametrik düzeltme işareti | `q/A ≤ 0.5` bölgesinde monodrominin `μ > A` vermesi; `q/A ≫ 1` bölgesinde bu test **geçersizdir**, orada çürütme iddiası da kurulamaz |
| `w = (Qy−1)/(3Qy−4y+1)` | yayınlanmış bir satırda `w`'nin `y`'den yeniden üretilememesi (test edilir: 5.6e-17) |
| üç ölçütün iç içe geçmesi | `y > 18.2` olan bir satır: orada T3 ⇒ T2 çöker |
| aşırı sönümlü kapanma | — (kapalı değil; `UNRESOLVED`. Çürütülecek bir iddia yok, kapatılacak bir hesap var) |

## 4. Lineer yaklaşımın kırıldığı yer

`|δψ| ≳ ψ_min` olduğunda δψ artık "küçük" değildir ve iki şey birden olur: (i) `λ_ψψ³` terimi lineer
denklemde olmayan üçüncü mertebe katkı verir, (ii) `δρ_ψ` `ρ_Φ` ile kıyaslanabilir hale gelir ve H
değişir. Bu, `Δρ ≈ |V_min|/2` mertebesinde bir enerji birikimine karşılık gelir — ve tam bu noktada
`ENERJI_AKTARIMI_O42.md` §5.2'de işaretlenen 17 satırda `|V_min|` zaten `ρ_Φ`'dan büyüktür. Yani o
satırlarda lineer yaklaşım, **daha başlamadan** tutarsızdır.

## 5. Sonlu hacim bağımlılığı

O4.2'nin tamamı `k = 0` (homojen) truncation içindedir. Bir kafes hesabı gradyan terimleri ve modlar arası
eşleşme ekler; `μ`'nün değeri değişir, işaret teoremleri değişmez (denklem yapısı aynı kalır), ama
"ne kadar enerji aktarılır" sorusu değişir. Bu, O4.2'nin **kapsamı dışındadır** ve böyle kaydedilmiştir.

## 6. Sonuçların birbirine bağımlılığı (dürüst muhasebe)

Aşağıdaki sonuçlar birbirinden **bağımsız değildir**; aynı üç denklemden türetilirler:

- büyüme çemberi, parametrik ayrıştırma ve aşırı sönümlü köşe → aynı lineer denklemin farklı limitleri;
- `Q`'nun türetilmesi, süreklilik ve Hamiltonian rotası → aynı arka plan denklemleri;
- `w`, `R` ve `Q*` → aynı yörünge istatistiklerinin farklı momentleri.

Bağımsız rota sayısı bu yüzden 4 değil, "4 rota × 1 denklem kümesi"dir; `BAGIMSIZ_DOGRULAMA_O42.md` bunu
açıkça tartışır. Bir sonucun tekrar tekrar aynı çıkması, bağımsız olarak doğrulandığı anlamına gelmez.

## 7. Bu belgenin kanıtlamadığı şeyler

- Tablo, sonuçların **doğru** olduğunu değil, **hangi koşulda** geçerli olduğunu söyler.
- Yanlışlanabilirlik sütunu bir çürütme **prosedürü** verir; hiçbiri bu pakette çalıştırılmamıştır
  (çalıştırmak P01 olurdu).
- `UNRESOLVED` satırlarının hiçbiri "yanlış" değildir: kapatılmamışlardır.
