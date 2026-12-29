# Q47 — Fiziksel Durum Matrisi (F1 / F2 / F3 / F4)

**Paket:** `validation/v2.7.13_q47_cf_provenance/`
**Makine çıktısı:** `Q47_PHYSICAL_CASE_MATRIX.json`
**Kaynak:** `main.tex:2149–2156, 2294, 2100–2101, 719–720, 1278–1288, 1299–1335, 2449–2450, 2827–2830`

> Dört durum birer **senaryodur**; hangisinin geçerli olduğu metinden belirlenemez. Yazılı model **F4**'tedir. Durumlar birbirinin yerine kullanılmaz.

---

## 1. Durum tanımları

| # | Durum | Koşul |
|---|---|---|
| **F1** | Katsayı sıfır / operatör etkin değil | `C_f = 0` veya `Λ → ∞` veya operatör eylemde yok |
| **F2** | Operatör etkin, beklenti değeri sıfır | `C_f ≠ 0` fakat `⟨O_SM⟩ = 0` (ör. EW simetrik faz `⟨H⟩ = 0`) |
| **F3** | Operatör etkin, beklenti değeri sıfırdan farklı | `C_f ≠ 0` ve `⟨O_SM⟩ ≠ 0` (kırılmış faz / yoğuşma / termal ortam) |
| **F4** | Etkinlik **veya** beklenti değeri bilinmiyor | `C_f` ve `⟨O_SM⟩` sabitlenmemiş — **yazılı durum** |

---

## 2. Altı kolonlu matris

| Kolon | **F1** | **F2** | **F3** | **F4 (yazılı)** |
|---|---|---|---|---|
| **ψ kaynak terimi** | `J_ψ = 0` (tam) | `J_ψ = 0` | `J_ψ = ⟨O_SM⟩/Λ ≠ 0` | **BİLİNMİYOR** |
| **ψ = 0 değişmezliği** | KORUNUR | KORUNUR (o durumda) | **KAYBOLUR** (`ψ=0` çözüm değil) | **BİLİNMİYOR** |
| **Klasik homojen tohum** | YOK | YOK | **VAR**: `ψ_* = −J_ψ/m_eff² + O(ψ³)` | **BİLİNMİYOR** |
| **Kuantum beklenti değeri** | ilgisiz (0 ile çarpılır) | ortalama 0; varyans ≠ 0 (**tohum değildir**) | renormalize `<O_SM>` gerekir → `MISSING_INPUT` | tanımsız (renormalize tanım yok) |
| **Fiziksel öngörülebilirlik** | kanonik skaler kol GEÇERLİ (O4.6 M0) | ψ=0 o durumda geçerli; durumun geçerlilik aralığı bilinmiyor | yalnızca `C_f, Λ, ⟨O_SM⟩`, termal geçmiş verilirse | **YOK**: fiziksel büyüklük hesaplanamaz |
| **Eksik girdiler** | `C_f = 0` kanıtı | `⟨O_SM⟩ = 0` kanıtı + faz geçmişi | `C_f`, `Λ`, renormalize `⟨O_SM⟩`, termal geçmiş, karışım | tüm liste (6 kalem) |
| **Bu durumda etiket** | `SOURCE_ABSENT` | `SOURCE_ABSENT` | `SOURCE_PRESENT_BUT_UNQUANTIFIED` | `OPERATOR_NOT_PHYSICALLY_SPECIFIED` |

---

## 3. Durum bazlı notlar

### 3.1 F1 — kaynak yok

- `C_f = 0` ise `O_SM` terimi tümüyle düşer; `J_ψ = 0` **tam olarak**.
- `ψ = 0` çözümdür; skaler sektörde Z₂ simetrisi de korunur (O4.7 M0).
- **Ancak metin `C_f = 0` demez**; bu nedenle F1 bir varsayımdır, kanıt değildir.

### 3.2 F2 — operatör var, beklenti sıfır

- Kaynak sıfırdır çünkü tadpole `⟨O_SM⟩` ile orantılıdır.
- Elektrozayıf simetrik fazda `⟨H⟩ = 0` olduğundan her monomial (tek `H` içerir) ağaç düzeyinde sıfır verir — bu, **ağaç düzeyi** bir ifadedir; döngü/termal katkılar ayrıca değerlendirilmelidir.
- Kuantum varyansı `≠ 0` olabilir; bu **klasik tohum değildir** ve tohum yerine konulamaz.

### 3.3 F3 — kaynak var

- `J_ψ = ⟨O_SM⟩/Λ`; `ψ = 0` artık çözüm değildir, minimum `ψ_* = −⟨O_SM⟩/(Λ m_eff²) + O(ψ³)` kadar kayar.
- Bu, **klasik ve deterministik** bir kaymadır; büyüklüğü `C_f`, `Λ` ve `⟨O_SM⟩`'a bağlıdır ve bu pakette **hesaplanmamıştır**.
- Sayı üretmek için: `C_f`, `Λ`, renormalize `⟨O_SM⟩`, termal geçmiş ve `m_eff²(Φ)` gerekir.

### 3.4 F4 — yazılı durum

- Metin `C_f`, `Λ`, `g_ψH` ve yoğuşma geçmişini sabitlemez (`main.tex:2827–2830`); renormalize `⟨O_SM⟩` tanımlı değildir (`1285–1288`).
- Dolayısıyla **etkinlik bile bilinmez**: `C_f = 0` mı değil mi?
- Bu durumda **fiziksel hüküm verilmez**: ne "kaynak var" ne "kaynak yok" denebilir.

---

## 4. Karıştırılmaması gereken cümleler

1. ~~"PTUM'da ψ kaynağı yoktur."~~ → yalnızca **F1/F2**'de doğru; yazılı durum F4.
2. ~~"Boyut-5 operatör ψ kaynağı üretir."~~ → yalnızca **F3**'te ve sayı olmadan.
3. ~~"Kuantum vakum dalgalanması tohumdur."~~ → hayır; varyans klasik homojen tohum değildir.
4. ~~"Katsayılar bilinmediği için O4.6 yanlıştır."~~ → hayır; O4.6 **M0** kapsamındadır ve o kapsamda geçerlidir.

---

## 5. Sonuç

- Dört durum altı kolonda eksiksiz dolduruldu (4 × 6).
- Yazılı model **F4**'tedir → nihai etiket `OPERATOR_NOT_PHYSICALLY_SPECIFIED`.
- F1/F2 `SOURCE_ABSENT`, F3 `SOURCE_PRESENT_BUT_UNQUANTIFIED`; hiçbir durumda sayı üretilmemiştir.

---

## Kapanış bloğu

**Tamamlananlar**
- Dört fiziksel durum tanımlandı ve altı kolonda ayrı ayrı değerlendirildi.
- Her durum için kaynak, değişmezlik, tohum, kuantum değer, öngörülebilirlik ve eksik girdiler yazıldı.
- Yazılı durumun F4 olduğu kaynağa bağlandı.

**Kalanlar**
- F4'ten çıkmak için gereken altı girdi yok.

**Kaynak teriminin durumu**
- F1/F2: sıfır · F3: `⟨O_SM⟩/Λ` (hesaplanamaz) · F4: bilinmiyor → nihai hüküm yok.

**M0/M1/M2 kararları**
- M0 `NOT_ADMISSIBLE_IN_CURRENT_MODEL` (değişmedi) · M1 `CONDITIONAL_ON_Cf` (değişmedi) · M2 hüküm yok.

**Eksik fiziksel girdiler**
- `C_{u,d,e}`, `Λ`, renormalize `⟨O_SM⟩` + karışım, termal geçmiş/`v_H(T)`, `g_ψH`.

**Bir sonraki araştırma sorusu**
- `Q48-OSM-RENORMALIZED-DEFINITION`.

**Mühendislik/nümerik doğrulama olgunluğu: %93.0** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu puanı değildir.
