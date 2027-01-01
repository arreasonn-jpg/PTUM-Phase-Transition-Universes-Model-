# Q51 Karar Duzeltmesi

**Kural:** Q51 paketi **degistirilmez** (`q51_package_modified = false`). Bu belge yalnizca Q52'nin
Q51 kararlarini nasil yeniden degerlendirdigini kaydeder.

## 1. Duzeltme defteri (11 kalem)

| # | Q51 iddiasi | Q52 durumu | Kanit duzeyi | Not |
|---|---|---|---|---|
| 1 | `Q51-L10` mod-2 fermiyon paritesi iki blokta ayni (+1) | **ONAYLANDI** | `ESTABLISHED_MATHEMATICS` | N3 |
| 2 | `Q51-L11` U(1)_F iki blokta ayni (0) | **ONAYLANDI** | `ESTABLISHED_MATHEMATICS` | dogru ve ayirt edici degil |
| 3 | `Q51-L12` psi-paritesi iki blokta ayni (-1) | **ONAYLANDI** | `ESTABLISHED_MATHEMATICS` | dogru |
| 4 | `Q51-L13` R7 tek yasaklayici kuraldir | **GERI CEKILDI** | `NOT_ESTABLISHED` | oncul sonucu gerektirmiyor (CX1) |
| 5 | `Q51-L14` R7 kinematik bir secim kuralidir | **REVIZE** | `NOT_ESTABLISHED` | ne simetri ne kanitli kural: **sezgisellik** |
| 6 | `Q51-L15` 9 capraz ciftin tamami R7 ile yasak | **REVIZE** | `NOT_ESTABLISHED` | 27 cift `NOT_ASSESSED` |
| 7 | `Q51-L16` capraz blokta izinli cift yok | **REVIZE** | `NOT_ESTABLISHED` | "izinli cift yok" gosterilmedi |
| 8 | `Q51-L17` capraz blok diyagrami yok | **REVIZE** | `ESTABLISHED_ARGUMENT_NOT_FORMALISED` | T1 alan sayimi var; sifir diverjans hesabi yok |
| 9 | `Q51-L18` karsiterim harici bacaklari tasimalidir | **ONAYLANDI** | `DEFINITIONAL` | dogru, ama bu **tanim**; "kinematik kural" etiketi yanlisti |
| 10 | alt karar `cross_sector_mixing.decision = FORBIDDEN_ALL_PAIRINGS` | **DUZELTILDI** -> `NOT_ESTABLISHED` | `NOT_ESTABLISHED` | 27 cift `NOT_ASSESSED` |
| 11 | (`Q51-L19`) psi EOM'unun dikkate alinmamasi | **EKSIK BULUNDU** | `ESTABLISHED_MATHEMATICS` | `main.tex:2096-2102`: `-O_SM/Lambda` |

Dagilim: `CONFIRMED` = 4, `WITHDRAWN` = 1, `REVISED` = 4, `CORRECTED` = 1, `MISSED` = 1
(toplam 11).

## 2. Geri cekilen etiket

| Alan | Deger |
|---|---|
| Etiket | `FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` |
| Kullanim yeri | Q51'in dokuz capraz ciftinin tamami |
| Q52 durumu | **GERI ALINDI** |
| Yerine konan kural | **YOK** (`replacement_rule_installed = false`) |
| Gerekce | Oncul ("her vertex 0 veya 2 fermiyon bacagi tasir") dogru; sonuc ("harici bacak sayisi korunur") **yanlis** - bacak cifti kontrakte edilebilir (CX1), sayi 4 -> 2 duser |

**Neden yeni kural konmadi:** Kullanici talimati geregi R7 basarisiz olursa yerine **kanitlanmamis bir
kural konmaz**. Q52'de yalnizca iki ayri sey kaydedildi: (a) karisim matrisinin **tanimi**
(karsiterim bacak eslesmesi, `DEFINITIONAL`), (b) **T1 alan sayimi**
(`ESTABLISHED_ARGUMENT_NOT_FORMALISED`). Ikisi de simetri degildir.

## 3. Q51 ana karari etkileniyor mu?

| Karar | Etkilendi mi? |
|---|---|
| `Q51_VERDICT.verdict = COMBINED_BASIS_PARTIAL` | **Hayir** - bazin kapanisiyla ilgilidir, capraz karisim iddiasina **dayanmaz** |
| 27 karmasik / 54 gercek eleman (`conditional: True`) | Hayir |
| 9 bosonik id (Q50.1 tabani) | Hayir |
| R1-R6 (`forbids: False`) | Hayir |
| R7 (`forbids: True`) | **Evet** - kural geri cekildi |
| `only_rule_forbidding = R7` | **Evet** - artik yasaklayici kural yok |
| `combined_declared_size = None` | Hayir |
| `scheme_requirements` (14 kalem) | Hayir (Q52 16 kalemle genisletir, ama Q51 dosyasi degismez) |
| Olgunluk 93.0 / fizik 0.0 | Hayir |

**Sonuc:** Yalnizca `sub_decisions.cross_sector_mixing` duzeltilir; Q51 ana karari
(`COMBINED_BASIS_PARTIAL`) **aynen gecerlidir**. Alt karar duzeltmesi Q51 dosyalarina **yazilmaz**,
Q52 paketinde yasar.

## 4. Q47-Q50.1 kararlari

| Paket | Karar | Degisti mi? |
|---|---|---|
| Q47 | `OPERATOR_NOT_PHYSICALLY_SPECIFIED` | hayir |
| Q48 | `RENORMALIZATION_INCOMPLETE` | hayir |
| Q49 | `SYMBOLIC_STRUCTURE_ONLY` | hayir |
| Q50 | kendi kapsaminda | hayir |
| Q50.1 | `Q50_BASIS_CORRECTED` | hayir |
| Q51 | `COMBINED_BASIS_PARTIAL` | hayir (yalnizca alt karar) |

## 5. Neden bu duzeltme gerekliydi

Q51'in capraz karisim sonucu **tek bir kurala** (R7) dayaniyordu ve bu kural
`only_rule_forbidding` olarak kayitliydi. Kural coktugunde:
- hicbir cift `FORBIDDEN` etiketi **alamaz**,
- "9/9 yasak" sonucu **dogrulanmamis** olur,
- ve boyut dusuren kanallarin **hesaplanmamis** oldugu acikca gorunur.

Bu, Q51'in **bilimsel olarak degerini dusurmez**: Q51'in baz kapanisi, R1-R6 ve 27+9 eleman sayimi
aynen gecerlidir. Yalnizca capraz karisim **iddiasinin kanit duzeyi** duzeltilmistir.

> Not: Q52, Q51'in **blok-kosegen sonucunun** yanlis oldugunu iddia **etmez**; yalnizca o sonucun
> **gerekcesinin** (R7) kanitlanmadigini ve sektorlerin EOM duzeyinde **bagli** oldugunu kaydeder.
