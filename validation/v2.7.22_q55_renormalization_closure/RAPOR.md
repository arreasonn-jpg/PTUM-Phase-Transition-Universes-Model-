# Q55 — Bir-İlmek Renormalizasyon Kapanışı ve İki-İlmek Hazırlığı

**Paket:** `validation/v2.7.22_q55_renormalization_closure/`
**Amaç:** Q53/Q54'ün koşullu benchmark sonucunu **renormalizasyon bakımından** kapatmak:
D1 Z–γ tutarsızlığını çözmek, bare/renormalize ilişkisini sabitlemek, ε/μ konvansiyonlarını
uzlaştırmak, genlik tensöründen Lagranjiyen katsayısına geçişi doğrulamak, alan
renormalizasyonu için eksik girdileri belirlemek ve **ancak bunlar kapanırsa** iki-ilmek
hesabına geçmek.

---

## 0. Tek paragraf özet

Q54'ün **D1** bulgusu, Z yönü ve γ tanımı açıkça yazılıp **μ-türevi bare niceliğin μ
bağımsızlığından türetilerek** kapatıldı: tam `Fraction` seri cebiriyle

```
Z = 1 + Delta/eps ,  Delta = -p        (p = 12 ReT/(16 pi^2 Lambda))
d/dlnmu (C_R * Gamma_R) = 0  ->  g = p  ->  gamma_phys = dlnC_R/dlnmu = 2p
=>  gamma = -2 Delta   (TURETILDI, varsayilmadi)
```

Karar **`SIGN_CONVENTION_RECONCILED`**: büyüklük `|γ| = 24` üç pakette de doğru; **işaret
`+24`'tür** ve kanonik çift **Q54 C-a**'dır. Q53'ün `(Z=−12/ε, γ=−24)` çifti kendi ilan ettiği
kuralla çelişir (yalnızca **işaret** hatası), Q54'ün **C-b**'si de kendi kuralıyla çelişir
(`+24` beklenirken `−24` yazılmış). Hiçbir önceki paket değiştirilmedi. ε konvansiyonu
(`d=4−2ε` ↔ `d=4−ε'`) için `Δ' = 2Δ`, `γ = −Δ'` dönüşümü kanıtlandı ve **fiziksel anormal
boyutun değişmediği** gösterildi (`12` vs `24` aynı fiziğin iki yazımı). Operatör
normalizasyonundaki son iki çarpan **bağımsız** türetildi: h.c. çifti (2) ve fonksiyonel türev
(`∂⁴(H†H)² = 2T`, 16 atama). Alan renormalizasyonu envanteri **15 kalem, hepsi `null`**
(hesaplanmamış = 0 **değil**). İki-ilmek hazırlığı: bacak/döngü sayımıyla **3 sınıf**
(`(n_Y,n_λ) = (5,0), (3,1), (1,2)`), **8 alt-divergence** kalemi; **katsayı ilan edilmedi**
(`TWO_LOOP_NOT_READY`: `λ_H`, gauge fixing, `μ`, alan `Z`'leri yok). Kapanış **yalnızca koşullu
benchmark** içindir; kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak **değişmedi**.

## 1. A — D1 tutarsızlığının çözümü

Başlangıçta `(Z = −12/ε, γ = −24)` **doğru kabul edilmedi**; her nesne ayrı tanımlandı
(bare/renormalize operatör, bare/renormalize Wilson katsayısı, Z yönü, ADM tanımı, RG yönü).

| adım | işlem | sonuç |
|---|---|---|
| 1 | Q54 S10'dan bare 1PI vertex | `1 − p(1/ε + L)`, `L = ln(μ²/Δ)` |
| 2 | Z, kutbu iptal edecek şekilde **türetilir** | `Z = 1 + Δ/ε`, `Δ = −p` |
| 3 | `Z⁻¹Γ₀` çarpımı | `1 − pL + O(p²)`; **p¹'de kutup yok** |
| 4 | μ-türevi | `d/dlnμ (1 − pL) = −2p` |
| 5 | `d/dlnμ(C_RΓ_R) = 0` çözümü | `g = p` |
| 6 | fiziksel koşu | `γ_phys = dlnC_R/dlnμ = 2p` |
| 7 | Δ ile ilişki | **`γ = −2Δ`** (türetildi) |

Alternatif Z yönü (`O_R = Z′O_0`) ayrı yazıldı: `Δ′ = −Δ`, `γ = +2Δ'` → **aynı** `2p`. İki
konvansiyonun fiziksel eşdeğerliği bu şekilde kanıtlandı; **işaret yön ile birlikte döner**.

| çift | `Z` | Δ | kural | beklenen γ | yazılan γ | tutarlı |
|---|---|---|---|---|---|---|
| Q53 | `−12/ε` | −12 | `γ=−2Δ` | **+24** | −24 | ❌ |
| Q54 C-a | `−12/ε` | −12 | `γ=−2Δ` | **+24** | +24 | ✅ |
| Q54 C-b | `+12/ε` | +12 | `γ=+2Δ'` | **+24** | −24 | ❌ |

**Karar: `SIGN_CONVENTION_RECONCILED`.** Bulgular: **F1** kural doğru, Q53'ün γ **işareti**
hatalı; **F2** Q54 C-a kanonik; **F3** Q54 C-b kendi kuralıyla tutarsız; **F4** fizik değişmez
(`|γ| = 24`, `dlnC_R/dlnμ = +24 ReT/(16π²Λ)` → katsayı μ ile **artar**).

## 2. B — Epsilon konvansiyonları

| | `d = 4−2ε` | `d = 4−ε'` (`ε'=2ε`) |
|---|---|---|
| döngü kutbu | `1/ε` | `2/ε'` |
| genlik kutbu | `−p/ε` | `−2p/ε'` |
| `Z` kutup katsayısı | `Δ = −p` | `Δ' = −2p = 2Δ` |
| γ kuralı | `γ = −2Δ` | `γ = −Δ'` |
| **γ** | **`2p`** | **`2p`** ✅ |
| yazılan katsayı | `12/(16π²εΛ)` | `24/(16π²ε'Λ)` |

**Fiziksel anormal boyut ε tanımından bağımsızdır**; `12` ve `24` aynı fiziğin iki yazımıdır
(hangi ε'da olduğu her zaman belirtilmelidir).

## 3. C — Operatör normalizasyonu

`24 = 2·3·1·2·2` ayrıştırmasının **son iki** çarpanı bağımsız türetildi:

* **h.c. çifti (2):** 24 `(bacak, sıra)` düzenlemesi **tektir** (`all_unique = true`); 8'i
  sıralıdır (4 `T` + 4 `T*`); eşlenik çiftler `T + T* = 2ReT` verir ve eşlenme sıralı desenlerde
  **sabit noktasızdır** → bu `2` Wick çokluğu değil, h.c. eşlenmesidir.
* **operatör normalizasyonu (2):** `∂⁴/∂H∂H†∂H∂H† (H†H)² = 2T`, **16 ayrı** indeks atamasında;
  genlik `∝ T` olduğundan `C = (tensör katsayısı)/2`.

Genlik → Lagranjiyen geçişi 6 adımda yazıldı: `8ReT ×3 ×1 = 24ReT → /2 = 12ReT`. Q54'ün kayıtlı
sayılarıyla birebir: `1104 = 24·46`, `552 = 12·46`. **Çift sayım yok.**

## 4. D — Alan renormalizasyonu

15 kalem listelendi (`Z_ψ, Z_H, Z_Q, Z_d, Z_u, Z_l, Z_{g_s}, Z_g, Z_{g'}, Z_{λ_H}, Z_{μ_H²},
Z_{A1A1}, Z_{F_dF_d}, Z_{F_d→A1}, μ`). **Hiçbiri hesaplanmadı**: her biri `value = null`,
`is_zero = false`, gerekçeli. `Z_{F_d→A1}` yalnızca **koşullu benchmark**'ta (12) vardır.
Kanonik kaynakta `λ_H`, `g_s`, `g`, `g'`, `g_ψH`, `μ`, MS̄ şeması **yok** → tam `γ` **ilan edilmez**.

## 5. E — İki-ilmek hazırlığı

Bacak/döngü sayımı (`n_f = n_I+n_Y`, `n_H = (n_I+n_Y+4n_λ−4)/2`, `L = n_f+n_H−V+1`) ile
`n_I = 1`, `L = 2` için **tam üç sınıf**: `(n_Y,n_λ) = (5,0), (3,1), (1,2)`.
`λ_H` kanalı ikisinde açıktır. **8 alt-divergence** kalemi sınıflandırıldı (`Z_ψ`, `Z_H`,
`Z_Q/Z_d`, `Z_y`, `Z_{λ_H}`, `Z_{F_dA1}` (girdi), `Z_{A1A1}`, örtüşen iki-ilmek).
Subdivergence gereksinimi: `1/ε²` ve `1/ε` katsayıları bir-ilmek `Z`'lerle **tam** iptal
edilmeli; örtüşen diverjanslar için iki-ilmek `Z`'si gerekir.
**Fizibilite: `TWO_LOOP_NOT_READY`**; katsayı **`null`** (0 de değil). Gauge (gauge fixing +
ghost) ve flavour (`tr[C_dYY†YY†…]` tipi yeni izler) etkileri **niteliksel** olarak yazıldı,
**hesaplanmadı**.

## 6. Kapanış

### Tamamlananlar
1. D1 çözümü: 7 adımlı türetme, tam `Fraction` cebir, karar `SIGN_CONVENTION_RECONCILED`.
2. Bare/renormalize ilişkisi, Wilson katsayısı yönü, ADM ve RG yönü açıkça sabitlendi.
3. ε konvansiyonları (`4−2ε` ↔ `4−ε'`) tablosu ve **değişmezlik kanıtı**.
4. Operatör normalizasyonu ve h.c. çarpanının bağımsız türetimi + çift sayım kanıtı.
5. Alan renormalizasyonu envanteri (15 kalem, hepsi `null`).
6. İki-ilmek sınıf sayımı (3 sınıf) + alt-divergence envanteri (8) + eksik girdi listesi (10).
7. Q53/Q54/Q55 uzlaştırma tablosu (13 satır, 12 uyum; tek fark D1 işareti).
8. Kanonik/benchmark ayrımı: 16 renormalizasyon girdisi + 10 benchmark varsayımı.
9. 40 sayısal denetim (40/40), 34 iddia, 9 Türkçe rapor, manifest.

**Testler (ayrı raporlanır).** *Yerel* (`/tmp/q53venv`): Q55 test dosyası **137 passed**; tam
suite **2056 passed, 1 skipped**; `v2.7.4` mutasyonu `git checkout --` ile geri alındı.
*CI* (run `52746298916`, sha `62810bf`): **success** — `python-regression`, `latex-build`,
`detect-bundled-archive` ve dört lattice/grid işi başarılı; `scan-*` ve `class-cobaya-archive-audit`
tasarım gereği **skipped**.

### Kalanlar
1. Kanonik `Z_ψ, Z_H, Z_{λ_H}`, `Z_γ`, `Z_y` (girdi yok).
2. Kanonik `λ_H`, `g_s`, `g`, `g'`, `y_d` **sayısal** değerleri.
3. MS̄ şeması + `μ` tanımı + `γ₅`/evanescent reçetesi.
4. İki-ilmek katsayısı ve `1/ε²` yapısı.
5. `β` fonksiyonu (alan `Z`'leri ve `μ` olmadan türetilemez).
6. Gauge fixing + ghost sektörü; örtüşen diverjanslar.

### D1 kararı
**`SIGN_CONVENTION_RECONCILED`** — kanonik çift Q54 **C-a**: `Z = −(1/ε)(12/16π²)ReT`,
`γ = +24/(16π²)ReT`; büyüklük `24`, işaret `+`, fizik değişmedi.
Q53 ve Q54 **değiştirilmedi**; farklar yalnızca Q55'te kayıtlıdır.

### Bir-ilmek benchmark kararı
**Kapanış `CLOSED_CONDITIONALLY`**: Z–γ işareti, bare/renormalize ilişkisi, ε/μ konvansiyonu,
operatör normalizasyonu ve alan envanteri kapatıldı; **benchmark** kararı
`CONDITIONAL_BENCHMARK_COMPUTED_NONZERO` olarak korunuyor. **PTUM katsayısı değildir.**

### İki-ilmek fizibilitesi
**`TWO_LOOP_NOT_READY`** (`lambda_H` değeri, gauge fixing, `μ`, alan `Z`'leri yok). Katsayı
**ilan edilmedi**; D1 çözüldüğü için *kavramsal* engel kalmadı, engel **girdi**dir.

### Kanonik PTUM kararı
**`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`** — **değişmedi**. `numeric_coefficients_for_ptum = 0`,
`may_be_reported_as_ptum_result = false`.

### Mühendislik/nümerik olgunluk (%)
**%90.0** — ağırlığın `%7`'si kanonik `Z/γ/β` hesabına, `%3`'ü hesaplanmış iki-ilmek
katsayısına ayrıldı ve **0 puan** aldı.

### Fiziksel tamamlanma (%)
**%0.0** — kanonik `Z`, `γ`, `β` veya Wilson katsayısı hesaplanmadı.

### Q56 önerisi
**`Q56-CANONICAL-SCHEME-AND-FIELD-RENORMALIZATION`**: (i) PTUM için kanonik bir şema (MS̄ +
`γ₅`/evanescent reçetesi + `μ`) tanımlanabilir mi; (ii) `λ_H`, `g_s`, `g`, `g'`, `y_d` için
kanonik kaynaktan (veya ilan edilmiş bir benchmark'tan) sayısal değer çıkarılabilir mi;
(iii) `Z_ψ, Z_H, Z_{λ_H}` bir-ilmek düzeyinde hesaplanıp **tam** `γ_{A1,F_d}` yazılabilir mi?
**İki-ilmek hesabına ancak bu girdiler tanımlandıktan sonra geçilmelidir.**
