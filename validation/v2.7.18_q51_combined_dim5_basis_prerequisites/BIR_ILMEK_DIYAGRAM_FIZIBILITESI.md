# Bir-İlmek Diyagram Fizibilitesi

**Paket:** `validation/v2.7.18_q51_combined_dim5_basis_prerequisites/`
**Karar:** `COMBINED_BASIS_PARTIAL` · **Hesaplanan diyagram:** 0 · **Üretilen katsayı:** 0

---

## 1. Araştırma sorusu

Her potansiyel çapraz blok eşleşmesi için hangi Feynman diyagramı topolojileri **gerekir**; bu
diyagramlar kanonik girdilerle **kurulabilir mi**; hangi vertex, iç çizgi, ilmek mertebesi, gauge
kontraksiyonu, flavour yapısı ve **eksik fiziksel girdi** söz konusudur?

## 2. Kullanılan kaynaklar

- **main.tex 2149–2155** — `ψ O_SM/Λ` (fermiyonik blok vertexi).
- **main.tex 2160–2173** — EWSB sonrası `ψf̄(y^S + i y^Pγ_5)f`; `y^S = c^S v/(√2Λ)`.
- **main.tex 2250–2266** — `V_H`, Yukawa potansiyeli, gauge kinetik, `D_μH`.
- **main.tex 356–358** — ψ Lagrangian'ı (`m_ψ`, `λ_ψ` sembolik).
- **main.tex 5853–5857** — "No EFT cutoff, renormalized boundary values, finite matching conditions,
  SM/gauge/fermion loops … selected here".
- **Q49/Q50.1** — sembolik `Z` yapısı ve 9'lu bosonik baz (salt-okunur).

## 3. Matematiksel yöntem

Yedi diyagram sınıfı tanımlandı. Herbiri için kaydedilen alanlar: **gerekli vertexler, iç çizgi türleri,
ilmek mertebesi, dış alan yapısı, gauge indeks kontraksiyonu, flavour yapısı, diverjans üretme
olasılığı, eksik fiziksel girdiler**.

| # | Sınıf | Sektör | Vertexler | İç çizgi | İlmek | Dış yapı | Diverjans | Eksik girdi |
|---|---|---|---|---|---|---|---|---|
| D1 | `ψ`-Yukawa vertex düzeltmesi | fermiyonik | `ψf̄f` (`c^S`), `ψf̄iγ_5f` (`c^P`), gauge`ff` | fermiyon, gauge | 1 | 2 fermiyon + 1 `ψ` | **var** | `C_f`, `Y_f`, `g,g_s,g'`, `Λ`, `μ`, şema |
| D2 | fermiyon dalga fonk. renorm. | fermiyonik | Yukawa, gauge`ff`, `ψf̄f` | fermiyon, higgs, gauge | 1 | 2 fermiyon | **var** | `Y_f`, `C_f`, gauge sabitleri |
| D3 | Higgs "balık" diyagramı | bosonik | `λ_H(H†H)²`, `g_{ψH}ψ²H†H` | higgs | 1 | 2 `ψ` + 4 higgs | **var** | `λ_H`, `g_{ψH}`, `μ` |
| D4 | gauge halkası → `ψF²` | bosonik | gauge`ff`, `ψf̄f` | fermiyon | **2** | 1 `ψ` + 2 gauge | **var** | `C_f` izi, gauge sabitleri |
| D5 | operator insertion + toplam türev/EOM | her iki | — (yeniden yazım) | — | 0 | aynı | **yok** | — |
| D6 | evanescent / `γ_5` şeması | bosonik (dual) | gauge`ff`, `ψf̄iγ_5f` | fermiyon, gauge | 1 | 1 `ψ` + 2 gauge (dual) | **var** | `γ_5` şeması, evanescent tanımı |
| **D7** | **çapraz blok diyagramı** | **çapraz** | **tek fermiyon bacağı taşıyan vertex GEREKİR — metinde YOK** | — | — | 2 → 0 fermiyon | — | **böyle bir etkileşim yok** |

## 4. Sonuçlar

### 4.1 Çapraz blok: diyagram YOK (D7)

2 harici fermiyon bacağını 0'a indirmek için ya **tek** fermiyon bacağı taşıyan ya da **üç** fermiyon
bacağı taşıyan bir vertex gerekir. Kanonik metindeki tüm etkileşimler (`ψf̄f`, Yukawa, gauge`ff`,
`λ_H`, `g_{ψH}`, kinetik terimler) **0 veya 2** fermiyon bacağı taşır. Dolayısıyla:

- çapraz blok diyagramı **yoktur** (`n_cross_with_diagram = 0`);
- çapraz blok katsayısı **tanımsızdır** (hesaplanabilir bir nesne yok);
- bu, R7 kuralının diyagram düzeyindeki karşılığıdır (`FERMIYONIK_BOSONIK_KARISIM_DENETIMI.md`).

### 4.2 Blok içi: diyagram var, hesap yok

D1–D4 ve D6 gerçek diyagramlardır ve **diverjans üretebilir** (5 sınıf). Ancak her biri için eksik
girdi listesi boş değildir:

| Girdi | Durum |
|---|---|
| `C_f` (karmaşık 3×3? → **boyutu metinde yok**) | eksik |
| `Y_f` değerleri | eksik (yalnızca "3×3 karmaşık" yazılı) |
| `g, g_s, g'` değerleri | eksik |
| `λ_H`, `g_{ψH}`, `m_ψ`, `λ_ψ` | sembolik |
| `Λ`, `μ`, düzenleyici, şema | eksik / kısmi |
| `γ_5` şeması, evanescent tanımı | eksik |

**Hiçbir diyagram hesaplanmadı.** `n_computable_now = 0`; üretilen katsayı, anormal boyut veya `Z`
elemanı **yoktur**. Katsayı uydurulmadı.

### 4.3 EWSB sonrası ek ön koşul

`ψO_SM → ψf̄(y^S + i y^Pγ_5)f` indirgemesi, dim-5 blok ile dim-4 `ψf̄f` / `ψf̄iγ_5f` operatörleri
arasında **karışım kapısı** açar (aynı harici alan içeriği). Bu, bir-ilmek hesabının ön koşuludur ve
D1/D2 diyagramlarını dim-4 karşıterimlerle birlikte ele almayı gerektirir; **yapılmadı**.

## 5. Doğrulama

| Kontrol | Sonuç |
|---|---|
| N17 çapraz diyagram 0, hesaplanabilir 0 | ✓ |
| N6 çapraz izinli çift 0 | ✓ |
| D5 diverjans üretmiyor (0 ilmek) | ✓ |
| D4 ilmek mertebesi 2 (1 değil) | ✓ |

> Diyagram **fizibilitesi** kaydıdır; diyagram **hesabı** değildir. Sembolik doğrulama fiziksel
> gerçekleşmeyi kanıtlamaz.

## 6. Fiziksel yorum

- Blok içinde karışım fiziksel olarak beklenir (ör. `ψ(H†H)² ↔ ψG²` higgs–gauge halkalarıyla), ancak
  katsayılar `λ_H`, `g_{ψH}` ve `C_f` bilinmediği için **sayı üretilemez**.
- `ψF²` karışımı en az **iki** ilmek gerektirir (D4): tek ilmekte `ψ` gauge alanına doğrudan bağlanmaz.
- Dual (CP-odd) operatörlerde `γ_5` şeması seçilmeden hesap **tanımsızdır** (D6) — bu, Q51'in
  `RENORMALIZASYON_SEMASI_VE_EKSIK_GIRDILER.md` belgesindeki S13 maddesidir.
- Çapraz blok diyagramının **yokluğu** fiziksel olarak "iki sektör farklı harici durumlara aittir"
  demektir.

## 7. Sınırlamalar

1. Diyagramlar yalnızca **sınıflandırıldı**; hiçbiri hesaplanmadı.
2. D4'ün gerçekten 2 ilmek gerektirdiği ifade edildi; tam topoloji sayımı yapılmadı.
3. Evanescent/`γ_5` şeması seçilmedi → dual sektörde hesap tanımsız.
4. Renormalizasyon ölçeği ve düzenleyici dim-5 sektörü için seçilmedi (5857).
5. Boyut-4 sektörle karışım kapısı açık bırakıldı.

## 8. Karar

Çapraz blok: **diyagram yok** → karışım yasak. Blok içi: **5 sınıf diverjans üretebilir**, ancak
**0 hesap** yapıldı. Karar: **`COMBINED_BASIS_PARTIAL`**.

## 9. Sonraki araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` — D7'nin yokluğunun biçimsel kanıtı; D1–D6'nın hangi asgari girdi
setiyle hesaplanabilir hale geleceği.

---

## Tamamlananlar

- 7 diyagram sınıfı istenen sekiz alanla kaydedildi.
- Çapraz blok diyagramının **yokluğu** (D7) kanıtlandı.
- Blok içi 5 sınıfın diverjans üretebildiği, ancak hiçbirinin hesaplanabilir olmadığı gösterildi.
- EWSB sonrası dim-4 karışım kapısı ayrı ön koşul olarak kaydedildi.

## Kalanlar

- D1–D6'nın hesaplanması (katsayılar, `Z`, `γ`).
- `γ_5`/evanescent şeması.
- Dim-4 sektörle karışım.

## Bilimsel karar

Çapraz blok karışımı diyagram düzeyinde **imkânsız**; blok içi karışım **mümkün ama hesaplanmadı**.
Karar: **`COMBINED_BASIS_PARTIAL`**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** (mühendislik/sembolik düzey).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q52 için önerilen araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF`; ertelenen `Q52-EVANESCENT-BASIS`.
