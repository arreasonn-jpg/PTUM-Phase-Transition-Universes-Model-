# Q76 — Bilimsel Karar

Bu dosya **her önemli iddianın kararını** ve kararın ne anlama geldiğini
kaydeder. Sayısal kanıt: `evidence/`. Makine okunur matris:
`evidence/Q76_F3_DECISION_MATRIX.json`.

## Karar sözlüğü

| karar | anlamı |
|---|---|
| `VALIDATED` | bağımsız yöntem ve yeterli kanıtla doğrulandı |
| `CONDITIONALLY_VALIDATED` | açıkça belirtilmiş varsayımlar altında doğrulandı |
| `NUMERICALLY_REPRODUCED` | sayısal olarak yeniden üretildi; fiziksel yorum sınırlı |
| `ANALYTICALLY_DERIVED` | matematiksel türetim tamamlandı |
| `PROVISIONAL` | makul, fakat kapanış kanıtı eksik |
| `NOT_MET` | gerekli koşul karşılanmadı |
| `OPEN` | araştırma gerektiriyor |
| `REJECTED` | önceki iddia geçersiz bulundu |
| `NOT_APPLICABLE` | mekanizma mevcut model kapsamına girmiyor |

> **Hiçbir `PASS` otomatik olarak `VALIDATED` değildir.**

---

## 1. İddia karar matrisi (14 çekirdek iddia)

| ID | iddia | karar |
|---|---|---|
| C-01 | `H² = V/[3M_Pl²(1−X²)]` | **VALIDATED** |
| C-02 | `ε_H = 3X²` | **ANALYTICALLY_DERIVED** |
| C-03 | `ψ = χ/a`, `dψ/dN = (u′−u)/a` | **ANALYTICALLY_DERIVED** |
| C-04 | `(ξ_ψ−1/6)Rψ²` karşıt-terimi | **PARTIAL** |
| C-05 | 6 bağımsız sonlu parça (genel) / 3 (homojen) | **ANALYTICALLY_DERIVED** |
| C-06 | `c_ψ` ailesi, ölçek `1.266515×10²⁴ GeV²` | **NUMERICALLY_REPRODUCED** |
| C-07 | FRC-1'in fiziksel çıpası yok | **OPEN** |
| C-08 | `64.84` ve `8.04` tanıları | **NUMERICALLY_REPRODUCED** |
| C-09 | UV asimptotu `k_c²m_ψ²/(4π²a⁵)` | **VALIDATED** |
| C-10 | taşyonik sınır `k_c(P>0)` | **NUMERICALLY_REPRODUCED** |
| C-11 | süreklilik denklemi (koşan kütleli) | **VALIDATED** |
| C-12 | `sign(Q_Φ) = sign(ΦΦ̇)` | **ANALYTICALLY_DERIVED** |
| C-13 | `⟨ψ²⟩_ren`, `⟨T_μν⟩_ren` HESAPLANAMAZ | **OPEN** |
| C-14 | seviye-2 / seviye-3 geri tepkime | **REJECTED** |

**Karar dağılımı:** VALIDATED 3 · ANALYTICALLY_DERIVED 4 · NUMERICALLY_REPRODUCED 3 · PARTIAL 1 · OPEN 2 · REJECTED 1.

### Dokuz soru, her satır için ayrı yanıtlanmıştır

`Q76_F3_DECISION_MATRIX.json` her iddia için şunları tek tek yanıtlar:
denklem doğru mu · boyutlar doğru mu · bağımsız türetim var mı · nümerik
yakınsama var mı · fiziksel parametre sabitlenmiş mi · renormalizasyon kapanmış
mı · geri tepme tutarlı mı · gözlenebilir bağlantısı mevcut mu · makalede
kullanılabilir mi.

**Kritik olan şudur:** `C-08` (64.84 / 8.04) için "fiziksel parametre
sabitlenmiş mi" = **hayır**, "renormalizasyon kapanmış mı" = **hayır**. Bu iki
`hayır`, sayıların doğru olmasından bağımsızdır ve onları bir fiziksel öngörü
olmaktan çıkarır.

---

## 2. On kapanış katmanı

| # | katman | durum |
|---|---|---|
| 1 | klasik arka plan dinamiği | **MET** |
| 2 | alan denklemlerinin matematiksel tutarlılığı | **MET** |
| 3 | nümerik çözümün yakınsaması | **PARTIAL** |
| 4 | kuantum modlarının hesaplanabilirliği | **MET** |
| 5 | renormalize niceliklerin tanımlanabilirliği | **NOT MET** |
| 6 | geri tepmenin fiziksel hesaplanabilirliği | **NOT MET** |
| 7 | geri tepmenin arka plana tutarlı geri beslenmesi | **OPEN** |
| 8 | kozmolojik gözlenebilirlerin hesaplanabilirliği | **PARTIAL** |
| 9 | gözlemsel veriyle karşılaştırma | **NOT MET** |
| 10 | modelin bağımsız fiziksel öngörü üretmesi | **NOT MET** |

**3 MET, 2 PARTIAL, 4 NOT MET, 1 OPEN.**

Katman 3'ün `PARTIAL` olmasının nedeni nümerik değildir: arka plan ve mod
ODE'leri yakınsar (`evidence/Q76_C2_CONVERGENCE.json`). Yakınsamayan **çıplak
`⟨ψ²⟩`'nin UV kuyruğudur** ve bu bir *fiziksel ıraksamadır*, sayısal bir kusur
değildir.

---

## 3. Fiziksel öngörü zinciri — kırılan halka

```
Lagrangian → alan denklemleri → kuantum durumu → renormalizasyon
      → geri tepme → kozmolojik evrim → gözlenebilir → veri karşılaştırması
```

| halka | durum |
|---|---|
| 1 Lagrangian → alan denklemleri | **KAPALI** |
| 2 alan denklemleri → kuantum durumu | **PARTIAL** (durum bir *seçim*; `Q76_C4`) |
| 3 kuantum durumu → renormalizasyon | **KIRIK** |
| 4 renormalizasyon → geri tepme | **KIRIK** |
| 5 geri tepme → kozmolojik evrim | **KIRIK** |
| 6 evrim → gözlenebilir | **PARTIAL** |
| 7 gözlenebilir → veri | **OPEN** |

**İlk kırık halka 3'tür.** 4, 5 ve 10 numaralı katmanların hepsi aynı tek nedene
bağlıdır: `δm_ψ²`'nin sonlu kısmı için hiçbir fiziksel koşul mevcut değildir.

**Kodda hesaplanabilir olmak, fiziksel olarak öngörülebilir olmak değildir.**

---

## 4. Önceliklendirilmiş engeller

### P0 — kritik fiziksel engeller (3)

| ID | engel | etkilediği iddialar |
|---|---|---|
| **P0-1** | `δm_ψ²`'nin sonlu kısmı için **fiziksel yeniden normalizasyon koşulu yok** (FRC-1) | C-06, C-07, C-08, C-13, C-14 |
| **P0-2** | operatör tabanı **6** bağımsız sonlu parça verir, 4 değil | C-04, C-05, C-13 |
| **P0-3** | `⟨T_μν⟩_ren` hesaplanamaz → öz-tutarlı semiklasik arka plan yok | C-13, C-14 |

### P1 — matematiksel/nümerik engeller (3)

| ID | engel |
|---|---|
| **P1-1** | başlangıç kuantum durumu bir seçimdir; her sonuç ona bağlıdır |
| **P1-2** | adyabatik çıkarım `P(k) ≤ 0` bölgesinde tanımsızdır — tam da şelalenin yaşadığı yer |
| **P1-3** | seviye-1 tanı 64.84 kesmeye bağlıdır; çıplak sayı fiziksel kanıt değildir |

### P2 — dokümantasyon/provenance engelleri (3)

| ID | engel |
|---|---|
| **P2-1** | Q73/Q74 JSON kanıtı anlık görüntü kırpılmasıyla kayboldu (`T0e` artık `false`) |
| **P2-2** | `.gitignore` satır 40 = `*.json`; kanıt bu yüzden izlenmiyor |
| **P2-3** | iki ayrışık el yazması soyu, kanonik olan yok |

---

## 5. Q77 için öneri

**Tek hedef: P0-1** — `ψ` sektörü için **PTUM içinde fiziksel olarak seçilebilir
bir yeniden normalizasyon koşulu** kurmak ve sınamak.

Gerekçe: Q76'daki diğer bütün açık problemler bu tek eksik halkanın
türevidir. Yalnızca dokümantasyon düzelten veya nümeriği tekrar koşturan bir Q77
hiçbir kararı değiştirmez.

Üç somut yol (`evidence/Q76_F5_Q77_PROPOSAL.json`):

| seçenek | yol | risk |
|---|---|---|
| **A (önerilen)** | taşyonik olmayan bir faz (şelale sonrası salınım, `m_eff² > 0`) kurup orada **kutup koşulu** dayatmak, sonra taşyonik faza geri taşımak | taşyonik faz sürekli bağlı olmayabilir; o zaman koşul biçimseldir ve öyle ilan edilmelidir |
| B | `⟨T_μν⟩` üzerine kovaryant Hadamard koşulu (Q62/Q66 hattı) | Hadamard koşulu *durumu* sabitler, sonlu kısmı değil |
| C | bir UV tamamlanması kurup eşleştirme ölçeğinde sonlu parçaları eşleştirmek | bu bir model-inşa kampanyasıdır, denetim değil |

**Q77 kabul ölçütü:** adı konmuş bir fiziksel koşul + operasyonel tanımı +
türetilmiş `c_ψ` + bağımsız sayısal kontrol + neyin konvansiyon olarak kaldığının
açık beyanı.

---

## 6. Neyin kanıtlanmış, neyin kanıtlanmamış olduğu

**Kanıtlanmış (bağımsız):**
klasik arka plan ve alan denklemleri tutarlıdır; `ε_H = 3X²`; `ψ = χ/a`
dönüşümü ve `dψ/dN = (u′−u)/a`; UV asimptotu; süreklilik denklemi; enerji
alışverişinin işareti; bağımsız bir motor Q74'ün iki tanısını 3×10⁻⁵ ve 2×10⁻⁵
bağıl farkla yeniden üretir.

**Kanıtlanmamış ve kanıtlanamaz (mevcut eylemle):**
`⟨ψ²⟩_ren`, `⟨T_μν⟩_ren`, kuantum düzeltmeli arka plan, seviye-2/3 geri tepkime,
herhangi bir yeniden normalize fiziksel öngörü.

**Yanlış bulunmuş:**
"dört koşul yeterli" (→ 6 / 3); Q75'in doğal ölçeği (10 kat hatalı);
Q75'in ıraksama ifadesinin nesnesi ve katsayısı (λ_ψ eksik).
