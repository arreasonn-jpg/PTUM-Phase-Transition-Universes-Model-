# Provenans ve Değişmezler — Q51

**Paket:** `validation/v2.7.18_q51_combined_dim5_basis_prerequisites/`
**Not:** Provenans ile bilimsel hesap **ayrı** raporlanır; bu belge yalnızca köken/izlenebilirlik ve
değişmezlerle ilgilidir.

---

## 1. Araştırma sorusu

Q51'in dayandığı commit'ler, manifestler ve dosyalar beklenen durumda mı? Önceki sekiz paket gerçekten
değişmedi mi? Kanonik kaynaklar (`main.tex`, `ptum_task1_simulation.py`, P01 prereg) ve önceki
kararlar korunuyor mu?

## 2. Kullanılan kaynaklar

| Kaynak | Beklenen | Doğrulama |
|---|---|---|
| Q50.1 head | `515ba28` | `rev-parse --short` + `merge-base --is-ancestor` |
| Q50 head / base | `1a4179c` / `329acaf` | aynı |
| Q49 commit | `00d3a4f` | aynı |
| Q50.1 değişiklik kapsamı | `(22, 0, 0)` | `git show --name-status` |
| Q50 değişiklik kapsamı | `(24, 0, 0)` | aynı |
| 8 paket manifesti | 34/19/26/19/24/26/23/21 | SHA-256 yeniden hesap |
| `main.tex` | `0d326d5e…b887daa` | hash |
| `ptum_task1_simulation.py` | `c957bbe5…974a9` | hash |
| P01 prereg | `e384e6f1…5f375d` | hash |

## 3. Matematiksel yöntem

1. **Commit zinciri:** `00d3a4f` → `329acaf` → `1a4179c` → `515ba28`; sabit SHA'ya çapalanır,
   **HEAD ile eşitlik karşılaştırması yapılmaz**.
2. **Kapsam denetimi:** `git show --name-status` ile `A/M/D` sayıları beklenenle karşılaştırılır.
3. **Manifest:** her paketin SHA-256 değerleri yeniden hesaplanır; manifest kendi hash'ini içermez.
4. **Yokluk taraması:** `main.tex`'te bulunmaması gereken 14 dizgi taranır (anormal boyut, evanescent,
   NDR, gauge-fixing, `Z_{ij}`, karışım matrisi, …).
5. **Değişmezler:** PR/gate/karar durumları JSON olarak sabitlenir.

## 4. Sonuçlar

### 4.1 Provenans

| Kontrol | Sonuç |
|---|---|
| Q50.1 head `515ba28` mevcut ve ata | ✓ |
| Q50 `1a4179c` / `329acaf` mevcut ve ata | ✓ |
| Q49 `00d3a4f` mevcut ve ata | ✓ |
| Q50.1 ebeveyni = Q50 düzeltmesi (`1a4179c`) | ✓ |
| Q50.1 kapsamı `(22, 0, 0)` | ✓ |
| Q50 kapsamı `(24, 0, 0)` | ✓ |
| 8 manifest, 0 uyuşmazlık | ✓ |
| 3 kanonik hash | ✓ |

**Provenans: `TAM DOGRULANDI`**, `failing_checks: []` (20 kontrol).

### 4.2 Çapalar ve yokluk

- **25 çapa** (`Q51-S01…S25`), `all_tokens_ok: true`.
- **14 kalem yokluk taraması**, hepsi **0** → `absence_all_zero: true`.
- **Sema sözcüğü** (MS-bar, `d=4−ε`) 320/338/5532/5543/5857'de **vardır**, ama yalnızca skaler
  etkin potansiyel / ısı çekirdeği bağlamında; bu, `scheme_vocabulary` bloğunda kapsamıyla kayıtlıdır.

### 4.3 Değişmezler

| Değişmez | Değer |
|---|---|
| PR #36 | **OPEN** |
| PR #37 | **DRAFT** |
| Gate 5 / 6 / 9 | NOT MET |
| Gate 8 | PARTIAL |
| Stage-5 | CLOSED |
| P01 | NOT STARTED (v1.1 açılmadı) |
| S1 | `SUSPENDED_PENDING_PREREQUISITE` |
| Q47 | `OPERATOR_NOT_PHYSICALLY_SPECIFIED` (değişmedi) |
| Q48 | `RENORMALIZATION_INCOMPLETE` (değişmedi) |
| Q49 | `SYMBOLIC_STRUCTURE_ONLY` (değişmedi) |
| Q50 | `COMPLETE_BOSONIC_DIM5_BASIS` (değişmedi) |
| Q50.1 | `Q50_BASIS_CORRECTED` (değişmedi) |
| Q51 | `COMBINED_BASIS_PARTIAL` |
| Sayısal atama | **0** |
| Birleşmiş baz ilanı | **yok** |

### 4.4 Önceki paketlerin dokunulmazlığı

Sekiz paketin tamamı (`o45`…`q501`) manifest ile yeniden doğrulandı: **0 uyuşmazlık**.
`git status --porcelain` bu dizinler için **boş**.

## 5. Doğrulama

- Modül manifesti: **19 girdi, 0 uyuşmazlık** (paket dosyaları + test modülü).
- Önceki 8 manifest: 0 uyuşmazlık.
- Provenans kontrolü: 20, `failing = []`.
- Yokluk: 14 kalem, hepsi 0.

> Provenans doğrulaması **kökeni** kanıtlar, bilimsel doğruluğu kanıtlamaz.

## 6. Fiziksel yorum

Provenans ve değişmez denetimi fiziksel iddia içermez. Amacı, Q51'in bulgularının (özellikle Q50.1'in
gerekçesinin düzeltilmesi) hangi commit'lere dayandığını ve **hangi kararların sabit kaldığını**
denetlenebilir kılmaktır.

## 7. Sınırlamalar

1. Kanonik kaynakların **içeriği** değil yalnızca hash'i denetlenir.
2. PR durumu GitHub API'sinden okunur.
3. Manifest kendi hash'ini içermez (tanım gereği).
4. CI iş durumları ayrı raporlanır (PR gövdesi).

## 8. Karar

Provenans **`TAM DOGRULANDI`**; değişmezler korunmuş; önceki 8 paket değişmemiş. Bilimsel karar
`RAPOR.md` §8'dedir: **`COMBINED_BASIS_PARTIAL`**.

## 9. Sonraki araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` — biçimsel kanıt için hangi yeni provenans kalemleri (sembolik `Z`
matrisi, evanescent tabanı, `γ_5` şeması) önceden tanımlanmalıdır?

---

## Tamamlananlar

- Commit zinciri sabit SHA'lar ile doğrulandı; kapsamlar `(22,0,0)` ve `(24,0,0)` teyit edildi.
- Sekiz paketin manifesti yeniden hesaplandı: 0 uyuşmazlık.
- 3 kanonik hash ve 25 çapa doğrulandı; 14 kalemlik yokluk taraması hepsi 0.
- Tüm önceki kararlar ve gate/PR durumları değişmez olarak kaydedildi.

## Kalanlar

- CI iş durumları (PR gövdesinde).
- Kanonik kaynakların içerik denetimi (kapsam dışı).

## Bilimsel karar

Provenans tam doğrulandı, değişmezler korundu. Bilimsel karar: **`COMBINED_BASIS_PARTIAL`**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** (mühendislik/sembolik düzey).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q52 için önerilen araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` (ertelenen: `Q52-EVANESCENT-BASIS`).
