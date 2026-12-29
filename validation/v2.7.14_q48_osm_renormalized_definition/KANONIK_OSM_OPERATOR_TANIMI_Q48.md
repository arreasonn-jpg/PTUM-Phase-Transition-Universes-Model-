# Kanonik `𝒪_SM` Operatör Tanımı (Q48, Level A)

Bu belge **yalnızca tanım** kurar. Renormalizasyon (Level B) ve fiziksel beklenti değeri (Level C)
ayrı belgelerdedir. Hiçbir katsayı, hiçbir beklenti değeri ve hiçbir matris elemanı **atanmamıştır**.

---

## 1. Kaynaktaki tanım (birebir)

`main.tex:2140`, `2149–2156`:

```
L_rh = −(ψ/Λ) 𝒪_SM − ½ g_ψH ψ² H†H
𝒪_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.
```

`main.tex:2294` (eylem içinde aynı terim):

```
S_matter = ∫ d⁴x √(−g) [ L_PTUM^(0) + L_SM^(0) − U_Y − U_ψH ],
U_Y = ψ 𝒪_SM / Λ.
```

`ψ` operatörün **içinde değildir**: `ψ` yalnızca çarpan olarak girer (`main.tex:2140`, `2294`).
`ψ` gerçek bir SM gauge singletidir (`main.tex:2145`).

---

## 2. Bileşenler

### 2.1 Fermiyon alanları ve temsiller (`main.tex:2196–2206`)

| Alan | SU(3)_c | SU(2)_L | Y | 𝒪_SM'deki rolü |
|---|---|---|---|---|
| `Q_L` | 3 | 2 | 1/6 | iki monomda (d ve u yuvaları) |
| `u_R` | 3 | 1 | 2/3 | `H̃` ile eşlenir |
| `d_R` | 3 | 1 | −1/3 | `H` ile eşlenir |
| `L_L` | 1 | 2 | −1/2 | lepton monomunda |
| `e_R` | 1 | 1 | −1 | `H` ile eşlenir |
| `H` | 1 | 2 | 1/2 | iki monomda; `H̃` üçüncüde |

Elektrik yükü normalizasyonu: `Q_em = T₃ + Y` (`main.tex:2195`). Üç fermiyon nesli vardır ve minimal
alan içeriğinde **sağ-elli nötrino yoktur** (`main.tex:2196`).

### 2.2 Higgs

`V_H(H) = −μ_H² H†H + λ_H (H†H)²`, `μ_H² > 0`, `λ_H > 0` (`main.tex:2250`);
`H̃ = i τ₂ H*` (`main.tex:2250`, ayrıca `2157`'de `H̃ = iσ₂ H*`).

### 2.3 Üç monom

| # | Monom | Yuva (Yukawa analoğu) | h.c. |
|---|---|---|---|
| 1 | `Q̄_L C_d H d_R` | aşağı-tip kuark | dahil |
| 2 | `Q̄_L C_u H̃ u_R` | yukarı-tip kuark | dahil |
| 3 | `L̄_L C_e H e_R` | yüklü lepton | dahil |

Her monom, `U_{SM,Y}`'deki karşılık gelen Yukawa monomu ile **aynı alan içeriğine** sahiptir
(`main.tex:2255`): bu, §4.2'deki zorunlu karışımın kaynağıdır.

---

## 3. Flavour yapısı

| Nicelik | Metnin beyanı | Kaynak |
|---|---|---|
| `C_{u,d,e}` | "**dimensionless flavour matrices**" | `main.tex:2157` |
| `C`'nin boyutu/bileşenleri | **yazılmamıştır** | — |
| `Y_{u,d,e}` | 3×3 karmaşık flavour matrisleri | `main.tex:2255` |
| `C_{f,ii}` | köşegen elemanlar `c^S_{fi} + i c^P_{fi}` | `main.tex:2166` |
| `y_ψf^eff` | `Re[(C_f)_{ii}] v_H /(√2 Λ)` | `main.tex:1311` |

**Bu paket `C` matrislerinin boyutunu ve bileşenlerini VARSAYMAZ.** `Y` için "3×3" ifadesi metinde
vardır; `C` için aynı ifade **yoktur** ve buradan `C`'ye taşınamaz (Q48-L04, Q48-L05).
`C ≠ Y` hiçbir yerde iddia edilmemiştir; yalnızca ikisinin ayrı semboller olduğu açıktır.

---

## 4. Gauge indeksleri, Hermitiklik, normalizasyon

### 4.1 Gauge indeksleri

Metin SU(2)/SU(3) indekslerini **açıkça yazmaz**; yalnızca her monomun SM gauge-singlet olduğunu
ve `ψ`'nin singlet olduğunu belirtir (`main.tex:2145`). Yapısal gerekçe (bu paketin türetimi):

- `Q̄(3̄,2) × H(1,2) → (3̄,1)` ile `d_R(3,1) → (1,1)` singlet,
- `Q̄(3̄,2) × H̃(1,2) → (3̄,1)` ile `u_R(3,1) → (1,1)`,
- `L̄(1,2) × H(1,2) → (1,1) ⊕ (1,3)`; `e_R(1,1)` ile yalnızca `(1,1)` parçası singlet kalır
  (dolayısıyla `ε_{ij}` yapısı zorunludur, ama metinde yazılı değildir).

**Belirsizlik:** `ε` yapısının ve renk/spinör indekslerinin açık yazımı metinde yoktur; bu paket
bunları *varsaymaz*, yalnızca singletlik argümanını kaydeder.

### 4.2 Hermitiklik

`h.c.` açıkça `𝒪_SM` içinde olduğundan operatör Hermitiktir. Numerik kimlik **N1** bunu doğrular:
`(ū_L C v_R)† = v̄_R C† u_L`, sapma `1.8e-15` (Q48-L07).

### 4.3 Katsayı konumu ve normalizasyon

| Nicelik | İfade | Boyut | Kaynak |
|---|---|---|---|
| Etkileşim | `L_int = −(ψ/Λ) 𝒪_SM` | 4 | `main.tex:2140` |
| Katsayı | `C_f/Λ` | **−1** | `main.tex:2358` |
| `U_Y` | `ψ 𝒪_SM/Λ` | 4 | `main.tex:2294` |
| Boyut tablosu | `[g_ψH]=[λ_H]=[Y_f]=[C_f]=[g_s]`, `[Λ]=[M_Pl]` | — | `main.tex:2356` |

Ek çarpan **yoktur** (1/2 veya 1/Λ² yok). Numerik kimlikler:

- **N2:** `f̄_L C f_R + h.c. = Re C f̄f + i Im C f̄γ₅ f` — fazladan 2 çarpanı **yok**, sapma `2.5e-15`.
- **N3:** metnin `y^S = c^S v/(√2Λ)`, `y^P = c^P v/(√2Λ)` formülü ile `C_f = c^S + i c^P`
  ayrışımı birebir uyuşur; max bağıl sapma `4.9e-15`.

Sonuç: **metnin kendi normalizasyonu tutarlıdır**; Q48'de normalizasyon hatası bulunmamıştır
(Q48-L08, Q48-L09).

---

## 5. Dörtlü ayrım (korunmuştur)

### (a) Metinde AÇIKÇA tanımlı

1. `𝒪_SM` ifadesi ve h.c. (`2149–2156`)
2. `L_rh = −(ψ/Λ)𝒪_SM − ½ g_ψH ψ²H†H` (`2140`)
3. `U_Y = ψ𝒪_SM/Λ`, `S_matter` içinde `−U_Y − U_ψH` (`2294`)
4. `H̃ = iτ₂H*`, `H` dubleti (`2250`, `2201`)
5. Tam `ψ` EOM'de `−𝒪_SM/Λ` terimi (`2100–2101`)
6. Kırılmış fazda `L_ψf = −ψ f̄(y^S + i y^P γ₅)f` (`2166`)

### (b) Kullanılan ama tam tanımlı OLMAYAN semboller

| Sembol | Eksik olan | Kaynak |
|---|---|---|
| `C_{u,d,e}` | boyut, bileşenler, flavour yapısı, değerler | `2157` |
| `c^S, c^P` | değerler | `2166` |
| `Λ` | değer ve UV kökeni | `2827` |
| `⟨𝒪_SM⟩` | renormalize tanım, durum, değer | `1288`, `1285` |
| `v_H` | değer ve T/zaman bağımlılığı | `1311` |
| `g_ψH` | değer | `2827` |

### (c) Genel SM yapısı (PTUM'a özgü değil)

`U_{SM,Y}` (`2255`), `L_SM^(0)` (`2263`), temsil tablosu (`2201`), üç nesil + sağ-elli nötrino yokluğu
(`2196`).

### (d) PTUM'a özel eksik fiziksel girdiler

`C_f` değerleri, `Λ` değeri, `⟨𝒪_SM⟩` renormalize değeri, operatör renormalizasyonu/karışım/şema,
termal ve Higgs geçmişi → hepsi `MISSING_INPUT` (`Q48_MISSING_INPUTS.json`).

---

## 6. Sonuç

**Level A durumu: TAMAM.** Formel tanım (alan içeriği, monomlar, h.c., katsayı konumu) kaynakta
tamdır ve bu belgede yeniden kurulmuştur. Eksik olan (i) `C` matrislerinin boyutu/bileşenleri,
(ii) gauge indekslerinin açık yazımı, (iii) renormalizasyon tanımı (Level B) ve (iv) fiziksel
beklenti değeri (Level C)'dir.

---

## Tamamlananlar

- Üç monom + h.c. + `H̃` + katsayı konumu kaynaktan birebir yeniden kuruldu.
- Temsil tablosu ve `Q_em = T₃ + Y` normalizasyonu kaydedildi.
- Flavour yapısı ayrımı yapıldı: `Y` 3×3 (metinde), `C` boyutu **belirsiz** (varsayılmadı).
- Hermitiklik ve normalizasyon iki numerik kimlikle (N1, N2, N3) doğrulandı.
- Dörtlü ayrım (a/b/c/d) eksiksiz dolduruldu.

## Kalanlar

- `C_{u,d,e}` boyutu ve bileşenleri (kaynakta yok — varsayılmayacak).
- SU(2)/SU(3) indekslerinin ve `ε_{ij}` yapısının açık yazımı (kaynakta yok).
- `v_H`, `Λ`, `C_f`, `g_ψH` değerleri (fiziksel girdi).

## Formal operatör tanımı

`𝒪_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.` — tanımlı, boyut 4, gauge singlet,
Hermitik, `ψ` içermez (`main.tex:2149–2156`, `2140`, `2294`).

## Renormalize operatör durumu

**EKSİK.** Bu belge yalnızca bare/formal tanımı kurar; `Z_O`, `Z_Oi`, şema ve μ
`OPERATOR_RENORMALIZASYONU_Q48.md`'de ele alınır ve orada da **tanımsız** bulunur.

## Fiziksel beklenti değeri durumu

**TANIMSIZ.** `⟨𝒪_SM⟩` ne sıfır ne sıfırdan farklı varsayılmıştır; kaynak "does not fix this
renormalized expectation value" der (`main.tex:1285`).

## Q47 kararının güncel durumu

`OPERATOR_NOT_PHYSICALLY_SPECIFIED` — değişmedi. Bu belge Q47'nin "operatör fiziksel olarak
belirtilmemiş" hükmünü **destekler** (Level A tamam, B/C boş).

## Sonraki araştırma sorusu

`Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION` — tek-ilmek `Z_O`/`Z_Oi` ve `γ_O` hesabı
(`Q48_MISSING_INPUTS.json` → `next_question`).

## Mühendislik/nümerik doğrulama olgunluğu (%)

Bu belgenin kapsadığı Level A bileşeni: **%100** (3 monom + h.c. + katsayı konumu + dörtlü ayrım).
Paket geneli: **%90.0** — mühendislik/nümerik olgunluk; `Z_O` ve beklenti değeri hesapları 0.0.
