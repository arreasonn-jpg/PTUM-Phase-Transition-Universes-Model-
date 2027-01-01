# O4.6 — Provenance ve Depo Bütünlüğü Denetimi

**Bu dosya bilimsel sonuç içermez.** Yalnızca O4.5 kanıtının (`909f72e`) ve donmuş
girdilerin bozulmadığını denetler. Bilimsel değerlendirmeler `RAPOR_O46_PSI_SEED_ADMISSIBILITY.md`
ve diğer raporlardadır.

**Karar:** `TAM DOGRULANDI` · git erişimi: True · denetim anındaki HEAD:
`909f72e0e2fc…`

`Bu dosya HICBIR fiziksel iddia icermez; yalnizca depo butunlugu ve kaynak kimligi denetimi yapar. Bilimsel sonuclar ayri raporlardadir.`

---

## 1. Kontroller (9)

| Kontrol | Sonuç | Ayrıntı |
|---|---|---|
| `o45_change_scope` | GEÇTİ | {"added": 36, "deleted": 0, "match": true, "modified": 0} |
| `o45_commit_exists` | GEÇTİ | True |
| `o45_manifest_entries` | GEÇTİ | {"expected": 34, "match": true, "observed": 34} |
| `o45_manifest_hashes` | GEÇTİ | {"bad": [], "match": true, "mismatches": 0} |
| `o45_parent_is_a443` | GEÇTİ | {"expected": "a47c49994781ee868eb7697846d84582649a95d9", "match": true, "observed": "a47c49994781ee868eb7697846d84582649a95d9"} |
| `o4_o45_packages_untouched` | GEÇTİ | {"match": true, "unexpected_lines": []} |
| `prereg_hash` | GEÇTİ | {"expected": "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d", "match": true, "observed": "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"} |
| `sim_hash` | GEÇTİ | {"expected": "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9", "match": true, "observed": "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"} |
| `tex_hash` | GEÇTİ | {"expected": "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa", "match": true, "observed": "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"} |

Karar kontrolü (decisive) listesi: `o45_commit_exists`, `o45_parent_is_a443`, `o45_change_scope`, `o45_manifest_entries`, `o45_manifest_hashes`, `o4_o45_packages_untouched`, `tex_hash`, `sim_hash`, `prereg_hash`.
Başarısız: yok.

## 2. Doğrulanan kimlikler

| Öğe | Değer |
|---|---|
| O4.5 commit | `909f72e0e2fc7f1cdade7c190acbfe9fdf13e9ed` |
| Ebeveyni (O4.4.3) | `a47c49994781ee868eb7697846d84582649a95d9` |
| O4.5 değişiklik kapsamı | 36 ekleme / 0 değişiklik / 0 silme |
| O4.5 manifest girdisi | 34 / 34 eşleşti |
| `main.tex` sha256 | `0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa` |
| simülasyon sha256 | `c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9` |
| P01 v1.0 sha256 | `e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d` |

## 3. Değişmezler

O4–O4.5 paketleri salt-okunur: `unexpected_lines` = [].
P01 v1.0 hash değişmedi; P01 başlatılmadı; v1.1 açılmadı. Gate 5/6/9 NOT MET, Gate 8 PARTIAL,
Aşama-5 KAPALI. Hiçbir önceki kanıt dosyası yeniden üretilmedi veya üzerine yazılmadı.

## 4. Yöntem

- `git cat-file -p` ile ebeveyn nesnesi okunur (sığ klonda güvenli).
- `git diff --name-status` ile değişiklik kapsamı sayılır.
- O4.5 manifestindeki her yolun sha256'sı diskte yeniden hesaplanır.
- `git status --porcelain` ile O4–O4.5 paket yollarında beklenmeyen değişiklik aranır.
- **Bu paket kendi manifestini en son yazar**; bu nedenle provenance denetimi kendi paketini
  kapsamaz (kendini hash'leme yanlış uyuşmazlık üretirdi).
