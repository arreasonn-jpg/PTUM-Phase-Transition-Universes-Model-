# Q54 — Bağımsız Bir-İlmek Yeniden Üretim ve Karşıterim Denetimi

**Paket:** `validation/v2.7.21_q54_independent_one_loop_reproduction/`
**Hedef:** Q53'ün koşullu benchmark sonucunu **sıfırdan, bağımsız bir hatla** yeniden üretmek ve
karşıterim normalizasyonunu/işaretini denetlemek.
**Sonuç:** Katsayı **12 · Re tr[C_d Y_d† Y_d Y_d†]** bağımsız olarak **doğrulandı**; iki atıf/işaret
farkı **çözülmemiş bulgu** olarak kaydedildi (ikisi de sessizce düzeltilmedi).

---

## 0. Tek paragraf özet

Q53'ün kodu ve ara JSON'ları **kullanılmadı**; Q53 verisi yalnızca S11 karşılaştırmasında
"Q53'ün iddiası" olarak okundu. Bağımsız hat: (i) `F_d` vertexi kaynak tanımdan yeniden çıkarıldı
(4 vertex, açık renk/SU(2)/flavour indisleri); (ii) **8 fermiyon bacağının tüm kapanışları**
numaralandırıldı → 3×3 = 9 adayın **6'sı** tek 4-döngü verir, 3'ü reddedilir; (iii) **16 = 2⁴**
kiralite deseni tam sayıldı, A1 uyumlu **6 = C(4,2)**; (iv) Dirac izleri **üç bağımsız temsille**
(2×2 Weyl blok, yoğun kiral, yoğun Dirac–Pauli) **kesirli Gaussian rasyonel** aritmetikle
hesaplandı → üçü de 16 desende **birebir aynı**; (v) integral **Feynman parametresiyle** türetildi.
Sonuçlar: log-diverjan **2** desen (`DCDC`, `CDCD`), UV-sonlu **14**; sıralı desenlerde
`a = 2`; renk **3**; SU(2) indis kontraksiyonu **1**; iki sıralı desen kompleks eşlenik →
`2 Re`; **operatör normalizasyonu 2** (fonksiyonel türevle kanıtlandı); dolayısıyla

```
24 = 2 (Dirac) × 3 (renk) × 1 (SU(2)) × 2 (h.c. çifti) × 2 (operatör normalizasyonu)
→ Lagranjiyen katsayısı = 12 · Re tr[C_d Y_d† Y_d Y_d†]     ✓ Q53 ile AYNI
```

Kutup **kütleden bağımsızdır** — Q54 bunu Q53'ten farklı olarak **m_Q ≠ m_d** ile sınadı ve
`a`/kutup değişmedi. Kanonik karar değişmedi: **`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`**.

## 1. Ne yapıldı (13 madde)

1. **F_d vertexi** kaynaktan yeniden çıkarıldı: `−(ψ/Λ)(C_d)_{ij} ε_{αβ}(P_R) δ^a{}_b`, h.c. `(C_d†)_{ji} ε^{αβ}(P_L)`.
2. **Üç Yukawa vertexi** ayrı yazıldı: direct `−(Y_d)_{ij}ε_{αβ}(P_R)δ`, h.c. `−(Y_d†)_{ji}ε^{αβ}(P_L)δ`.
3. **Tüm fermiyon hattı yönleri** listelendi: 2 yön (O⁺, O⁻ = h.c.).
4. **Tüm dış Higgs yönelimleri**: 2 H + 2 H† dağılımı 4! = 24 (bacak, sıra) terimi.
5. **Gauge indisleri** açıkça kontrakte edildi: `tr_c[δ] = N_c = 3`.
6. **Flavour indisleri** açıkça kontrakte edildi: kural `tr[M1 M4ᵀ M3 M2ᵀ]`, 48 kontrolde doğrulandı.
7. **İşaret ve simetri faktörü** ayrı hesaplandı: halka `−1`, simetri faktörü `1`.
8. **16 kiralite deseni** bağımsız yeniden üretildi + eksiksizlik gerekçesi (`2⁴`, `C(4,2)`, `4×3/2`).
9. **Her desen için** projektör dizisi, paylar, payda, Dirac izi, momentum derecesi, UV derecesi, kutup.
10. **Kombinatorik katsayı**: `12 = 2×3×2` ayrıştırması yeniden türetildi (atıf düzeltmesiyle).
11. **Dim-reg**: Feynman parametresi, `d=4−2ε` vs `d=4−ε` normalizasyon farkı (12 vs 24), UV/IR ayrımı.
12. **Karşıterim / Z / γ**: işaret zinciri tek tek kuruldu; iki tutarlı konvansiyon (C-a, C-b) yazıldı.
13. **Q53 karşılaştırması**: 16 satır, 12 uyum, **2 çözülmemiş bulgu**.

## 2. Kilit sayılar

| Nicelik | Değer |
|---|---|
| Kiralite deseni | **16 = 2⁴** |
| A1 uyumlu desen | **6 = C(4,2)** |
| Tek döngü veren Wick kapanışı | **6** (9 adaydan) |
| Log-diverjan desen | **2** (`DCDC`, `CDCD`), `a = 2` |
| UV-sonlu desen | **14** (A1 uyumlu 4'ü dahil) |
| Renk faktörü | **3** |
| SU(2) indis kontraksiyonu | **1** |
| h.c. çifti | **2** |
| Operatör normalizasyonu | **2** |
| **Kutup katsayısı** | **12** |
| `\|γ^{(0)}\|` | **24 = 2 × 12** |
| Sayısal denetim | **35/35 geçti** |

## 3. Kanonik PTUM kararı (değişmedi)

**`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`** — 16 kanonik girdinin **1'i tam** (KC01: `F_d` tanımı),
**3'ü kısmen** (KC04, KC11, KC16), **12'si hiç** belirtilmemiş. `C_d` boyutu/texture/değeri,
`Y_d` değerleri, `Λ`, `μ`, MS̄ operatör reçetesi, `Z_ψ/Z_H/Z_f`, `CP(ψ)`, EOM/IBP tabanı,
gauge fixing, matching ve farklı-bacak ADM konvansiyonu yok. 9 ifadelik yokluk taraması
(`operator mixing`, `anomalous dimension`, `evanescent`, `NDR`, `Fierz`, `Feynman gauge`,
`regularization scheme`, `'t Hooft`, `mixing matrix`) **0 isabet**.

## 4. Bağımsız benchmark kararı

**`CONDITIONAL_BENCHMARK_COMPUTED_NONZERO`** — 10 varsayım (BQ1–BQ10): 2'si kanonik kaynakta var,
3'ü kısmen, **5'i yok**. Bu sonuç bir **PTUM katsayısı değildir** ve kanonik karar yerine
kullanılamaz.

## 5. Çözülmemiş bulgular (sessizce düzeltilmedi)

| # | Bulgu | Tür |
|---|---|---|
| **D1** | Q53'ün `(Z = −12/ε, γ = −24)` çifti kendi kuralı `γ = −2Δ` ile **tutarsızdır**; tutarlı çiftler `(C-a) Z = −12/ε, γ = +24` veya `(C-b) Z = +12/ε, γ = −24`. **Büyüklük 24 doğrulandı.** | konvansiyon / iç tutarsızlık |
| **D2** | Q53 ikinci `2`yi `ε_{αβ}ε^{αβ} = 2` (SU(2) izi) olarak etiketler; Q54 açık indis toplamıyla **SU(2) = 1**, ikinci `2`nin **h.c. çifti** olduğunu gösterir. **Çarpım 12 aynı.** | atıf farkı (sayısal sonuç aynı) |

Q53 paketi **değiştirilmedi** (hash'leri S1'de doğrulandı).

## 6. Sinirlar

* Yalnızca **bir ilmek**; iki-ilmek kanalları yok (Q55).
* Alan renormalizasyonu (`Z_ψ`, `Z_H`) ve diyagonal `Z` girdileri **hesaplanmadı**.
* `β` fonksiyonu **türetilmedi**.
* Sonlu kısım ve ölçek bağımlılığı raporlanmadı (reçete kanonik değil).
* Sayısal flavour matrisleri örnek 3×3 matrislerdir; PTUM değeri **değildir**.

---

## Tamamlananlar

1. Bağımsız vertex envanteri (4 vertex, açık indis yapıları, işaret/i faktörleri).
2. Fermiyon hattı kapanışlarının **tam numaralandırılması** (9 aday → 6 tek döngü, 3 ret gerekçeli).
3. **16 desenin eksiksizliği** ve `6 = C(4,2)`; `4×3/2 = 6` ile ikinci bağımsız yol.
4. **Üç bağımsız Dirac motoru** ile 16 desenin kesirli iz hesabı; üçü birebir aynı.
5. Her desen için pay/payda/UV derecesi/kutup tablosu; `P_R k̸ P_R = 0` üç motorda.
6. Gauge (renk 3), SU(2) (1), flavour (`tr[M1 M4ᵀ M3 M2ᵀ]`, 48 kontrol) kontraksiyonları.
7. **Operatör normalizasyonu** (fonksiyonel türev = 2T) ve `24 → 12` geçişinin türetimi.
8. Feynman parametresiyle integral; `d=4−2ε` (12) vs `d=4−ε` (24) tablosu; UV/IR ayrımı.
9. İşaret zinciri + iki tutarlı `(Z, γ)` konvansiyonu; `|γ| = 2 × 12`.
10. Q53 ile 16 satırlık karşılaştırma; 2 bulgu kaydı; Q53 paketi salt okunur.
11. Kanonik girdilerin bağımsız yeniden denetimi (1/3/12) ve benchmark ayrımı (BQ1–BQ10).
12. 35 sayısal denetim, 34 iddia, manifest, önceki 8 paketin hash değişmezliği.

## Kalanlar

1. Kanonik `Z/γ/β`: `C_d`, `Y_d`, `Λ`, `μ`, alan `Z`'leri olmadan **hesaplanamaz**.
2. İki-ilmek (`λ_H` içeren) kanallar.
3. Alan renormalizasyonu katkıları ve diyagonal `Z` girdileri.
4. Eşik eşleşmesi; sonlu kısım ve ölçek koşusu.
5. `CP(ψ)` tanımlanınca A1 karşıteriminin CP yorumu.
6. Diğer 26 çift için aynı bağımsız hat.

## Bilimsel karar

**Bağımsız benchmark:** katsayı **12** ve flavour yapısı **bağımsız olarak doğrulandı**;
Q53'ün sayısal sonucu **hatalı değildir**, ancak `γ` işareti ve ikinci `2`nin kaynağı
konusunda iki bulgu açıktır.
**Kanonik PTUM:** `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`.

## Mühendislik/nümerik olgunluk (%)

**%96.0** — ağırlığın `%3`'ü kanonik `Z/γ/β` hesabına, `%1`'i iki-ilmek kanallarına ayrıldı ve
**0 puan** aldı.

## Fiziksel tamamlanma (%)

**%0.0** — kanonik `Z`, `γ`, `β` veya Wilson katsayısı **hesaplanmadı**; benchmark katsayısı
(`12`) bir PTUM katsayısı **değildir**.

## Q55 için önerilen araştırma sorusu

**Q55-EXPLICIT-TWO-LOOP-AND-ANOMALOUS-DIMENSION:** `Z_ψ` ve `Z_H` alan renormalizasyonları ile
birlikte aynı `F_d → A1` kanalı iki-ilmek düzeyinde (özellikle `λ_H` içeren) hesaplandığında
`γ_{A1,F_d}` **değişir mi**; ve `C_d`/`Y_d` için kanonik bir şema tanımlandığında bu giriş sayısal
bir PTUM katsayısına dönüşebilir mi? **İki-ilmek hesabına ancak Q53'ün bir-ilmek katsayısı
bağımsız olarak doğrulandıktan sonra geçilmelidir — Q54 bunu yaptı.**
