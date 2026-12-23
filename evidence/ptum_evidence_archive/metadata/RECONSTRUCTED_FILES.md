# Yeniden Oluşturulan Dosyalar Kayıt Defteri — `RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT`

- **Kayıt:** Faz 0I (2026-12-23).
- **Kural:** Bağlamdan yeniden yazılmış dosyalar tarihsel orijinal olarak sunulmaz; her biri dosya-içi `STATUS: RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT` işaretiyle işaretlenmiştir.

## İşaretli dosyalar (3)

| Dosya (arşiv yolu = `/home/user/PTUM_AUDIT_OUTPUT/` yolu) | Yeniden-öncesi bilinen hash (Faz0G.3) | İşaret sonrası yeni hash | Not |
|---|---|---|---|
| `PTUM_FAZ0G_LEGACY_EVIDENCE_CLASSIFICATION_v1.0.2.md` | `2d152f8f747096db300e15028b4980d6fc33b3a37019415ed2f76a1655e9ff82` | (arşiv künyesinde: `PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt`) | içeriği ~10:51 kaybından sonra oturum bağlamından birebir yeniden yazıldı |
| `PTUM_FAZ0G_CLASSIFICATION_CHANGELOG_v1.0.2.md` | `2606eaf94bc7b1608151e37072264e9ee07699c9114f17c9bfe797ba439e2182` | (arşiv künyesinde) | aynı |
| `PTUM_FAZ0H_VERSION_LINEAGE_INVESTIGATION_v1.0.md` | `a2d879adc6ad2fa9db1e4c86b1ea563df760c702789e6430283a4c1dbfd9aa9e` | (arşiv künyesinde) | aynı |

## İşaretlenmeyen raporlar (3) — bunlar bu oturumun özgün ürünleridir

| Dosya | Hash (brief ile doğrulandı) |
|---|---|
| `PTUM_FAZ0G_LEGACY_EVIDENCE_CLASSIFICATION_v1.0.3.md` | `403c1d41b8b75d9905d0c5073d2b90867af04eecb2748d3e26d3198ce9714b92` ✓ brief |
| `PTUM_FAZ0G_CLASSIFICATION_CHANGELOG_v1.0.3.md` | `aef997f861d437e19d0e0755ec746580d905fddfe454dd3b8b87a8ef85c261ab` ✓ brief |
| `PTUM_FAZ0H_VERSION_LINEAGE_INVESTIGATION_v1.0.1.md` | `1e32a6b378b3af2161fad89b97af91ea5e5e62e81222a3d436e754097033340c` ✓ brief |

## Bilgi notu

- Yeniden-öncesi hash'ler "eski sürümün özgün hash'i" olarak değil, **Faz0G.3 kayıt değeri** olarak saklanır; byte-eşdeğerlik kanıtlanmamıştır.
- Arşiv kopyaları ile `/home/user/PTUM_AUDIT_OUTPUT/` kopyaları işaretlemeden sonra birebir aynıdır (hash eşitliği çift-kayıt).
