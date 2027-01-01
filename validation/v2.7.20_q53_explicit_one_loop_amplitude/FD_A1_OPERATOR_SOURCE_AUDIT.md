# F_d ve A1 Operatörlerinin Kaynak Denetimi

## 1. F_d — kanonik operatör (Lagrangian'da VAR)

**Tanım (main.tex:2149-2155):**

```
O_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.
L_ψSM^(5) = −(ψ/Λ) O_SM
```

Dolayısıyla `F_d = −(ψ/Λ)[Q̄_L C_d H d_R] + h.c.`

| Özellik | Değer | Kaynak |
|---|---|---|
| Alan içeriği | ψ, Q̄_L, H, d_R | 2149-2155 |
| Fermiyon alanı sayısı | 2 | — |
| ψ gücü | 1 | 2154 |
| Yapı boyutu | **5** (`[ψ]=1`, `[O_SM]=4`) | 2345-2360 |
| Lagrangian terimi boyutu | **4** (`[U_Y]=[ψ]+[O_SM]−[Λ]=4`) | 2358 |
| `C_f` boyutu | 0 (boyutsuz) | 2360 |
| `C_f` matris boyutu | **metinde YAZILMAMIŞ** | 2157 |
| Flavour texture | **belirtilmemiş** | 2184-2186 |
| Hermitik eşlenik | `(ψ/Λ) d̄_R H† C_d† Q_L` | türetim |
| ψ-paritesi | **tek** (odd) | 2181-2184 |

### Gauge singlet koşulu — indisler açıkça

* **SU(3):** `Q_L ~ 3`, `d_R ~ 3̄` → `Q̄_L^a (C_d)_{ab} d_R^b` içinde `δ^a{}_b` izi alınır → **singlet**.
* **SU(2):** `Q_L ~ 2`, `H ~ 2` → `ε_{αβ} Q̄_L^α H^β` (ε₁₂ = +1) → **singlet**.
* **U(1):** `Y(Q_L)=1/6`, `Y(H)=1/2`, `Y(d_R)=−1/3` → `−1/6 + 1/2 − 1/3 = 0` → **singlet**.
* **ψ:** SM gauge singleti (main.tex:2146).

### Lorentz ve kiralite

`Q̄_L C_d H d_R` bir **skaler** bilineerdir: türev yok, `γ` yapısı yok. Alan projektörleriyle
yazıldığında `Q̄_L = Q̄ P_R` ve `d_R = P_R d` olduğu için vertex matrisi

```
Γ_direct = P_R ,      Γ_hc = P_L
```

olur. **Kritik:** `Q̄_L γ₅ d_R = Q̄ P_L P_R d = 0` olduğundan, dim-5 seviyesinde **pseudoskalar
bileşen yoktur**. Kaynakta görülen `c^S`/`c^P` ayrımı **yalnızca vev sonrasında**, L ve R elli
terimler birleştiğinde ortaya çıkar (`main.tex:2160-2173`). Bu olgu, Q53'ün iz hesabında `γ₅`
geçmemesinin nedenidir.

## 2. A1 — aday baz operatörü (Lagrangian'da YOK)

**Tanım:** `A1 = ψ (H†H)²`, katsayı `c_{A1}/Λ`.

| Özellik | Değer | Kaynak |
|---|---|---|
| Kanonik metinde | **YOK** | main.tex'te 4-Higgs ψ operatörü yok |
| Kaynak | Q50.1 `Q50_1_OPERATOR_SPACE.json` (dim = 5), `physically_independent` listesi | Q50.1 |
| Alan içeriği | ψ, H, H†, H, H† | — |
| Fermiyon alanı sayısı | 0 | — |
| Yapı / Lagrangian boyutu | 5 / 4 | Q50.1 (`dimension: 5`) |
| Hermitik | evet | Q50.1 (`hermitian: true`) |
| Z₂ paritesi | tek (odd) | Q50.1 (`z2_parity: odd`) |
| Katsayı | **verilmemiş** (`c_{A1}` serbest) | — |

### En yakın kanonik terimler

* `V_H = −μ_H² H†H + λ_H (H†H)²` (main.tex:2250) — 4-Higgs ama **ψ'siz**.
* `U_ψH = ½ g_ψH ψ² H†H` (main.tex:2141) — ψ'li ama **2-Higgs**.

Yani A1, kanonik olarak **var olmayan** bir operatördür; katsayısı "sıfır" değil, **tanımsızdır**.

## 3. Boyut karşılaştırması

| Düzey | F_d | A1 | Eşit mi? |
|---|---|---|---|
| Operatör yapısı | 5 | 5 | **evet** |
| Lagrangian terimi (1/Λ ile) | 4 | 4 | **evet** |

Q51'in `F_d` kaydındaki `dim: 5`, `dim_no_psi: 4` konvansiyonu bununla tutarlıdır.

## 4. Kiralite uyuşmazlığı — karışımın kaynağı

| | F_d | A1 |
|---|---|---|
| Fermiyon alanı | 2 | 0 |
| Higgs alanı | 1 | 4 |

F_d'nin iki fermiyon bacağı **kapatılmadan** A1'in 4-Higgs dış alan yapısına ulaşılamaz. Kapatma
yalnızca Yukawa vertex'leriyle mümkündür (gauge vertex'i Higgs üretmez) ve her Yukawa vertex'i bir
Higgs verir. Bu nedenle A1 yapısı için **3 Yukawa vertex'i** gerekir — Q53'ün tüm hesabı bu
gözlemin üzerine kuruludur (bkz. `ONE_LOOP_DIAGRAMS.md`).

## 5. Eksik girdiler (operatör düzeyinde)

| Girdi | Durum |
|---|---|
| `C_d` matris boyutu (3×3?) | **belirtilmemiş** (3×3 ifadesi yalnızca `Y_f` için, 2260) |
| `C_d` texture | **belirtilmemiş** (2184-2186) |
| `C_d`, `Y_d` değerleri | **yok** |
| `Λ` değeri | **yok** (2362: "Wilson matrices and cutoff remain free parameters") |
| `c_{A1}` değeri | **yok** |
| `CP(ψ)` | **tanımlı değil** |
| ψ-paritesi: tam mı kırık mı | **kısmen** (2181-2186) |

Bu eksikler §6'daki kanonik kararın dayanağıdır; varsayım yapılmadı.

## 6. Kapsam notu

Bu denetim yalnizca **tanim** duzeyindedir. Buradan bir PTUM katsayisi, Z, gamma veya beta
**cikmaz**; karisim hesabi `AMPLITUDE_AND_UV_POLE.md` icinde ve yalnizca **kosullu benchmark**
haltinda yapilir.
