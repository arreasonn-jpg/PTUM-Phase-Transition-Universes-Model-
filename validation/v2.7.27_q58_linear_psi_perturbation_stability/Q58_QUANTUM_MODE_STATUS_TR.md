# Q58 — Kuantum Mod Durumu: Vakum, Normalizasyon, Parçacık Sayısı

**Kanıt:** `evidence/Q58_QUANTUM_STATUS.json`, `evidence/Q58_MODES.json`, `evidence/Q58_DECISION.json`
**Karar:** `QUANTUM_PRODUCTION_NOT_COMPUTABLE`

> İlke: **Klasik lineer çözüm ≠ kuantum üretim.** Klasik büyüme hızı hesaplanmış olması, parçacık
> üretiminin hesaplandığı anlamına gelmez. Bu bölümde `n_k` yalnızca kanonik kabul koşulları
> sağlandığında verilir; aksi halde **`null`** döner ve nedeni yazılır.

---

## 1. Vakum tanımı — kanonik olarak ne var, ne yok

| Öğe | Kanonik kaynak | Durum |
|---|---|---|
| Vakumun **formu** (birinci mertebe WKB) | `main.tex:744-756` | **VAR** |
| **Normalizasyon** (`XẊ*−ẊX* = i`) | `main.tex:757-760` | **VAR** |
| Başlangıç zamanı `t_i` | `main.tex:744-747`: kriter var, **sayı yok** | `CONDITIONALLY_ASSUMED` (`ω = r_start H`, `r_start=100`) |
| Adiyabatiklik eşiği | `main.tex:762-775`: eşik kavramı var | sayısal seçim (`0.1`) |
| Wronskian drift eşiği | aynı yer | sayısal seçim (`1e−7`) |
| Fiziksel vakum seçimi (sonlu zamanda) | **yok** | **NOT_SPECIFIED** |

**Sonuç:** `CANONICAL_DEFINED_UP_TO_NUMERICAL_THRESHOLDS`.
Sonlu zamanlı arka planda vakum seçimi **tek değildir**; adiyabatik geçmiş varsayımıyla birinci
mertebe WKB vakumu standart seçimdir ve `exp(−ω/H)` mertebesinde belirsizdir. Kanonik kaynak
vakumun **fiziksel olarak zorunlu** olduğunu belirtmez.

## 2. Wronskian normalizasyonu

```
X = a^{3/2}δψ :  X Ẋ* − Ẋ X* = i
u = δψ       :  u u̇* − u̇ u* = i/a³
```

Sayısal doğrulama (S2): `W_X = 1.0000000000000002 i`, `W_u a³ = 1.0000000000000004 i`, gerçek
kısımlar `0`. Mod çözümlerinde ölçülen göreli drift, ölçülebilir modlarda `≤ 1.49e−08`
(`max_wronskian_drift`), yani `1e−7` eşiğinin altında.

**Ölçüm sınırı:** büyüyen rejimde mutlak W anlamsızdır; drift, `X` değişkeninde ve amplifikasyon
≤ 100 olan ilk noktada ölçülür. Yuvarlama tabanı `a³|ψ||ψ'|` mertebesine çıkan modlarda değer
`null` bırakılır (`wronskian_drift_note` nedenini yazar).

## 3. Kabul kuralı (dört koşul, hepsi zorunlu)

`main.tex:762-775` + bu paketin açıkça beyan edilmiş pencere kuralı:

1. `Ω_f² > 0` — adiyabatik parçacık basisi var mı?
2. son andaki adiyabatiklik `|Ω̇|/Ω² < 0.1` — sayı operatorü tanımlı mı?
3. Wronskian drift `< 1e−7` — normalizasyon sayısal olarak doğrulandı mı?
4. ölçülen pencere `≥ 0.5` e-kat — \|β\|² bir *geçiş* ölçümü mü, yoksa dayatılan ilk koşulun
   *kalıntısı* mı?

Koşullardan biri sağlanmazsa `n_k = null`; **`0` yazılmaz**.

## 4. Mod mod durum (21 κ)

| κ | `Ω²_f/μ²` | son adiyabatiklik | pencere (e-kat) | `n_k` | Neden |
|---|---|---|---|---|---|
| `1e−3 … 100` (19 mod) | `< 0` (min `−50.25`) | — | 0.80 – 16.39 | **null** | `NO_ADIABATIC_BASIS`: Ω_f²≤0, tachyonic/büyüyen bant |
| `300` | `+30.20` | `0.006715` | `0.0089` | **null** | `SHORT_WINDOW`: pencere <0.5 e-kat |
| `1000` | `+843.72` | `0.000444` | `0.0089` | **null** | `SHORT_WINDOW`: pencere <0.5 e-kat |

**Özet:** `n_modes_tested = 21`, `n_defined = 0`, `n_undefined = 21`
(`NO_ADIABATIC_BASIS = 19`, `SHORT_WINDOW = 2`, `ADIABATICITY = 0`, `WRONSKIAN = 0`).

### κ ≥ 300 için neden "tanımlı" değil?

Bu iki modda `Ω_f² > 0` ve son andaki adiyabatiklik eşiğin altındadır; naif olarak `n_k` verilebilir
görünür. Ancak:

- kanonik pencerede `ω > 100H` koşulu yalnızca **son 0.0089 e-katta** sağlanır;
- bu kadar kısa bir pencerede ilk koşul, adiyabatik rejimin **içinde** dayatılır;
- dolayısıyla ölçülen `|β|²` (κ=300 için `7.94e−02`, κ=1000 için `4.31e−04`) bir **geçiş genliği**
  değil, dayatılan vakumun **kalıntısıdır**.

Bu nedenle değerler `beta_abs2_formal_diagnostic` alanında **tanısal** olarak saklanır, `n_k`
alanına **yazılmaz**.

## 5. Formal |β|² değerleri (tanısal, parçacık sayısı DEĞİL)

| κ | `|β|²` (formal) | Yorum |
|---|---|---|
| `300` | `7.94e−02` | kısa pencere kalıntısı |
| `1000` | `4.31e−04` | kısa pencere kalıntısı |
| diğer 19 mod | `null` | Ω_f²≤0, basis yok |

Aralık: `4.31e−04 … 7.94e−02`. Bu sayılar **hiçbir yerde** "üretilen parçacık sayısı" olarak
sunulmaz; `n_k` alanları `null`'dur.

## 6. UV davranışı ve vakum enerjisi

Tek mod enerjisi (adiyabatik vakum): `ρ_k = ω_k/2`. Kümülatif toplam, `Λ = 10⁻² … 10⁶ μ` için
hesaplandı; log–log eğim:

```
ölçülen üs = 4.00   (beklenen 4)
```

Yani toplam enerji `~ Λ⁴` ile ıraksar. Bu, **renormalize edilmemiş** vakum enerjisinin fiziksel
yoğunluk olarak sunulamayacağını gösterir. Bu pakette **hiçbir çıkarma şeması uygulanmadı**;
Q48–Q55 renormalizasyon girdileri "tamamlanmış" gibi gösterilmedi.

## 7. `n_k = null` ne demek, ne demek değil

| İfade | Doğru mu? |
|---|---|
| "`null` = üretim yok" | **HAYIR** — hesaplanamaz demektir |
| "`null` = 0 parçacık" | **HAYIR** — `0` ile `null` değiştirilemez |
| "Büyüyen bantta basis yok" | EVET — `Ω_f² ≤ 0`, adiyabatik parçacık basisi tanımsız |
| "Kuantum üretim ihmal edilebilir" | **HAYIR** — hesaplanmadı; "ihmal edilebilir" iddiası için hesap gerekir |
| "Klasik büyüme kanıtlandı ⇒ üretim kanıtlandı" | **HAYIR** — klasik lineer çözüm kuantum üretim değildir |

## 8. Karar

```
QUANTUM_PRODUCTION_NOT_COMPUTABLE
```

**Gerekçe (veri odaklı):** 21 modun hiçbirinde dört kabul koşulu birlikte sağlanmıyor;
19 modda adiyabatik parçacık basisi yok, 2 modda pencere geçiş ölçümü için çok kısa.
Bu nedenle `n_k` hiçbir modda verilmedi. Kuantum üretimin hesaplanabilmesi için gereken boşluklar
`Q58_LIMITATIONS_TR.md` §4'te listelenmiştir (ψ sektörü renormalizasyon şeması, sonlu zamanlı vakum
seçiminin fiziksel sabitlenmesi, lineer rejim sonrası evrim).
