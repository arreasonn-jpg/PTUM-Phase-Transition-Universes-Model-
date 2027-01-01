# Gauge-Invariance Düzeltmesi — `ψ B W` / `ψ B W̃` Neden Geçersiz?

**Paket:** `validation/v2.7.17_q501_gauge_invariant_basis_correction/`
**İlgili dosya:** `code/ptum_q501_basis_correction.py` · `Q50_1_OPERATOR_SPACE.json` · `Q50_1_NUMERIC_IDENTITIES.json`
**Karar:** **`Q50_BASIS_CORRECTED`**

---

## 1. Araştırma sorusu

`ψ B_{μν}W^{Iμν}` ve duali `ψ B_{μν}W̃^{Iμν}` gerçekten `SU(3)_c × SU(2)_L × U(1)_Y` altında
**singlet** midir? Q50 bu iki yapıyı "rank-2 karışık gauge sektörü" olarak bazda tuttu (D5-B7, D5-B8).
Bu tutum matematiksel olarak savunulabilir mi?

## 2. Kullanılan kaynaklar

- **main.tex 2193** — gauge grubu `SU(3)_c × SU(2)_L × U(1)_Y`, `Q_em = T_3 + Y`.
- **main.tex 2199–2206** — temsiller; `H` = `(1, 2, +1/2)`.
- **main.tex 2210–2212** — `Φ, ψ, χ, Φ_res` gerçek `(1,1,0)` skalerleri (ψ singlet).
- **main.tex 2240–2244** — `G^A_{μν} = ∂_μG^A_ν − ∂_νG^A_μ + g_s f^{ABC}G^B_μG^C_ν`;
  `W^I_{μν} = ∂_μW^I_ν − ∂_νW^I_μ + g ε^{IJK}W^J_μW^K_ν`;
  `B_{μν} = ∂_μB_ν − ∂_νB_μ` — **hiçbir grup indeksi yok**.
- **main.tex 2263–2266** — `−¼G² − ¼W² − ¼B²` kanonik kinetik terimler.
- **Q50** `Q50_OPERATOR_SPACE.json` (D5-B7, D5-B8), `Q50_NUMERIC_IDENTITIES.json` (kontrol 11),
  `Q50_VERDICT.json` — salt-okunur, `329acaf`/`1a4179c`.

## 3. Matematiksel yöntem

### 3.1 Temsil tablosu

| Alan | SU(3)_c | SU(2)_L | U(1)_Y | taşıdığı indeksler | kütle boyutu |
|---|---|---|---|---|---|
| `ψ` | 1 | 1 | 0 | — | 1 |
| `H` | 1 | **2** | +1/2 | `α, β` | 1 |
| `H†` | 1 | **2** | −1/2 | `α, β` | 1 |
| `H†H` | 1 | 1 | 0 | — | 2 |
| `H†τ^I H` | 1 | **3** | 0 | **`I`** | 2 |
| `G^A_{μν}` | **8** | 1 | 0 | **`A`** | 2 |
| `W^I_{μν}` | 1 | **3** | 0 | **`I`** | 2 |
| `B_{μν}` | **1** | **1** | 0 | **—** | 2 |
| `D_μ` | 1 | 1 | 0 | `μ` | 1 |

### 3.2 Kural

Bir yapı fiziksel olarak yazılabilir ancak ve ancak:

1. Her grup indeksi (`A`, `I`, `α`, `β`) o indeksi **taşıyan** bir alana bağlanmışsa;
2. Her grup indeksi **tam iki kez** (bir yukarı, bir aşağı) görünüyorsa;
3. Lorentz indeksleri bir yukarı bir aşağı eşleşiyorsa;
4. Hiperyükler toplamı sıfırsa.

Bu, "gauge dönüşümü altında değişmezlik" ifadesinin bileşen düzeyindeki karşılığıdır ve tamamen
grup temsillerinden türetilir; hiçbir varsayım eklenmez.

### 3.3 Uygulama

`ψ B_{μν}W^{Iμν}` yapısında tek grup indeksi `I` vardır. Kapatılması için `I` taşıyan ikinci bir alan
gerekir: ya başka bir `W^I`, ya `H†τ^I H`, ya da `ψ`'nin kendisi (`(1,1,0)`, taşımaz). `B_{μν}` bir
**singlet** olduğu için `I` taşımaz; `B^{Iμν}` yazımı anlamsızdır. Sonuç: **serbest `I` indeksi kalır**.

## 4. Sonuçlar

| Yapı | boyut | serbest indeks | gauge-invariant | SU(2) singlet | durum |
|---|---|---|---|---|---|
| `ψ B W` (`X1`) | 5 | `[I]` | **HAYIR** | **HAYIR** | **REDDEDİLDİ** |
| `ψ B W̃` (`X2`) | 5 | `[I]` | **HAYIR** | **HAYIR** | **REDDEDİLDİ** |
| `ψ (H†τ^I H) B W` (`D7-1`) | **7** | — | EVET | EVET | dim-7 kaydı |
| `ψ (H†τ^I H) B W̃` (`D7-2`) | **7** | — | EVET | EVET | dim-7 kaydı |
| `ψ G^A G^A` | 5 | — | EVET | EVET | bazda |
| `ψ B B` | 5 | — | EVET | EVET | bazda |

Modülün ürettiği tip hatası metni (`Q50_1_OPERATOR_SPACE.json`, `rejected`):

```
B alani 'I' indeksini TASIMAZ (SU(3)=1, SU(2)=1, Y=0.0); tasidigi indeksler=[]
```

Bu, "değişmezlik kontrolü başarısız" demekten **daha güçlüdür**: ifade iyi-tanımlı bile değildir,
çünkü `I` indeksli bir `B` alanı yoktur.

### 4.1 Q50'nin N11 kontrolü neden geçersiz?

Q50'nin `check_11` (adjoint-invariance) kontrolü `B` alanına **SU(2) adjoint temsili** atfederek
`B^{Iμν}`'yi `I` taşıyan bir nesne gibi işlemiştir. Bu atama temsil tablosuyla çelişir
(`B: (1,1,0)`). Dolayısıyla Q50'nin "rank-2 karışık gauge sektörü geçerlidir" sonucu **geçersiz
gerekçeye** dayanır ve Q50.1'de düzeltilmiştir. Q50 paketi **değiştirilmedi**; düzeltme bu pakette
kayıtlıdır.

### 4.2 Karışık sektörün gerçek yeri

`B` ile `W`'yi tek bir gauge-invariant yapıda birleştirmenin **tek** yolu Higgs üçlüsüdür:
`H†τ^I H` (boyut 2, `I` taşır, `Y=0`). O zaman

```
psi (H^dag tau^I H) B_{mu nu} W^{I mu nu}      -> boyut 1+2+2+2 = 7
```

Boyut 7 olduğu için **dim-5 bazına ait değildir**; Q50.1 onu yalnızca *kaydeder*, numaralandırmaz.

## 5. Sayısal/cebirsel doğrulama

| Kontrol | Yöntem | Sonuç |
|---|---|---|
| N1 temsil-farkında tipleme | 13 geçerli aday + 2 geçersiz | 13 ✓, `X1`/`X2` hata listesi dolu ✓ |
| N2 SU(2) singlet | yalnızca `X1`, `X2` başarısız | ✓ |
| N3 hiperyük | tüm geçerli adaylar `Y=0` | ✓ |
| N11 dim-7 | `D7-1`, `D7-2`: boyut 7, serbest indeks yok | ✓ |
| N8 `∂·J` | sembolik türev, H EOM ile | sapma `0.0` |

> Sembolik doğrulama, ifadelerin **tutarlılığını** gösterir; fiziksel gerçekleşmeyi kanıtlamaz.

## 6. Fiziksel yorum

- Fiziksel olarak `B` ile `W`'yi aynı köşede birleştirmek, elektrozayıf simetri kırılmasından sonra
  `A_μ` ve `Z_μ`'nün karışmasıyla ilgilidir; ancak bu, **foton/Z karışması**dır ve `SU(2)` singleti
  olarak yazılabilmesi için Higgs üçlüsü gerekir (dim-7).
- Q50'nin "karışık dim-5 sektörü" fiziksel olarak **boştur**: 11 elemanlı bazın 2 elemanı
  gerçekte var olmayan yapılardı.
- Kalan 6 gauge operatörü CP-odd (`G G̃`, `W W̃`, `B B̃`) ve CP-even (`G²`, `W²`, `B²`) çiftleri
  hâlindedir; CP(ψ) tanımsız olduğundan CP etiketleri iki koşullu dal altında verilir.

## 7. Sınırlamalar

1. Sonuç **grup temsillerine** dayanır; katsayılar hakkında hiçbir şey söylemez.
2. Dim-7 uzayı tam olarak numaralandırılmadı (yalnızca 2 kayıt).
3. Anormal boyutlar ve karışma nedeniyle operatörlerin ölçek altında karışması incelenmedi.
4. Q50 paketi salt-okunur; Q50 verdict'i sessizce değiştirilmedi — düzeltme ayrı karar olarak kayıtlı.

## 8. Karar

**Geçersiz:** `ψ B W`, `ψ B W̃` (tipte hatalı — `B` `I` taşımaz).
**Baz:** 11 → **9**; karışık dim-5 gauge sektörü **boş**.
**Q50 karşılaştırması:** Q50'nin N11 kontrolü geçersiz gerekçeli olarak işaretlendi; Q50 verdict'i
`COMPLETE_BOSONIC_DIM5_BASIS` kayıtta duruyor, Q50.1 tarafından **ikame edildi**.
**Genel:** `Q50_BASIS_CORRECTED`.

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — dim-7 karışık sektörün bir-ilmek etkisi, düzeltilmiş bazın
karışma matrisiyle birlikte ele alınmasını gerektirir mi? (Ertelenen: `Q51X-DIM7-COMPLETION`.)

---

## Tamamlananlar

- `B`'nin `(1,1,0)` singlet olduğu ve `I` taşımadığı temsil tablosuyla sabitlendi.
- `ψ B W`, `ψ B W̃` tipte hatalı olarak **reddedildi** (tip hatası metniyle birlikte).
- Higgs'li karşılıkların **boyut 7** olduğu hesaplandı ve gauge-invariant oldukları doğrulandı.
- Q50'nin N11 kontrolünün geçersiz gerekçesi belgelendi.

## Kalanlar

- Dim-7 uzayının tam numaralandırılması.
- `H†τ^I H` içeren yapıların ölçek karışması.
- Katsayılar: yok (atama 0).

## Bilimsel karar

`ψ B W` ve `ψ B W̃` **geçersizdir**; karışık dim-5 gauge sektörü **boştur**; baz **9**'dur.
Karar: **`Q50_BASIS_CORRECTED`**.

## Mühendislik/nümerik olgunluk (%)

**%96.0** (yalnızca mühendislik/sembolik doğrulama düzeyi; fiziksel gerçekleşme değil).

## Fiziksel tamamlanma (%)

**%0.0** — katsayı yok, gözlemsel nicelik yok.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`; ertelenen alt soru: `Q51X-DIM7-COMPLETION`.
