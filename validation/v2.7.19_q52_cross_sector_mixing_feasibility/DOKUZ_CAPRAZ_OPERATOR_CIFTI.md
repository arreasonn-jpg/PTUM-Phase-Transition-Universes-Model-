# Capraz Operator Ciftleri: 27'lik Matris

**Etiket dagilimi:** `NOT_ASSESSED` = 27, `FORBIDDEN_BY_ESTABLISHED_SYMMETRY` = 0,
`POSSIBLE_BY_SYMMETRY` = 0, `DIAGRAM_TOPOLOGY_POSSIBLE` = 0, `COMPUTED` = 0.

Her cift icin kaydedilen alanlar: fermiyonik operator, bosonik operator, kutle boyutu, gauge
temsilleri ve singlet kosulu, Lorentz yapisi, CP kosullari, psi-paritesi ve gercekten tanimli diger
simetriler, ilgili Yukawa/gauge/skaler etkilesimleri, olasi topoloji, ilk mumkun dongu mertebesi,
eksik girdiler, **tek** karar, karar dayanagi, kanit duzeyi.

## 1. Fermiyonik blok (3 tur)

| Id | Operator | Tur | Fermiyon alani | CP |
|---|---|---|---|---|
| `F_d` | `(psi/Lambda) Qbar_L C_d H d_R` | down | 2 | `c^S` (CP-cift) + `c^P` (CP-tek) |
| `F_u` | `(psi/Lambda) Qbar_L C_u Htilde u_R` | up | 2 | `c^S` + `c^P` |
| `F_e` | `(psi/Lambda) Lbar_L C_e H e_R` | lepton | 2 | `c^S` + `c^P` |

Kaynak: `main.tex:2149-2155` (`O_SM`), `2157` (`C_f`), `2160-2173` (kanonik ifade),
`2181-2186` (psi'de tek, texture belirtilmemis). 3x3 `C_f` boyutu metinde **yazilmamistir**;
flavour texture'lari **belirtilmemistir** - bu nedenle her tur **kosullu** kabul edilir.

## 2. Bosonik blok (9 operator, Q50.1'in dondurulmus tabani)

| Id | Operator | Sinif |
|---|---|---|
| `A1` | `psi (H^dag H)^2` | Higgs portal uzantisi |
| `G1` | `psi G^A_{munu} G^{A munu}` | gauge alan siddeti |
| `G2` | `psi G^A_{munu} Gtilde^{A munu}` | gauge dual |
| `W1` | `psi W^I_{munu} W^{I munu}` | gauge alan siddeti |
| `B1` | `psi B_{munu} B^{munu}` | gauge alan siddeti |
| `W2` | `psi W^I_{munu} Wtilde^{I munu}` | gauge dual |
| `B2` | `psi B_{munu} Btilde^{munu}` | gauge dual |
| `M1` | `psi^3 H^dag H` | coklu-psi |
| `M2` | `psi^5` | coklu-psi |

## 3. Matris (27 cift)

| # | Fermiyonik | Bosonik | Boyut | Gauge | Lorentz | CP ayirt? | psi-parite | Karar |
|---|---|---|---|---|---|---|---|---|
| P01 | F_d | A1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P02 | F_d | G1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P03 | F_d | G2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P04 | F_d | W1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P05 | F_d | B1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P06 | F_d | W2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P07 | F_d | B2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P08 | F_d | M1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P09 | F_d | M2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P10 | F_u | A1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P11 | F_u | G1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P12 | F_u | G2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P13 | F_u | W1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P14 | F_u | B1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P15 | F_u | W2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P16 | F_u | B2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P17 | F_u | M1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P18 | F_u | M2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P19 | F_e | A1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P20 | F_e | G1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P21 | F_e | G2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P22 | F_e | W1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P23 | F_e | B1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P24 | F_e | W2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P25 | F_e | B2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P26 | F_e | M1 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |
| P27 | F_e | M2 | 5=5 | singlet=singlet | skaler=skaler | hayir | -1 = -1 | NOT_ASSESSED |

(`NOT_ASSESSED` = degerlendirilmedi/hesaplanmadi. Hicbir satir `COMPUTED` degildir.)

## 4. Neden 27 ciftin tamami `NOT_ASSESSED`

1. **Simetri yasagi yok:** alti aday simetrinin hicbiri iki blogu ayirt etmiyor -> `FORBIDDEN_BY_ESTABLISHED_SYMMETRY` kullanilamaz.
2. **`POSSIBLE_BY_SYMMETRY` de kullanilamaz:** "simetri izin veriyor" demek icin karisimin gercekten
   olusmasi gerekmez ama en azindan bir **korunmus niceligin izin verdigini** gostermek gerekir;
   burada korunan nicelikler **notr** (ayirt edici degil), yani "izin" bilgisi de bos kumeden gelir.
   Bu yuzden bu etiket de kullanilmadi.
3. **`DIAGRAM_TOPOLOGY_POSSIBLE` genel etiket olarak kullanilamaz:** boyut koruyan ADM girisi icin
   topoloji T1 ailesi bosonik karsiterim vermiyor; etiket yalnizca **boyut dusuren kanallar** icin
   (`CH1`, `CH2`, diyagram `D7`) kullanildi.
4. **`COMPUTED` imkansiz:** hicbir diverjans hesaplanmadi -> 0 katsayi.

## 5. Q51'in dokuz cifti ile esleme

| Q51 cifti | Q52 karsiligi |
|---|---|
| Q51-P1 (F_d <-> A1) | P01 |
| Q51-P2 (F_u <-> A1) | P10 |
| Q51-P3 (F_e <-> A1) | P19 |
| Q51-P4 (F_d <-> psi H^dag H, dim-3) | kanal `CH2` (27'lik matrisin disinda) |
| Q51-P5 (F_d <-> G1) | P02 |
| Q51-P6 (F_u <-> W1) | P13 |
| Q51-P7 (F_e <-> B1) | P23 |
| Q51-P8 (CP-tek fermiyonik <-> dual gauge) | P03, P06, P08, P12, P15, P17, P21, P24, P26 |
| Q51-P9 (F_d <-> M2) | P09 |

Q51'in dokuz ciftinin hepsi Q52'de **tek bir karar** aldi: `NOT_ASSESSED`. Q51'in
`FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` etiketi **geri alindi** (bkz. `Q51_KARAR_DUZELTMESI.md`).

## 6. Her cift icin ortak eksik girdiler

`C_f` (boyut/texture/deger), `Y_f` degerleri, `g, g_s, g'`, `Lambda`, `mu`/esik, duzenleyici + sema,
`gamma_5` recetesi, evanescent taban, alan `Z`'leri. Bunlarin 0'i tam belirtilmistir
(`Q52_PREREQUISITES.json`).

## 7. Okuma kurallari

- **Topoloji mumkun** != **diverjans sifirdan farkli**.
- **Vev indirgemesi** != **UV karisim**.
- **Etiket** != **hesap**.
- **Test gecmesi** != **fiziksel gerceklesme**.
