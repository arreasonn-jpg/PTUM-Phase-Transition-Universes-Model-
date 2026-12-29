# Q47 — O_SM'in Standard Model İçeriği ve Beklenti Değerleri

**Paket:** `validation/v2.7.13_q47_cf_provenance/`
**Makine çıktısı:** `Q47_OPERATOR_MAP.json`
**Kaynak:** `main.tex:2149–2156` (operatör), `2201` (temsiller), `2250–2263` (Higgs + SM Yukawa + SM Lagrangian), `719–720`, `1278–1288`, `1299–1327`, `2449–2450`

> Temel kural: **⟨O_SM⟩ = 0 veya ≠ 0 varsayılmaz.** Bu rapor yalnızca hangi beklenti-değeri kavramının modelde **tanımlı** olduğunu kaydeder.

---

## 1. Operatörün tam içeriği

```
O_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.        (main.tex:2149–2156)
```

| Monomial | Alanlar (temsiller, `main.tex:2201`) | SM karşılığı | Boyut |
|---|---|---|---|
| `Q̄_L C_d H d_R` | `Q_L (3,2,1/6)`, `d_R (3̄,1,−1/3)`, `H (1,2,1/2)` | aşağı-tip kuark Yukawa yapısı | 4 |
| `Q̄_L C_u H̃ u_R` | `Q_L`, `u_R (3̄,1,2/3)`, `H̃ = iτ₂H*` | yukarı-tip kuark Yukawa yapısı | 4 |
| `L̄_L C_e H e_R` | `L_L (1,2,−1/2)`, `e_R (1,1,−1)`, `H` | lepton Yukawa yapısı | 4 |
| `h.c.` | — | Hermityen eşlenik → operatör gerçek | 4 |

- **Boyut 4**: "each term in `O_SM` has dimension four" (`main.tex:2356`).
- **Gauge değişmezliği**: `ψ` gerçek SM gauge singleti (`main.tex:2146–2148`); her monomial SU(3)×SU(2)×U(1) altında singlet (ör. `Q̄(3̄,2) × H(1,2) → (3̄,1)` ile `d_R(3,1)` çarpımı singlet).
- **Yapısal özdeşlik**: `O_SM`, SM Yukawa potansiyeli `U_{SM,Y} = Q̄_L Y_d H d_R + Q̄_L Y_u H̃ u_R + L̄_L Y_e H e_R + h.c.` (`main.tex:2255–2258`) ile **aynı operatör ailesidir**; tek fark `Y → C` yazılmasıdır. Metin `C = Y` **eşitliğini iddia etmez**; `C` yeni, serbest Wilson matrisleridir.
- **Reormalize edilemez**: "it is not a renormalizable chiral-SM interaction" (`main.tex:2175`).

---

## 2. Beş beklenti-değeri kavramı — ayrı ayrı

| # | Kavram | Modelde tanımlı mı? | Dayanak | Eksik |
|---|---|---|---|---|
| E1 | **Vakum** `⟨O_SM⟩₀` | **TANIMSIZ** | "it does not fix this renormalized expectation value" (1285–1286); renormalize `⟨f̄f⟩₀` verilmemiş | renormalize kondensat (şema + subtraction), `C_f` |
| E2 | **Sonlu sıcaklık termal** `⟨O_SM⟩_T` | **KISMEN TANIMLI (koşullu)** | İdeal-gaz tek-ilmek: `Δ_T⟨f̄f⟩` (1299–1307), `y^eff` (1311), `ε^(T)` (1325–1327) | `C_f`, `v_H(T)`, `T(t)`, gauge/QCD düzeltmeleri, termal kütleler |
| E3 | **Kozmolojik zamanla değişen** `⟨O_SM⟩(t)` | **TANIMSIZ** | SM alanları evrilmez (2449–2450); termal geçmiş sabit değil (2827–2830) | SM arka plan evrimi **veya** termal geçmiş |
| E4 | **Reormalize bileşik operatör** `[O_SM]_R` | **TANIMSIZ** | "operator renormalization … must be specified" (1288, 1337); karışım hiç tartışılmamış | şema/subtraction, boyut-5 karışım matrisi, ölçek koşması |
| E5 | **Klasik alan yaklaşımı karşılığı** | **SIFIR KABULÜ ile tanımlı** | "with the expectation value of the SM source operator neglected, the zero-field solution remains an exact classical solution" (719–720) | kaynağı sıfır kabul etmeyen klasik alan hesabı |

**Dağılım:** 3 `NOT_DEFINED`, 1 `PARTIALLY_DEFINED`, 1 `DEFINED_AS_ZERO_BY_ASSUMPTION`, 0 tam `DEFINED`.

### 2.1 E5'in kritik anlamı

Homojen sayısal kodun `ψ = 0` çözümünün "tam klasik çözüm" olması, kaynağın **hesaplanmış** olmasından değil, **sıfır kabul edilmesinden** kaynaklanır. Bu, O4.6'nın M0 kapsamının neden geçerli olduğunu açıklar: kanonik kolda `J_ψ` hesaplanmaz, **kapatılır**.

---

## 3. Termal parçanın yazılı biçimi (tek kısmen tanımlı kavram)

```
Δ_T⟨f̄f⟩ = (2 N_c m_f T²/π²) ∫₀^∞ dx · x²/E_f(x) · 1/(e^{E_f(x)} + 1),   E_f = √(x² + (m_f/T)²)   (1299–1307)
y^eff_{ψf} = Re[(C_f)_ii] v_H/(√2 Λ)                                                          (1311)
ε^(T)_bias = −Σ_f y^eff_{ψf} Δ_T⟨f̄f⟩                                                          (1325–1327)
```

Bu ifade **şunları gerektirir** ve metin bunu açıkça sınırlar (`main.tex:1330–1337`): kırılmış faz Higgs VEV'i, dengede fermiyon banyosu; ve **içermedikleri**: gauge/QCD düzeltmeleri, termal kütleler, kimyasal potansiyeller, non-equilibrium üretim, elektrozayıf crossover, renormalize sıfır-sıcaklık kondensatı. Metin özetler: "It is therefore **not a prediction** of the PTUM bias or wall lifetime."

Ek olarak `m_f ≪ T` limiti verilir: `Δ_T⟨f̄f⟩ ≈ N_c m_f T²/6` (`main.tex:1307–1308`).

### 3.1 İşaret yasası (türetilebilir, sayısal değer değil)

`Δ_T⟨f̄f⟩` integrandı `x²/E · 1/(e^E+1) > 0` olduğundan integral `m_f > 0` için **pozitiftir** (keyfi `m_f/T = 0.01, 0.1, 0.5` sondalarında sayısal olarak doğrulandı, `Q47_SOURCE_TERM.json → thermal_sign_law`). Dolayısıyla:

```
sign(ε^(T)) = −sign(Σ_f Re[(C_f)_ii]),      sign(J_ψ^(T)) = +sign(Σ_f Re[(C_f)_ii])
```

Bu bir **işaret yasasıdır**, büyüklük değildir; `C_f` işareti bilinmediği için sayıya çevrilemez. Sondalarda kullanılan `m_f/T` değerleri **keyfi matematiksel** değerlerdir, PTUM parametresi değildir.

---

## 4. Operatör karışımı ve renormalizasyon

| Konu | Modelde | Sonuç |
|---|---|---|
| `[O_SM]_R` şeması | yok | `MISSING_INPUT` |
| subtraction / sıfır-sıcaklık çıkarması | yalnızca **ifade** edilir ("Subtracting the zero-temperature vacuum condensate", 1297–1298); sayısal tanım yok | `MISSING_INPUT` |
| boyut-5 operator karışımı (ör. `ψH†H`, diğer boyut-5 terimler) | **hiç tartışılmamış** | `MISSING_INPUT` |
| anormal boyut / ölçek koşması | yok | `MISSING_INPUT` |
| `O_SM`'in başka operatörlere karışarak `ψ`'de tek terim üretmesi | değerlendirilmemiş | `MISSING_INPUT` |

---

## 5. Sonuç

1. `O_SM` **tam olarak** üç Yukawa-tipi monomial + h.c.'dir; boyut 4, gauge-invariant, renormalize edilemez.
2. Beş beklenti-değeri kavramından **hiçbiri tam tanımlı değildir**: üçü tanımsız, biri koşullu-kısmi, biri sıfır kabulü.
3. Model, `⟨O_SM⟩` için **tek bir kısmi formül** verir (ideal-gaz termal parça) ve bunu "tahmin değildir" diye sınırlar.
4. Bu nedenle `⟨O_SM⟩ = 0` veya `≠ 0` **iddia edilemez**; kaynak teriminin büyüklüğü ve işareti hesaplanamaz.

---

## Kapanış bloğu

**Tamamlananlar**
- `O_SM`'in üç monomiali, temsilleri ve boyutu kaynağa bağlandı.
- Beş beklenti-değeri kavramı ayrı ayrı sınıflandırıldı (3 tanımsız, 1 kısmi, 1 sıfır kabulü).
- Termal parçanın yazılı formülü ve işaret yasası türetildi (sayı üretilmedi).

**Kalanlar**
- Reormalize `⟨O_SM⟩`, operator karışımı, `v_H(T)` ve termal geçmiş yok.

**Kaynak teriminin durumu**
- `J_ψ = ⟨O_SM⟩/Λ`; `⟨O_SM⟩` tanımsız olduğu için kaynak **hesaplanamaz** (koşullu mekanizma).

**M0/M1/M2 kararları**
- M0 kararı geçerli; M1 `CONDITIONAL_ON_Cf`; M2 için hüküm yok.

**Eksik fiziksel girdiler**
- `C_f`, `Λ`, renormalize `⟨O_SM⟩` + karışım, `v_H(T)`/termal geçmiş.

**Bir sonraki araştırma sorusu**
- `Q48-OSM-RENORMALIZED-DEFINITION`.

**Mühendislik/nümerik doğrulama olgunluğu: %93.0** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu puanı değildir.
