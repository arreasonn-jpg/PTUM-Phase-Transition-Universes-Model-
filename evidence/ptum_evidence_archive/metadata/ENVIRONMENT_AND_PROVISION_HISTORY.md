# Ortam ve Provizyon Geçmişi — PTUM Kanıt Arşivi (Faz 0G.4/0H.2/0I)

- **Kayıt tarihi:** 2026-12-23 (UTC), Faz 0I başlangıcı (~11:23 UTC).
- **Amaç:** Provizyon kayıplarını ve mevcut ortam durumunu kanıt-zinciriyle belgelemek.

## 1. Bilinen provizyon olayları

| # | Zaman (UTC) | Olay | Kanıt |
|---|---|---|---|
| 1 | 2026-12-23 ~05:14 | Bu oturumun ilk provizyonu: yeni klon (reflog `clone: from …main` + `checkout: arena/1663d800-…`); `/home/user/PTUM_AUDIT_OUTPUT/` ve `/tmp/` boş; `evidence_backup_faz0A_2026-12-22/` YOK (silinmiş) | reflog2 kayıt; batch-1 doğrulaması PASSED (05:34) |
| 2 | 2026-12-23 ~10:51 | **Üçüncü yeniden-provizyon:** `PTUM_AUDIT_OUTPUT/` + `/tmp/` tamamen silindi; yeni klon (reflog `clone` @10:51:30 + `checkout` @10:51:31); HEAD/status/worktree kanıt hash'leri önceki oturumla birebir aynı | reflog; Faz0G.3 başlangıç yeniden-doğrulaması |
| 3 | (2026-12-23 ~11:07–11:23 arası) | **Dördüncü provizyon YOK** — Faz0G.3 raporları ve worktree kanıtları bugün11:23'te yerinde ve hash-eşit | bu envanter (aşağıda §2–3) |

## 2. Faz0I başlangıç envanteri (2026-12-23 11:23–11:28)

- **Repo:** `/home/user/PTUM-Phase-Transition-Universes-Model-`
- **Aktif dal:** `arena/1663d800-ptum-phase-transition-universe`
- **Yerel HEAD:** `55668f07e88dc146673e8d9e011117c0bd94ac4b` (main; branch bundan dallanmış)
- **Uzak dal / PR #36 head:** `13eb089f2946a9405150947c343149a053447550` — **yerel HEAD, uzak dalın ANCESİDİR** (`git merge-base --is-ancestor55668f0713eb089` = EVET; merge-base = `55668f07`). Yerel dal uzakta geride; çalışma sırasında `git fetch` ile `origin/arena/1663d800-…` getirildi (salt-okunur).
- **git status:** **17 satır** (8 M +9 ??) — Faz0G.3 ile aynı kompozisyon; worktree kanıt dosyaları değişmedi.
- **Reflog (yerel):** yalnız2 kayıt (clone + checkout) — bu oturumda yerel HEAD değiştirilmedi.
- **Uzak:** origin main +34 dal (toplam35 ref); tag: **yok**.
- **PR #36:** `state=open`, `merged=false`, `merged_at=null`, `base=main`, `head=arena/1663d800-…@13eb089`.
- **CI:** son başarılı koşu `51133787352` @`13eb089` (2026-12-22T18:16:51Z, `success`); toplam1153 artifact kaydı (ad-düzeyi tarama §RECOVERY).

## 3. Repo dışı dizinler (11:23)

| Dizin | Durum |
|---|---|
| `/home/user/PTUM_AUDIT_OUTPUT/` | **VAR** —6 rapor dosyası, Faz0G.3 hash'leriyle birebir (v1.0.3 üçlüsü brief'teki bilinen hash'lerle eşit: `403c1d41…`, `aef997f8…`, `1e32a6b3…`) |
| `/tmp/` | kanonik indirme dosyaları YOK (önceki provizyonda silinmiş); yalnız platform dosyaları (`arena-workspace/` — bizim kanıtımız değil) |
| `evidence_backup_faz0A_2026-12-22/` | **YOK** (önceki oturumlarda silinmiş; Faz0A-yakalama-kanıtı yalnız batch-1 hash kayıtlarında) |
| `evidence/` (repo içi) | Faz0I'de bu paketle OLUŞTURULDU |

## 4. Git object database durumu (Faz0I)

- Nesne DB: **2261 blob +1319 commit +1919 tree** (tüm35 dal fetch edildikten sonra; `git cat-file --batch-all-objects`).
- **Unreachable (3):** tam olarak brief'in üç tarihsel blob'u:
  1. `e19fa0ea1b84623dc0d9ed395ec68fd41958350c` (plan içeriği)
  2. `04a1ec22bc36a362f835bbd943ba7ca03a1ddd13` (KZ script içeriği)
  3. `5f5de8b4a48b68b1dc87e4f53f8a5065daf2e6c7` (ACCEPTANCE içeriği)
  Üçü de `git cat-file` ile **MEVCUT**; worktree içerikleri `git hash-object` ile üçüyle de **birebir eşit** (§legacy_git_blobs/BLOB_STATUS.md).
- Provizyon sırasında hiçbir worktree kanıt dosyası değiştirilmedi (hash'ler §EVIDENCE_INVENTORY_23.md).

## 5. Provizyon kayıpları — envanter etkisi

| Kayıp | Durum | Etki |
|---|---|---|
| `evidence_backup_faz0A_2026-12-22/` (Faz0E yedeği,23 dosya) | kalıcı silindi (dış süreç) | içerikleri worktree/kanonikten yeniden erişilebilir (arşiv §legacy_evidence); yakalama-anı kanıtı yalnız batch-1 kayıtlarında |
| `/tmp` kanonik indirmeleri (Faz0H.1) | silindi | yeniden indirildi (hash'ler öncekiyle birebir doğrulandı) |
| Faz0G.3 raporları (10:51) | silindi → oturum bağlamından yeniden yazıldı | **RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT** işaretli (§RECONSTRUCTED_FILES.md) |
|8 özgün pre-loss JSON içeriği | **Aramada bulunamadı** (hash'ler korunuyor) | §json/original_preloss/ + §PTUM_EVIDENCE_MISSING_ITEMS_v1.0.md |
| ALL17 manifest özgün içeriği | **Aramada bulunamadı** (kısmi hash `1f9c4364…` biliniyor) | §manifests/ALL17_STATUS.md |

*— son —*
