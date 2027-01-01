# Provenans ve Degismezler (Q52)

## 1. Provenans zinciri

| Nesne | Deger |
|---|---|
| Q52 baslangic HEAD | `af1b918` (Q51 kapanisi) |
| Q51 ebeveyni | `515ba28` (Q50.1) |
| Q50 HEAD | `1a4179c`, Q50 tabani `329acaf` |
| Q49 commit | `00d3a4f` |
| Kanonik `main.tex` sha256 | `0d326d5e...b887daa` |
| Simulasyon sha256 | `c957bbe5...2a9974a9` |
| Prereg sha256 | `e384e6f1...0f5f375d` |
| Manifest sayisi (onceki paketler) | 9 |
| Manifest uyusmazligi | **0** |
| Provenans karari | `TAM DOGRULANDI` (`failing_checks = []`) |

Onceki paketler **salt okunur**: Q47, Q48, Q49, Q50, Q50.1, Q51. Q52 hicbir onceki paket dosyasini
degistirmez, silmez veya uzerine yazmaz. Duzeltmeler yalnizca Q52 paketinde yasar.

## 2. Kaynak haritasi

- **25 capa** (`Q52-S01` ... `Q52-S25`), her biri `main.tex` icinde **gercek satir numarasi** ve
  **zorunlu token listesi** ile bagli.
- Karar verici capa: `main.tex:2096` (`\Box\psi`, yani psi denklemi; span 2096-2102 icinde
  `-O_SM/Lambda` terimi vardir).
- Token dogrulamasi: `all_tokens_ok = true`, eksik token **yok**.

### Yokluk taramasi (`main.tex` icinde 0 isabet)

| Ifade | Isabet |
|---|---|
| `fermion number` | 0 |
| `Noether` | 0 |
| `Grassmann` | 0 |
| `Berezin` | 0 |
| `anomalous` | 0 |
| `operator mixing` | 0 |
| `mixing matrix` | 0 |
| `NDR` | 0 |
| `evanescent` | 0 |
| `Z_{ij}` | 0 |
| `\mathrm{CP}` | 0 |

**Sonuc:** "fermiyon sayisi mod 2" gerekcesi ve `gamma_5` semasi **kanonik metne dayanmiyor**;
Q52 bunlari yalnizca genel alan teorisi bilgisi olarak kullanir ve **kosullu** sayar.

### Kapsam siniri notu
`MS-bar`, `dimensional regularization`, `counterterm`, `renormalization scale`, `Wilson coefficient`
ifadeleri metinde **gecer** (`320`, `5532`, `5543`, `5857`), ama bunlar skaler isi cekirdegi / CW
potansiyeli baglamindadir. Bu nedenle dogru ifade "metinde renormalizasyon yok" **degil**,
"operator karisimi icin renormalizasyon recetesi **kapsam disi**"dir.

## 3. Degismezler (Q52'nin degistirmedigi seyler)

| Karar | Deger | Degisti mi? |
|---|---|---|
| Q47 | `OPERATOR_NOT_PHYSICALLY_SPECIFIED` | hayir |
| Q48 | `RENORMALIZATION_INCOMPLETE` | hayir |
| Q49 | `SYMBOLIC_STRUCTURE_ONLY` | hayir |
| Q50 | kendi kapsami | hayir |
| Q50.1 | `Q50_BASIS_CORRECTED` | hayir |
| Q51 | `COMBINED_BASIS_PARTIAL` | hayir (yalnizca **alt karar** duzeltildi) |
| Gate 5 / 6 / 9 | `NOT MET` | hayir |
| Gate 8 | `PARTIAL` | hayir |
| Stage-5 | `CLOSED` | hayir |
| P01 | `NOT STARTED` (v1.1 **acilmaz**) | hayir |
| S1 | dondurulmus | hayir |
| PR #36 | `OPEN` | hayir |
| PR #37 | `DRAFT` | hayir (birlesme yok) |

## 4. Sayisal atama denetimi

| Nicelik | Atandi mi? |
|---|---|
| `Z` elemanlari | hayir |
| `gamma` elemanlari | hayir |
| beta fonksiyonlari | hayir |
| Wilson katsayilari | hayir |
| ADM (anormal boyut matrisi) elemanlari | hayir |
| karisim katsayilari | hayir |
| `Y_f` degerleri | hayir |
| `C_f` degerleri | hayir |
| `Lambda`, `mu` | hayir |

`numeric_assignments = 0`. Hesaplanmamis nicelikler **"sifir" degil**, **"hesaplanmamis"** olarak
kayitlidir. Hicbir yeni etkilesim, simetri, parametre veya kaynak terimi modele **eklenmedi**.

## 5. Kapsam disi birakilanlar

- simulasyon baslatilmadi, ODE cozulmedi, parametre taramasi yapilmadi;
- 36 = 27 + 9 otomatik ilan **edilmedi** (kombine baz tamamlanmasi != renormalizasyon tamamlanmasi);
- 3x3 `C_f` boyutu, tam eleman bagimsizligi ve flavour texture **kosullu** kaldi;
- sembolik/etiket ciktisi **analitik kanit** sayilmadi;
- test gecmesi **fiziksel gerceklesme** sayilmadi.

## 6. Olgunluk

| Olcu | Deger | Kapsam |
|---|---|---|
| Muhendislik / numerik olgunluk | **%93.0** | yalnizca test / provenans / kapsam kalitesi |
| Fiziksel tamamlanma | **%0.0** | Z/gamma/beta/Wilson katsayisi hesaplanmadigi surece **artmaz** |

Agirlik toplami `1.0`; agirligin `0.07`'si **gercek bir-ilmek hesabina** ayrilmistir ve **0 puan**
almistir - bu, olgunluk yuzdesinin fizik hesabini **gizlemedigini** gosterir.

## 7. Denetim kontrolleri

`Q52_NUMERIC_IDENTITIES.json`: **21 kontrol**, `all_passed = true`. Kontroller; etiket tekligi,
simetri yasaginin yoklugu, `COMPUTED` yasagi, R7 geri cekme tutarliligi, T1 alan sayimi, boyut/gauge/
psi-parite esitligi, vev ayrimi, on kosul sayimi, Q51 duzeltme sayimi ve provenans bütünlügünü
kapsar. **Sinir:** bu kontroller bir Z/gamma/beta elemaninin hesaplandigini **gostermez**.

## 8. Manifest

`Q52_SHA256_MANIFEST.txt`: paket dosyalari + `tests/test_ptum_q52_cross_sector_mixing.py`;
manifest **kendisini icermez**; dogrulama `0 uyusmazlik`.
