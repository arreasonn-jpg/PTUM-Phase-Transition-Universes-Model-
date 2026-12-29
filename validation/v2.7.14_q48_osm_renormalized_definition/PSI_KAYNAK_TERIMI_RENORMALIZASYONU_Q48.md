# ψ Kaynak Teriminin Renormalizasyonu (Q48)

İncelenen ifade:

```
L_int = −(ψ/Λ) 𝒪_SM        (bare biçim, main.tex:2140)
L_int^R = −(ψ_R/Λ_R) [𝒪_SM]_R(μ)   (renormalize biçim, Q48'in kurduğu hedef)
```

`Λ_R = Λ` yazılır çünkü EFT içinde `Λ` bir ölçek (bookkeeping) parametresidir ve **koşmaz**; koşan
nicelik `C_f(μ)`'dür (`main.tex:2358`: `[C_f]=0`, `[Λ]=1`, fiziksel katsayı `C_f/Λ` boyut −1).
Ancak `Λ`'nın **değeri ve UV kökeni** fiziksel girdidir ve `MISSING_INPUT`'tır (`main.tex:2827`).

Kaynak: `Q48_SOURCE_TERM_RENORMALIZATION.json`. Katsayı **atanmamıştır**.

---

## 1. Beş soru, beş yanıt

### Soru 1 — ψ alanının renormalizasyonu kaynak katsayısını nasıl etkiler?

`ψ_R = Z_ψ^{1/2} ψ_bare` yazılırsa

```
L_int = −(Z_ψ^{1/2} ψ_R / Λ) 𝒪_SM
```

yani kaynak katsayısı **`Z_ψ^{1/2}` ile çarpılır**. Buna ek olarak `𝒪_SM`'in kendi `Z_O`'su ve
`Λ`'nın (sabit kalsa da) UV değeri çarpan olarak girer.

**Durum:** `MISSING_INPUT` — `Z_ψ` metinde yoktur (`main.tex:5757`: polish/CTP düzeltmeleri ve
döngü katkıları hesaba katılmamıştır).

### Soru 2 — `1/Λ` bağımsız bir Wilson katsayısı olarak mı ele alınmalı?

Hayır, iki ayrı şey karıştırılmamalıdır:

- **EFT içinde** bağımsız katsayı `C_f/Λ` **çarpımıdır** (boyut −1). `Λ` bir ölçek etiketidir, EFT
  içinde koşmaz; koşan `C_f(μ)`'dür.
- **Fiziksel olarak** `Λ`'nın değeri ve UV kökeni bağımsız bir girdidir (`main.tex:2827`:
  "coefficients `C_f`, cutoff `Λ`, Higgs-portal coupling … are not fixed").

Metin `C_f` ile `1/Λ`'yı **ayrı nicelikler** olarak kullanır (`main.tex:2356`, `2358`, `1285`).

**Durum:** `MISSING_INPUT` — `Λ` değeri ve `C_f(μ)` koşması yoktur.

### Soru 3 — `C_f/Λ` çarpımı için hangi normalizasyon bilgileri gerekiyor?

| # | Bilgi | Durum |
|---|---|---|
| (i) | `𝒪_SM`'in h.c. dahil normalizasyonu | **metinde açık** (`main.tex:2149–2156`) |
| (ii) | Higgs beklenti değeri normalizasyonu (`⟨H⟩ = (0, v/√2)`) | **metinde kullanılan konvansiyon** (`main.tex:2166`) |
| (iii) | `Y_f` ile `C_f` arasındaki ölçek/fark ilişkisi | **eksik** |
| (iv) | fermiyon dalga fonksiyonu normalizasyonu (`Z_f`) | **eksik** |

(i) ve (ii) numerik kimliklerle doğrulanmıştır: `f̄_L C f_R + h.c. = Re C f̄f + i Im C f̄γ₅ f`
(N2, sapma `2.5e-15`) ve metnin `y^S = c^S v/(√2Λ)` formülü bu ayrışımla birebir uyuşur
(N3, max bağıl sapma `4.9e-15`). Yani **fazladan 2 çarpanı yoktur**; metnin normalizasyonu kendi
içinde tutarlıdır (Q48-L08, Q48-L09).

**Durum:** `KISMI` — (i), (ii) doğrulandı; (iii), (iv) eksik.

### Soru 4 — μ bağımlılığı fiziksel gözlenebilirlerde nasıl dengelenmeli?

Gözlenebilir bir nicelikte `μ` bağımlılığı şu üç katkının toplamında ortadan kalkmalıdır:

```
d/d ln μ [ (C_f(μ)/Λ) · ⟨𝒪_SM⟩_R(μ) · Z_ψ^{1/2}(μ) ] = 0
   ⇔  β(C_f) ile γ_O (⟨𝒪_SM⟩_R) ve Y_f/Higgs koşması dengelenir
```

Metinde `γ_O`, `β(C_f)`, `β(Y_f)` **hiçbiri yoktur** (`main.tex:2448`: "does not include quantum
trace anomalies, loop-induced curvature operators, or a renormalized in-in effective action").
Dolayısıyla dengeleme **gösterilemez**.

**Durum:** `MISSING_INPUT`.

### Soru 5 — Kaynak teriminin renormalizasyonu yalnızca `𝒪_SM`'in renormalizasyonundan mı ibaret?

**Hayır.** En az altı bileşen gereklidir:

1. `Z_ψ^{1/2}` (ψ dalga fonksiyonu),
2. `Z_O` ve `Z_Oi` (bileşik operatör ve karışımı),
3. `Λ` (UV girdisi; EFT içinde koşmaz),
4. `Y_f` / Higgs / vev renormalizasyonu (`⟨𝒪_SM⟩` içinde görünür),
5. `U_{SM,Y}` ile **zorunlu karışım** (aynı monom yapısı, bkz. `KARISIM_DEFTERI_Q48.md` §2),
6. potansiyeldeki sabit (vakum) terimin çıkarılması.

**Durum:** `MISSING_INPUT` — altısı da eksik.

---

## 2. Tutarlılık gereksinimleri (özet liste)

```
ψ_R      = Z_ψ^{1/2} ψ_bare
[𝒪_SM]_R = Z_O 𝒪_SM + Σ_i Z_Oi 𝒪_i
Λ_R      = Λ   (EFT içinde koşmaz) + UV değeri fiziksel girdi
d/dlnμ   [ (C_f/Λ) ⟨𝒪_SM⟩_R ] = 0  (toplam denge)
vakum    : sabit terim potansiyelden çıkarılır
```

`Z_ψ`, `Z_O`, `Z_Oi`, `γ_O`, `β` fonksiyonları için **hiçbir analitik/sayısal değer üretilmemiştir**.

---

## 3. Metnin kendi yöntemsel uyarısı (doğrudan alıntı)

`main.tex:5974–5977`:

> "A finite renormalized `⟨ψ²⟩` need not be positive, so the sign of the renormalized finite source
> must be evaluated rather than inferred from `Ṁ²` alone."

Bu, metnin **tek** "renormalize edilmiş beklenti değeri" beyanıdır ve `⟨ψ²⟩` içindir. Q48 için
yöntemsel anlamı: **renormalize sonlu bir niceliğin işareti bare argümandan çıkarsanamaz, hesap
gerekir.** Aynı ilke `⟨𝒪_SM⟩` ve kaynak katsayısı `ε_bias` için de geçerlidir; bu nedenle Q48
`⟨𝒪_SM⟩` için hiçbir işaret **varsaymamıştır** (Q48-L19).

---

## 4. Sonuç

Kaynak teriminin renormalizasyonu, `𝒪_SM`'in renormalizasyonundan **fazlasını** gerektirir ve
gereken altı bileşenin hiçbiri metinde verilmemiştir. Bu nedenle renormalize kaynak terimi
**tanımlı değildir** ve büyüklüğü/işareti hesaplanamaz.

---

## Tamamlananlar

- Renormalize biçim `−(ψ_R/Λ_R)[𝒪_SM]_R(μ)` kuruldu ve `Λ_R = Λ` gerekçesi yazıldı.
- Beş sorunun beşi ayrı ayrı yanıtlandı: 0 tam, 1 kısmi, 4 `MISSING_INPUT`.
- Normalizasyon konvansiyonu iki numerik kimlikle (N2, N3) doğrulandı: fazladan 2 çarpanı yok.
- Altı bileşenli tutarlılık gereksinim listesi çıkarıldı.
- Metnin `⟨ψ²⟩` işaret uyarısı (`5976`) yöntemsel ilke olarak kaydedildi.

## Kalanlar

- `Z_ψ`, `Z_O`, `Z_Oi`, `γ_O`, `β(C_f)`, `β(Y_f)`: **yok**.
- `Λ` değeri ve `C_f` değerleri: **yok**.
- `μ` bağımlılığının denge gösterimi: **yapılamaz** (girdi yok).
- Vakum (sabit) terimin operator düzeyinde çıkarma kuralı: **tanımsız**.

## Formal operatör tanımı

Level A tamam: `𝒪_SM` üç monom + h.c., boyut 4, singlet, Hermitik; `ψ` yalnızca çarpan.

## Renormalize operatör durumu

**EKSİK.** `[𝒪_SM]_R(μ)` tanımsız olduğu için kaynak teriminin renormize biçimi de tanımsızdır;
`RENORMALIZED_OPERATOR_DEFINED` kazanılmamıştır.

## Fiziksel beklenti değeri durumu

**TANIMSIZ.** Kaynak büyüklüğü `C_f⟨𝒪_SM⟩/Λ` üç girdiye bağlıdır; üçü de eksik. İşaret ve değer
**varsayılmamıştır**.

## Q47 kararının güncel durumu

`OPERATOR_NOT_PHYSICALLY_SPECIFIED` — değişmedi. Q47'nin `CONDITIONAL_ON_Cf` durumu da korunmuştur:
`C_f` sabitlenmedikçe koşullu kalır.

## Sonraki araştırma sorusu

`Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION`: `γ_O` ve tek-ilmek karışım matrisi belirlenmiş şemada
hesaplanabilir mi; ψ'ye bağlı fermiyon kütle kayması şema-bağımsız mı?

## Mühendislik/nümerik doğrulama olgunluğu (%)

Kaynak terimi bileşeni (5 soru): **%100**. Katsayı hesabı: **%0**. Paket geneli: **%90.0**
(mühendislik/nümerik).
