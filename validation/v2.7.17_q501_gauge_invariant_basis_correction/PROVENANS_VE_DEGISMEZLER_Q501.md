# Provenans ve Değişmezler — Q50.1

**Paket:** `validation/v2.7.17_q501_gauge_invariant_basis_correction/`
**Not:** Provenans ile bilimsel hesap **ayrı** raporlanır. Bu belge yalnızca köken/izlenebilirlik ve
değişmezlerle ilgilidir; bilimsel karar `RAPOR.md` §8'dedir.

---

## 1. Araştırma sorusu

Q50.1'in üzerine kurulduğu commit'ler, manifestler ve dosyalar gerçekten beklenen durumda mı? Q50
paketi hiç değişmedi mi? Kanonik kaynaklar (`main.tex`, `ptum_task1_simulation.py`, P01 prereg) ve
önceki verdict'ler korunuyor mu?

## 2. Kullanılan kaynaklar

| Kaynak | Beklenen | Doğrulama yöntemi |
|---|---|---|
| Q50 head commit | `1a4179c` | `git cat-file -t` / `rev-parse --short` |
| Q50 base commit | `329acaf` | aynı |
| Q50 ebeveyn | `00d3a4f` (Q49) | `merge-base --is-ancestor` |
| Q50 kapsamı | `added 24, modified 0, deleted 0` | `git show --numstat` |
| Q50 manifestleri | 7 dosya, 0 uyuşmazlık | SHA-256 yeniden hesap |
| `main.tex` | donmuş SHA-256 | hash karşılaştırma |
| `ptum_task1_simulation.py` | donmuş SHA-256 | hash karşılaştırma |
| P01 prereg | donmuş SHA-256 | hash karşılaştırma |

## 3. Matematiksel yöntem

1. **Commit zinciri:** `00d3a4f` (Q49) → `329acaf` (Q50) → `1a4179c` (Q50 düzeltmesi). Zincir
   `merge-base --is-ancestor` ile doğrulanır; **HEAD ile eşitlik karşılaştırması yapılmaz**
   (Q50'de bu bir hataydı ve `1a4179c`'de düzeltildi).
2. **Kapsam denetimi:** Q50 commit'lerinin dosya istatistiği `added/modified/deleted` olarak okunur;
   beklenen `(24, 0, 0)` ve `(added 0..)` düzeltme commit'i için ayrı kontrol.
3. **Manifest:** her paket manifestindeki SHA-256 değerleri yeniden hesaplanır; manifest kendi
   hash'ini **içermez**.
4. **Yokluk taraması:** main.tex'te bulunmaması gereken dizgiler (`B^{Iμν}`, `W B` karışımı,
   dual yazımlar, `H†τ^I H`) taranır; hepsinin **0** bulunması gerekir.
5. **Değişmezler:** PR durumu, gate durumları, önceki verdict'ler JSON olarak sabitlenir.

## 4. Sonuçlar

### 4.1 Provenans

| Kontrol | Sonuç |
|---|---|
| Q50 head `1a4179c` mevcut | ✓ |
| Q50 base `329acaf` mevcut | ✓ |
| `00d3a4f` atası mı? | ✓ (`merge-base --is-ancestor`) |
| Q50 kapsamı `(24, 0, 0)` | ✓ |
| 7 manifest, 0 uyuşmazlık | ✓ |
| 3 donmuş hash (`main.tex`, sim, P01) | ✓ |
| Q50 değişmezleri (verdict, gate'ler) | ✓ |

**Provenans durumu: `TAM DOGRULANDI`**, `failing_checks: []` (16 kontrol).

### 4.2 Yokluk taraması (15 kalem)

main.tex'te **bulunmaması gereken** ve 0 kez bulunan dizgiler: `B^{Iμν}` biçiminde `I` indeksli `B`,
`ψ B W` karışımı, `B_{μν}W^{Iμν}`, dual karışım yazımları, `H†τ^I H` üçlüsü, `ψ` için CP tanımı vb.
`absence_all_zero: true`.

### 4.3 Değişmezler

| Değişmez | Değer |
|---|---|
| PR #36 | **OPEN** |
| PR #37 | **DRAFT** (`draft: true`, `state: open`) |
| Gate 5 | NOT MET |
| Gate 6 | NOT MET |
| Gate 8 | PARTIAL |
| Gate 9 | NOT MET |
| Stage-5 | CLOSED |
| P01 | NOT STARTED |
| Q47 | `OPERATOR_NOT_PHYSICALLY_SPECIFIED` |
| Q48 | `RENORMALIZATION_INCOMPLETE` |
| Q49 | `SYMBOLIC_STRUCTURE_ONLY` |
| Q50 | `COMPLETE_BOSONIC_DIM5_BASIS` (`q50_verdict_updated: false`) |
| Q50.1 | `Q50_BASIS_CORRECTED` |
| v1.0 | dondurulmuş (v1.1 açılmayacak) |

### 4.4 Q50 paketinin dokunulmazlığı

Q50 dizinindeki 23 dosyanın manifesti yeniden hesaplandı: **0 uyuşmazlık**. Q50.1 hiçbir Q50 dosyasını
yazmadı, taşımadı veya silmedi. Bu paket yalnızca **yeni** dosyalar ekler.

## 5. Sayısal/cebirsel doğrulama

- Modül manifesti: **13 girdi, 0 uyuşmazlık** (`Q50_1_SHA256_MANIFEST.txt`).
- Q50 manifesti: **23 girdi, 0 uyuşmazlık** (salt-okunur doğrulama).
- Provenans kontrol sayısı: 16, `failing = []`.
- Yokluk kalemi: 15, tümü 0.

> Provenans doğrulaması **kökeni** kanıtlar, bilimsel doğruluğu kanıtlamaz.

## 6. Fiziksel yorum

Provenans ve değişmez denetimi fiziksel bir iddia içermez. Amacı, Q50.1'in düzeltmesinin
**izlenebilir** ve **denetlenebilir** olmasını sağlamaktır: hangi commit'e dayandığı, hangi paketin
okunmadığı/değiştirilmediği ve hangi kararların sabit kaldığı belgelenir.

## 7. Sınırlamalar

1. Kanonik kaynakların **içeriği** denetlenmez; yalnızca hash'leri.
2. PR durumu GitHub API'sinden okunur; yerel kopya ile senkron olduğu varsayılır.
3. Manifestler kendi hash'lerini içermez (tanım gereği); manifesti değiştirmek denetim dışıdır.
4. CI iş durumları ayrı raporlanır (`RAPOR.md` CI tablosu / PR gövdesi).

## 8. Karar

Provenans **`TAM DOGRULANDI`**; 16 kontrol başarılı, Q50 paketi değişmemiş, kanonik kaynaklar
korunmuş, değişmezler sabit. Karar: **`Q50_BASIS_CORRECTED`** (bilimsel karar `RAPOR.md` §8).

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — bir-ilmek ön koşulları için hangi provenans kalemleri
(katsayı dosyaları, `Z` matrisi, `Λ`) **önceden** tanımlanmalıdır?

---

## Tamamlananlar

- Q50 commit zinciri (`00d3a4f` → `329acaf` → `1a4179c`) sabit SHA ile doğrulandı.
- Q50 kapsamı `(24, 0, 0)` olarak teyit edildi; Q50 paketi değişmedi (23/23 manifest).
- 3 kanonik kaynak hash'i ve 15 kalemlik yokluk taraması doğrulandı.
- Tüm önceki verdict'ler ve gate/PR durumları değişmez olarak kaydedildi.

## Kalanlar

- CI iş durumları: PR gövdesinde/CI tablosunda ayrıca raporlanır.
- Kanonik kaynakların içerik denetimi: kapsam dışı (yalnızca hash).

## Bilimsel karar

Provenans tam doğrulandı; değişmezler korundu. Bilimsel karar: **`Q50_BASIS_CORRECTED`**.

## Mühendislik/nümerik olgunluk (%)

**%96.0** (mühendislik/sembolik düzey; fiziksel gerçekleşme değil).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` (ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`,
`Q51X-DIM7-COMPLETION`).
