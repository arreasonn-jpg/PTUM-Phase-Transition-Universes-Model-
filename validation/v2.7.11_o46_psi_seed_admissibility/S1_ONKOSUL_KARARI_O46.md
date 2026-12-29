# O4.6 — S1 Önkoşul Kararı

> ## Karar: `NOT_ADMISSIBLE_IN_CURRENT_MODEL`
>
> Kanonik PTUM eyleminde psi'yi sıfırdan çıkaran bir kaynak yoktur; psi = 0 tam klasik dinamiğin değişmez altuzayıdır. S1 yalnızca ek (ve açıkça belirtilmemiş) bir kuantum/klasikleştirme veya açık Z2-kırıcı kaynak varsayımıyla başlatılabilir.
>
> **S1 durumu:** `SUSPENDED_PENDING_PREREQUISITE` — S1 "mevcut modelin doğrulanmış devamı"
> olarak sunulamaz.

İzin verilen kararlar: `READY`, `CONDITIONAL`, `NOT_ADMISSIBLE_IN_CURRENT_MODEL`.

---

## 1. Gerekçe zinciri

| # | Nokta | Tür | Dayanak iddialar |
|---|---|---|---|
| 1 | psi = 0 değişmez altuzay | MATEMATİK | `O46-L04`, `O46-L05`, `O46-L07` |
| 2 | Homojen ve uzaysal denklemde psi-bağımsız kaynak terimi yok | MATEMATİK | `O46-L04`, `O46-L05`, `O46-L06` |
| 3 | Kararsızlık bir yumşaltec; tohum sağlamaz | MATEMATİK | `O46-L20` |
| 4 | Kuantum varyansı klasik homojen tohuma çeviren formalizm modelde tanımlı değil | FORMALİZM | `O46-L15`, `O46-L16`, `O46-L17`, `O46-L18` |
| 5 | Z2-kırıcı kaynak ve termal bias koşullu/belirtilmemiş; kanonik eylemde yok | KAYNAK | `O46-L09`, `O46-L10`, `O46-L11`, `O46-L12`, `O46-L14` |
| 6 | Kontrol kolu bir başlangıç koşuludur, üretim kanıtı değildir | KAPSAM | `O46-L21`, `O46-L22`, `O46-L23` |

Kanıt zinciri (defter kimlikleri): `O46-L04`, `O46-L05`, `O46-L06`, `O46-L07`, `O46-L14`, `O46-L17`, `O46-L20`, `O46-L23`.

## 2. Mekanizma tablosu (13 mekanizma)

| ID | Mekanizma | Etiket (kaynak rolü) | Rol | Modelde bulunuşu |
|---|---|---|---|---|
| `A1` | Homojen psi denkleminde psi=0'da sıfır olmayan kaynak | `NOT_A_SOURCE_MECHANISM` | NONE | `IN_MODEL` |
| `A2` | Phi dinamiği tek başına psi=0 çözümünü terk ettirebilir mi? | `NOT_A_SOURCE_MECHANISM` | NONE | `IN_MODEL` |
| `A3` | psi = psi_dot = 0 başlangıcından klasik deterministik evrim psi != 0 üretebilir mi? | `NOT_A_SOURCE_MECHANISM` | NONE | `IN_MODEL` |
| `B1` | Uzaysal gradyanlar psi=0 arka planında bağımsız kaynak oluşturur mu? | `NOT_A_SOURCE_MECHANISM` | NONE | `IN_MODEL` |
| `B2` | Sıfır başlangıçlı pertürbasyonlar kaynak olmadan gelişebilir mi? | `NOT_A_SOURCE_MECHANISM` | AMPLIFIER | `IN_MODEL` |
| `C1` | <psi> = 0 ile <psi^2> = 0 ifadelerinin ayrılması | `MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED` | NONE | `NOT_IN_MODEL` |
| `C2` | Vakum varyansı klasik homojen tohum ile özdeş mi? | `MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED` | NONE | `NOT_IN_MODEL` |
| `C3` | Kuantum modların büyümesi için gerekli durum/renormalizasyon bilgileri | `MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED` | AMPLIFIER | `PARTIAL_IN_MODEL` |
| `C4` | Varyanstan klasik alan beklentisine / etkin geri tepmeye geçiş formalizmi | `UNRESOLVED` | SOURCE | `NOT_IN_MODEL` |
| `D1` | Potansiyelde psi -> -psi simetrisini kıran terim | `MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED` | SOURCE | `CONDITIONAL_IN_EFT` |
| `D2` | Eylemde lineer psi kaynağı veya Phi'ye bağlı bağımsız kaynak terimi | `REQUIRES_MODEL_EXTENSION` | SOURCE | `NOT_IN_MODEL` |
| `E1` | Termal fermiyon kondensatı kaynaklı lineer terim | `MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED` | SOURCE | `CONDITIONAL_IN_EFT` |
| `E2` | Stokastik gürültü / dissipasyon / parçacık banyosu terimi | `REQUIRES_MODEL_EXTENSION` | SOURCE | `NOT_IN_MODEL` |

**Etiket sayımları:** `MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED` 5, `NOT_A_SOURCE_MECHANISM` 5, `PRESENT_IN_CANONICAL_MODEL` 0, `REQUIRES_MODEL_EXTENSION` 2, `UNRESOLVED` 1

Önemli ayrım: **etiket**, mekanizmanın *kaynak* rolünü sınıflandırır; **`presence`** alanı
mekanizmanın modelde nerede yaşadığını söyler. Örneğin tachyonic kararsızlık (`B2`) modelde
**vardır** (`IN_MODEL`) ama bir **kaynak değildir** (yükselteç).

- Kanonik modelde **kaynak** rolünde bulunan mekanizma sayısı: **0**
- Modelde bulunup rolü yükselteç olan: `B2`
- Model uzantısı gerektiren yollar: `D2`, `E2`
- EFT'de koşullu olarak yazılı olanlar: `D1`, `E1`

## 3. Kararı `CONDITIONAL`'a çevirecek varsayımlar

Bu varsayımlar **mevcut modelde yoktur**; eklenmeleri hâlinde S1 ancak onlara bağlı olarak
başlatılabilir:

- **A-QUANTUM-VARIANCE** — Vakum varyansından renormalize edilmiş bir klasik etkin tohum tanımı (<psi^2>_ren -> psi_eff, homojen geri tepme) açıkça belirtilirse (eksik: renormalizasyon şeması, vakum çıkarma, klasikleştirme/ortalama-alan haritası) — model dışı varsayım (yeni formalizm)
- **B-EXPLICIT-BIAS** — Boyut-5 operatorun renormalize vakum bias'i |eps_bias| ve işareti hesaplanıp sabitlenirse (eksik: Wilson katsayıları C_f, renormalize <O_SM>, termal geçmiş) — eksik model girdisi (koşullu)
- **C-ENVIRONMENTAL** — Stokastik/termal banyo terimi kanonik eyleme eklenip parametreleri sabitlenirse (eksik: gürültü spektrumu, dissipasyon çekirdeği, banyo sıcaklığı) — model uzantısı (yeni araştırma kolu)

## 4. Bu karar NE DEĞİLDİR

- Bu karar 'psi üretilemez' şeklinde bir fiziksel olanaksızlık iddiası Değildir.
- Bu karar kuantum vakum dalgalanmalarının yokluğunu iddia ETMEZ.
- Bu karar S1'i iptal etmez; S1'in önkoşulunun karşılanmadığını kaydeder.
- Bu karar gate durumlarını veya P01'i değiştirmez.

## 5. Kararın sınırları

- Karar **yazılı klasik eylem** ve **mevcut başlangıç koşulları** için geçerlidir.
- Kuantum düzeyi, renormalizasyon, klasikleştirme ve termal/çevresel yollar bu karara **dahil
  edilmemiştir**; bunlar `MISSING_INPUT` olarak sonraki soruya devredilmiştir.
- Hiçbir yeni terim eklenmemiş, hiçbir parametre seçilmemiştir.
- Kapı durumları, Aşama-5 ve P01 sınırları değişmemiştir; PR #36 OPEN, PR #37 DRAFT kalır.

## 6. İlişkili defter iddiaları

Toplam 25 iddia; etiket dağılımı:
`ANALYTICALLY_DERIVED` 5, `CONDITIONALLY_SUPPORTED` 0, `MATHEMATICALLY_PROVEN` 17, `NUMERICALLY_REPRODUCED` 0, `RETRACTED` 0, `UNRESOLVED` 3.
Kararın çekirdeği: `O46-L04`, `O46-L05`, `O46-L06`, `O46-L07`, `O46-L14`, `O46-L17`, `O46-L20`,
`O46-L24`.
