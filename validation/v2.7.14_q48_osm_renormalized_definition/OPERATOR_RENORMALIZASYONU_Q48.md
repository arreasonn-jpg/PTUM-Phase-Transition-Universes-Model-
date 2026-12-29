# `𝒪_SM` Bileşik Operatörünün Renormalizasyonu (Q48, Level B)

Bu belge, `𝒪_SM`'in **kuantum bileşik operatör** olarak renormalize edilip edilemeyeceğini inceler.
Sonuç baştan söylenir: **genel formül yazılabilir, ama doldurulamaz.** `Z_O`, `Z_Oi`, `γ_O`, şema ve
μ metinde yoktur; bu paket hiçbir katsayı **atamaz**.

---

## 1. Genel yapı (yalnızca formal gereksinim)

```
[𝒪_SM]_R(μ) = Z_O(μ) 𝒪_SM^bare + Σ_i Z_Oi(μ) 𝒪_i^bare
```

Bu ifade `Q48_RENORMALIZATION_MAP.json` içinde `usable_in_this_package: false` olarak kayıtlıdır.
Gerekçe: (i) operatör bazısı belirlenmemiş, (ii) karışım matrisi `Z_Oi` bilinmiyor, (iii) `γ_O`
hesaplanmamış, (iv) `𝒪_SM` için şema/μ beyanı yok, (v) EOM-redundant operatörler sistematik olarak
bazdan çıkarılmamış.

**Sayısal atama yasağı:** `Z_O`, `Z_Oi`, `γ_O` için tek bir sayı dahi üretilmemiştir
(`Q48_INVARIANTS.json` → `numeric_assignment_audit`).

---

## 2. Gereksinim haritası (R01–R12)

| ID | Gereksinim | Durum | Dayanak / eksik |
|---|---|---|---|
| R01 | kanonik boyut | **BELİRLENMİŞ** — `[𝒪_SM]=4` | `main.tex:2356` |
| R02 | ölçek μ | **KISMİ** — yalnızca skaler CW potansiyelinde `μ_R = O(E_th)` | `main.tex:337–341` |
| R03 | şema seçimi | **KISMİ** — MS-bar (`c_i = 3/2`) yalnızca CW'de | `main.tex:337–341` |
| R04 | dalga fonksiyonu renorm. (`Z_ψ, Z_H, Z_f`) | **YOK** | `main.tex:2448`, `5757` |
| R05 | Yukawa parametresi renorm. (`Y_f` koşması) | **YOK** | `main.tex:2255` |
| R06 | `Z_O` ve `Z_Oi` | **YOK** | `main.tex:1288` |
| R07 | anormal boyut `γ_O` | **YOK** | `main.tex:5757` |
| R08 | EOM-redundant operatörler | **KISMİ** — tek bir örnek (off-shell iz) | `main.tex:2444` |
| R09 | Hermitiklik | **BELİRLENMİŞ** | `main.tex:2149–2156` |
| R10 | gauge-invariance | **BELİRLENMİŞ** | `main.tex:2145`, `2201` |
| R11 | counterterm yapısı (`δZ_O`) | **YOK** | `main.tex:5757` |
| R12 | vakum (sabit) çıkarması | **KISMİ** — yalnızca termal ifadede | `main.tex:1299` |

**Özet:** 12 gereksinimden **3'ü karşılanmış**, **9'u eksik** (R02/R03/R08/R12 kısmi).
`Q48_RENORMALIZATION_MAP.json` → `n_satisfied: 3`, `n_missing: 9`.

---

## 3. Tek tek inceleme

### 3.1 Kanonik boyut ve karışım imkânı

`[𝒪_SM] = 4` (`main.tex:2356`). Boyut-4 olduğu için `𝒪_SM`, aynı boyut ve aynı kuantum sayılarına
sahip **tüm** operatörlerle karışabilir; boyut-6 operatörlerle karışmaz (bastırılmış).
Bu, karışımın *varlığını* değil, *imkânını* gösterir: karışım katsayıları hesaplanmadan hiçbir şey
söylenemez (Q48-L10).

### 3.2 Ölçek μ ve şema

Metin, renormalizasyon ölçeğini **yalnızca skaler sektörde** tanımlar: Coleman–Weinberg toplamında
`μ_R ~ E_th` seçilir ve `c_i = 3/2` sabiti MS-bar şemasına karşılık gelir (`main.tex:337–341`).
`𝒪_SM` için μ ve şema **beyan edilmemiştir**. Dolayısıyla "PTUM'da hiç şema yok" demek yanlış olur;
doğru ifade: **şema yalnızca skaler CW potansiyeli için vardır, fermiyonik bileşik operatör için
yoktur** (Q48-L14).

### 3.3 Metnin kendi kapsam beyanı

`main.tex:5753–5757` (renormalizasyon modülü hakkında):

> "The implementation does not select `Λ_EFT` or `μ_R`, fix finite renormalization conditions,
> apply a pole prefactor, include SM/gauge/fermion or graviton loops, compute CTP finite parts, or
> construct the renormalized force and stress tensor. It is therefore an R0 algebraic UV-coefficient
> check only, **not a completed renormalization prescription**."

Bu beyan Q48'in Level B hükmünü doğrudan destekler: metin kendi renormalizasyon programının
tamamlanmadığını açıkça söyler (Q48-L13).

`main.tex:2447–2450` ek sınırlar: "This is a classical tree-level EFT derivation. It does not include
quantum trace anomalies, loop-induced curvature operators, or a renormalized in-in effective action,
and the current homogeneous simulation does not evolve these SM fields."

Yani: (i) ağaç düzeyi klasik türetim, (ii) kuantum iz anomalileri yok, (iii) renormalize in-in
etkin eylem yok, (iv) SM alanları simülasyonda evrilmiyor.

### 3.4 Yalnızca ψ sektöründe bir "renormalize beklenti değeri" uyarısı vardır

`main.tex:5967–5977`: renormalizasyon öncesi dış-kütle sektör özdeşliği
`ρ̇_ψ + 3H(ρ_ψ+p_ψ) = ½ Ṁ² ⟨ψ²⟩` ve

> "A finite renormalized `⟨ψ²⟩` need not be positive, so the sign of the renormalized finite source
> must be evaluated rather than inferred from `Ṁ²` alone."

Bu, metnin **tek** "renormalize edilmiş beklenti değeri" beyanıdır ve `⟨ψ²⟩` içindir, `⟨𝒪_SM⟩` için
**değildir**. Yöntemsel olarak önemlidir: metin, renormalize sonlu niceliğin işaretinin bare
argümandan **çıkarsanamayacağını** kabul eder. Bu ilke `⟨𝒪_SM⟩`'ye de uygulanmalıdır (Q48-L19).

### 3.5 EOM-redundant operatörler

`main.tex:2443–2446`:

> "The ordinary Yukawa potential is already accounted for in the off-shell trace and its EOM
> reduction, so no separate `−g^{μν}U_{SM,Y}` term is added a second time."

Bu, EOM indirgemesinin **tek** anılışıdır ve enerji-momentum tensörü bağlamındadır. Sistematik bir
redundant-operatör analizi (hangi kombinasyonların bazdan düşüleceği, `∂_μ J^μ` ve EOM-vanishing
terimlerin sayımı) **yoktur**. Karışım hesabı için bu baz seçimi zorunludur (Q48-L15).

### 3.6 Hermitiklik ve gauge-invariance

`𝒪_SM` h.c. dahil edildiği için Hermitik (N1 ile doğrulandı, sapma `1.8e-15`); her monom SM
gauge-singleti, `ψ` singlet (`main.tex:2145`). Sonuç: karışım **yalnızca** gauge-singlet
operatörlerle olabilir ve Hermitik bazda `Z` matrisi Hermitik kisitle bağlıdır. Bunlar karışımı
*kısıtlar*, hesaplamaz.

### 3.7 Anormal boyut

`γ_O = d ln Z_O / d ln μ` hiçbir yerde verilmemiş; hiçbir ilmek hesabı yoktur (`main.tex:2448`,
`5757`). Bu nedenle `𝒪_SM`'in koşması bilinmez (Q48-L13).

---

## 4. Operatör bazısı sayımı

Varsayımlar açıkça yazılır: üç fermiyon nesli (`main.tex:2196`), sağ-elli nötrino yok, flavour-düzeyi
sayım (bu nedenle `C` matrisinin boyutu **varsayılmaz**).

| Sınıf | Boyut | Aynı kuantum sayıları? | Karışır mı? |
|---|---|---|---|
| 3 tür × 3×3 flavour = **27 karmaşık** `Q̄ C H (d/u)`, `L̄ C H e` | 4 | evet | evet (kendi bileşenleri) |
| `U_{SM,Y}` | 4 | evet | **zorunlu** (bkz. §5) |
| toplam türevler | 4 | kısmen | bazdan düşülebilir |
| EOM-vanishing kombinasyonlar | 4 | kısmen | redundant |
| `ψ f̄ f` (ψ'li Yukawa) | 4 | hayır (ek ψ) | ψ-sayısı/simetri analizi gerekir |
| dört-fermiyon, `(H†H)𝒪_SM` | 6 | hayır | **karışmaz** (boyut uyuşmazlığı) |

Bu sayım `Q48_OPERATOR_MIXING_LEDGER.json` → `operator_basis_counting` içinde kayıtlıdır ve
**metinde yapılmamıştır** (`computed_in_text: false`).

---

## 5. Zorunlu karışım: `𝒪_SM` ↔ `U_{SM,Y}`

`𝒪_SM` (main.tex:2149) ve `U_{SM,Y}` (main.tex:2255) **aynı alan içeriğine** ve **aynı monom
yapısına** sahiptir:

```
U_{SM,Y} + U_Y = Q̄_L (Y_d + C_d ψ/Λ) H d_R + Q̄_L (Y_u + C_u ψ/Λ) H̃ u_R
                + L̄_L (Y_e + C_e ψ/Λ) H e_R + h.c.
```

Dolayısıyla renormalizasyon grubu altında ikisi **aynı operatör ailesidir**; fiziksel olarak yalnızca
toplam katsayı görünür. Kırılmış fazda bu, metnin verdiği `y^S_{ψf} = c^S v/(√2Λ)` yapısıyla
tutarlıdır (`main.tex:2166`, `1311`).

**Bu bir karışım *sonucu* değildir:** toplam katsayının varlığı yapısaldır; `Z_Oi` katsayıları,
koşma ve şema bağımlılığı **hesaplanmamıştır** ve bu belgede bir sonuç olarak sunulmamaktadır
(Q48-L11).

---

## 6. Karışım için gereken (ve eksik olan) girdiler

1. uygun operatör bazısı (boyut 4, gauge-singlet, flavour-düzeyi),
2. SM simetri kısıtları (SU(3)×SU(2)×U(1), CP),
3. hesaplama düzeni (en az tek ilmek),
4. şema ve μ seçimi,
5. EOM-redundant operatörlerin bazdan çıkarılması.

Beşi de eksiktir → karışım **hesaplanamaz**.

---

## 7. Sonuç

**Level B: EKSİK.** `[𝒪_SM]_R(μ)` tanımlı değildir. Q48 bu boşluğu *belgeler*; doldurmaz.
Bir sonraki adım tek-ilmek `Z_O`/`Z_Oi`/`γ_O` hesabıdır (`Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION`).

---

## Tamamlananlar

- Genel renormalizasyon formülü yazıldı ve **kullanılamaz** olduğu gerekçelendi.
- 12 gereksinim (R01–R12) tek tek durumlandı: 3 karşılanmış, 9 eksik.
- Şema durumu netleştirildi: MS-bar yalnızca skaler CW potansiyelinde (`main.tex:341`).
- Metnin kendi kapsam beyanı ("not a completed renormalization prescription", `5757`) alıntılandı.
- `⟨ψ²⟩` işaret uyarısı (`5976`) yöntemsel ilke olarak kaydedildi.
- Flavour-düzeyi baz sayımı (27 karmaşık operatör) varsayımlarıyla yapıldı.
- Zorunlu `𝒪_SM` ↔ `U_{SM,Y}` karışımı yapısal olarak gerekçelendirildi (sonuç olarak sunulmadı).

## Kalanlar

- `Z_O`, `Z_Oi`, `γ_O`: **yok** (tek-ilmek hesap gerekir).
- `𝒪_SM` için şema ve μ beyanı: **yok**.
- EOM-redundant bazın sistematik belirlenmesi: **yok**.
- Karışım katsayıları: **hesaplanmadı**, varsayılmadı.

## Formal operatör tanımı

Level A tamamdır (`KANONIK_OSM_OPERATOR_TANIMI_Q48.md`): `𝒪_SM` üç monom + h.c., boyut 4, singlet,
Hermitik.

## Renormalize operatör durumu

**EKSİK.** `Z_O=1+δZ_O`, `δZ_O`, `Z_Oi`, `γ_O` hiçbiri verilmemiştir; formül formal gereksinim
düzeyinde kalır. `RENORMALIZED_OPERATOR_DEFINED` etiketi **kazanılmamıştır**.

## Fiziksel beklenti değeri durumu

**TANIMSIZ.** Renormalize operatör tanımlı olmadığı için beklenti değeri de tanımsızdır; ayrıca
kuantum durumu ve termal geçmiş yoktur (`VAKUM_VE_TERMAL_BEKLENTI_Q48.md`).

## Q47 kararının güncel durumu

`OPERATOR_NOT_PHYSICALLY_SPECIFIED` — değişmedi. Q48'in Level B bulguları bu etiketi
**destekler**: eksik olan tam olarak renormalizasyon tanımıdır.

## Sonraki araştırma sorusu

`Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION`: tek-ilmek `Z_O`/`Z_Oi`/`γ_O`, belirlenmiş şemada ve
EOM-redundant operatörler çıkarılarak hesaplanabilir mi? ψ'ye bağlı fermiyon kütle kayması
şema-bağımsız mı?

## Mühendislik/nümerik doğrulama olgunluğu (%)

Bu belgenin kapsadığı renormalizasyon haritası bileşeni: **%100** (12 gereksinim belgelendi).
`Z_O`/`Z_Oi`/`γ_O` hesabı bileşeni: **%0**. Paket geneli: **%90.0** (mühendislik/nümerik).
