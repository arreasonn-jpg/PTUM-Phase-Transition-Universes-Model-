# ψ Kaynak Teriminin RG Tutarlılığı (Q49)

Kaynak: `Q49_PSI_SOURCE_RG.json`.

İncelenen nicelik:

```
⟨[𝒪_SM]_R(μ)⟩ / Λ_R(μ)        (Λ_R = Λ ; EFT içinde koşmaz)
```

---

## 1. Beş soru, beş yanıt

### 1. Operatörün ölçek bağımlılığı Wilson katsayısına nasıl aktarılır?

`[𝒪_SM]_R(μ) = Z_O(μ) 𝒪_SM` olduğundan `L_int = −(ψ/Λ)[𝒪_SM]_R(μ)` yazılır. `𝒪_SM` kendi içinde
`C_f`'yi taşıdığı için μ-bağımsızlık `C_f(μ)`'nin koşmasıyla sağlanır:

```
μ dC_f/dμ = C_f γ_O
```

**Durum:** `SYMBOLIC_ONLY` (denklem yazılı; `γ_O` yok).

### 2. ψ alanının renormalizasyonu kaynak terimini nasıl etkiler?

`ψ_B = Z_ψ^{1/2} ψ_R` ⇒ kaynak katsayısı `Z_ψ^{1/2}` ile çarpılır. Bu, `𝒪_SM`'in kendi `Z_O`'sundan
**ayrı** bir çarpandır.

**Durum:** `MISSING_INPUT` (`Z_ψ` metinde yok; `main.tex:5757`).

### 3. Operatör karışımı beklenti değerine nasıl yansır?

```
⟨[𝒪_SM]_R⟩ = Z_O ⟨𝒪_SM⟩ + Σ_i Z_Oi ⟨𝒪_i⟩
```

Karışım, beklenti değerine **diğer operatörlerin beklentileri** üzerinden katkı verir — özellikle
`U_{SM,Y}` (zorunlu karışım) ve boyut-5 bozonik sınıflar (MOC-1…6). Yani karışım hesabı, beklenti
değerini yalnızca *çarpmaz*, **başka beklentileri de devreye sokar**.

**Durum:** `MISSING_INPUT` (`Z_Oi` ve `⟨𝒪_i⟩` — ikisi de yok).

### 4. Kaynak teriminin RG tutarlılığı için hangi β fonksiyonları gerekir?

Dördü birlikte gerekir:

1. `γ_O` (bileşik operatör),
2. `β(C_f)` (Wilson),
3. `γ_f`, `γ_H` (alan; `Z_ψ^{1/2}` üzerinden),
4. `β(Y_f)` (Yukawa; zorunlu karışım nedeniyle).

Bu dördü olmadan `d/dlnμ[(C_f/Λ)⟨𝒪⟩_R] = 0` **gösterilemez**.

**Durum:** `MISSING_INPUT` — metinde `anomalous dimension` ve `beta function` **0 kez** geçer.

### 5. Bu hesap fiziksel beklenti değerini belirlemeye yeterli midir?

**HAYIR.** `γ_O`'nun hesaplanması (hatta hesaplanabilir olması) yalnızca operatörün **ölçek koşmasını**
verir. `⟨𝒪_SM⟩`'in **değeri** şunlara bağlıdır:

- kuantum durumu (vakum / termal denge / denge-dışı) — Q48 `MI-06`,
- termal geçmiş `T(t)`, `g_*` ve `v_H(T)` / EW crossover — Q48 `MI-08`, `MI-09`,
- `C_f` ve `Λ` değerleri — Q48 `MI-10`, `MI-11`.

**Durum:** `MISSING_INPUT`.

> **Kritik ayrım:** `γ_O ≠ ⟨𝒪_SM⟩`. Renormalizasyonun tamamlanması, fiziksel beklenti değerinin
> hesaplandığı anlamına **gelmez**. Q48'in Level C boşluğu aynen durur.

---

## 2. Metnin kendi uyarısı (doğrudan alıntı)

`main.tex:5974–5977`:

> "A finite renormalized `⟨ψ²⟩` need not be positive, so the sign of the renormalized finite source
> must be evaluated rather than inferred from `Ṁ²` alone."

Q49 için anlamı: renormalize sonlu bir niceliğin **işareti** bare argümandan çıkarsanamaz. Bu ilke
`⟨𝒪_SM⟩` ve `ε_bias` için de geçerlidir; Q49 hiçbir işaret **varsaymamıştır**.

---

## 3. Q48 ile bağlantı

| Q48 kalemi | Q49 durumu |
|---|---|
| `MI-05` (`Z_O`, `Z_Oi`, `γ_O`) | **kapanmadı** — tek-ilmek hesabı yapılamadı |
| `MI-06` (kuantum durumu) | Q49 kapsamı dışı; durum değişmedi |
| `MI-10` (`C_f`) | yapısal olarak ele alındı; **değer yok** |
| `MI-11` (`Λ`) | rolü netleşti (koşmaz); **değer yok** |
| Level B | **hâlâ eksik** |
| Level C | **tanımsız** |

---

## Tamamlananlar

- Beş sorunun beşi ayrı ayrı yanıtlandı (1 `SYMBOLIC_ONLY`, 4 `MISSING_INPUT`).
- `Λ_R = Λ` gerekçesi ve `ψ_R = Z_ψ^{1/2}ψ_R` çarpanı açıkça yazıldı.
- Karışımın beklenti değerine **diğer beklentiler** üzerinden girdiği formülize edildi.
- Gereken dört β fonksiyonu listelendi; hiçbirinin metinde olmadığı yokluk taramasıyla gösterildi.
- "5. soru" ayrımı (`γ_O ≠ ⟨𝒪_SM⟩`) vurgulandı.

## Kalanlar

- `Z_ψ`, `γ_O`, `β(C_f)`, `β(Y_f)`: **yok**.
- `⟨𝒪_i⟩` (karışım karşılıkları): **yok**.
- Kuantum durumu ve termal/Higgs geçmişi: **yok** (Q48'den devir).
- `C_f`, `Λ` değerleri: **yok**.

## Operatör bazının durumu

Karışım terimleri baz tarafından belirlenir; boyut-5 bozonik sınıflar eksik olduğu için beklenti
değerine giren `⟨𝒪_i⟩` listesi **tam değil** (KE).

## Tek-ilmek hesabının durumu

**YAPILAMADI** — `Z_ψ`, `Z_O`, `Z_Oi` yok.

## Anormal boyut matrisi

**ÜRETİLMEDİ** — `γ_O` değer olarak yok.

## Wilson katsayısı RG akışı

**SYMBOLIC_ONLY** — `μ dC/dμ = Cγ` biçimi verildi; katsayı yok.

## Q48 kararının güncel durumu

`RENORMALIZATION_INCOMPLETE` — **değişmedi**. Q47 `OPERATOR_NOT_PHYSICALLY_SPECIFIED` ve S1
`SUSPENDED_PENDING_PREREQUISITE` da korunmuştur.

## Sonraki araştırma sorusu

`Q50-PSI-DIM5-BOSONIC-BASIS` — karışımın beklenti değerine hangi `⟨𝒪_i⟩`'lerin gireceğini belirler.

## Mühendislik/nümerik doğrulama olgunluğu (%)

ψ kaynak terimi bileşeni (5 soru): **%100** (5/5 yanıt). Katsayı bileşeni: **%0**.
Paket geneli: **%88.0** (mühendislik/nümerik; fizik tamamlanması %0.0).
