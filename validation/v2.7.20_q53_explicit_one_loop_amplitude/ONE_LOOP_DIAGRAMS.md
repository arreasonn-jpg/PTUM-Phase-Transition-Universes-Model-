# Bir-İlmek Diyagramları: Sayım, Topoloji ve İz Hesabı

## 1. Aranan dış alan yapısı

`A1 = ψ (H†H)²` → dış alanlar: **ψ (1) + 2H + 2H†**, fermiyon **0**, gauge **0**.
Ekleme: `F_d` → dış **ψ** + iç fermiyon bacağı **2** + **1 H**.

## 2. Fermiyon bacaklarının kapatılması

| Propagator | Bağladığı bacaklar |
|---|---|
| `⟨Q_L Q̄_L⟩` | `Q̄_L` ↔ `Q_L` (aynı kiralite tipi) |
| `⟨d_R d̄_R⟩` | `d_R` ↔ `d̄_R` (aynı kiralite tipi) |

`Q̄_L` ile `d_R` **doğrudan** kontrakte edilemez (aralarında propagator yoktur). Kapatma için bir
Yukawa vertex'i gerekir ve o vertex **bir Higgs** verir:

* 1 Yukawa → dış `ψ + 2H` (boyut 3, `ψ H†H`) — **A1 değil**;
* 2 Yukawa → dış `ψ + 3H` (boyut 4) — A1 değil;
* **3 Yukawa → dış `ψ + 4H` = A1** ✓.

## 3. Bacak/döngü sayımı (tam tarama)

Kurallar: dış ψ = 1, dış Higgs = 4, dış fermiyon = 0, dış gauge = 0, `L = I − V + 1`, tadpole ve
kopuk parçacık yasak. Taranan vertex kümesi: Yukawa, `λ_H(H†H)²`, `g_ψH ψ²H†H`, `λ_ψψ⁴`, gauge.

| # | `n_Y` | `n_λ` | `n_{ψ²H}` | `n_{ψ⁴}` | `n_g` | V | I | L | Durum |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 0 | 0 | 0 | 0 | 4 | 4 | **1** | **tek bağlı 1PI çözüm** |
| 2 | 1 | 1 | 0 | 0 | 0 | 3 | 3 | 1 | elendi: kuartik tadpole → kopuk |
| 3 | 1 | 0 | 1 | 0 | 0 | 3 | 3 | 1 | elendi: ψ tadpole (tek dış ψ) |
| — | 1 | 1 | 0 | 0 | 0 | 3 | 4 | 2 | iki-ilmek (hesaplanmadı) |

> #2 ve #3'ün elenmesi: bir kuartik vertex'in 4 bacağından 2'si kendi kendine kapanırsa
> **tadpole** oluşur ve parçacık halkadan kopar; halkaya bağlanırsa iki iç Higgs propagatorü
> gerekir ve döngü sayısı 2'ye çıkar. Aynı şekilde tek dış ψ varken `ψ²H†H`'nin iki ψ bacağı
> yalnızca kendi aralarında kapanabilir.

**Sonuç:** bir ilmekte A1 dış alan yapısına **tek** topoloji ulaşır: ekleme + 3 Yukawa vertex'li
kapalı fermiyon halkası (4 fermiyon propagatorü).

## 4. Altı A1-uyumlu kiralite düzeni

Halkada her vertex "direct" (`H`, matris `P_R`) ya da "h.c." (`H†`, matris `P_L`) olabilir.
Dış içerik `2H + 2H†` için tam olarak 2 direct + 2 h.c. gerekir → `C(4,2) = 6` düzen:

| Diyagram | Projektör dizisi | Flavour izi | `a` (`k⁴`) | `b` (`m²k²`) | UV |
|---|---|---|---|---|---|
| R4-03 | L L R R | `tr[C_d†Y†YY]` | 0 | 2 | sonlu |
| R4-05 | **L R L R** | `tr[C_d†YY†Y]` | **2** | 0 | **log, 1/ε** |
| R4-06 | L R R L | `tr[C_d†YYY†]` | 0 | 2 | sonlu |
| R4-09 | R L L R | `tr[C_dY†Y†Y]` | 0 | 2 | sonlu |
| R4-10 | **R L R L** | `tr[C_dY†YY†]` | **2** | 0 | **log, 1/ε** |
| R4-12 | R R L L | `tr[C_dYY†Y†]` | 0 | 2 | sonlu |

Hermitik eşlenme (`R ↔ L`) üç çift verir: {LLRR, RRLL}, {LRRL, RLLR}, {LRLR, RLRL}.
**Diverjan çift yalnızca {LRLR, RLRL}'dir.**

## 5. Neden komşu projektörler UV sonlu

`P_R k̸ P_R = 0` (Dirac özdeşliği; kesirli aritmetikle doğrulandı). Dolayısıyla

```
P_R (k̸ + m) P_R = m P_R
```

Komşu iki aynı projektör, `k̸` payını **öldürür** ve yalnızca bir kütle faktörü bırakır. Halka
integrali bu durumda `m² k²/(k²−m²)⁴` mertebesine iner; derece `−2` → **UV sonlu**.

Sıralı (alternating) düzende ise `P_R k̸ P_L = k̸ P_L` olduğu için `k̸`'ler hayatta kalır ve iz

```
Tr[k̸₁k̸₂k̸₃k̸₄] → 2 k⁴   (eşit momentum limitinde)
```

verir; derece `0` → **log diverjans**.

## 6. Denenen ama yanlış olan sezgiler

| Sezgi | Neden yanlış |
|---|---|
| "Dış fermiyon bacağı yoksa karışım olamaz" | Fermiyon bacakları halkada kapanır; yasak değildir (Q52'nin CX1'i). |
| "Kiralite projektörleri her şeyi öldürür" | Yalnızca **komşu** projektörleri öldürür; sıralı düzenlerde iz sıfırdan farklıdır. |
| "Kütlesiz limitte integral sıfırsa UV kutbu yoktur" | Ölçeksiz integral dim-reg'de sıfırdır; UV ve IR kutupları birlikte gider. |
| "Kuramsal olarak dim-5 → dim-5 karışımı imkânsızdır" | Aynı-bacak ADM'de tanım gereği yoktur; **farklı-bacak** kanalında vardır (bu belge). |

## 7. Hesaplanmayanlar

* iki-ilmek kanalları (`λ_H` içerenler),
* alan renormalizasyonu katkıları,
* diğer 26 çiftin diyagramları,
* eşik/matching.

## 8. Kapsam notu

Bu belgedeki tum iz/kutup ifadeleri **kosullu benchmark** hattina aittir; kanonik PTUM karari
`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalir ve burada hesaplanan katsayi bir PTUM
katsayisi degildir.
