# Provenans ve Değişmezler (Q50) — Bilimsel Hesaptan Ayrı Rapor

Kaynak: `Q50_PROVENANCE.json`, `Q50_INVARIANTS.json`.

> Bu belge **yalnızca depo düzeyi doğrulama** içerir. Hiçbir fiziksel iddia bu belgeye dayandırılmaz;
> bilimsel hesap `RAPOR.md` ve yedi teknik belgede ayrıca raporlanmıştır.

---

## 1. Araştırma sorusu

Q50'nin dayandığı tüm önceki kanıtlar (Q49 commit'i, altı manifest, üç donmuş hash, beş paket) hâlâ
geçerli mi; Q50 bunların hiçbirini değiştirdi mi?

## 2. Kullanılan kaynaklar

| Kontrol | Beklenen | Gözlenen |
|---|---|---|
| Q49 commit | `00d3a4f` | `00d3a4f` ✓ |
| Q49 ebeveyn | `cecf650` | `cecf650` ✓ |
| Q49 değişiklik kapsamı | A=27 / M=0 / D=0 | A=27 / M=0 / D=0 ✓ |
| Q49 kararı | `SYMBOLIC_STRUCTURE_ONLY` | aynı ✓ |
| Q49 → Q48 kararı dokunulmamış | `q48_verdict_updated = false` | `false` ✓ |
| Q48 kararı | `RENORMALIZATION_INCOMPLETE` | aynı ✓ |
| Q48 → Q47 kararı dokunulmamış | `q47_verdict_changed = false` | `false` ✓ |
| Q49 değişmezleri (kapılar, Stage-5, P01, S1) | dondurulmuş | dondurulmuş ✓ |

## 3. Matematiksel yöntem

Altı manifest satır satır yeniden hash'lenir (`sha256`); her manifestin **girdi sayısı** ve
**uyuşmazlık sayısı** ayrı ayrı raporlanır (JSON biçimli O4.5 manifesti ayrı işlenir). Paketler için
`git status --porcelain` boş olmalıdır.

## 4. Operatör bazının sonucu

*Bu belge için:* operatör bazısı hakkında iddia **yoktur**; aşağıdaki tablo yalnızca depo
durumunu (manifest/hash) kaydeder. Operatör bazısının sonucu `TAM_BOSONIK_OPERATOR_BAZI.md`
ve `RAPOR.md` §4'tedir.

| Paket | Manifest | Girdi | Uyuşmazlık |
|---|---|---|---|
| O4.5 | `SHA256_MANIFEST_O45.json` | **34** | 0 |
| O4.6 | `O46_SHA256_MANIFEST.txt` | **19** | 0 |
| O4.7 | `O47_SHA256_MANIFEST.txt` | **26** | 0 |
| Q47 | `Q47_SHA256_MANIFEST.txt` | **19** | 0 |
| Q48 | `Q48_SHA256_MANIFEST.txt` | **24** | 0 |
| Q49 | `Q49_SHA256_MANIFEST.txt` | **26** | 0 |

**Donmuş hash'ler:** `main.tex` `0d326d5e…d887daa` · `ptum_task1_simulation.py` `c957bbe5…74a9` ·
P01 `e384e6f1…375d` — üçü de değişmedi.
**Önceki paketler:** `git status --porcelain` → boş (değişiklik yok).

## 5. Sayısal/cebirsel doğrulama

*Depo düzeyi:* 18/18 kontrol.

- `failing_checks: []` → provenans kararı **TAM DOĞRULANDI**.
- 18 ayrı kontrol yapıldı (commit, ebeveyn, kapsam, iki karar zinciri, altı manifest, üç hash,
  paket dokunulmazlığı, Q49 değişmezleri).

## 6. Fiziksel yorum

Yok — bu belge fiziksel yorum içermez. Fiziksel yorum `RAPOR.md` §6 ve teknik belgelerdedir.

## 7. Sınırlamalar

- Hash doğrulaması **depo bütünlüğünü** gösterir, bilimsel doğruluğu göstermez.
- CI iş durumları bu dosyada tutulmaz (PR düzeyinde raporlanır).

## 8. Karar

Provenans: **TAM DOĞRULANDI**. Q50 hiçbir önceki paketi, hiçbir donmuş hash'i ve hiçbir kararı
değiştirmedi.

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` (provenans zinciri Q50 manifesti ile bir uzar).

---

## Tamamlananlar

- Q49 commit/ebeveyn/kapsam/karar zinciri doğrulandı.
- Altı manifest (34/19/26/19/24/26) satır satır doğrulandı: **0 uyuşmazlık**.
- Üç donmuş hash değişmedi.
- Önceki paketlerde hiçbir dosya değişmedi.
- 11 değişmez karar ve 6 önceki iddia sayısı kayda geçirildi; 14 sembol için **0 sayısal atama**.

## Kalanlar

- Q50 manifesti MD'ler eklendikçe yeniden üretilmelidir.
- CI iş durumları PR düzeyinde raporlanacaktır.

## Bilimsel karar

Provenans TAM DOĞRULANDI; hiçbir karar değişmedi.

## Mühendislik/nümerik olgunluk (%)

Provenans bileşeni %100 (18/18 kontrol); paket geneli %95.0.

## Fiziksel tamamlanma (%)

%0.0.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`.
