# Eksik ve Çözümsüz Kanıt Listesi — `PTUM_EVIDENCE_MISSING_ITEMS_v1.0`

- **Kayıt:** Faz 0I, 2026-12-23. Kategoriler: PRESERVED / RECOVERED / RECONSTRUCTED / VERIFIED / PARTIAL / UNRESOLVED / NOT RECORDED / NOT_RECOVERABLE_FROM_SEARCHED_SOURCES.

## A. Kalıcı olarak erişilemeyen (arama sonuçlu)

| # | Öğe | Bilinen kayıt | Durum | Not |
|---|---|---|---|---|
| M1 |8 özgün pre-loss summary JSON **içeriği** |8 tam sha256 (LOCAL manifest) | **NOT_RECOVERABLE_FROM_SEARCHED_SOURCES** (özgün içerik) + HASH_ONLY + REGENERATED_CANONICAL (kanonik, `9ada298d`) + LINEAGE_UNRESOLVED | arama defteri: `metadata/RECOVERY_SEARCH_LOG.md` |
| M2 | ALL17 manifest özgün **içeriği** | kısmi hash `1f9c4364…` | **NOT_RECOVERABLE_FROM_SEARCHED_SOURCES** + HASH_ONLY | `manifests/ALL17_STATUS.md` |
| M3 | Faz0A yedek dizininin **yakalama-anı kanıtı** (dosya-sistemi kopyası) | batch-1 hash kayıtları (23/23) | **NOT_RECOVERABLE_FROM_SEARCHED_SOURCES** (dizin silindi) — içerikler worktree/kanonikten PRESERVED | provizyon kaybı |
| M4 | Silinen `/tmp` kanonik indirme kopyaları (Faz0H.1) | hash'ler raporlarda | yeniden indirildi → **RECOVERED** (hash-birebir doğrulandı) | artık arşivde |

## B. Kanıtlanmış belirsizlikler (kapanmaz — yeni kanıt gelene kadar)

| # | Öğe | Durum | Ayrım |
|---|---|---|---|
| U1 |7 NPZ'in **üretici kod sürümü** (producer lineage) | **UNRESOLVED** / NOT RECORDED (JSON/NPZ'de üretim-alanı yok) | f8/f32 = koşullu uyumsuzluk; kesin dışlama yok |
| U2 | KZ script'in NPZ'leri hangi sürümle ürettiği (producer) | **PARTIAL** (yalnız dolaylı kanıt: schema adı, rapor deliverable, test) | test/source lineage ≠ producer lineage |
| U3 | plan/kz worktree-içerik → git halkası | **PARTIAL** (git-zinciri uçları pinli; WT içerik hiçbir commit'te değil) | içerik-lineage |
| U4 | #2/#4/#13 özgün kökeni | **PARTIALLY_UNKNOWN / LINEAGE_UNRESOLVED** | mevcut içerik `9ada298d`'de pinli ≠ tarihsel köken |
| U5 | ACCEPTANCE/CB ara-commit halkaları | **PARTIAL** (uçlar + diff teyitli; tekil halka taraması yapılmadı) | — |

## C. Eksik sayılmayanlar (kontrol)

-23 legacy kanıt dosyası: **23/23 PRESENT** (§EVIDENCE_INVENTORY_23.md) — eksik yok.
- Üç legacy blob: **3/3 RECOVERED** (DB'de + dışa aktarımda).
- Kanonik JSON8: **8/8 RECOVERED** (kanonik uç; özgün-öncesi değil).
- Rapor zinciri6 dosya: **6/6 mevcut** (3 özgün +3 işaretli-reconstructed).
- Hiçbir eksik öğe "kurtarıldı" olarak etiketlenmemiştir.
