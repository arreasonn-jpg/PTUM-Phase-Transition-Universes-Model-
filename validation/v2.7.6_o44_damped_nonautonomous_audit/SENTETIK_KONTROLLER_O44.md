# O4.4 — E: Sentetik Kontroller (yalnızca analitik olarak tanımlı katsayılar)

> **UYARI.** Bu belgedeki **hiçbir** sonuç PTUM fiziği değildir ve PTUM için kanıt olarak kullanılamaz.
> Bütün sistemler analitik olarak tanımlanmış katsayılarla kurulmuştur; amaç yalnızca O4.4'te kullanılan
> yöntemlerin (log-norm üst sınırı, temel matris, adım çarpımı, kapalı form) doğruluğunu sınamaktır.

**Etiket:** `NUMERICALLY_REPRODUCED` (kapalı form karşılaştırmaları dahil).
**Kaynak:** `O44_SYNTHETIC.json`.

---

## 1. Önceden bildirilmiş sistemler (yalnızca bunlar)

| # | Sistem | Katsayılar | Analitik referans | İkinci yöntem |
|---|---|---|---|---|
| S1 | Sabit pozitif kütle + sabit H (iki rejim) | `m² = +4, H = 3`; `m² = +1, H = 3` | kapalı form (`cos`/`cosh` dalları) | `DOP853` |
| S2 | Sabit negatif kütle + sabit H | `m² = −4, H = 1`; `m² = −4, H = 0` | kapalı form `e^{−3Ht/2}cosh(Δt)` | `DOP853` |
| S3 | Periyodik kütle + sönüm | `m² = m₀²(1 + ε cos ωt)`, `ω = 2√(m₀²)`, `H ∈ {0, 0.3}` | birinci mertebe Mathieu: `G = εω₀T/4` | `expm` çarpımı + `DOP853` |
| S4 | Yavaş değişen kütle ve H | `m² = −κ²(1+st)`, `H = H₀(1+2st)`, `s ∈ [2e−3, 2]` | adyabatik integral `∫γ dt` | temel matris |
| S5 | Periyodik olmayan katsayı (quench) | `m² = −κ²` (t<T/2), `+m₁²` (t>T/2), `H` sabit | **tam**: `expm(A₂T/2)·expm(A₁T/2)` | adım çarpımı |
| S6 | Sönüm bastırma kontrolü | `|m²| = κ²` sabit, `H/κ ∈ {0, 0.25, 0.5, 1, 2, 5, 20}` | kapalı form `γ(H, κ²)` | `DOP853` |

## 2. S1/S2 — sabit katsayılar

Kapalı form (`analytic_constant`), `Δ = √(9H²/4 − m²)` (ya da `ω = √(m² − 9H²/4)`):

```
m² > 9H²/4 : ψ = e^{−3Ht/2}[ψ₀ cos ωt + ((ψ̇₀ + (3H/2)ψ₀)/ω) sin ωt]
diğer      : ψ = e^{−3Ht/2}[ψ₀ cosh Δt + ((ψ̇₀ + (3H/2)ψ₀)/Δ) sinh Δt]
```

| Sistem | maks. bağıl hata | `G` (analitik) | `∫μ` sınırı | sınır ihlali |
|---|---|---|---|---|
| `m²=+4, H=3` | `1.2e−15` | `−0.4124` | `0.0000` | yok |
| `m²=+1, H=3` | `1.6e−15` | `−0.0998` | `0.0000` | yok |
| `m²=−4, H=1` | `2.5e−15` | `+1.7769` | `2.0000` | yok |
| `m²=−4, H=0` | `1.5e−15` | `+3.3072` | `4.0000` | yok |

**Okuma.** (i) Sayısal entegrasyon kapalı formu `1e−15` doğrulukla yeniden üretir. (ii) Kararlı dalda
(`m² > 0`) sınır `0`'dır — yani teorem yalnızca "ağırlıklı norm büyümez" der; spektral sönme
`−3H/2 ± √(9H²/4 − m²)` daha hızlıdır ama tek bir sabit norm bunu yakalayamaz (non-normal sistem).
(iii) Kararsız dalda `G ≤ γT` ve sabit katsayıda **eşitlik** (optimal `κ₀ = √|m²|`) mertebesindedir:
`1.777 < 2.000`, çünkü tohum `(1, 0)` en hızlı büyüyen özvektör değildir; durum normu için eşitlik sağlanır
(`fundamental_matrix` çıktısında `G_state_norm_W = γT`).

## 3. S6 — sönüm bastırma taraması

`|m²| = κ²` sabit, `H/κ` taranır (yalnızca 7 değer; parametre taraması değil, önceden bildirilmiş kontrol):

| `H/κ` | `G` (kapalı form) | `G/(κT)` | sınır ihlali |
|---|---|---|---|
| 0 | 1.325 | 0.663 | yok |
| 0.25 | 1.0005 | 0.500 | yok |
| 0.5 | 0.7785 | 0.389 | yok |
| 1 | 0.5179 | 0.259 | yok |
| 2 | 0.2986 | 0.149 | yok |
| 5 | 0.1284 | 0.064 | yok |
| 20 | 0.0330 | 0.017 | yok |

**Sonuç.** Sönüm üssü **monoton** olarak azaltır (`monotone_suppression_with_H = True`) ama **hiçbir sonlu
`H` için sıfırlamaz**: `γ > 0` her zaman. Yani "sönüm büyümeyi tamamen bastırır" ifadesi yanlıştır; doğru
ifade "sönüm üssü gereklilik eşiğinin altına düşürebilir"dir.

## 4. S3 — periyodik kütle + sönüm (Mathieu)

`m² = m₀²(1 + ε cos ωt)`, `ω = 2√(m₀²)` (asal rezonans), `T = 40` periyot.

| `H` | `ε` | `G` (expm) | `G` (DOP853) | birinci mertebe `εω₀T/4` | `∫μ` sınırı | sönüm/pompalama |
|---|---|---|---|---|---|---|
| 0 | 0.2 | **6.2731** | 6.2759 | **6.2832** (hata %0.16) | 8.3225 | 0 |
| 0.3 | 0.2 | **−55.789** | −55.788 | 6.2832 (geçersiz) | 0.8407 | **9.0** |
| 0.3 | 0.05 | **−56.156** | −56.156 | 1.5708 (geçersiz) | 0.1575 | **36.0** |

**Okuma.** (i) `H = 0` iken birinci mertebe Mathieu sonucu tam sayısal sonucu %0.16 doğrulukla verir — yöntem
doğrulanmıştır. (ii) `1.5H` sönüm oranı pompalama oranı `εω₀/4`'ü aştığında (oran 9 ve 36) üstel büyüme
**tamamen** kaybolur ve yerini sönmeye bırakır. (iii) Bu, periyodik pompalamanın negatif kütle
kararsızlığından temel farkıdır: pompalamanın **eşiği** vardır (sönüm > pompalama ise büyüme yok), negatif
kütlenin eşiği yoktur (§3'te `γ > 0` her `H` için).

## 5. S4 — yavaş değişen kütle ve H

`m² = −κ²(1+st)`, `H = H₀(1+2st)`, `T = 4`, `κ = 1`, `H₀ = 0.35`.

| `s` | `ε_adiab` | `G` (temel matris) | `∫γ dt` (adyabatik) | mutlak hata | sınır |
|---|---|---|---|---|---|
| 0.002 | 0.008 | 2.41677 | 2.41584 | `9.2e−4` | sağlanır |
| 0.010 | 0.040 | 2.40880 | 2.40842 | `3.8e−4` | sağlanır |
| 0.050 | 0.200 | 2.37513 | 2.37502 | `1.2e−4` | sağlanır |
| 0.200 | 0.800 | 2.28767 | 2.28673 | `9.4e−4` | sağlanır |
| 0.500 | 2.000 | 2.22316 | 2.19157 | `3.2e−2` | sağlanır |
| 1.000 | 4.000 | 2.16170 | 2.11516 | `4.7e−2` | sağlanır |
| 2.000 | 8.000 | 2.11450 | 2.04841 | `6.6e−2` | sağlanır |

**Okuma.** Hata `s`'te monoton değildir: `ε ≤ 0.8` için `1e−3`'ün altında kalır (minimum `ε ≈ 0.2`
civarında), `ε ≥ 2` için `1e−2 – 7e−2`'ye çıkar. Geçiş `ε ~ 1` mertebesindedir. **Hiçbir yakınsama
mertebesi iddia edilmemektedir**; yalnızca "küçük `ε`'de adyabatik okuma `1e−3` doğrulukla çalışır, büyük
`ε`'de çöker" ifadesi kayıtlıdır. PTUM satırlarının `ε_adiab = 1.72 – 344` değerleri bu eşiğin çok
üzerindedir.

## 6. S5 — periyodik olmayan katsayı (quench)

`m² = −κ² = −1` (t < T/2), `+m₁² = +1` (t > T/2), `H = 0.3`, `T = 4`, `κ = 1`.

| Nicelik | Değer |
|---|---|
| adım çarpımı vs tam `expm` çarpımı | bağıl hata **0** |
| `G` (genlik, `(1,0)` tohumu) | `0.02229` |
| `m² < 0` kesir | 0.500 |
| log-norm sınırı | 1.2979 |
| sınır ihlali | yok |

**Okuma.** "Yalnızca tachyonik yarıyı sayan" bir sınır, gerçekte olanın kabaca **iki katını** öngörür; pozitif
kütleli yarıyı sayıya katmak yasaktır (`note_on_duty`). Bu, O4.2/O4.3'teki global `duty` çarpanının neden
kaba bir düzeltme olduğunun sentetik kanıtıdır — O4.4 bu düzeltmeyi terketmiş ve noktasal `γ(t)` ile
çalışmıştır.

## 7. Varsayımlar ve geçerlilik

| Varsayım | Not |
|---|---|
| Katsayılar analitik olarak tanımlı | hiçbiri PTUM arka planından gelmez |
| Başlangıç koşulları `(1, 0)` | tek tohum; doğrusallık nedeniyle üs tohumdan bağımsızdır |
| Sabit `κ₀` (log-norm) | sınırın normu; optimum `κ₀ = √|m²|` |
| S1-S2 kapalı form | `m² = 9H²/4` kritik durumu hariç tutulmuştur (orada formda `t·e^{−3Ht/2}` çıkar) |
| Yakınsama mertebesi iddiası yok | S4'te hata monoton değil |

**Karşı örnek.** S3'te `H = 0.3`, `ε = 0.2` durumunda "periyodik pompalama büyüme üretir" ifadesi
**yanlıştır** (sonuç `−55.8`); aynı sistemde `H = 0` ile doğrudur (`+6.27`). Periyodik pompalama ile ilgili
herhangi bir iddia sönüm oranını içermek zorundadır.

## 8. Sonuç

1. Altı önceden bildirilmiş sentetik sistem, yöntemlerin doğruluğunu `1e−15` (S1/S2), `%0.16` (S3 birinci
   mertebe) ve tam (S5) düzeyinde doğrular — `NUMERICALLY_REPRODUCED`.
2. Log-norm üst sınırı **hiçbir** kontrolde ihlal edilmedi.
3. Adyabatik kestirimin geçerlilik eşiği `ε ~ 1` olarak ölçüldü; PTUM satırları bu eşiğin çok üzerinde.
4. Periyodik pompalama eşiklidir, negatif kütle kararsızlığı eşiksizdir — iki mekanizma ayrı etiketlenmelidir.
5. **Bu sonuçların hiçbiri PTUM için kanıt değildir.**
