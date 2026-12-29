# Q47 — O4.6 / O4.7 Kararlarının Uzlaştırılması ve Nihai Etiket

**Paket:** `validation/v2.7.13_q47_cf_provenance/`
**Makine çıktısı:** `Q47_RECONCILIATION.json`, `Q47_RESEARCH_DECISION.json`
**Önceki kararlar:** O4.6 → `NOT_ADMISSIBLE_IN_CURRENT_MODEL` (M0) · O4.7 → `CONDITIONAL_ON_Cf` (commit `cf8186d`, `2011a29`)
**Nihai etiket (Q47):** **`OPERATOR_NOT_PHYSICALLY_SPECIFIED`**

---

## 1. Üç katmanlı karar yapısı

| Katman | Karar | Durum | Dayanak |
|---|---|---|---|
| **M0** — kanonik skaler sektör | `NOT_ADMISSIBLE_IN_CURRENT_MODEL` | **GEÇERLİ (değişmedi)** | ψ EOM'de derece-0 terim yok; `⟨O_SM⟩` ihmal edilir (`main.tex:719–720`) |
| **M1** — boyut-5 operatör dahil genişletilmiş sektör | `CONDITIONAL_ON_Cf` | **GEÇERLİ (değişmedi)** | `J_ψ = ⟨O_SM⟩/Λ`; `C_f` sabit değil |
| **M2** — parametreleri eksik yazılı etkileşim | hüküm yok | **GEÇERLİ** | yazılı durum budur (F4) |

**Kritik:** O4.6'nın **M0 hükmü değiştirilmedi** (paketi salt-okunur). O4.7'nin etiketi de **değiştirilmedi**, çünkü Q47'de `C_f`/operatör hakkında **yeni katsayı kanıtı ortaya çıkmadı**; yalnızca tanım/eksik-girdi yapısı netleşti.

---

## 2. Nihai etiket ve gerekçe

**`OPERATOR_NOT_PHYSICALLY_SPECIFIED`**

Operatörün **yazılı biçimi** ve mekanizması tam belirlidir:
- gauge-invariant boyut-5 terim, eylemde `−U_Y` olarak var (`main.tex:2294`);
- tam ψ EOM'de `−O_SM/Λ` olarak **açıkça** yazılı (`main.tex:2100–2101`);
- türetme ve metnin ideal-gaz formülü **cebirsel olarak aynı** kaynağı verir (fark `0.0`).

Ancak operatör **fiziksel olarak tanımlanmamıştır**:
1. `C_f` ve `Λ` değerleri yok (`main.tex:2359–2361`, `2827–2830`);
2. `⟨O_SM⟩`'nin renormalize tanımı yok (`1285–1288`, `1337`);
3. boyut-5 operator karışımı hiç tartışılmamış;
4. termal geçmiş / `⟨O_SM⟩(t)` sabit değil (`2449–2450`, `2827–2830`).

Bu dört eksik olmadan `J_ψ` hesaplanamaz → kaynak **tanımlı ama nicelleştirilmemiş**; etkinliği bile bilinmiyor.

### 2.1 Diğer üç etiketin reddi

| Etiket | Karar | Gerekçe |
|---|---|---|
| `SOURCE_ABSENT` | **reddedildi** | `C_f = 0` **kanıtlanmadı**; kaynağın sıfır olduğu varsayılamaz |
| `SOURCE_PRESENT_BUT_UNQUANTIFIED` | **reddedildi (koşullu olarak geçerli)** | F3 senaryosunda doğru etikettir ve "koşullu kaynak mekanizması" ifadesinin karşılığıdır; ancak yazılı durum F4 (etkinlik bile bilinmiyor) olduğu için nihai etiket olarak yetersizdir. `C_f ≠ 0` kanıtlanıp yalnızca `⟨O_SM⟩` belirsiz kalırsa etiket **bu** olur |
| `SOURCE_QUANTIFIABLE` | **reddedildi** | hiçbir katsayı ve beklenti değeri verilmediği için sayı üretilemez |

---

## 3. Durum bazlı etiketler (özet)

| Durum | Etiket |
|---|---|
| F1 (`C_f = 0`) | `SOURCE_ABSENT` |
| F2 (`⟨O_SM⟩ = 0`) | `SOURCE_ABSENT` |
| F3 (`C_f ≠ 0`, `⟨O_SM⟩ ≠ 0`) | `SOURCE_PRESENT_BUT_UNQUANTIFIED` |
| F4 (yazılı durum) | **`OPERATOR_NOT_PHYSICALLY_SPECIFIED`** |

---

## 4. Kararı değiştirecek gelişmeler

| # | Gelişme | Yeni etiket |
|---|---|---|
| W1 | `C_f = 0` gösterilir | `SOURCE_ABSENT` (F1) |
| W2 | `C_f ≠ 0` + `⟨O_SM⟩ = 0` (ilgili devirde) | `SOURCE_ABSENT` (F2) |
| W3 | `C_f`, `Λ`, renormalize `⟨O_SM⟩` verilir | `SOURCE_PRESENT_BUT_UNQUANTIFIED` (F3) |
| W4 | W3 + termal geçmiş + karışım matrisi | `SOURCE_QUANTIFIABLE` |

---

## 5. Araştırma sorusunun cevabı

> **PTUM'un boyut-5 etkileşimi, mevcut fiziksel girdilerle ψ için hesaplanabilir bir kaynak tanımlıyor mu, yoksa yalnızca koşullu bir kaynak mekanizması mı sunuyor?**

**Hesplanabilir bir kaynak tanımlamıyor; yalnızca koşullu bir kaynak mekanizması sunuyor:**

```
J_ψ(t) = ⟨O_SM⟩/Λ
```

Mekanizma türetilmiştir, metnin kendi formülüyle iç tutarlıdır ve işaret/boyut/normalizasyonu denetlenmiştir. Ancak:
- katsayılar (`C_f`, `Λ`) yok → **UV model uzantısı** gerekir;
- `⟨O_SM⟩`'nin renormalize tanımı yok → **kanonik tamamlama** gerekir;
- termal geçmiş yok → **kanonik tamamlama** gerekir.

Bu nedenle **kaynak büyüklüğü tahmini yapılmamıştır** (`magnitude_estimation_attempted = false`).

---

## 6. Eksik girdilerin önem sırası ve sınıflandırması

| Sıra | Girdi | Belirleyicilik | Sınıf |
|---|---|---|---|
| 1 | `C_{u,d,e}` değerleri + flavor yapısı | kaynağın **var/yok** sorusu (`C_f = 0` mı?) | `MODEL_EXTENSION` |
| 2 | `Λ` kesme değeri (UV ölçek) | `J_ψ` ölçeği | `MODEL_EXTENSION` |
| 3 | `O_SM`'in renormalize tanımı (şema, subtraction, karışım) | `⟨O_SM⟩` sonlu/sema-bağımsız mı? | `CANONICAL_COMPLETION` |
| 4 | `⟨O_SM⟩`'nin ilgili durumda hesabı (vakum/termal/kozmolojik) | kaynağın işareti ve büyüklüğü | `CANONICAL_COMPLETION` |
| 5 | termal geçmiş, `T(t)`, `v_H(T)` (EW crossover) | `J_ψ(t)` profili | `CANONICAL_COMPLETION` |
| 6 | `g_ψH` | kaynağı **değiştirmez** (ψ'de çift) | `MODEL_EXTENSION` |

Dağılım: **3 `MODEL_EXTENSION`** (1, 2, 6) + **3 `CANONICAL_COMPLETION`** (3, 4, 5).

**Yorum:** kaynağın *varlığı* UV uzantısına, *tanımı ve zaman profili* kanonik tamamlamaya bağlıdır. İlk adım kanonik tamamlama tarafında atılabilir (sıra 3), çünkü `C_f` gelmeden bile `⟨O_SM⟩`'nin tanımlı olup olmadığı belirlenebilir.

---

## 7. Değişmeyen durum

| Öğe | Durum |
|---|---|
| PR #36 | **OPEN** (birleştirilmedi) |
| PR #37 | **DRAFT** |
| Gate 5 / 6 / 9 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED**; v1.0 donmuş, v1.1 açılmadı |
| O4.5 / O4.6 / O4.7 iddiaları | 45 / 25 / 23 — **değişmedi** |
| S1 | `SUSPENDED_PENDING_PREREQUISITE` — **değişmedi** |

---

## Kapanış bloğu

**Tamamlananlar**
- Üç katman (M0/M1/M2) ayrı tutuldu; O4.6 ve O4.7 kararlarının **değişmediği** kanıtlandı.
- Dört izinli etiketten biri seçildi (`OPERATOR_NOT_PHYSICALLY_SPECIFIED`), diğer üçünün red gerekçesi yazıldı.
- Durum bazlı etiketler (F1–F4), dört karar-değiştirici gelişme ve altı eksik girdinin sıralaması/sınıflandırması verildi.

**Kalanlar**
- Altı eksik girdi (3 model uzantısı + 3 kanonik tamamlama); kaynak büyüklüğü bu nedenle hesaplanamaz.

**Kaynak teriminin durumu**
- Tanım: `J_ψ = ⟨O_SM⟩/Λ` (boyut 3). Durum: **koşullu mekanizma, nicelleştirilmemiş**; yazılı durum F4.

**M0/M1/M2 kararları**
- M0: `NOT_ADMISSIBLE_IN_CURRENT_MODEL` (**değişmedi**) · M1: `CONDITIONAL_ON_Cf` (**değişmedi**) · M2: hüküm yok.
- Q47 nihai etiketi: `OPERATOR_NOT_PHYSICALLY_SPECIFIED`.

**Eksik fiziksel girdiler**
- `C_{u,d,e}` (1), `Λ` (2), renormalize `O_SM` tanımı (3), `⟨O_SM⟩` hesabı (4), termal geçmiş/`v_H(T)` (5), `g_ψH` (6).

**Bir sonraki araştırma sorusu**
- **`Q48-OSM-RENORMALIZED-DEFINITION`** — *`O_SM` bileşik operatörünün renormalize tanımı (şema, subtraction, boyut-5 karışım matrisi) kanonik EFT içinde tamamlanabilir mi; tamamlanırsa `⟨O_SM⟩`'nin işareti ve büyüklüğü hangi termal geçmişte hesaplanabilir hale gelir?*

**Mühendislik/nümerik doğrulama olgunluğu: %93.0** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu veya fiziksel gerçeklik puanı **değildir**.
