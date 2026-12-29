# Vakum ve Termal Beklenti Değerleri (Q48, Level C)

Amaç: `⟨𝒪_SM⟩` için **hangi tanımların gerektiğini** ve metnin ne verip ne vermediğini belgelemek.
Hiçbir beklenti değeri **atanmamıştır**; `⟨𝒪_SM⟩` ne sıfır ne sıfırdan farklı varsayılmıştır.

Kaynak: `Q48_EXPECTATION_VALUE_REQUIREMENTS.json`.

---

## 1. Dört kavram

| ID | Nicelik | Durum | Neden |
|---|---|---|---|
| **EV1** | `⟨𝒪_SM⟩_0^bare` (bare vakum) | **TANIMSIZ** | Metin bare beklenti değeri tanımlamaz; subtraction kuralı yok |
| **EV2** | `⟨𝒪_SM⟩_0,R(μ)` (renormalize vakum) | **TANIMSIZ** | Şema, μ, `Z_O`, vakum çıkarması yok (`main.tex:1285`, `1288`) |
| **EV3** | `⟨𝒪_SM⟩_T` (sonlu sıcaklık) | **KISMİ (koşullu)** | Yalnızca ideal-gaz farkı `Δ_T⟨f̄f⟩` ve `y^eff` üzerinden (`main.tex:1299–1325`) |
| **EV4** | `Δ⟨𝒪_SM⟩_R = ⟨𝒪_SM⟩_{T,R} − ⟨𝒪_SM⟩_{0,R}` | **KISMİ (formal olarak iyi-güdümlü)** | Serbest Dirac gazında T-bağımsız ıraksama çıkarılır (`main.tex:1294`) |

---

## 2. Metnin verdiği tek somut ifade

`main.tex:1294–1310`, açıkça **koşullu** olarak (denge, kırılmış elektrozayıf faz, sabit fermiyon
kütlesi ve Higgs beklentisi, ideal Dirac gazı):

```
Δ_T⟨f̄f⟩ = (2 N_c m_f T²/π²) ∫₀^∞ dx (x²/E_f(x)) · 1/(e^{E_f(x)} + 1),
E_f(x) = √(x² + (m_f/T)²).
```

`m_f ≪ T` limitinde: `Δ_T⟨f̄f⟩ ≃ N_c m_f T²/6` (`main.tex:1310`).

`main.tex:1311–1316`:

```
y^eff_{ψf} = Re[(C_f)_ii] v_H /(√2 Λ),
```

`v_H` = sabit kırılmış-faz Higgs beklenti değeri; `i` köşegen fermiyon kütle öz-durumu.

`main.tex:1318–1325`:

```
ΔV_T(ψ) ⊃ Σ_f y^eff_{ψf} Δ_T⟨f̄f⟩ ψ ,
ε_bias^(T) = − Σ_f y^eff_{ψf} Δ_T⟨f̄f⟩ .
```

Bunlar **`⟨𝒪_SM⟩`'nin kendisi değildir**: `𝒪_SM`'in kırılmış fazdaki indirgenmiş biçiminin
(yani `ψ f̄f` yapısının) tek-ilmek ideal-gaz beklentisidir.

---

## 3. Metnin kendi sınırlama listesi

`main.tex:1327–1332` ("This is a conditional one-loop ideal-gas contribution only") şunları
**dışlar**:

- gauge/QCD düzeltmeleri,
- termal kütleler,
- sonlu kimyasal potansiyeller,
- denge-dışı üretim,
- elektrozayıf crossover,
- renormalize sıfır-sıcaklık kondensatı.

> "It is therefore **not a prediction of the PTUM bias** or …" (`main.tex:1332`).

Ayrıca `main.tex:5753–5757` renormalizasyon programının tamamlanmadığını, `main.tex:2447–2450`
ise SM alanlarının mevcut homojen simülasyonda **evrilmediğini** belirtir.

---

## 4. Termal fark ve şema bağımlılığı

**İddia:** Vakumdan çıkarılmış fark `Δ⟨𝒪_SM⟩_R = ⟨𝒪_SM⟩_{T,R} − ⟨𝒪_SM⟩_{0,R}`,
T-bağımsız UV ıraksamasını çıkardığı için **önde gelen mertebede** şema bağımlılığını azaltır.

Gerekçe (serbest gaz): `Δ_T⟨f̄f⟩` prefaktörü `T²`'dir ve `T → 0` limitinde üstel sonum ile sıfıra
gider (numerik kimlik **N4**: `F(z)` eğrisi `z≈2`'de tepe yapar, `z=5` sonrası monoton azalır,
`z=40`'ta `0.0`). Dolayısıyla fark, vakum ıraksamasına duyarlı değildir.

**Ancak şema bağımlılığı tamamen kaybolmaz:**
- etkileşim/gauge düzeltmeleri (metinde dışlanmış) şema bağımlılığı getirebilir,
- termal kütle yeniden tanımları `m_f(T)` gerektirir,
- `y^eff` içindeki `v_H` ve `C_f` koşması `μ`'ye bağlıdır.

**Metin bu iddiayı kanıtlamaz** (`proven_in_text: false`); Q48 yalnızca koşullu ifadeyi kaydeder.

---

## 5. Higgs VEV, EW crossover ve fermiyon kondensatları — yalnızca formal bağlam

| Kavram | Metindeki durum | Kaynak |
|---|---|---|
| `v_H` | "sabit kırılmış-faz Higgs beklenti değeri" olarak **girdi**; değeri ve `T`-bağımlılığı yok | `main.tex:1311–1316` |
| elektrozayıf crossover | termal bias ifadesinden **açıkça dışlanmış** | `main.tex:1329–1330` |
| fermiyon kondensatı | yalnızca `Δ_T⟨f̄f⟩` (ideal gaz); renormalize `⟨f̄f⟩_0` yok | `main.tex:1294–1310` |
| Higgs geçmişi (PTUM) | **tanımsız** | — |

Bunlar Q48'de **yalnızca formal bağlam** olarak anılır; hiçbiri için değer üretilmemiştir.

---

## 6. PTUM'un termal ve Higgs geçmişi: `MISSING_INPUT`

Metinde homojen iki-akışkan termal geçmiş **makinerisi** vardır: `T(N) = (30ρ_r(N)/(π²g_*))^{1/4}`
(`main.tex:2850`), `g_*` ve `S_com` ile birlikte. Ancak:

- `𝒪_SM`'e özgü **termal geçmiş** (bu operatörün hangi `T(t)` ve kimyasal potansiyelde
  değerlendirileceği) tanımlı değildir,
- **Higgs geçmişi** ve EW crossover tanımlı değildir (`main.tex:1329`),
- kuantum durumu (vakum / termal denge / denge-dışı) seçilmemiştir,
- in-in (CTP) formalizmi ve vakum çıkarma kuralı metinde dışlanmıştır (`main.tex:2448`, `2299`).

Bu dördü birlikte `⟨𝒪_SM⟩`'nin **hangi durumda** alınacağını belirsiz bırakır.

---

## 7. Sonuç

- **Vakum beklenti değeri:** TANIMSIZ (bare ve renormalize).
- **Termal beklenti değeri:** KISMİ — yalnızca koşullu ideal-gaz farkı.
- **Termal fark:** formal olarak iyi-güdümlü; önde gelen mertebede şema bağımlılığı azalır, ama
  metin bunu kanıtlamaz ve etkileşim düzeltmeleri dışlanmıştır.
- **Fiziksel beklenti değeri (Level C):** hesaplanamaz; dört girdi eksik.

---

## Tamamlananlar

- Dört beklenti kavramı (EV1–EV4) ayrı ayrı durumlandı.
- Metnin tek somut termal ifadesi (`Δ_T⟨f̄f⟩`, `y^eff`, `ε_bias^(T)`) formülleriyle kaydedildi.
- `T → 0` limiti numerik kimlik N4 ile doğrulandı (fark sıfıra gider).
- Şema bağımlılığı tartışması koşullarıyla yazıldı; metnin kanıtlamadığı açıkça belirtildi.
- Metnin kendi sınırlama listesi (6 kalem) alıntılandı.
- PTUM termal/Higgs geçmişi `MISSING_INPUT` olarak işaretlendi.

## Kalanlar

- `⟨𝒪_SM⟩_0,R(μ)`: **tanımsız** (şema, μ, `Z_O`, subtraction yok).
- `v_H(T)` ve EW crossover geçmişi: **yok**.
- Kuantum durumu ve in-in formalizmi: **yok**.
- `C_f`, `Λ`: **yok** → `y^eff` hesaplanamaz.
- Etkileşim/gauge/termal kütle düzeltmeleri: **yok**.

## Formal operatör tanımı

Level A tamam (`KANONIK_OSM_OPERATOR_TANIMI_Q48.md`).

## Renormalize operatör durumu

**EKSİK.** Beklenti değerinin renormalize tanımı, operatörün renormalize tanımına bağlıdır; o da
eksiktir (`OPERATOR_RENORMALIZASYONU_Q48.md`).

## Fiziksel beklenti değeri durumu

**TANIMSIZ.** Vakum beklentisi tanımsız; termal beklenti koşullu ve kısmi; fiziksel `⟨𝒪_SM⟩`
hesaplanamaz. Hiçbir değer veya işaret **varsayılmamıştır**.

## Q47 kararının güncel durumu

`OPERATOR_NOT_PHYSICALLY_SPECIFIED` — değişmedi. Bu belge, Q47'nin Q48'e devrettiği
"kuantum durumu belirlenmemiş" boşluğunun **kapanmadığını** belgeler.

## Sonraki araştırma sorusu

`Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION` (ilk adım: renormalize operatör), ardından
`Q49X-THERMAL-SCHEME-INDEPENDENCE` (ertelendi: termal alan teorisi + termal geçmiş girdisi gerekir).

## Mühendislik/nümerik doğrulama olgunluğu (%)

Beklenti değeri gereksinimleri bileşeni: **%100** (4 kavram + fark + şema tartışması).
Fiziksel beklenti hesabı bileşeni: **%0**. Paket geneli: **%90.0** (mühendislik/nümerik).
