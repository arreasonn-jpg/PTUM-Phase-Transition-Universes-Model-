# PTUM Consolidated Evidence Integrity and Lineage Report **v1.0**

- **Paket:** Faz 0G.4 + Faz 0H.2 + Faz 0I — Consolidated Evidence Integrity, Preservation & Lineage Package.
- **Tarih:** 2026-12-23 (UTC). **Kapsam:** kanıt koruma, tarihsel köken, dosya bütünlüğü, sürüm bağlantısı, yeniden üretilebilirlik açıkları; tekil kanonik arşiv; GitHub kalıcılığı.
- **Sınırlar (ihlal YOK):** PR #36 OPEN (merge yok) · Gate 5 NOT MET · Stage-5 CLOSED · yeni simülasyon/lattice/tarama/hesaplama YOK · ham NPZ/JSON değiştirilmedi · eski kanıtların üzerine yazılmadı · uydurma commit/tarih/parametre/üretici YOK · özgün JSON sentetik sunulmadı · ALL17 yeniden-üretim gösterilmedi · her değişiklik hash/kaynak/commit ile kayıtlı.
- **Ortam:** yerel HEAD `55668f07e88dc146673e8d9e011117c0bd94ac4b` (PR head `13eb089`'un atası); durum başlangıçta17 satır; provizyon geçmişi §1.

---

## 1. Ortam ve provizyon geçmişi

- Üç bilinen provizyon olayı (05:14 ilk klon;10:51 rapor-silme;11:23 Faz0I başlangıcında4. olay **YOK**) — tam kayıt: `metadata/ENVIRONMENT_AND_PROVISION_HISTORY.md`.
- Kayıplar envantere dahil edildi: Faz0A yedeği (silindi), /tmp kanonik indirmeleri (silindi→yeniden indirildi), Faz0G.3 raporları (silindi→bağlamdan yeniden yazıldı+işaretlendi),8 özgün JSON (aramada bulunamadı), ALL17 (aramada bulunamadı).
- Git DB:2261 blob/1319 commit/1919 tree; üç tarihsel blob **mevcut** (unreachable); worktree kanıt hash'leri değişmedi.

## 2. Legacy ve canonical workspace durumları

| Workspace | HEAD/ref | Durum |
|---|---|---|
| Yerel worktree (`arena/1663d800-…`) | `55668f07` |23 kanıt dosyası yerinde, hash-doğrulandı; status17 (8M+9??); yerel ref bu çalışmada **değiştirilmedi** |
| Uzak dal / PR #36 head | `13eb089f2946a9405150947c343149a053447550` | open; bu paketin commit'i bu head'in üzerine FF olarak eklenir (§7) |
| Kanonik referans | `13eb089` (2026-12-22T18:16:42Z) | GH GET ile doğrulandı |

**Provizyon-farkı kararı:** yerel dal uzakta geride olduğundan (yerel=temel, uzak=ileri), kanıt-bozulması riski olmadan kalıcılık için **fetch + geçici indeks + commit-tree (parent=`13eb089`) + FF push** yöntemi seçildi — worktree/index/yerel-ref sıfırdan değiştirilmez; eski kanıt üzerine yazılmaz.

## 3.23 dosyalık kanıt envanteri

**23/23 PRESENT + hash-doğrulandı (güncel doğrulanmış sonuç).** Bilinen16 hash birebir;7 yeni kaydedildi; kanonik uçlar: BYTE_EQUAL (FINAL, KZ raporu,7 NPZ), BYTE_DIFFERENT (ACCEPTANCE21, CB11, plan141, kz15, test92, manifest29≠213). Tam tablo: `metadata/EVIDENCE_INVENTORY_23.md`. Kategoriler: hepsi `PRESERVED` (legacy worktree kanıtı); `RECONSTRUCTED` etiketi hiçbirine uygulanmadı.

## 4. Manifest karşılaştırması (D1) ve yedek envanteri (D2) — ayrı

- **D1 (29 girdi):** `29 =13 byte-equal +10 içerik-farklı +6 kanonik-karşılığı-yok` — LOCAL `f1132881…` (29 satır) vs kanonik `138567ea…` (213 hash satırı). Farklı belgeler.
- **D2 (23 dosya):** Faz0E yedek envanteri23/23 kaynak-hedef eşleşme (batch-1 + Faz0I yeniden doğrulama) — **D1 ile aynı kontrol DEĞİL**.
- **PRE_LOSS:** `8c4c6266…` binding birebir (157 satır;8 JSON satırı içermez).

## 5.7 NPZ envanteri

7/7 PRESENT, kimlik üçlü doğrulu (worktree=manifest=ağaç), toplam8.442.056 B; `tau=(81,) f8 [0,20]`, `psi_history=<f8 (81,N,N,N)`, üretim-alanı YOK → **üretici sürüm UNRESOLVED** (f8/f32 koşullu uyumsuzluk: "kanonik script'in doğrudan ve dönüşümsüz çıktı üreticisi olduğu iddiasıyla uyumsuz; dönüşüm yokluğu doğrulanmadıkça kesin dışlama yok"). Arşiv: `legacy_evidence/reports/kz_stage1/` + `npz/` (duplicate).

## 6.8 özgün/canonical JSON durumu

8/8 özgün içerik **NOT_FOUND_IN_SEARCHED_SOURCES** (tüm35 dal geçmişi + tüm DB2261 blob içerik taraması + CI artifact/run kayıtları + worktree + repo-dışı arşivler); **HASH_ONLY** (8 tam sha256 korunuyor); mevcut dosyalar **REGENERATED_CANONICAL** (`9ada298d`, kanonik manifestle8/8 eşitli); tarihsel köken **LINEAGE_UNRESOLVED**. Kesin ifade korundu: *"Sekiz özgün pre-loss JSON içeriği, denetlenen mevcut kaynaklarda yeniden elde edilemedi. Hash kayıtları korunmuştur. Kanonik JSON'lar `9ada298d` sürümünde NPZ verilerinden yeniden oluşturulmuştur. Bu dosyalar özgün JSON'ların byte-eşdeğeri olarak kabul edilemez."* Arşivde `json/original_preloss/` (kayıt) + `json/canonical_regenerated_9ada298d/` (köken-işaretli) ayrımıyla.

## 7. Üç legacy blob durumu

3/3 **RECOVERED**: `e19fa0ea…` (plan), `04a1ec22…` (kz), `5f5de8b4a48b68b1…` (ACCEPTANCE) — DB'de mevcut (unreachable), dışa aktarıldı, `git hash-object` + sha256 çift doğrulama VERIFIED (`legacy_git_blobs/`).

## 8. Plan ve KZ kodu diff değerlendirmesi

- Plan: **141 satır /2 hunk** — kanonik tarafa Stage-2/3 sonuç metni ekler (kapsam dışı, sınıflandırıldı); özgün bias-tasarım sayısal enumerasyonunu (`1.57e-8/2.8e-8/1e-6/1e-4/1e-2 μ³`) çıkarır (kayıt altında).
- KZ: **15 satır /2 hunk /6 ölçüt** — settled değişikliği Stage-1 grid'inde karşılaştırılan değer için etkisiz (kapsam-grenli; genelleme YASAK); dtype değişikliği raporlama katmanında; **üretici sürüm UNKNOWN**.

## 9. Test/source lineage

**VERIFIED — yalnız doğrudan commit bağlantısı kapsamı:** WT `5883cb65` = git içeriği `6ef96322…9723bb9f` (4 uç), geçişler `a14464e4` + `9ada298d`, kuyruk `13eb089` (`29053782`). **NPZ producer lineage kanıtı DEĞİLDİR** (E10).

## 10. NPZ producer lineage

**UNRESOLVED** (doğrudan üretim commit/hash kanıtı yok). KZ script producer = **PARTIAL** (yalnız dolaylı: schema adı, rapor deliverable beyanı, test). Hash ≠ üretim parametresi; manifest ≠ producer commit (kurallar uygulandı).

## 11. Rapor sürümlerinin hash doğrulaması

| Dosya | Durum | Hash |
|---|---|---|
| Classification v1.0.3 | özgün (brief eşleşmesi ✓) | `403c1d41b8b75d9905d0c5073d2b90867af04eecb2748d3e26d3198ce9714b92` |
| Changelog v1.0.3 | özgün (✓) | `aef997f861d437e19d0e0755ec746580d905fddfe454dd3b8b87a8ef85c261ab` |
|0H investigation v1.0.1 | özgün (✓) | `1e32a6b378b3af2161fad89b97af91ea5e5e62e81222a3d436e754097033340c` |
| Classification v1.0.2 | **RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT** (işaretli) | işaret-öncesi `2d152f8f…` → yeni `b7c71e16bb7804df49fefd180f957f72119e40aacf275d43f1bea4256f6dfd9e` |
| Changelog v1.0.2 | RECONSTRUCTED (işaretli) | `2606eaf9…` → yeni `f71bebacf64a93b780b031ab042196c6ffac882a378b552454227c466e687f7c` |
|0H investigation v1.0 | RECONSTRUCTED (işaretli) | `a2d879ad…` → yeni `8e9bc01aa7d90621b9bd4cbeb566b4407b26e1cd5e603d0b21e49496cd1a913b` |

Eski hash'ler sessizce yeniden yazılmadı; yeni hash'ler raporlandı (`metadata/RECONSTRUCTED_FILES.md`).

## 12. Eksik kanıtlar

M1–M4 + U1–U5: `PTUM_EVIDENCE_MISSING_ITEMS_v1.0.md`. Özet:8 özgün JSON içeriği, ALL17 içeriği, Faz0A yakalama-anı kanıtı → NOT_RECOVERABLE_FROM_SEARCHED_SOURCES; üretici-sürüm/köken soruları → UNRESOLVED/PARTIAL (yeni kanıt gelmeden kapanmaz).

## 13. Kurtarılan kanıtlar

-3 legacy blob (RECOVERED + VERIFIED).
- Faz0H.1 `/tmp` kanonik indirmeleri (RECOVERED — yeniden indirme, hash-birebir).
- (İçerik-düzeyinde)23 kanıt dosyası yedeksiz worktree'de PRESERVED — arşivle iki-nokta kopyalandı.

## 14. Yeniden oluşturulan dosyalar

3 Faz0G.3 raporu (işaretli; §11). Hiçbiri tarihsel orijinal olarak sunulmuyor; arşiv + /home/user/PTUM_AUDIT_OUTPUT çift-kopya birebir (cmp OK6/6).

## 15. Kanonik arşiv içeriği

`evidence/ptum_evidence_archive/` — kök teslimler5 ana dosya +8 alt dizin (README §yapı). **Toplam:67 dosya (65 içerik + manifest + SHA256SUMS), ≈18.3 MB** (byte toplamı bu raporun kendisi de içerdiğinden sabitlenmez; kesin değer `du` + `PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt`). Kırılım:23 legacy +3 blob-dışa aktarım +7×2 NPZ +8 kanonik JSON +1 preloss-kayıt +5 manifest-dosyası +7 rapor (6 zincir +1 birleşik) +1 backlog +5 metadata (GIT_IGNORE_NOTE dahil) +2 lineage +5 kök kayıt. `PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt` **66 satır** (kendisi hariç) — `sha256sum -c` **TÜMÜ OK**. JSON dosyalarının `.gitignore:40 (*.json)` nedeniyle `git add -f` ile eklendiği `metadata/GIT_IGNORE_NOTE.md` altında kayıtlıdır.

## 16. Hash ve byte eşleşme sonuçları

- Kaynak→arşiv kopya eşitliği: **41/41 OK,0 FARK** (H6) + rapor çiftleri6/6 cmp OK.
- Kanonik JSON indirme = manifest: **8/8 OK**.
- PRE_LOSS/kanonik manifest indirme = bilinen hash: birebir.
- D1:29=13+10+6; D2:23/23.
- Blob çift-doğrulama:3/3.

## 17. Git commit ve PR bağlantısı

- **Yöntem:** fetch (salt-okunur) → geçici indeks `read-tree FETCH_HEAD` → arşiv dosyaları ekle → `write-tree` → `commit-tree -p13eb089` → `git push origin <sha>:arena/1663d800-…` (fast-forward; worktree/yerel-ref/index'e dokunulmaz).
- **Commit mesajı:** `docs(evidence): preserve legacy evidence and consolidate lineage audit`
- **[POST-COMMIT]** commit sha, PR head güncellemesi ve status: bu raporun2. güncellemesinde doldurulacak (aşağıda §17.1).
- **[POST-COMMIT]** CI sonucu: §17.2.

### §17.1 Commit kaydı
- **Commit1 (arşiv):** `f5640ff7d0733a1c87867935dab26a34524a7443` — parent `13eb089f2946a9405150947c343149a053447550`, mesaj `docs(evidence): preserve legacy evidence and consolidate lineage audit`.
- **Diff kapsamı:** **+56 dosya** (tümü `evidence/ptum_evidence_archive/`), silinen **0**, değiştirilen **0** → mevcut kod/bilimsel/kabul dosyalarına istemsiz değişiklik **YOK** (geçici indeks `read-tree13eb089` + `commit-tree` ile; worktree/yerel-ref/index'e dokunulmadı).
- **Push:** fast-forward `13eb089..f5640ff` → `refs/heads/arena/1663d800-ptum-phase-transition-universe`; **PR #36 head = `f5640ff7d073`**, state **OPEN**, merged=false (updated2026-12-23T11:45:40Z).
- **Yerel durum:** HEAD `55668f07` **değişmedi**; gerçek status18 satır (önceki17 + `?? evidence/`); staged boş; bilimsel dosya hash'leri aynen (QC5–QC7).
- **Commit2 (bu raporun §17 güncellemesi):** `[PUSH SONRASI — aşağıdaki CI kaydından sonra eklenecek; değerler teslim raporunda]`

### §17.2 CI kaydı
- **Koşu `51324218254`** — "PTUM scientific regression tests" (run #1247), head `f5640ff7d073`, **status=completed, conclusion=SUCCESS** (2026-12-23).
- İş dağılımı: **8 success** (python-regression3m27s, latex-build1m42s, twofield-lattice-classical-convergence14m20s, twofield-lattice-classical-smoke20s, adiabatic-band-convergence-audit24s, lattice-uv-cutoff-audit18s, prethreshold-mode-grid-audit25s, detect-bundled-archive16s) + **4 skipped** (scan-convergence, scan-full-grid-convergence, full-waterfall-scan, class-cobaya-archive-audit) + **0 failure**.
- İş-notu: `detect-bundled-archive` — "PTUM.zip is not tracked in this tree; archive inventory job SKIPPED" (arşiv bu pakette `evidence/` altındadır; atlanma başarısızlık değildir).
- `gh pr checks36`: pass/skip, **fail yok**. Test-raporlama binding'i ile uyumlu: **0 failed**, skip'ler ayrı kayıtlı.

## 18. Çözülemeyen bilimsel ve tarihsel sınırlar

1. NPZ/KZ-script **producer sürümü** (UNRESOLVED/PARTIAL) — f8/f32 yalnız koşullu.
2.8 özgün JSON kökeni + içeriği (LINEAGE_UNRESOLVED / NOT_FOUND).
3. ALL17 kapsamı (NOT_FOUND, kısmi hash).
4. plan/kz WT→git halkaları (PARTIAL).
5. #2/#4/#13 tarihsel kökeni (PARTIALLY_UNKNOWN).
6. Stage-2/3/5 kapsamı: bu paket doğrulamaz — Gate5 NOT MET, Stage5 CLOSED korunur.

## 19. Kategorilerin uygulandığı ana sonuçlar

| Sonuç | Kategori |
|---|---|
|23 kanıt dosyası worktree + arşiv | **PRESERVED** |
|3 blob DB'den dışa aktarım | **RECOVERED** |
|3 Faz0G.3 raporu (işaretli) | **RECONSTRUCTED** |
|23/23 +41/41 kopya +8/8 JSON-manifest + PRE_LOSS binding +29=13+10+6 + test zinciri + blob çift-doğrulama | **VERIFIED** |
|plan/kz içerik-lineage, KZ-script producer, ACCEPTANCE/CB, JSON mevcut-içerik lineage, D2 envanter | **PARTIAL** |
|NPZ producer, ALL17, özgün JSON kökeni, #2/#4/#13, WT→git halkaları | **UNRESOLVED** |
|NPZ/JSON üretim-parametreleri, KZ raporu üretim-commiti | **NOT RECORDED** |
|8 özgün JSON içeriği, ALL17 içeriği, Faz0A yakalama-anı | **NOT_RECOVERABLE_FROM_SEARCHED_SOURCES** |

*— Rapor v1.0, bölüm2 (arşiv push + CI SUCCESS sonrası güncellemesi; bölüm1 içeriği korunur) —*
