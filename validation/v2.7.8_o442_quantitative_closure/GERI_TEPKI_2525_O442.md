# §3 — Geri Tepki ve `2525.19` Faktörünün Fiziksel Anlamı

**Kaynak JSON:** `O442_BACKREACTION.json` · **Modül:** `gronwall → backreaction()`
**Etiketler:** `MATHEMATICALLY_PROVEN` (cebir), `NUMERICALLY_REPRODUCED` (yörünge), `CONDITIONALLY_SUPPORTED` (kriter)

---

## 1. Tanımlar — kaynaktan yeniden türetildi

`ptum_task1_simulation.py` (SHA `c957bbe5…a9974a9`) satır 178–200'den:

```
m_eff²(Φ) = m_ψ² ( α Φ²/E_th² − 1 ) = m_ψ² ( Φ²/Φ_c² − 1 ),      α = (E_th/Φ_c)² = 1.734e-5
U(ψ; Φ)   = ½ m_eff²(Φ) ψ² + ¼ λ_ψ ψ⁴
```

Durağan nokta ve potansiyel derinliği:

```
ψ_min(Φ)    = √( |m_eff²(Φ)| / λ_ψ )
V_min(Φ)    = −m_eff⁴(Φ) / (4 λ_ψ)            (|ψ| = ψ_min'de)
```

**Belirleyici ayrıntı:** `m_eff²(Φ_c) = m_ψ²(Φ_c²/Φ_c² − 1) = 0` **tam olarak**. Yani:

* `Φ = Φ_c`'de kuyu **yoktur** (saf kuvartik), `ψ_min(Φ_c) = 0`;
* `Φ < Φ_c`'de tachyonik dal (`m² < 0`) açılır ve derinlik `|m_eff|` ile büyür;
* `Φ → 0`'da `|m_eff| → m_ψ` ve derinlik **maksimumuna** ulaşır.

Bu yüzden "tohum noktası" `Φ_c` **değildir**. Ön-kayıttaki `ρ_norm = 0.99` tam olarak şu anlama gelir:

```
Φ_ref = ρ_norm · Φ_c = 0.99 Φ_c        ⇒      |m_eff(Φ_ref)| = μ ≡ m_ψ √(1−ρ_norm²)
ψ₀ = ψ_min(Φ_ref) = √(μ²/λ_ψ),        ψ̇₀ = μ ψ₀  (kaçış hızı)
```

`m_ψ = 1e13` için `μ = 1.4107e12`. (Sayısal kontrol: satır 20'de `ψ₀ = 1.4107e14 = √(μ²/λ)`,
`λ=1`, `m_ψ=1e15` — O4.4/O4.4.1 ile birebir aynı tohum.)

---

## 2. Üç derinlik ve oran — sembolik kanıt

```
D_ref  = |V_min(Φ_ref)| = μ⁴ / (4λ_ψ)          (tohum noktası derinliği)
D_full = |V_min|max     = m_ψ⁴ / (4λ_ψ)        (gerçek minimum, Φ → 0)
```

Oran (`sympy`, `algebra` bloğu):

```
D_full / D_ref = (m_ψ/μ)⁴ = (1 − ρ²)⁻²   =  2525.18875785965
D_ref / D_full = (1 − ρ²)²
```

Sayısal doğrulama (satır 20, `m_ψ=1e15`, `λ=1`):

| nicelik | değer |
|---|---|
| `D_ref` | `9.90025e55` |
| `D_full` | `2.5e59` |
| oran | `2525.18875785964` |
| `equals_1_minus_rho2_inverse_squared` | **true** |

`MATHEMATICALLY_PROVEN`. **2525.19 rastgele bir sayı değil; `(1−ρ_norm²)⁻²`'nin tam kendisidir.**

Ancak cebirsel kimliğin *anlamı* şudur ve bu ayrım kritiktir:

> 2525.19, **iki farklı alan noktasındaki potansiyel derinliklerinin** oranıdır:
> en derin nokta (`Φ → 0`, `|m_eff| = m_ψ`) ile tohum referans noktası (`Φ = 0.99Φ_c`, `|m_eff| = μ`).
> Gerçek bir **derinlik oranıdır** — bir "kütle proksisi" değildir (O4.4.1'in ifadesi bu noktada
> doğrudur) — ama **geri tepme oranı değildir**.

---

## 3. Geri tepme oranı β — 2525.19 ile çarpılmaz

```
β(t) = ρ_ψ(t) / ρ_Φ(t),    ρ_ψ = ½ψ̇² + U(ψ),    ρ_Φ = V(Φ) + ½Φ̇²
```

Neden oran `β`'ya "doğrudan uygulanamaz":

1. `β`'nın paydası `ρ_Φ(t)`'dir ve **zamanla değişir** (satır 20'de `ρ_Φ` pencerede sabit değil,
   `Φ` neredeyse kımıldamasa da `H` ve `Φ̇` değişir).
2. `β`'nın payı `ρ_ψ(t)`'dir; `|V_min|` yalnızca `|ψ| ≥ ψ_min(t)` anında bir **alt sınırdır**
   (`ρ_ψ ≥ U(ψ) ≥ V_min`). Yörünge tavana ulaşmıyorsa `V_min` hiç devreye girmez.
3. O4.4.1 `β_full/β_o44 = 2525.19` yazarken `ρ_Φ`'yı **`Φ_c`'de sabitledi**. O sabitleme
   oranı bir **üst sınır** yapar, eşitlik yapmaz.

**Doğru ifade:** `2525.19 = D_full/D_ref`; `β`'nın kendisi `ρ_ψ/ρ_Φ`'dır ve bu faktörle
çarpılmaz. Faktörün geçerli olduğu tek cümle: *"iki ayrı alan noktasındaki derinlik-oranlı β
tanımı arasındaki geçiş katsayısı, `ρ_Φ` sabit varsayıldığında 2525.19'dur."*
`MATHEMATICALLY_PROVEN`

---

## 4. Yörünge boyunca β(t) — 21 satır

Her satır için arka plan (`Φ̇₀ = 0`, `T_full`) + ψ çözümü (`rtol=1e-10`), `β(t)` doğrudan enerjiden.
`β_seed = β(0)` **pencere ve tavan tartışmasından bağımsız** tek sabittir.

| satır | `β_seed` | `β_ref = D_ref/ρ_Φ` | `β_full = D_full/ρ_Φ` | `ψ₀/taban` | geri tepme kararı |
|---:|---:|---:|---:|---:|---|
| 0 | 2.529e-17 | 5.139e-18 | 1.298e-14 | 8.5 | VALID |
| 1 | 2.529e-18 | 5.139e-19 | 1.298e-15 | 2.7 | VALID |
| 2 | 2.529e-19 | 5.139e-20 | 1.298e-16 | **0.85** | VALID (taban altı) |
| 3 | 2.529e-19 | 5.139e-20 | 1.298e-16 | **0.85** | VALID (taban altı) |
| 4 | 2.529e-20 | 5.139e-21 | 1.298e-17 | **0.27** | VALID (taban altı) |
| 5 | 2.529e-21 | 5.139e-22 | 1.298e-18 | **0.085** | VALID (taban altı) |
| 6 | 2.529e-11 | 5.139e-12 | 1.298e-08 | 85.2 | VALID |
| 7 | 2.529e-12 | 5.139e-13 | 1.298e-09 | 26.9 | VALID |
| 8 | 2.529e-13 | 5.139e-14 | 1.298e-10 | 8.5 | VALID |
| 9 | 2.529e-20 | 5.139e-21 | 1.298e-17 | **0.27** | VALID (taban altı) |
| 10 | 2.529e-21 | 5.139e-22 | 1.298e-18 | **0.085** | VALID (taban altı) |
| 11 | 2.529e-22 | 5.139e-23 | 1.298e-19 | **0.027** | VALID (taban altı) |
| 12 | 2.529e-12 | 5.139e-13 | 1.298e-09 | 26.9 | VALID |
| 13 | 2.529e-13 | 5.139e-14 | 1.298e-10 | 8.5 | VALID |
| 14 | 2.529e-14 | 5.139e-15 | 1.298e-11 | 2.7 | VALID |
| 15 | **2.529e+05** | 5.139e+04 | 1.298e+08 | 8.5e7 | **INVALID (tohum enerjisi)** |
| 16 | **2.529e+04** | 5.139e+03 | 1.298e+07 | 2.7e7 | **INVALID** |
| 17 | **2.529e+03** | 5.139e+02 | 1.298e+06 | 8.5e6 | **INVALID** |
| 18 | **2.529e+02** | 5.139e+01 | 1.298e+05 | 2.7e6 | **INVALID** |
| 19 | **2.529e+01** | 5.139e+00 | 1.298e+04 | 8.5e5 | **INVALID** |
| 20 | **2.529** | 5.139e-01 | 1.298e+03 | 2.7e5 | **INVALID** |

**Birleşik karar** (`combined_verdict_counts`):

| sebep | satırlar | sayı |
|---|---|---|
| tohum kuantum tabanının **altında** (`ψ₀ < H/(2π)`) | 2,3,4,5,9,10,11 | **7** |
| tohum enerjisi Φ sektörünü **aşıyor** (`β_seed > 1`) | 15,16,17,18,19,20 | **6** |
| geçerli | 0,1,6,7,8,12,13,14 | **8** |

Toplam **13 INVALID / 8 VALID** → O4.4.1'in `verdict_counts_new = {INVALID_BACKGROUND: 13,
RESOLVED_GROWTH: 8}` ile **birebir aynı** (`combined_reproduces_o441_counts = true`).
`NUMERICALLY_REPRODUCED`

**Önemli fark:** O4.4.1'in 13 gerekçesi tek bir mekanizmaya (derinlik) bağlanmıştı; buradaki
bağımsız hesap gösteriyor ki **iki ayrı sebep** vardır ve satır 15–20'nin geçersizliği derinlikle
değil, **tohumun kendi enerjisiyle** ilgilidir.

---

## 5. `β_seed` neden `β_ref`'den büyüktür?

Tohum kaçış hızıyla atılır: `½ψ̇₀² = ½μ⁴/λ = 2 D_ref`. Ayrıca `t=0`'da `m_eff² > 0`
(`Φ = 1.01Φ_c`), yani potansiyel **pozitif**. Dolayısıyla

```
ρ_ψ(0) = ½ψ̇₀² + ½m_eff²(0)ψ₀² + ¼λψ₀⁴  ≈  2 D_ref + (küçük pozitif terimler)
β_seed ≈ 2.5 × |D_ref|/ρ_Φ = 2.5 × β_ref
```

Satır 20'de `β_ref = 0.5139` → `β_seed = 2.529 = 4.92 × β_ref` (pozitif `m²` terimi dahil).
Yani **yalnızca kuyu derinliğini sayan** O4.4 tanımı (`β = |V_min|/ρ_Φ = 0.5139`), tohumun
kinetik enerjisini ve `t=0`'daki pozitif potansiyelini atladığı için geri tepmeyi
**faktör ~5 küçümser** ve `β < 1` diyerek "geçerli" sonucuna varır.

---

## 6. Eşik: geri tepme arka planı ne zaman geçersiz kılar?

```
yeterli koşul :  |V_min(Φ(t))| = m_eff⁴/(4λ) ≥ ρ_Φ(t)   ve   |ψ(t)| ≥ ψ_min(Φ(t))
kanıt adımı   :  ρ_ψ = ½ψ̇² + U(ψ) ≥ U(ψ) ≥ V_min(Φ)   (her t, her ψ)
```

Koşul **yeterlidir, gerekli değildir**: tavan geçilmezse arka plan geçerli kalabilir. Bu yüzden
`×2525 ile çarpıp "geçersiz" demek` bir **gerekçe** değil, bir **üst sınırdır**.

Uygulamada bu paket iki bağımsız yol kullanır ve **ikisi de aynı satırları işaretler**:
1. yörünge enerjisinden doğrudan `β(t)` (`β_seed`, `β_max`);
2. `D_full ≥ ρ_Φ` eşiği (satırlar 15–20 için `1.3e2 … 1.3e8`).

`CONDITIONALLY_SUPPORTED` (koşul: tavan geçilir / tohum enerjisi sayılır).

---

## 7. Özet karar

| Soru | Yanıt | Etiket |
|---|---|---|
| 2525.19 nedir? | `D_full/D_ref = (1−ρ²)⁻²` — iki alan noktasındaki **derinlik** oranı | `MATHEMATICALLY_PROVEN` |
| Geri tepme oranı mı? | **Hayır.** `β = ρ_ψ/ρ_Φ`; 2525.19 ile çarpılmaz | `MATHEMATICALLY_PROVEN` |
| β'ya uygulanabilir mi? | Yalnızca `ρ_Φ` sabit varsayılırsa, iki derinlik-oranlı tanım arasında; o zaman **üst sınır** | `ANALYTICALLY_DERIVED` |
| O4.4'ün `β = 0.514`'ü | Derinlik-oranlı tanım; tohum enerjisini atlar → ~5× küçümser | `NUMERICALLY_REPRODUCED` |
| O4.4.1'in `β_full = 1297.7`'si | Doğru sayı (asemptotik derinlik), ama `ρ_Φ` `Φ_c`'de sabit | `NUMERICALLY_REPRODUCED` |
| Satır 20 geçerli mi? | **Değil** — `β_seed = 2.529 > 1` | `NUMERICALLY_REPRODUCED` |
