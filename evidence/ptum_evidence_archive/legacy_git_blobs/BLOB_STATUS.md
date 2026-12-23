# Legacy Git Blob Dışa Aktarım Durumu (Faz 0I)

Üç tarihsel unreachable blob, mevcut Git DB'den dışa aktarıldı ve worktree içerikleriyle **çift doğrulama** yapıldı (blob-ID eşitliği `git hash-object` + içerik sha256 eşitliği).

| Dışa aktarım dosyası | Blob ID (git sha1) | İçerik sha256 | Worktree karşılığı | Worktree sha256 | Eşitlik |
|---|---|---|---|---|---|
| `plan_legacy_e19fa0ea1b84623dc0d9ed395ec68fd41958350c.md` | `e19fa0ea1b84623dc0d9ed395ec68fd41958350c` | `d22e82f77f8f1edaa75e54e8a61792b274272f5eb7faae7b9f405ad90c19de3c` | `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` | aynı | **VERIFIED** |
| `kz_legacy_04a1ec22bc36a362f835bbd943ba7ca03a1ddd13.py` | `04a1ec22bc36a362f835bbd943ba7ca03a1ddd13` | `b6b57572343732e987983e0ac55b37ce994c88de2dc76b16bcdd48603c65f019` | `ptum_gate5_kz_stage1.py` | aynı | **VERIFIED** |
| `acceptance_legacy_5f5de8b4a48b68b1dc87e4f53f8a5065daf2e6c7.md` | `5f5de8b4a48b68b1dc87e4f53f8a5065daf2e6c7` | `56be3754839d75b93eeaab5c8b69aafc80f2af9fadc046d63ec35cba84010a8b` | `PTUM_10_OF_10_ACCEPTANCE.md` | aynı | **VERIFIED** |

**Durum:** üçü de DB'de **MEVCUT** (`git cat-file -e` ✓); fsck'te unreachable (hiçbir dal ucundan erişilemez — içerik-worktree'de yaşar). Dışa aktarımlar arşivde kalıcıdır.

**Not:** DB'de ayrıca önceki provizyonlardan kalan erişilebilir (fetch'lenmiş35 dal üzerinden) binlerce nesne vardır; üç blob dışında ek "kurtarılabilir legacy" aranmadı (brief kapsamı yalnız bu üçtür).
