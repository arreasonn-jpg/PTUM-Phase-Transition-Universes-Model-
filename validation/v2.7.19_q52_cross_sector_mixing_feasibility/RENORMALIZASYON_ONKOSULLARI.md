# Renormalizasyon On Kosullari (16 Kalem)

**Durum ozeti:** `SPECIFIED` = **0**, `PARTIALLY_SPECIFIED` = **5**, `NOT_SPECIFIED` = **11**.
Hicbir sayi **uydurulmadi**; her kalem "atanmis deger: yok" olarak kayitlidir.

## 1. On kosul matrisi

| Id | Kalem | Durum | Kaynak | Sonuc / not |
|---|---|---|---|---|
| R01 | tam etkilesim Lagrangiyeni (dim-4 + dim-5) | `PARTIALLY_SPECIFIED` | `main.tex:2149-2155`, `2256-2272` | dim-4 SM + `psi O_SM/Lambda` yazili; dim-6+ ve diger skaler sektorler yok |
| R02 | `C_f` matrislerinin tanimi ve flavour yapisi | `NOT_SPECIFIED` | `main.tex:2157`, `2184-2186` | boyut (3x3?) ve texture belirtilmemis -> **kosullu** |
| R03 | psi'nin CP donusumu | `NOT_SPECIFIED` | - | `CP(psi)` metinde **tanimli degil** |
| R04 | psi-paritesinin tam veya kirik olmasi | `PARTIALLY_SPECIFIED` | `main.tex:1086-1089`, `2181-2184` | acik kirilma (`C_f != 0`) ve kendiliginden kirilma dallari var; hangisi secildigi belirtilmemis |
| R05 | EFT cutoff `Lambda` ve Wilson normalizasyonu | `PARTIALLY_SPECIFIED` | `main.tex:2154-2159`, `2356` | `1/Lambda` yapisi var; deger ve normalizasyon kosulu yok |
| R06 | alan renormalizasyonlari (`Z_H`, `Z_psi`, `Z_f`, `Z_A`) | `NOT_SPECIFIED` | - | hicbiri tanimli degil |
| R07 | dimensional regularization konvansiyonlari (dim-5 sektor) | `NOT_SPECIFIED` | `main.tex:5532` | `d = 4 - epsilon` yalnizca skaler isi cekirdegi icin |
| R08 | MS-bar operator renormalizasyon recetesi | `NOT_SPECIFIED` | `main.tex:5543`, `5857` | MS-bar yalnizca skaler CW/beta oracle icin; operator karisimi icin **yok** |
| R09 | `gamma_5` ve CP-tek operator recetesi | `NOT_SPECIFIED` | - | NDR/HV `main.tex`'te **hic gecmiyor** |
| R10 | evanescent operatorlar | `NOT_SPECIFIED` | - | tanim yok |
| R11 | EOM/IBP redundant operator muamelesi | `NOT_SPECIFIED` | `main.tex:2096-2102` | psi EOM yazili ama redundant operator **tabani** secilmemis |
| R12 | gauge fixing ve gauge bagimsizligi kontrolleri | `NOT_SPECIFIED` | - | gauge-fixing / `R_xi` / Feynman gauge hic gecmiyor |
| R13 | matching ve esik kosullari | `NOT_SPECIFIED` | `main.tex:5857` | finite matching conditions secilmemis |
| R14 | Yukawa matrisleri `Y_f` degerleri | `PARTIALLY_SPECIFIED` | `main.tex:2256-2260` | 3x3 karmasik yazili; degerler yok |
| R15 | skaler potansiyel parametreleri | `PARTIALLY_SPECIFIED` | `main.tex:2250-2253`, `2096-2102` | isaretler ve semboller var; sayi yok |
| R16 | CP-tek operatorler icin sema secimi (dual sektor) | `NOT_SPECIFIED` | - | `psi F Ftilde` icin sema yok |

## 2. Q51'e gore yeni eklenen kalemler

- `R03` psi'nin CP donusumu (Q51'de CP-tek/CP-cift ayrimi icin gerekli oldugu yaziliydi, ama kalem
  olarak ayrilmamisti),
- `R04` psi-paritesinin tam/kirik durumu (Q51 `R1`/`R2` kapsaminda kismen),
- `R13` matching/esik kosullari (**vev indirgemesi** bolumu icin zorunlu),
- `R16` dual sektor icin sema secimi (`gamma_5` ve epsilon tensor birlikte).

## 3. Neden bu on kosullar olmadan hesap yapilamaz

| Eksik | Etkisi |
|---|---|
| `C_f` tanimi/flavour | hangi 27/54 elemanin hesaplanacagi belirsiz |
| CP(psi) | CP-tek/CP-cift ayrimi ve `gamma_5` isi tanimsiz |
| psi-paritesi durumu | acik/kendiliginden kirilma dallari farkli karisim matrisi verir |
| `Lambda` + normalizasyon | Wilson katsayilari boyutsuz normalize edilemez |
| alan `Z`'leri | karsiterim bacak eslesmesi kurulamaz |
| `gamma_5`/evanescent | dual operatorlerde `1/epsilon` kutup yapisi semaya bagimli |
| EOM/IBP tabani | gereksiz operatorlar karisim matrisini karistirir |
| gauge fixing | gauge bagimsizligi kontrolu yapilamaz |
| matching | esik duzeltmesi ile UV karisim karistirilir |

## 4. Kapsam siniri (kaynak metinle ilgili onemli not)

`main.tex` icinde `MS-bar`, `dimensional regularization`, `counterterm`, `renormalization scale`,
`Wilson coefficient` ifadeleri **gecer** (ozellikle `320`, `5532`, `5543`, `5857` satirlari), ama
bunlar **skaler isi cekirdegi / CW potansiyeli** baglamindadir. **Operator karisimi** icin bir recete
**yoktur**. Bu nedenle dogru ifade "metinde hic renormalizasyon yok" degil, **"kapsam sinirli"**dir.

## 5. Sonuc

`n_items = 16`, `n_specified = 0`. Hicbir Z, `gamma` veya beta elemani hesaplanamaz; Q52 bu nedenle
hicbir katsayi uretmedi ve `no_value_invented = true` olarak kayitlidir.
