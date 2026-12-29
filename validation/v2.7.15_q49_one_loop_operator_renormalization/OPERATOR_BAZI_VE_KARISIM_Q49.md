# Operatör Bazısı ve Karışım (Q49)

Kaynak: `Q49_OPERATOR_BASIS.json`, `Q49_CLOSURE.json`, `Q49_MIXING` alanları.

Bu belge **sınıflandırma** yapar; karışım katsayısı **hesaplamaz**. Temel ayrım:

> **Karışımın mümkün olması** (simetri/boyut izin veriyor) ile **karışım katsayısının sıfırdan farklı
> olması** (hesaplanmış `Z_Oi ≠ 0`) **farklı iddialardır**. Bu belge yalnızca birincisini kurar.

---

## 1. Başlangıç operatörleri (3 + h.c.)

`main.tex:2149–2156`: `𝒪_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.`

| | `𝒪_d` | `𝒪_u` | `𝒪_e` |
|---|---|---|---|
| **İfade** | `Q̄_L C_d H d_R` | `Q̄_L C_u H̃ u_R` | `L̄_L C_e H e_R` |
| **h.c.** | `d̄_R H† C_d† Q_L` | `ū_R H̃† C_u† Q_L` | `ē_R H† C_e† L_L` |
| **Boyut** | 4 | 4 | 4 |
| **Lorentz** | skaler (`f̄_L … f_R`, H skaler) | skaler | skaler |
| **Chirallik** | `Q_L` (sol) + `d_R` (sağ); H ile köprü | `Q_L` + `u_R` | `L_L` + `e_R` |
| **SU(3)** | `3̄ ⊗ 3 → 1` (`δ_ij`) | `3̄ ⊗ 3 → 1` | singlet (renksiz) |
| **SU(2)** | `2 ⊗ 2 → 1` (`ε_αβ`) | `2 ⊗ 2 → 1` (`ε_αβ`, `H̃`) | `2 ⊗ 2 → 1` (`ε_αβ`) |
| **U(1)_Y** | `−1/6 + 1/2 − 1/3 = 0` | `−1/6 − 1/2 + 2/3 = 0` | `+1/2 + 1/2 − 1 = 0` |
| **Flavour** | `C_d`: iki fermiyon flavour indeksi; **boyut metinde yazılmamış** | `C_u` aynı | `C_e` aynı |
| **Hermitiklik** | tek başına **değil**; h.c. ile birlikte **Hermitik** | aynı | aynı |

Yukarıdaki U(1) toplamları numerik olarak doğrulandı (**N5**, üçü de `0.0`), `Q_em = T₃ + Y`
konvansiyonuyla (`main.tex:2195`) ve `H̃` hiperyükü `−1/2` alınarak.

Flavour sayımı (**yapısal**): 3 tür × 3 nesil² = **27 karmaşık operatör**; h.c. Hermitiklikle dahil.
`C` matrisinin boyutu metinde **yazılmadığı** için bu sayı varsayım olarak işaretlidir.

---

## 2. Lorentz yapısı neden 2 boyutlu?

İki fermiyon + bir skaler ile kurulabilecek **Lorentz skaleri** Dirac bilineerleri yalnızca `1` ve `γ₅`'tir;
`γ^μ` vektör, `σ^{μν}` tensor olduğundan skaler değildir ve `σ^{μν}` ancak alan şiddeti/türev ile
(boyut 5'te) skaler hâle gelir. Dolayısıyla dim-4'te `Γ ∈ {1, γ₅}` ve karmaşık `C_f` bu iki yapıyı
**gerer** (`Re C → skaler`, `Im C → pseudoskalar`). Numerik kontrol: `γ₅² = 1` (sapma `0.0`) ve
skaler bilineer sayısı **2** (N4).

---

## 3. Ek sınıflar (A01–A06)

| ID | Sınıf | Boyut | Aynı kuantum sayıları? | Karışım durumu | Katsayı |
|---|---|---|---|---|---|
| A01 | `U_{SM,Y}` (Yukawa bloğu, `main.tex:2256`) | 4 | **evet** | **ZORUNLU karışım (yapısal)** | **yok** |
| A02 | EOM-redundant kombinasyonlar | 4 | kısmen | bazdan düşülmeli; sistematik seçim yok (`2444`) | yok |
| A03 | Toplam türevler | 4 | kısmen | fiziksel etkisiz; indirgenmeli | yok |
| A04 | Alt-boyut (<4) gauge-singlet operatörler | <4 | **hayır** | **karışım YOK** (aşağıda §5) | yok |
| A05 | ψ-tek, bozonik boyut-5 sınıfı (`MOC-1…6`) | 5 | **evet** (ψ-tek, singlet) | **baz kapalı değil** | yok |
| A06 | Boyut-6 ve üzeri | ≥6 | hayır | karışmaz (boyut uyuşmazlığı) | — |

### A01 — neden "zorunlu (yapısal)"?

`𝒪_i` ile `U_{SM,Y}` **aynı alan içeriğine** ve **aynı monom yapısına** sahiptir:

```
U_{SM,Y} + U_Y  ⇒  Q̄_L (Y_d + C_d ψ/Λ) H d_R + Q̄_L (Y_u + C_u ψ/Λ) H̃ u_R + L̄_L (Y_e + C_e ψ/Λ) H e_R + h.c.
```

Bu, `C_f ≠ Y_f` iddiası **değildir** (metin böyle bir eşitlik/farklılık iddiası içermez); yalnızca iki
sembolün ayrı olduğunu ve renormalizasyon grubunda aynı aileyi oluşturduğunu söyler. **`Z_Oi`
katsayısı hesaplanmamıştır.**

---

## 4. Kapanış: 5 düzey

| Düzey | Sonuç | Gerekçe |
|---|---|---|
| **CL1** dim-4 fermiyonik sınıf (tek ekleme) | **CLOSED** | `T^A X T^A = C_F X` (N1, sapma `0.0`); `Σ_I t^I t^I ε = −¾ ε` (N2, oran `−0.75`); Lorentz `{1,γ₅}` (N4) |
| **CL2** Yukawa bloğu | **MANDATORY_MIXING_STRUCTURAL** | aynı monom yapısı; katsayı yok |
| **CL3** EOM / toplam türev | **BASIS_NOT_REDUCED** | `main.tex:2444` tek örnek; sistematik analiz yok |
| **CL4** alt-boyut | **NOT_APPLICABLE** | §5 |
| **CL5** fiziksel boyut-5 (`ψ𝒪_SM`) | **NOT_CLOSED** | §6, 6 eksik sınıf |

**CL1'in anlamı:** tek-ilmek karşıterimi, aynı üç operatörün doğrusal kombinasyonudur — **yapı**
korunur. Bu bir **katsayı** sonucu değildir; `Z_ij` değerleri verilmemiştir.

---

## 5. Alt-boyutlu operatör karışımı neden yok?

1. İki fermiyon + Higgs ile kurulabilecek **dim < 4 gauge-singlet** operatör yoktur: `f̄_L f_R` tek başına
   SM singleti değildir (`Q_L(2) × d_R(1) → (1,2)`; leptonlarda `L̄_L e_R → (1,2)`).
2. `ψ H†H` boyut 3'tür ama **ψ-çift**; operatör ise **ψ-tek**. Tek ekleme mertebesinde tüm ilmekler
   ψ-çift alanlardan geçtiği için ψ-paritesi blok köşegenliği korunur.

> **Uyarı:** burada `ψ↦−ψ`'nin **tam simetri** olduğu iddia edilmez (`2181`'de kırıldığı yazılıdır);
> yalnızca **tek ekleme mertebesinde** blok-köşegenlik kullanılır.

Dolayısıyla "alt-boyutlu karışım için gereken kütle ölçekleri" kalemi `NOT_APPLICABLE`'dır; yine de
`v_H`, `m_f`, `μ_H` sembolleri mevcut olup değerleri **yoktur** (`IN-21`: `PARTIAL`).

---

## 6. Fiziksel boyut-5 sektör: baz **kapalı değil**

Boyut muhasebesi (metinle birebir, `main.tex:2345–2350`): `[ψ]=[H]=[Λ]=1`, `[f]=3/2` ⟹ `[𝒪_SM]=4`,
`[ψ𝒪_SM]=5`, `[U_Y]=4` (N3).

`ψ𝒪_SM`, **ψ-tek + gauge-singlet + boyut-5** sektöründedir. Bu sektörün tamamı:

| ID | Operatör | Metinde var mı? |
|---|---|---|
| — | `ψ 𝒪_d`, `ψ 𝒪_u`, `ψ 𝒪_e` | **var** (`2149`, `2140`) |
| MOC-1 | `ψ (H†H)²` | **yok** |
| MOC-2 | `ψ G^A_{μν}G^{Aμν}` | **yok** |
| MOC-3 | `ψ G^A_{μν}G̃^{Aμν}` | **yok** |
| MOC-4 | `ψ W^I_{μν}W^{Iμν}` | **yok** |
| MOC-5 | `ψ B_{μν}B^{μν}` | **yok** |
| MOC-6 | `ψ B_{μν}W^{Iμν}` | **yok** |

`ψ↦−ψ` simetrisi `ψ𝒪_SM` tarafından kırıldığı için (`main.tex:2181`) bu sınıflar **yasaklı değildir**;
karşıterim olarak gereklidir. Metin bunları içermediği için **baz, metnin operatör içeriği içinde
kapalı değildir**.

> Bu, katsayı iddiası **değil**, bazis iddiasıdır: hangi sınıfların `Z` matrisinde satır/sütun olarak
> **bulunması gerektiğini** söyler.

---

## 7. Hermitiklik

Tek başına hiçbir `𝒪_i` Hermitik değildir; baz `{𝒪_d, 𝒪_u, 𝒪_e}` **+ h.c.** ile Hermitik kapanır (N7).
Hermitik bazda `Z` matrisi Hermitik bir kisitle bağlıdır — bu karışımı **kısıtlar**, hesaplamaz.

---

## Tamamlananlar

- Üç operatör + h.c. gauge/Lorentz/boyut/chirallik/flavour/Hermitiklik açısından tam sınıflandırıldı.
- U(1)_Y singletliği üç operatör için numerik olarak doğrulandı (N5).
- Lorentz yapısının `{1, γ₅}` ile 2 boyutlu olduğu kanıtlandı (N4).
- Altı ek sınıf (A01–A06) ayrı ayrı sınıflandırıldı; zorunlu Yukawa karışımı yapısal olarak gerekçelendirildi.
- Kapanış 5 düzeyde değerlendirildi; dim-4 sınıf grup teorisiyle **CLOSED**, dim-5 sektör **NOT_CLOSED**.
- Altı eksik bozonik sınıf (MOC-1…6) isimlendirildi.

## Kalanlar

- `Z_ij` katsayıları (tek-ilmek): **yok**.
- EOM-redundant ve toplam türev indirgemesi: **yapılmadı** → baz minimal değil.
- `C_{u,d,e}` flavour yapısı ve boyutu: **belirtilmemiş**.
- MOC-1…6 operatörlerinin Wilson katsayıları: **yok** (ve metinde operatörün kendisi de yok).

## Operatör bazının durumu

**PARTIAL.** Fermiyonik dim-4 sınıf yapısal olarak kapalı ve Hermitik; Yukawa bloğu ile karışım zorunlu;
EOM/türev indirgemesi eksik; alt-boyut karışımı yok; **fiziksel boyut-5 sektör 6 sınıf eksik olduğu için
kapalı değil**.

## Tek-ilmek hesabının durumu

**YAPILAMADI** — baz kapanışı bir *yapı* sonucudur; `Z_ij` katsayıları için gauge-fixing, propagator,
şema, `γ₅` şeması ve `Z_f/Z_H` gerekir; hiçbiri metinde yok.

## Anormal boyut matrisi

**YOK.** Baz boyutu 27 (flavour düzeyi, varsayım) olarak belirlendi; matrisin hiçbir girdisi hesaplanmadı.

## Wilson katsayısı RG akışı

**SYMBOLIC_ONLY** — karışım yapısı (`Z_Oi`) bilinmeden `β(C_f)` matrisi yazılamaz; yalnızca genel
`μ dC/dμ = Cγ` biçimi verilebilir.

## Q48 kararının güncel durumu

`RENORMALIZATION_INCOMPLETE` — **değişmedi**. Bu belge bazı genişletir (dim-5 bulgusu) ama `Z`
katsayısı üretmez.

## Sonraki araştırma sorusu

**`Q50-PSI-DIM5-BOSONIC-BASIS`** — MOC-1…6 sınıflarının tam numaralandırılması ve metindeki mevcudiyet
durumu.

## Mühendislik/nümerik doğrulama olgunluğu (%)

Baz sınıflandırma bileşeni: **%100** (3 operatör + 6 sınıf + 5 kapanış düzeyi).
Kalışım katsayısı bileşeni: **%0**. Paket geneli: **%88.0** (mühendislik/nümerik; fizik tamamlanması %0.0).
