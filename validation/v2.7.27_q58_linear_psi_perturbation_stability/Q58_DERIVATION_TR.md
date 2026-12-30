# Q58 — Lineer Mod Denkleminin Bağımsız Türetilmesi

**Kanonik kaynak:** `main.tex`, sha256 `0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa`
**İlgili ankrajlar:** 217–231 (metrik, T_μν), 297, 355–380 (aktivasyon Lagrangianı, eşik kutusu),
412–420 ve 503–504 (ψ hareket denklemi), 722–775 (lineer mod denklemi ve kabul kriterleri),
777–787 (boyutsuz κ).
**Kanıt:** `evidence/Q58_DERIVATION.json`, `evidence/Q58_CANONICAL_MODEL.json`

> İlke: `U_Φψ = cΦ²ψ²` **varsayılmadı**; kanonik Lagrangian'dan türetildi. Standart `δψ_k`
> denklemi **varsayılmadı**; iki bağımsız yoldan yeniden türetildi ve sayısal olarak karşılaştırıldı.

---

## 1. Kanonik Lagrangian ve potansiyel

`main.tex:355-360`:

```
L = −½ g^{μν} ∂_μψ ∂_νψ − V(Φ,ψ) ,   V(Φ,ψ) = ½ m_ψ²(αΦ²/E_th² − 1)ψ² + (λ_ψ/4)ψ⁴
```

`g^{μν}` işareti `(−+++)` (`main.tex:217`). `m_eff` tanımı `main.tex:362-364`:

```
m_eff²(Φ) = m_ψ²(αΦ²/E_th² − 1) = 2cΦ² − m_ψ² ,   c = α m_ψ²/(2E_th²)
```

**Sayısal değer:** `c = 8.669964978297253e−12` (boyutsuz).

**Eşik kutusu** (`main.tex:367-374`): `m_eff²<0 ⟺ |Φ|<Φ_c = E_th/√α`,

```
Φ_c = 2.401465382399408e18 GeV = 0.986228 M_Pl ,  E_th = 1e16 GeV ,  α = 1.7340e−5
```

**Karışık türev:** `∂²V/∂Φ∂ψ = 2 m_ψ² αΦ/E_th² · ψ = 4cΦψ`. `ψ=0`'da **tam sıfır**
(`Q58_CANONICAL_MODEL.mixed_second_derivative_zero = 0.0`). Yani ψ=0 arka planda Φ ile ψ
**lineer mertebede ayrışır**; bağlaşım yalnızca ikinci mertebeden (ψ² üzerinden) görünür. Bu,
aşağıdaki lineer mod denkleminin kaynak terimi içermemesinin nedenidir.

**Analitik–sayısal türev kontrolü:** `dV/dψ`, `d²V/dψ²`, `∂²V/∂Φ∂ψ` için göreli hatalar
`1.3e−11`, `9.0e−11`, `8.1e−12`.

## 2. Yol A — Kozmik zamanda Euler–Lagrange (kovaryant)

```
∂_μ(√(−g) g^{μν} ∂_νψ) = √(−g) V_,ψ
√(−g) = a³ ,  g^{00} = −1
⇒ −a³(ψ̈ + 3Hψ̇) = a³ V_,ψ
⇒ ψ̈ + 3Hψ̇ + V_,ψ = 0
```

ψ = 0 + δψ doğrusallaştırması: `V_,ψ = m_eff²δψ + λ_ψδψ³ → m_eff²δψ` (O(δψ)).
Uzaysal gradyan `−∇²δψ → +k²/a² δψ` (Fourier, `e^{ikx}`, comoving `k`):

```
δψ̈_k + 3H δψ̇_k + (k²/a² + m_eff²(t)) δψ_k = 0        (Yol A)
```

Bu, `main.tex:412-420` ve `503-504` ile **aynıdır**; sürtünme katsayısı **tam olarak 3H**'dir.

## 3. Yol B — Konformal zamanda mod eyleminin ikinci varyasyonu

```
ψ(η,x) = ψ̄ + ∫ d³k/(2π)³ δψ_k(η) e^{ikx}
S₂ = ∫ dη d³k [ ½|δψ_k'|² − ½(k² + a²m_eff²)|δψ_k|² ]
E−L:  δψ_k'' + 2ℋ δψ_k' + (k² + a²m_eff²) δψ_k = 0
```

`d/dη = a d/dt` ile bölerek kozmik zamana dönülür:

```
δψ̈_k + 3H δψ̇_k + (k²/a² + m_eff²(t)) δψ_k = 0        (Yol B)
```

**Eşdeğerlik:** `max_rel_diff_A_vs_B = 3.1666324138445606e−07`
(dört örneklemede `3.17e−07 … 3.10e−09`). Fark, sonlu fark/enterpolasyon kaynaklıdır; operatör aynıdır.

**Varyasyonel kontrol (S2 fonksiyoneli):** ayrık fonksiyonelin bir düğümdeki fonksiyonel türevi ile
aynı şemanın EOM artığı karşılaştırıldı → `rel_diff = 2.9329798336606276e−09`.

**Boyutlar:** `[δψ̈]=3`, `[3Hδψ̇]=3`, `[k²/a²]=2`, `[m_eff²]=2`, `[ω_k²]=2` — tüm terimler
`[GeV²]·[alan]` mertebesinde tutarlı (`Q58_CANONICAL_MODEL.dimensions`).

## 4. Kanonik değişken ve Ω²

`main.tex:733-742`:

```
X_k = a^{3/2} δψ_k
Ω_k² = k²/a² + m_eff² − (3/2)Ḣ − (9/4)H²
Ẍ_k + Ω_k² X_k = 0
```

**Kritik uyarı:** `Ω²` işareti, fiziksel tachyonic koşul (`k²/a² + m_eff² < 0`) ile **aynı değildir**;
`−(3/2)Ḣ−(9/4)H²` terimi işareti değiştirebilir. Bu pakette her mod için **her iki** nicelik ayrı
raporlanır (`omega2_f_over_mu2` ve `Omega2_f_over_mu2`).

`X`'e geçişin sayısal artıkları: `1.02e−08`, `2.61e−11`, `1.64e−08`, `7.80e−12`, `1.80e−08`,
`6.52e−12` — dönüşüm tutarlı.

## 5. Wronskian normalizasyonu

```
u = δψ :  u u̇* − u̇ u* = i/a³
X = a^{3/2}u :  X Ẋ* − Ẋ X* = i
```

Sayısal doğrulama (S2, üç zaman): `W_X = 1.0000000000000002 i`, `W_u·a³ = 1.0000000000000004 i`
(gerçek kısımlar `0`). Bu, kuantum normalizasyonunun (`main.tex:757-760`) doğru uygulandığını
gösterir.

**Ölçüm uyarısı:** muhafazakâr büyüyen rejimde iki lineer bağımsız çözüm birbirine yaklaşır ve
`|ψ|²` ölçeği nedeniyle **mutlak** W sayısal olarak anlamsızlaşır (yuvarlama tabanı `a³|ψ||ψ'|`
mertebesine çıkar). Bu nedenle drift, **X değişkeninde** ve amplifikasyon ≤ 100 olan **ilk** noktada
ölçülür; ölçülemeyen modlarda değer `null` bırakılır ve nedeni yazılır.

## 6. Vakum başlangıç koşulu (birinci mertebe WKB)

`main.tex:744-756`:

```
X = 1/√(2Ω) ,   Ẋ = (−iΩ + Ω̇/(2Ω)) X ,   Ω = r_start · H ile seçilen t_i
```

Kodda eşdeğer biçimde:

```
amp = 1/√(2ω) ,  δψ = amp ,  δψ̇ = (−3H/2 − ω̇/(2ω) − iω) δψ
```

`−3H/2` terimi `δψ = a^{−3/2}X` dönüşümünden gelir; ihmal edilirse normalizasyon bozulur
(bu, geliştirme sırasında yakalanan ve düzeltilen bir hataydı — bkz. `Q58_LIMITATIONS_TR.md` §5).

**Vakumun statüsü:** form ve normalizasyon kanonik olarak **tanımlıdır**; ancak başlangıç zamanı
`t_i` ve kabul eşikleri (adiyabatiklik < 0.1, Wronskian drift < 1e−7) **sayısal seçimlerdir**.
Bu nedenle durum: `CANONICAL_DEFINED_UP_TO_NUMERICAL_THRESHOLDS`. Sonlu zamanlı arka planda vakum
seçimi **tek değildir**; `exp(−ω/H)` mertebesinde belirsizdir.

## 7. Tachyonic koşul ve adiyabatiklik ölçütleri

```
ω_k²(t) = k²/a² + m_eff²(t)                      (fiziksel frekans karesi)
Ω_k²(t) = ω_k² − 1.5Ḣ − 2.25H²                    (kanonik değişken frekans karesi)
adiyabatiklik = |dΩ²/dτ| / (2Ω³)                  (birinci mertebe; Ω²>0 iken)
```

Kabul kuralı (`main.tex:762-775` + bu paketin pencere kuralı):

| Koşul | Eşik | Sağlanmazsa |
|---|---|---|
| Ω_f² > 0 | — | adiyabatik parçacık basisi yok → `n_k = null` |
| son andaki adiyabatiklik | < 0.1 | sayı operatorü tanımsız → `n_k = null` |
| Wronskian drift | < 1e−7 | normalizasyon doğrulanamadı → `n_k = null` |
| ölçülen pencere | ≥ 0.5 e-kat | \|β\|² yalnızca ilk koşul kalıntısı → `n_k = null` |

Son satır bu paketin **açıkça beyan edilmiş** ek kuralıdır: pencere çok kısaysa, adiyabatik rejimin
*içinde* dayatılan ilk koşulun kalıntısı geçiş genliği gibi okunamaz.

## 8. Türetmenin özeti

| Adım | Sonuç | Doğrulama |
|---|---|---|
| Kanonik potansiyel | `m_eff² = 2cΦ² − m_ψ²` | analitik = sayısal, `1.3e−11` |
| Karışık türev | `4cΦψ`, `ψ=0`'da 0 | tam sıfır |
| Hareket denklemi | `δψ̈+3Hδψ̇+(k²/a²+m_eff²)δψ=0` | iki yol, `3.17e−07` |
| Varyasyonel tutarlılık | ayrık S₂ türevi = EOM artığı | `2.93e−09` |
| Kanonik değişken | `X=a^{3/2}δψ`, `Ω²` | `1.8e−08` |
| Wronskian | `X: i`, `u: i/a³` | `2e−16` |
| Kabul kuralı | 4 koşul, hepsi zorunlu | `Q58_QUANTUM_STATUS` |
