# Provenans ve Değişmezler (Q53)

## 1. Provenans zinciri

| Nesne | Değer |
|---|---|
| Q52 HEAD | `602d04d` |
| Q51 HEAD | `af1b918` |
| Q50 HEAD / taban | `1a4179c` / `329acaf` |
| Q49 commit | `00d3a4f` |
| Doğrulanan manifest sayısı | **7** (Q47, Q48, Q49, Q50, Q50.1, Q51, Q52) |
| Manifest uyuşmazlığı | **0** |
| `main.tex` sha256 | `Q53_PROVENANCE.json → tex_sha256` |
| Provenans kararı | **`TAM DOGRULANDI`** (`failing_checks = []`) |

Önceki paketler **salt okunur**. Q53 hiçbir önceki paket dosyasını değiştirmez, silmez veya
üzerine yazmaz.

## 2. Okunan kararlar (değişmedi)

| Paket | Karar | Q53'te değişti mi? |
|---|---|---|
| Q47 | `OPERATOR_NOT_PHYSICALLY_SPECIFIED` | hayır |
| Q48 | `RENORMALIZATION_INCOMPLETE` | hayır |
| Q49 | `SYMBOLIC_STRUCTURE_ONLY` | hayır |
| Q50 | kendi kapsamı | hayır |
| Q50.1 | `Q50_BASIS_CORRECTED` | hayır |
| Q51 | `COMBINED_BASIS_PARTIAL` | hayır |
| Q52 | `INSUFFICIENT_CANONICAL_INPUTS` | hayır |

Q53, Q52'nin 27 çiftinin **tamamının** `NOT_ASSESSED` olduğu kaydını **korur**; yalnızca
`(F_d, A1)` çifti için koşullu bir hesap **ekler** — Q52 dosyalarına dokunmadan.

## 3. Kaynak haritası

* **23 çapa** (`Q53-S01` … `Q53-S23`), her biri gerçek satır numarası + span + zorunlu token.
* Eksik token: **yok** (`all_tokens_ok: true`).
* Belirleyici çapa: `canonical_dimension_table` (`main.tex:2345-2372`):
  `[O_SM]=4`, `[U_Y]=[ψ]+[O_SM]−[Λ]=4`, `[C_f]=[Y_f]=0`.
* Kapsam sinyali çapaları: `msbar_scope_statement` (5543), `dimreg_scope_oracle` (5532),
  `beta_function_oracle` (5853) → **"metinde renormalizasyon yok" değil, "kapsam sınırlı"**.

### Yokluk taraması (9 ifade, hepsi 0 isabet)

`anomalous dimension`, `operator mixing`, `mixing matrix`, `evanescent`, `NDR`, `Fierz`,
`Feynman gauge`, `t Hooft`, `regularization scheme`.

**Sonuç:** kanonik metin operator karışımı, `γ₅` şeması ve gauge-fixing **tanımlamıyor**.
Bu, KI06/KI08/KI13/KI15 eksiklerinin kaynağıdır.

## 4. Değişmezler

| Karar | Değer | Değişti mi? |
|---|---|---|
| Gate 5 / 6 / 9 | `NOT MET` | hayır |
| Gate 8 | `PARTIAL` | hayır |
| Stage-5 | `CLOSED` | hayır |
| P01 | `NOT STARTED` (v1.1 **açılmaz**) | hayır |
| S1 | `SUSPENDED_PENDING_PREREQUISITE` | hayır |
| PR #36 | `OPEN` | hayır |
| PR #37 | `DRAFT` (birleştirme **yok**) | hayır |

## 5. Sayısal atama denetimi

| Nicelik | PTUM için atandı mı? |
|---|---|
| `Z` elemanları (diyagonal) | **hayır** |
| `Z_{A1,F_d}` sayısal değeri | **hayır** (yalnızca sembolik ifade) |
| `γ^{(0)}_{A1,F_d}` sayısal değeri | **hayır** |
| β fonksiyonları | **hayır** |
| Wilson katsayıları | **hayır** |
| `C_f`, `Y_f` değerleri | **hayır** |
| `Λ`, `μ` | **hayır** |
| Kütleler | **hayır** |

`numeric_assignments_for_ptum = 0`. Benchmark'taki **12** ve **−24** çarpanları Dirac izi ve grup
teorisinden gelen **yerel faktörlerdir**; PTUM parametresi değildir ve bu şekilde etiketlenmiştir.

## 6. Olgunluk

| Ölçü | Değer | Kapsam |
|---|---|---|
| Mühendislik/nümerik olgunluk | **%96.0** | test / provenans / hesap motoru / kapsam |
| Fiziksel tamamlanma (kanonik) | **%0.0** | Z/γ/β/Wilson katsayısı hesaplanmadı |

Ağırlık toplamı `1.0`; ağırlığın `%3`'ü kanonik Z/γ/β hesabına, `%1`'i iki-ilmek kanallarına
ayrıldı ve **0 puan** aldı. Bu, yüzdenin fizik hesabını gizlemediğini gösterir.

## 7. Denetimler

`Q53_NUMERIC_IDENTITIES.json`: **29 kontrol**, `all_passed = true`. Kapsam: provenans, çapalar,
boyut/gauge/Lorentz, Dirac özdeşlikleri, kütle yapısı, topoloji sayımı, 6/2/4 diyagram
sınıflandırması, iz katsayıları, integral kutupları, yerel faktör, karşıterim yapısı, `γ ↔ Z`
aritmetiği, kanonik/benchmark etiket ayrımı, sayısal atama yasağı.

**Sınır:** bu kontroller bir **PTUM katsayısının** hesaplandığını göstermez.

## 8. Manifest

`Q53_SHA256_MANIFEST.txt`: paket dosyaları + `tests/test_ptum_q53_explicit_one_loop_amplitude.py`;
manifest **kendisini içermez**; doğrulama **0 uyuşmazlık**.
