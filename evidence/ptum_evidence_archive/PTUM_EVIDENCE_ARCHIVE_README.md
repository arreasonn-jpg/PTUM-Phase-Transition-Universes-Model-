# PTUM Evidence Archive v1.0 — `evidence/ptum_evidence_archive/`

- **Oluşturma:** Faz 0G.4 + 0H.2 + 0I (2026-12-23), PR #36 çalışma dalında kalıcılaştırma paketi.
- **Amaç:** PTUM'un mevcut tüm bilimsel kanıtlarını kayıpsız/kalıcı korumak, tarihsel kökenleri en yüksek kanıt standardıyla belirlemek, sayısal/teknik doğrulama aşamasına güvenilir başlangıç bırakmak.
- **Bu paket YENİ BİLİMSEL KANIT ÜRETMEZ:** simülasyon yok, hesaplama yok, Gate-5 ilerlemesi iddiası yok.

## Dizin yapısı

| Dizin | İçerik |
|---|---|
| `legacy_evidence/` | Faz0E23 kanıt dosyası (özgün ad ve göreli yollarla, birebir kopya) |
| `legacy_git_blobs/` |3 tarihsel unreachable blob'un doğrulanmış dışa aktarımı + durum |
| `npz/` | Mevcut7 Stage-1 NPZ (ikinci kopya; duplicate hash ilişkili) |
| `json/canonical_regenerated_9ada298d/` |8 kanonik summary JSON (yeniden-üretim; özgün DEĞİL) |
| `json/original_preloss/` | Yalnız özgün hash kayıtları + durum defteri (içerik BİLİNÇLİ YOK) |
| `manifests/` | LOCAL (worktree) + kanonik + PRE_LOSS + CLASSES manifestleri; ALL17 durumu |
| `audit_reports/` | Faz0G.2/0G.3/0H.1 rapor zinciri + bu paketin birleşik raporu |
| `lineage/` | Kanıt grafiği |
| `metadata/` | Ortam/parvizyon geçmişi,23-envanter, reconstructed defteri, arama kayıtları, backlog |

## Kök dosyalar (ana teslimler)

- `PTUM_EVIDENCE_ARCHIVE_MANIFEST_v1.0.json` — her dosya için kaynak yolu, SHA256, boyut, tarihsel durum, kanonik karşılık, lineage statüsü + duplicates.
- `PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt` — arşiv bütünlük listesi (kendisi hariç tüm dosyalar; manifest'in hash'i burada).
- `PTUM_EVIDENCE_LINEAGE_MATRIX_v1.0.csv` — kenar-bazlı lineage matrisi (28 kenar).
- `PTUM_EVIDENCE_MISSING_ITEMS_v1.0.md` — eksik/çözümsüz kanıt listesi.
- `PTUM_EVIDENCE_ARCHIVE_README.md` — bu dosya.

## Koruma kuralları (binding)

1. Eski kanıtların üzerine yazılmaz; dosya adları/içerikleri değiştirilmez.
2. Özgün8 pre-loss JSON sentetik yeniden-üretimle sunulmaz (`regenerated` ayrımı).
3. ALL17 özgün kapsamı doğrulanmadan yeniden oluşturulmuş gösterilmez.
4. Yeniden-oluşturulan raporlar `RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT` işaretlidir.
5. Kaynağı bilinmeyen dosya için uydurma commit/tarih/parametre/üretici üretilmez.
6. PR #36 OPEN; Gate5 NOT MET; Stage-5 CLOSED — kanıt bulmak bunları değiştirmez.
7. Her değişiklik hash/kaynak/commit/sonuç olarak kayıt altındadır (manifest + SHA256SUMS + nihai rapor).

## Üretim sırası (öz-dışlama notu)

İçerik dosyaları → `PTUM_EVIDENCE_ARCHIVE_MANIFEST_v1.0.json` (kendi hash'i ve SHA256SUMS hash'i hariç tutulur) → `PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt` (kendi hariç her şeyi kapsar, manifest hash'ini de içerir). Bu nedenle manifest'te SHA256SUMS'e ait satır yoktur; SHA256SUMS manifest'in hash'ini taşır. Nihai toplam dosya sayısı/byte: `sha256sum` listesinin satır sayısı ve arşiv `du` değeri (teslim raporunda kayıtlıdır).
