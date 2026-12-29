# Q50 — ψ Boyut-5 Bosonik Operatör Bazısı ve PTUM Kapanış Denetimi

**Paket:** `validation/v2.7.16_q50_psi_dim5_bosonic_basis/`
**Karar:** **`COMPLETE_BOSONIC_DIM5_BASIS`** (bildirilen kapsam içinde)
**Fiziksel tamamlanma:** **%0.0** — hiçbir katsayı hesaplanmadı.

---

## 1. Araştırma sorusu

`−ψ𝒪_SM/Λ` etkileşimi, PTUM'un gerçek singlet skaleri ψ için mümkün olan **bütün** bağımsız,
gauge-invariant, bozonik boyut-5 operatörleri kapsıyor mu?

Q49'da (commit `00d3a4f`) CL5 düzeyi `NOT_CLOSED` çıkmış ve **MOC-1…6** adlı altı eksik sınıf
işaretlenmişti. Q50 bu listeyi sistematik biçimde yeniden kurar: **operatör uzayını numaralandırmak,
bağımsızlık ilişkilerini çözmek, kapanışı denetlemek**.

## 2. Kullanılan kaynaklar

| Kaynak | Kullanım |
|---|---|
| `main.tex` (21 çapa) | ψ tanımı `2210`, gauge temsiller `2199–2206`, alan şiddetleri `2240–2244`, `V_H` `2250`, ψ Lagrangian'ı `356–358`, `L_rh` `2140–2141`, boyut tablosu `2350–2357`, Z₂ `2181`/`1086–1093`, egrilik `5802–5809` |
| Q49 (`00d3a4f`) | `Q49_CLOSURE.json` (CL5), `Q49_Z_MATRIX.json`, `Q49_VERDICT.json` |
| Q48 (`cecf650`), Q47, O4.5–O4.7 | salt-okunur manifest doğrulaması (34/19/26/19/24/26 → 0 uyuşmazlık) |
| Donmuş hash'ler | `main.tex` `0d326d5e…`, `ptum_task1_simulation.py` `c957bbe5…`, P01 `e384e6f1…` |

Provenans: **TAM DOĞRULANDI**, `failing_checks: []`. Provenans ile bilimsel hesap **ayrı raporlanır**
(`PROVENANS_VE_DEGISMEZLER_Q50.md`).

## 3. Matematiksel yöntem

```
L_5 = Σ_i (c_i/Λ) 𝒪_i^(5)
```

ψ = gerçek gauge-singlet skaler `[ψ]=1`; `[H]=1`, `[F_{μν}]=2`, `[D]=1`, `[Λ]=1` (`main.tex:2350–2357`).
Sistematik numaralandırma, boyut-5'i **ψ × (boyut-4 yapı)** + **(∂ψ) × (boyut-3 yapı)** +
**çoklu-ψ** olarak ayrıştırır. Üç liste üretilir:

1. **Off-shell adaylar** (15),
2. **IBP/toplam türev sonrası** (14),
3. **EOM sonrası = fiziksel bağımsız** (11).

Kullanılan özdeşlikler: `□(H†H)=∂²(H†H)`; `(D^μH)†H = ½∂^μ(H†H) + (i/2)J^μ`;
`D²H = μ_H²H − 2λ_H(H†H)H`; `∂_μJ^μ = i[H†D²H − h.c.]`.

## 4. Operatör bazının sonucu

**Kapsam içi fiziksel bağımsız baz: 11 operatör.**

| Sınıf | Sayı | Üyeler |
|---|---|---|
| A — Higgs potansiyeli | 1 | `ψ(H†H)²` |
| B — gauge alan şiddeti | 8 | `ψG²`, `ψGG̃`, `ψW²`, `ψWW̃`, `ψB²`, `ψBB̃`, `ψWB`, `ψWB̃` |
| C — Higgs türev | 4 (ham) → **0** (bağımsız) | `ψ(DH)²`, `∂ψ∂(H†H)`, `∂ψJ`, `ψ□(H†H)` |
| M — çoklu-ψ | 2 | `ψ³H†H`, `ψ⁵` |

Boyutların tümü **5** (N0). CP: **7 even + 4 odd** (N5). Hepsi ψ-tek (N10).

**Kritik düzeltme:** Q49'un MOC-1…6 listesi **eksikti** — `ψWW̃`, `ψBB̃`, `ψWB̃` ve çoklu-ψ sınıfı
sayılmamıştı. Q50 MOC-7…MOC-11'i ekler; tek-ψ sektörü 6 değil **9** operatördür.

## 5. Sayısal/cebirsel doğrulama

**13/13 kontrol geçti** (`Q50_NUMERIC_IDENTITIES.json`, hepsi `all_passed: true`):

- N0 boyutlar, N1 U(1)_Y singletliği (ψ, H†H, alan şiddetleri, `𝒪_{d,u,e}` = 0.0),
- N2 LaTeX indeks dengesi (21 + 5 + 6 operatör; Lorentz indeksleri bir yukarı bir aşağı),
- N3 `F̃·G̃ = F·G`, `F̃·G = F·G̃` (sapma `0.0`), N4 karışık sektör rank **2** (artık `8.9e-16`),
- N5 `CP = P·C` (hepsi C-even), N6 akım ayrışımı (sapma `0.0`), N7 `∂·J` kimliği (`1.4e-17`),
- N8 IBP zinciri (`0.0`), N9 mükerrer yok, N10 ψ-paritesi, N11 adjoint kontraksiyon değişmezliği,
- N12 liste aritmetiği (15−1=14, 14−3=11).

> Bu kontroller **operatör uzayının ve sembolik cebirin** tutarlılığını doğrular. Fiziksel katsayıların
> değerini veya operatörlerin doğada gerçekleştiğini **kanıtlamaz**.

## 6. Fiziksel yorum

PTUM Lagrangian'ı bosonik boyut-5 sektörünün **hiçbir** üyesini yazmaz: 11/11 `ALLOWED_BUT_ABSENT`
(yokluk taraması 15 kalem, hepsi **0**). Mevcut etkileşim seti:

| Mevcut | Boyut | Yeri |
|---|---|---|
| `−ψ𝒪_SM/Λ` | 5 | `2140` (fermiyonik) |
| `−½g_ψH ψ²H†H` | 4 | `2141` |
| `−λ_ψψ⁴/4` | 4 | `358` |
| `½m_ψ²ψ²(αΦ²/E_th²−1)` | 4 | `357` |

Yani ψ–SM etkileşimi **bazın sınırlı bir alt kümesidir**: fermiyonik boyut-5 kaynak + boyut-4 skaler
portal. Bozonik boyut-5 portal (Higgs, gauge) **yoktur**.

**Önemli:** bir operatörün izinli olması, Wilson katsayısının sıfırdan farklı olduğunu **göstermez**.
Q50 hiçbir katsayı iddiasında bulunmaz.

## 7. Sınırlamalar

1. **Eğrilik sektörü kapsam dışı** (5 aday: `ψR²`, `ψRic²`, `ψRiem²`, `ψRR̃`, `ψ□R`); metin eğrilik
   operatörlerini yalnızca boyut-4 düzeyinde yazar (`5802–5809`) ve metrik konvansiyonu belirtilmez.
2. **Diğer PTUM skalerleri kapsam dışı** (6 aday: `ψΦ²H†H`, `ψχ²H†H`, `ψΦ_res²H†H`, çaprazlar).
3. **Alt-boyut karışımı**: `ψH†H` (boyut 3) bazda ayrı tutulmazsa 11 bağımsız **değildir**.
4. **Fermiyonik sektör** Q47–Q49'a aittir; burada yeniden hesaplanmadı.
5. Katsayılar, `Λ`, `Z_ψ`: **yok**. Renormalizasyon ve anormal boyut **hesaplanmadı**.

## 8. Karar

**`COMPLETE_BOSONIC_DIM5_BASIS`** — *bildirilen kapsam içinde* (ψ + SM bozonları, sabit metrik).
Dört koşul: ψ gerçek singlet; sabit arka plan; `ψH†H` ayrı tutulur; CP / ψ→−ψ varsayılmaz.
Duyarlılık: eğrilik dahil edilirse **`PARTIAL_BOSONIC_DIM5_BASIS`**; diğer skalerler dahil edilirse
en az 6 operatör daha.

**Değişmeyen kararlar:** Q47 `OPERATOR_NOT_PHYSICALLY_SPECIFIED` · Q48 `RENORMALIZATION_INCOMPLETE` ·
Q49 `SYMBOLIC_STRUCTURE_ONLY` · S1 `SUSPENDED_PENDING_PREREQUISITE` · Gate 5/6/9 NOT MET ·
Gate 8 PARTIAL · Stage-5 CLOSED · P01 NOT STARTED · PR #36 OPEN · PR #37 DRAFT.

## 9. Sonraki araştırma sorusu

**`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`** — 11 üyeli baz için bir-ilmek renormalizasyonunun ön
koşulları (gauge-fixing, propagator, şema, `γ₅`, `Z_ψ`, alt-boyut karışımı) hangi sırayla ve hangi
asgari ek girdiyle sağlanabilir? Ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`,
`Q51X-MULTI-SCALAR-BASIS`.

---

## CI durumu (commit `329acaf`, koşu `52554649429`)

| İş | Nihai durum | Süre |
|---|---|---|
| `python-regression` | **success** | 4m30s |
| `twofield-lattice-classical-convergence` | **success** | 7m31s |
| `latex-build` | **success** | 1m52s |
| `adiabatic-band-convergence-audit` | **success** | 26s |
| `prethreshold-mode-grid-audit` | **success** | 25s |
| `twofield-lattice-classical-smoke` | **success** | 24s |
| `lattice-uv-cutoff-audit` | **success** | 23s |
| `detect-bundled-archive` | **success** | 6s |
| `class-cobaya-archive-audit` | **skipped** | — |
| `full-waterfall-scan` | **skipped** | — |
| `scan-convergence` | **skipped** | — |
| `scan-full-grid-convergence` | **skipped** | — |

Koşu düzeyi sonuç: **completed / success**. `in_progress` veya `queued` iş **kalmadı**;
8 success + 4 skipped. (Skip'ler iş akışındaki koşullu tetikleyicilerden gelir, başarısızlık değildir.)
Önceki koşu `52551028777` (Q49 `00d3a4f`) da **completed / success**.

---

## Tamamlananlar

- 21 çapalı kaynak haritası (hepsi tek eşleşme, token'lar doğrulandı) + 15 kalemli yokluk taraması (hepsi 0).
- Ham operatör uzayı: **15 aday** (1 A + 8 B + 4 C + 2 M), her biri boyut/gauge/Lorentz/CP/ψ-paritesi ile.
- Üç ayrı liste: off-shell **15** → IBP **14** → EOM/fiziksel **11**; 6 indirgeme adımı özdeşlik + numerik kanıtla.
- CP sınıflandırması: **7 CP-even, 4 CP-odd**; CP-odd'lar CP-even sınıfına eritilmedi.
- `main.tex` ile kapanış denetimi: 11/11 `ALLOWED_BUT_ABSENT`, 0 `EXPLICITLY_PRESENT`, 5 eğrilik + 6 diğer skaler adayı statülendi.
- Q49'un 5 sorusu yanıtlandı; MOC listesi **6 → 11** olarak düzeltildi.
- **13/13** numerik/cebirsel kontrol; **28** iddialık 8 alanlı defter; manifest **14 girdi / 0 uyuşmazlık**.

## Kalanlar

- 11 katsayı `c_i` ve Wilson katsayıları: **yok** (atama 0).
- Eğrilik sektörü (5 aday) ve diğer PTUM skalerleri (6 aday): sınıflandırılmadı (kapsam dışı).
- Alt-boyut `ψH†H` karışım katsayısı: yok.
- Bir-ilmek `Z` matrisi, `γ`: **hesaplanmadı** (Q49'da da yoktu).

## Bilimsel karar

**`COMPLETE_BOSONIC_DIM5_BASIS`** (kapsam içi). PTUM Lagrangian'ı bu bazın **hiçbir** üyesini içermez;
ψ–SM etkileşimi bazın yalnızca sınırlı bir alt kümesini temsil eder. Bu, katsayılar hakkında **hiçbir**
iddia içermez.

## Mühendislik/nümerik olgunluk (%)

**%95.0** (ağırlık toplamı 1.0). Bileşenler: provenans 0.07 · çapa+yokluk 0.06 · ham numaralandırma 0.14 ·
IBP 0.12 · EOM/baz 0.12 · simetri/CP 0.10 · kapanış denetimi 0.11 · Q49 uzlaştırması 0.08 ·
numerik/cebirsel 0.10 · iddia defteri 0.05 (hepsi 1.0); katsayı hesabı 0.03 ve fiziksel gerçekleşme 0.02
bileşenleri **0.00**. Bu yüzde **yalnızca mühendislik, sembolik ve numerik doğrulama** düzeyidir;
teorinin doğruluğu veya fiziksel gerçekleşme olasılığı **değildir**.

## Fiziksel tamamlanma (%)

**%0.0** — hiçbir katsayı hesaplanmadı, hiçbir gözlemsel nicelik üretilmedi.

## Q51 için önerilen araştırma sorusu

**`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`**: 11 üyeli kapsam içi baz için bir-ilmek renormalizasyonunun
asgari ön koşul listesi ve sıralaması. Ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`,
`Q51X-MULTI-SCALAR-BASIS`.
