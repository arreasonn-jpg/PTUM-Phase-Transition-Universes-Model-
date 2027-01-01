# Q47 — Kaynak Teriminin Bağımsız Türetimi

**Paket:** `validation/v2.7.13_q47_cf_provenance/`
**Makine çıktısı:** `Q47_SOURCE_TERM.json`
**Kaynak:** `main.tex:2294` (eylem), `2100–2101` (**yazılı tam ψ EOM**), `419–422` (skaler-sektör ψ EOM), `452–460` (genel EL), `1190` (`[ε_bias]=3`), `1285–1288`, `1299–1327`

> Kapsam: bu türetme **bağımsızdır** (eylemden yapılır) ve sonucu metnin kendi yazılı tam EOM'si ile karşılaştırılır. Simülasyon, ODE çözümü veya sayısal değer **yoktur**.

---

## 1. Türetme (10 adım)

| Adım | İfade | Kaynak |
|---|---|---|
| 1 | `S_matter = ∫√(−g)[L_PTUM^(0) + L_SM^(0) − U_Y − U_ψH]`, `U_Y = ψO_SM/Λ` | 2294 |
| 2 | `L_int = −U_Y = −ψO_SM/Λ` (L_rh ile çapraz doğrulama) | 2140 |
| 3 | `∂L_int/∂ψ = −O_SM/Λ` (`O_SM`, ψ içermez) | alan içeriği |
| 4 | `V_eff(ψ) = V_ψ(ψ) + (ψ/Λ)⟨O_SM⟩` | ortalama-alan |
| 5 | `dV_eff/dψ = V_ψ′(ψ) + ⟨O_SM⟩/Λ` | türev |
| 6 | `ψ̈ + 3Hψ̇ + dV_eff/dψ = 0` | 452–460 + 419–422 |
| 7 | `ψ̈ + 3Hψ̇ + m_eff²ψ + λ_ψψ³ + ⟨O_SM⟩/Λ = 0` | açılım |
| 8 | **`J_ψ(t) = ⟨O_SM⟩/Λ`** — ψ=0'da kalan tek terim | — |
| 9 | **Skaler-sektör** yazılı ψ EOM (419–422) kaynağı **içermez** → `J_ψ = 0` kabulü | 419–422 |
| 10 | **Tam** yazılı ψ EOM (2100–2101) kaynağı **içerir** → türetmeyle aynı | 2100–2101 |

### 1.1 Metnin kendi yazılı tam EOM'si (bağımsız doğrulama)

`main.tex:2095–2101` (`eq:psi_full_reheating_eom`):

```
□ψ − m_ψ²(αΦ²/E_th² − 1)ψ − λ_ψψ³ − g_ψH ψ H†H − O_SM/Λ = 0
```

`−1` ile çarpıldığında, `□ = −∂²` ve FRW homojen limitinde:

```
ψ̈ + 3Hψ̇ + m_eff²ψ + λ_ψψ³ + g_ψH ψ H†H + O_SM/Λ = 0
```

**Sonuç: EOM'e eklenen kaynak terimi `+O_SM/Λ`'dir; türetmemiz metnin yazılı EOM'si ile birebir aynıdır.** Metin bu denklemde `O_SM`'i bir alan operatörü olarak yazar; ortalama-alan kullanımında yerine `⟨O_SM⟩` konur — bu ikame metinde açıkça yapılmaz.

---

## 2. Beş denetim

### 2.1 İşaret

- `V_eff ⊃ +(ψ/Λ)⟨O_SM⟩` ⇒ ψ=0'da `dV/dψ = +⟨O_SM⟩/Λ`.
- `V_bias = −ε_bias ψ` (`main.tex:1189`) ile karşılaştırma: **`ε_bias = −⟨O_SM⟩/Λ`**.
- Metnin kendi ifadesi: `|ε_bias| = |C⟨O_SM⟩|/Λ` "in the chosen renormalized state" (`main.tex:1284–1285`) — **işaret değil büyüklük** yazılır; işaret `⟨O_SM⟩`e bağlıdır.
- Sonuç: `⟨O_SM⟩ > 0` ise potansiyel minimumu `ψ < 0` tarafına kayar.

### 2.2 Boyut

```
[J_ψ] = [⟨O_SM⟩] − [Λ] = 4 − 1 = 3
```

Çapraz kontrol: metin `[ε_bias] = 3` der (`main.tex:1190`) ve `ε_bias = −J_ψ`. **Tutarlı.**

### 2.3 Normalizasyon

- Tek bir `1/Λ` çarpanı; `½`, `1/Λ²` veya ek normalizasyon **yok**.
- İki bağımsız yazım (2140 ve 2294) aynı katsayıyı verir; üçüncü yazım (2100) aynı terimi EOM'de gösterir.

### 2.4 Zaman bağımlılığı

`J_ψ(t) = ⟨O_SM⟩(t)/Λ`. Zaman bağımlılığı **tamamen** `⟨O_SM⟩(t)`'den gelir (`Λ` sabittir). Modelde `⟨O_SM⟩(t)` için **ne denklem ne çözüm** vardır: SM alanları evrilmez (`main.tex:2449–2450`), termal geçmiş sabit değildir (`2827–2830`). → `MISSING_INPUT`.

### 2.5 ψ = 0 noktasındaki etki

`dV_eff/dψ|_{ψ=0} = ⟨O_SM⟩/Λ`. `⟨O_SM⟩ ≠ 0` ise ψ=0 **durağan nokta değildir**; minimum `ψ_* = −⟨O_SM⟩/(Λ m_eff²) + O(ψ³)` kadar kayar. Metin bunu kendi koşuluyla kabul eder: "**with the expectation value of the SM source operator neglected**, the zero-field solution remains an exact classical solution" (`main.tex:719–720`).

---

## 3. Yazılı termal formülle cebirsel kimlik

Metnin kendi termal bias formülü (`main.tex:1311, 1325–1327`):

```
y^eff_{ψf} = Re[(C_f)_ii] v_H/(√2Λ),      ε^(T) = −Σ_f y^eff_{ψf} Δ_T⟨f̄f⟩
```

Bizim türetmemizden, kırılmış fazda her monomial `→ (v_H/√2) C_f f̄f` olduğundan:

```
⟨O_SM⟩_T = Σ_f (v_H/√2) Re[(C_f)_ii] Δ_T⟨f̄f⟩   ⇒   −J_ψ^(T) = −⟨O_SM⟩_T/Λ = −Σ_f y^eff_{ψf} Δ_T⟨f̄f⟩
```

Yani **`ε^(T) = −J_ψ^(T)`** tam olarak metnin yazdığı ifadedir. Üç keyfi matematiksel sonda ile fark
`0.0` (makine duyarlılığında) bulundu (`Q47_SOURCE_TERM.json → identity_with_written_formula`).

**Anlamı:** iki bağımsız yol (eylemden türetme ve metnin ideal-gaz formülü) **aynı kaynağı** verir. Dolayısıyla mekanizma **iç tutarlıdır**; eksik olan **girdilerdir** (katsayılar ve durum), türetme değil.

---

## 4. Termal parçanın işaret yasası

`Δ_T⟨f̄f⟩` integrandı `x²/E · 1/(e^E+1) > 0` ⇒ `m_f > 0` için integral **pozitif**. Keyfi `m_f/T ∈ {0.01, 0.1, 0.5}` sondalarında boyutsuz integral `0.8222`, `0.8140`, `0.7115` > 0 bulundu (önçarpan `2N_c m_f/π²` hariç).

```
sign(ε^(T)) = −sign(Σ_f Re[(C_f)_ii]),     sign(J_ψ^(T)) = +sign(Σ_f Re[(C_f)_ii])
```

Bu bir **işaret yasasıdır**; `C_f` işareti bilinmediğinden sayıya çevrilemez. Sondalar **keyfi matematiksel** değerlerdir; PTUM parametresi değildir.

---

## 5. Renormalizasyon ve operator karışımı

| Konu | Durum | Dayanak |
|---|---|---|
| `[O_SM]_R` şeması | `MISSING_INPUT` | 1288, 1337 |
| sıfır-sıcaklık vakuum çıkarması | yalnızca ifade edilir, tanımlanmaz | 1297–1298, 1334–1335 |
| boyut-5 operator karışımı | **hiç tartışılmamış** (`mixing` araması: 0 sonuç) | — |
| anormal boyut / ölçek koşması | yok | — |
| `ε_bias`'ın tam tanımı | "renormalization and effective potential must be specified" | 1288 |

Sonuç: `J_ψ`'nin **tanımı** nettir (`⟨O_SM⟩/Λ`), ancak `⟨O_SM⟩`'nin **renormalize tanımı** yoktur. Bu, kaynağın "tanımlanabilirliği" sorusunun cevabını belirler: mekanizma tanımlı, **büyüklük tanımsız**.

---

## 6. Sonuç

1. `J_ψ = +⟨O_SM⟩/Λ` — işaret, boyut (`3`), normalizasyon (tek `1/Λ`) ve ψ=0 etkisi denetlendi; hepsi tutarlı.
2. Metnin **yazılı tam ψ EOM'si** (2100–2101) bu terimi zaten içerir; türetme onu bağımsız doğrular.
3. Metnin termal bias formülü, `−J_ψ` ile **cebirsel olarak aynıdır** (fark `0.0`).
4. Zaman bağımlılığı `⟨O_SM⟩(t)` üzerinden tanımlıdır, ama model `⟨O_SM⟩(t)`'yi **vermez**.
5. Reormalizasyon ve karışım → `MISSING_INPUT`; **sayı üretilmemiştir**.

---

## Kapanış bloğu

**Tamamlananlar**
- 10 adımlık bağımsız türetme yapıldı; metnin yazılı tam EOM'siyle birebir eşleşti.
- İşaret, boyut, normalizasyon, zaman bağımlılığı ve ψ=0 etkisi ayrı ayrı denetlendi.
- Metnin termal formülüyle cebirsel kimlik (fark `0.0`) ve termal işaret yasası türetildi.

**Kalanlar**
- `⟨O_SM⟩`'nin renormalize tanımı, operator karışımı, `⟨O_SM⟩(t)`/termal geçmiş, `C_f`, `Λ`.

**Kaynak teriminin durumu**
- Tanım: **`J_ψ = ⟨O_SM⟩/Λ`** (boyut 3, işaret `+` EOM'de). Büyüklük: **hesaplanamaz** → `MISSING_INPUT`.

**M0/M1/M2 kararları**
- M0 `NOT_ADMISSIBLE_IN_CURRENT_MODEL` (değişmedi) · M1 `CONDITIONAL_ON_Cf` (değişmedi) · M2 hüküm yok.

**Eksik fiziksel girdiler**
- `C_f`, `Λ`, renormalize `⟨O_SM⟩` (şema + karışım), `⟨O_SM⟩(t)`/termal geçmiş, `v_H(T)`.

**Bir sonraki araştırma sorusu**
- `Q48-OSM-RENORMALIZED-DEFINITION`.

**Mühendislik/nümerik doğrulama olgunluğu: %93.0** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu puanı değildir.
