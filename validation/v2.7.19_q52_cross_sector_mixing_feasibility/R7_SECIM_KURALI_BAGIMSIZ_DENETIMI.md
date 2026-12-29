# R7 Secim Kuralinin Bagimsiz Denetimi

**Karar: R7 GERI CEKILDI (`WITHDRAWN_AS_STATED`).** Yerine yeni bir kural **konmadi**
(`replacement_rule_installed = false`).

## 1. Denetlenen kural (Q51'den alinti)

| Alan | Deger |
|---|---|
| Kimlik | `R7` |
| Ifade | "Her vertex 0 veya 2 fermiyon bacagi tasir; bu nedenle karsiterim ayni harici alan icerigine sahip olmalidir." |
| Oncul (premise) | her etkilesim vertex'i 0 veya 2 fermiyon bacagi tasir |
| Sonuc (conclusion) | harici fermiyon bacak sayisi korunur -> 2 bacakli fermiyonik operator 0 bacakli bosonik operatore karisamaz |
| Q51 etiketi | `FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` |
| Q51 statüsü | `only_rule_forbidding = R7` |

Q52 bu kurali **varsaymaz**; onculu ve sonucu ayri ayri test eder.

## 2. Alti alt soru

### S1 - Fermiyon paritesi neyi korur?
Nicelik: `(-1)^(#fermiyon alani)`, yani Z2 derecelendirmesi. Her renormalize edilebilir vertex bu
derecelendirmeyi korur. Ancak `psi Qbar H d` (iki fermiyon alani) ve `psi (H^dag H)^2` (sifir
fermiyon alani) **ayni +1** degerini alir. **Iki blogu ayirt ETMEZ.** Kanit duzeyi:
`ESTABLISHED_MATHEMATICS`.

### S2 - Fermiyon sayisi korunuyor mu?
Nicelik: `F = #fermiyon - #antifermiyon`. Tum vertexler F-notr (Yukawa: -1+1 = 0; gauge: -1+1 = 0),
yani U(1)_F **tam simetri**. Ama `psi Qbar H d` icin F = 0 ve `psi (H^dag H)^2` icin F = 0:
**ayni**. U(1)_F de iki blogu **ayirt ETMEZ**.

> Not: `main.tex` icinde "fermion number", "Noether", "Grassmann", "Berezin" ifadeleri **hic
> gecmiyor** (yokluk taramasi, 0 isabet). Yani "fermiyon sayisi mod 2" gerekcesi kanonik metne
> dayanmiyor; Q52 onu yalnizca genel alan teorisi bilgisi olarak kullaniyor ve ayirt edici
> olmadigini gosteriyor.

### S3 - Dis fermiyon bacagi sayisi etkilesimli diyagramlarda korunuyor mu?
**HAYIR.** Bir fermiyon bacak cifti kendi arasinda kontrakte edilebilir; o zaman harici bacak sayisi
**2 azalir**. Klasik ornek: dort-fermiyon operatorunun iki bacagi bir dongu olarak kapanir ve kalani
bir fermiyon bilineerine (kutle/dalga fonksiyonu) katki verir. Yani korunan sey bacak sayisi degil,
yalnizca **paritesidir**. Kanit duzeyi: `ESTABLISHED_MATHEMATICS`.

### S4 - Yukawa vertex'leri eklemedeki cizgileri kapatabilir mi?
Kapatma icin `Qbar` ile `d` bacagi birlesmelidir. Propagatorlar `Qbar-Q` ve `d-dbar` ciftlerini
baglar; `Qbar` ile `d`'yi **dogrudan** baglayan propagator yoktur. Bunlari tek bir Yukawa vertex'i
birlestirebilir, ama o vertex bir **H bacagi daha** verir. Sonuc: kapanma **mumkundur**, ama
karsiterim tum harici bacaklari sogurmak zorunda oldugu icin **iki fermiyon bacagi karsiterimde
kalir**. Kanit duzeyi: `ESTABLISHED_ARGUMENT_NOT_FORMALISED` (asagidaki T1 sayimi).

### S5 - Kapali fermiyon donguleri bosonik dis alanlara katki uretebilir mi?
**EVET**: fermiyon dongusu `psi F^2` veya `psi (H^dag H)^2` gibi tamamen bosonik operatorler
uretebilir. Ancak bu, **bosonik bir eklemeden** (0 harici fermiyon) kaynaklanir; iki harici fermiyon
bacagi olan bir amplitudun diverjansini 0 bacakli bir operatore cevirmez.

### S6 - Karisim icin gercek secim kurallari nelerdir?
(i) Ayni boyutlu operator karisimi, 1PI Green fonksiyonunun diverjansi olarak **tanimlanir**;
karsiterim o amplitudun **tum** harici bacaklarini tasimak zorundadir.
(ii) Bu bir **simetri degil**, karisim matrisinin **tanimidir** (`DEFINITIONAL`).
(iii) Fermiyon cifti kontraksiyonlari **alt-noktali** fonksiyonlara katki verir; bu ADM karisimi
degildir, ama Higgs vakum beklenti degeri alindiginda fiziksel olarak **onemlidir** (esik
eslestirmesi).
(iv) Simetri tabanli kurallar (F, parite, gauge, Lorentz) bu ciftleri **ayirt etmez**.

## 3. Karsi ornek: CX1 (R7'nin sonucu genel olarak yanlistir)

| Alan | Deger |
|---|---|
| Yapi | `(fbar Gamma f)(fbar Gamma f)` eklemesi; iki bacak bir dongu olarak kapanir |
| Once | 4 fermiyon bacagi |
| Sonra | 2 fermiyon bacagi |
| Fark | **-2** |
| Sonuc | "Harici fermiyon bacagi sayisi korunur" ifadesi **genel olarak YANLISTIR**; oncul bu sonucu **gerektirmez** |

Bu, R7'nin **etiket olarak** geri cekilmesinin gerekcesidir. Ayni boyutlu (dim-5 -> dim-5) karisim
icin ayrica **T1** argumani kaydedilir; T1 bir simetri kurali degildir.

## 4. Yapici topoloji T1: halka topolojisi

Operator: `psi(x) Qbar_L(x) H(x) d_R(x)`. `Qbar` ve `d` bacaklarini **n Yukawa vertex'inden** olusan
bir zincirle birlestir; her vertex bir H bacagi verir. Karsiterim **tum harici bacaklari** tasimali.

| n (Yukawa) | psi | fermiyon bacagi | Higgs | kutle boyutu | bosonik mi? |
|---|---|---|---|---|---|
| 0 | 1 | 2 | 1 | 5.0 | hayir |
| 1 | 1 | 2 | 2 | 6.0 | hayir |
| 2 | 1 | 2 | 3 | 7.0 | hayir |
| 3 | 1 | 2 | 4 | 8.0 | hayir |
| 4 | 1 | 2 | 5 | 9.0 | hayir |

**Sonuc:** n = 0..4 icin karsiterim **her zaman** iki fermiyon bacagi tasir; hicbir n degeri bosonik
bir karsiterim vermez. Dolayisiyla dim-5 fermiyonik -> dim-5 bosonik ADM girisi bu topoloji
ailesinden **cikmaz**. (`all_counterterms_fermionic = true`, kontrol N6.)

**Sinir:** Bu bir **alan sayimi argumanidir**; sifirdan farkli bir diverjans **hesabi degildir** ve
butun olasi topolojileri tuketmez. Bu yuzden hicbir cift `FORBIDDEN` etiketi almadi.

## 5. Simetri aramasi

| Aday | Fermiyonik blok | Bosonik blok | Ayirt ediyor mu? |
|---|---|---|---|
| U(1)_F | 0 | 0 | hayir |
| mod-2 fermiyon paritesi | +1 | +1 | hayir |
| psi-paritesi | -1 | -1 | hayir |
| CP | `c^S` / `c^P` dallari | `CP(psi)` tanimsiz | hayir |
| gauge temsili | SU(3)xSU(2)xU(1) singleti | singlet | hayir |
| Lorentz yapisi | skaler | skaler | hayir |

**Ayirt eden simetri sayisi: 0.** Bu nedenle `FORBIDDEN_BY_ESTABLISHED_SYMMETRY` etiketi hicbir cift
icin kullanilamaz.

## 6. Karar ve sonuclari

1. `R7.status = WITHDRAWN_AS_STATED`.
2. `label_withdrawn = FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS`.
3. `q51_nine_of_nine_status = UNVERIFIED_RECLASSIFIED_AS_NOT_ASSESSED`.
4. `replacement_rule_installed = false` - yeni bir **kanitlanmamis** kural konmadi.
5. Kaydedilen iki ayri sey: (a) karisim matrisinin **tanimi** (karsiterim bacak eslesmesi),
   (b) **T1 alan sayimi**. Ikisi de **simetri degildir**.

## 7. Bu denetimin sinirlari

- Sifirdan farkli bir diverjans hesaplanmadi.
- `gamma_5` semasi ve evanescent taban secilmedi (`R09`, `R10`, `R16`).
- `C_f` tanimi ve flavour yapisi belirtilmedi (`R02`).
- Tum bunlar nedeniyle `T1` sonucu "karisim yoktur" **kaniti** degil, "simetri yasagi yoktur"
  tespitinin yaninda kayitli bir **argumandir**.
