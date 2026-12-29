# Q47 — Operatörün Tam Katsayı Zinciri

**Paket:** `validation/v2.7.13_q47_cf_provenance/`
**Kaynak:** `main.tex` (sha256 `0d326d5e…7daa`, 6318 satır)
**Makine çıktısı:** `Q47_COUPLING_LEDGER.json` (13 kalem), `Q47_SOURCE_MAP.json` (31 çapa, tamamı token-doğrulandı)
**Kapsam:** yeni fizik yok, simülasyon yok, ODE yok, tarama yok, **hiçbir katsayıya sayısal değer atanmadı**.

---

## 1. Etkileşim ve normalizasyon

Eylemde (`main.tex:2294`):

```
S_matter = ∫ d⁴x √(−g) [ L_PTUM^(0) + L_SM^(0) − U_Y − U_ψH ]
U_Y  = ψ O_SM / Λ
U_ψH = ½ g_ψH ψ² H†H
```

Eşdeğer Lagrangian yazımı (`main.tex:2140–2142`):

```
L_rh = −(ψ/Λ) O_SM − ½ g_ψH ψ² H†H
```

İki bağımsız yazım **aynı katsayıyı** verir: `L_int = −ψ O_SM/Λ`. Ek bir ½, 1/Λ² veya yeniden normalizasyon çarpanı **yoktur**. Metin bunu kendi de yazar: "the chiral operator is a dimension-five EFT interaction with coefficient `C_f/Λ`, not a renormalizable `ψ f̄ f` Yukawa coupling" (`main.tex:2358–2360`).

---

## 2. Katsayı zinciri (13 kalem)

| # | Sembol | Tanım | Boyut | Kanonik değer | Kaynak | Bağımsız tanım yerleri | Diğerleriyle ilişkisi |
|---|---|---|---|---|---|---|---|
| C01 | `C_d` | `Q̄_L C_d H d_R` monomialinin flavor matrisi | **0** | **UNSPECIFIED** | 2149, 2157 | 2149 | C_f ailesinin d bileşeni; `Y_d` ile aynı yapı, **eşitlik iddia edilmez** |
| C02 | `C_u` | `Q̄_L C_u H̃ u_R` katsayısı | **0** | **UNSPECIFIED** | 2149, 2157 | 2149 | `H̃ = iσ₂H*` kullanılır |
| C03 | `C_e` | `L̄_L C_e H e_R` katsayısı | **0** | **UNSPECIFIED** | 2149, 2157 | 2149 | C_f ailesinin e bileşeni |
| C04 | `C_f` | Tek-flavor diyagonal katsayı `C_{f,ii} = c^S_{fi} + i c^P_{fi}` | **0** | **UNSPECIFIED** | 2162–2169 | 2162–2169, 1311 (Re kısmı) | `y^S`, `y^P`, `y^eff` bunlardan türer |
| C05 | `c^S_{fi}`, `c^P_{fi}` | `C_f`'nin skaler/pseudoskalar bileşenleri | **0** | **UNSPECIFIED** | 2160–2161 | — | `y^S = c^S v/(√2Λ)`, `y^P = c^P v/(√2Λ)` |
| C06 | `Λ` | UV kesme ölçeği | **1** | **UNSPECIFIED** | 2137, 2353, 2827–2830 | 2140, 2294 | `C_f/Λ` birleşik katsayısı boyut −1 |
| C07 | `C_f/Λ` | Fiziksel boyut-5 katsayısı | **−1** | **UNSPECIFIED** | 2358 | 2294 (`U_Y`) | C_f ve Λ'nın **çarpımı**; ikisi ayrı büyüklüktür |
| C08 | `y^S_{ψf}` | Kırılmış fazda skaler ψ-fermiyon eşleşmesi | **0** | **UNSPECIFIED** | 2167 | 2167, 1311 (`y^eff`) | `= c^S v/(√2Λ)`; `y^eff` ile aynı büyüklüğün iki yazımı (`v ↔ v_H`) |
| C09 | `y^P_{ψf}` | Pseudoskalar eşleşme | **0** | **UNSPECIFIED** | 2168 | 2168 | CP-even toplulukta bias'a katkısı yok (2171–2175) |
| C10 | `y^eff_{ψf}` | Termal bias'ta kullanılan etkin eşleşme | **0** | **UNSPECIFIED** | 1311 | 1311 | `= Re[(C_f)_ii] v_H/(√2Λ)`; `ε^(T) = −Σ y^eff Δ_T⟨f̄f⟩` |
| C11 | `Y_{u,d,e}` | SM Yukawa matrisleri (karşılaştırma) | **0** | SM değerleri (**metinde sayı yok**) | 2255–2258 | 2255 | C_f ile **aynı operatör yapısı**; metin eşitlik kurmaz |
| C12 | `v_H` (ve `v`) | Kırılmış faz Higgs VEV'i | **1** | **UNSPECIFIED** | 1311, 2167 | 1311, 2167 | `y^S` ve `y^eff`'in payı; `v_H(T)` verilmemiş |
| C13 | `g_ψH` | Higgs-portal katsayısı (kaynak için **gerekmez**) | **0** | **UNSPECIFIED** | 2140–2142, 2827 | 2140 | ψ'de **çift** → ψ=0 kaynağı üretmez |

**Sayısal değer sayısı: 0 / 13.** Metin bu zincirde hiçbir katsayıya sayı vermez; kendi de "`C_f`, `Λ`, `g_ψH`, condensate history … are not fixed, so no PTUM benchmark value is assigned" der (`main.tex:2827–2830`).

### 2.1 Matris şekli hakkında dürüstlük notu

`Y_{u,d,e}` için metin açıkça "dimensionless complex 3×3 flavour matrices" der (`main.tex:2257–2258`). `C_{u,d,e}` için yalnızca "**dimensionless flavour matrices**" denir (`main.tex:2157`); **"3×3" ifadesi C için yazılmamıştır**. Bu paket C'nin şeklini 3×3 varsaymaz; `matrix_shape` alanı bu nedenle "flavour matrisi (metin boyut sayısını vermez)" olarak kaydedilmiştir.

---

## 3. Özel kontrol: `C_f` ile `1/Λ` aynı katsayı mı?

**Yanıt: HAYIR.** Kanıt:

1. `[C_f] = 0` ve `[g_{\psi H}] = [\lambda_H] = [Y_f] = [C_f] = 0`; `[Λ] = [M_Pl] = 1` (`main.tex:2353–2356`).
2. Metin birleşik katsayıyı **çarpım** olarak yazar: "coefficient `C_f/Λ`" (`main.tex:2358–2359`).
3. `C_f`, "dimensionless flavour matrices" olarak tanımlanır (`main.tex:2157`); `Λ` bir kesme ölçeğidir.
4. Metinde `C_f = 1/Λ`, `C_f Λ = sabit` veya benzeri **hiçbir eşitlik yoktur**.

Sonuç: `C_f` boyutsuz Wilson matrisi, `Λ` kütle boyutlu kesmedir; fiziksel katsayı bunların **çarpımıdır** (`C_f/Λ`, boyut −1). Kırılmış fazda `y^S = c^S v/(√2Λ)` yine **çarpım** yapısıdır. Hiçbir yerde iki nicelik özdeşleştirilmemiştir; bu paket de özdeşleştirmez.

---

## 4. Operatörün eylemdeki yeri ve etkinliği

| Soru | Yanıt | Kaynak |
|---|---|---|
| Yazılı eylemde var mı? | **Evet**, `−U_Y` olarak | 2294 |
| Fermiyon EOM'lerinde etkin mi? | **Evet**, "active in the full action" | 2403 |
| Tam ψ EOM'de görünüyor mu? | **Evet**, `−O_SM/Λ` terimi açıkça yazılı | 2100–2101 |
| Homojen sayısal kodda var mı? | **Hayır**, kod SM alanlarını evrimleştirmez | 2449–2450 |
| Katsayı sabit mi? | **Hayır**, `C_f` ve `Λ` serbest | 2359–2361, 2827–2830 |
| Reormalize edilebilir mi? | **Hayır**, boyut-5 EFT | 2175, 2358 |

---

## 5. Sonuç

- 13 kalemlik katsayı zinciri tanım, boyut, kaynak satırı, bağımsız tanım yerleri ve karşılıklı ilişkilerle çıkarıldı.
- **Hiçbir kalemde sayısal değer yoktur**; 12 kalem `UNSPECIFIED`, `Y_f` ise "SM değerleri (metinde sayı verilmemiş)".
- `C_f` ile `1/Λ` **ayrı** büyüklüklerdir; fiziksel katsayı çarpımlarıdır.
- Normalizasyon iki bağımsız yazımda (2140 ve 2294) tutarlıdır; ek çarpan yoktur.

---

## Kapanış bloğu

**Tamamlananlar**
- 13 katsayı kalemi tam zincirle belgelendi (`Q47_COUPLING_LEDGER.json`); 31 kaynak çapası token-doğrulandı.
- `C_f` ≠ `1/Λ` kontrolü dört kanıtla yapıldı; hiçbir eşitlik varsayılmadı.
- Normalizasyonun iki bağımsız yazımda tutarlı olduğu gösterildi (2140 ↔ 2294).

**Kalanlar**
- Zincirdeki hiçbir katsayının sayısal değeri yok (12 `UNSPECIFIED` + `Y_f` sayısal olarak verilmemiş).
- `C_{u,d,e}`'nin matris şekli metinde belirtilmemiştir (3×3 varsayılmadı).

**Kaynak teriminin durumu**
- `J_ψ = ⟨O_SM⟩/Λ`; mekanizma yazılı ve iç tutarlı, büyüklük **hesaplanamaz** (katsayılar yok).

**M0/M1/M2 kararları**
- M0: `NOT_ADMISSIBLE_IN_CURRENT_MODEL` (değişmedi) · M1: `CONDITIONAL_ON_Cf` (değişmedi) · M2: hüküm yok.
- Q47 nihai etiketi: `OPERATOR_NOT_PHYSICALLY_SPECIFIED`.

**Eksik fiziksel girdiler**
- `C_{u,d,e}/C_f`, `Λ`, renormalize `⟨O_SM⟩`, `v_H(T)` + termal geçmiş, `g_ψH`, operator karışımı.

**Bir sonraki araştırma sorusu**
- `Q48-OSM-RENORMALIZED-DEFINITION`.

**Mühendislik/nümerik doğrulama olgunluğu: %93.0** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu veya fiziksel gerçeklik puanı **değildir**.
