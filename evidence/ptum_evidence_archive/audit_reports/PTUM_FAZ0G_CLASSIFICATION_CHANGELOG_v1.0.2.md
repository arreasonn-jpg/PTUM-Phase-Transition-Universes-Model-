> **STATUS: RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT**
> Bu dosya, ~10:51 (2026-12-23) ortam yeniden-provizyonunda silinen önceki sürümün **oturum bağlamından yeniden yazılmış** kopyasıdır; orijinal tarihsel dosyanın byte-eşdeğeri olduğu KANITLANMAMIŞTIR ve tarihsel orijinal olarak sunulmaz. Yeniden-öncesi bilinen hash: `2606eaf94bc7b1608151e37072264e9ee07699c9114f17c9bfe797ba439e2182` (Faz0G.3 kayıt değeri). İşaret eklendikten sonraki hash arşiv künyesinde kayıtlıdır.

# PTUM Faz 0G — Classification Changelog **v1.0.1 → v1.0.2**

- **Tarih:** 2026-12-23 (UTC).
- **Kapsam:** Yalnız sınıflandırma/terminoloji satırlarının değişimi. Her satır: eski değer → yeni değer → kanıt (kaynak + SHA256). Yeni bilimsel sonuç **yok**.
- **Kısaltmalar:** `GH` = GitHub API GET-only; `WT` = worktree (HEAD `55668f07e88dc146673e8d9e011117c0bd94ac4b`); `CAN` = kanonik ref `13eb089f2946a9405150947c343149a053447550` (2026-12-22T18:16:42Z).

---

## Değişen sınıflandırma satırları

| # | v1.0.1 değeri | v1.0.2 değeri | Kanıt (kaynak + SHA256 / ölçüm) |
|---|---|---|---|
| 1 | plan lineage = **LINEAGE_UNRESOLVED** ("yeni kanıt yoksa") | plan lineage = **VERIFIED (git-içerik zinciri uçları-pinlenmiş)**; worktree-içerik→git halkası ayrı not edildi | GH `contents?ref=` : `6ef96322`→`0327724409824e09…`, `fd64e604`→`03277244…`, `d5362e10`→`6784a5869bbf1f41…`, `9723bb9f`/`5cb5856d`/`13eb089`→`2b734ee073bfbd9e489d6672868b9ae154f38a43851edb8b0a71fd0b8833a0d1` (CAN tam indirme) |
| 2 | kz lineage = **LINEAGE_UNRESOLVED** | kz lineage = **PARTIAL** (git-zinciri VERIFIED `6ef96322…13eb089`; worktree `b6b57572…` hiçbir commit'te yok → geçiş-alkalı UNRESOLVED) | GH: `6ef96322`/`fd64e604`→`2736d37227bf3845…`, `d5362e10`/`9723bb9f`/`5cb5856d`→`67cc59bb13a23dde4ce233e9e25c84f79ea39a664afe627747f7a079dfc6cea3`; WT `b6b57572343732e987983e0ac55b37ce994c88de2dc76b16bcdd48603c65f019` |
| 3 | test_kz lineage için sabit satır yoktu ("canonical=967a928c" kaydı vardı) | test_kz lineage = **PARTIAL (her iki geçiş pinlendi)**: WT=`6ef96322…9723bb9f` içeriği → `a14464e4`'te `e47fc4da08b8` → `9ada298d`'e `a37895fa2592` → `13eb089` | GH blob sha1 ölçümü (4+3+6 uç); içerik sha256: WT/eski `5883cb65d66cf0e6c3a56f3f8ca77720e603dc244f370f714440bbfbc44ffc0c`, CAN `29053782bbe9f47406d2106ff6a2467f4b543bebc708358c7cc03542c7bf83e5` |
| 4 | NPZ üretici-sürümü: belirsiz (genel ifade) | NPZ üretici-sürümü: **NOT RECORDED + kanonik-kod hariç (negatif kanıt eklendi)**: mevcut7 NPZ'de `psi_history=<f8`; kanonik kz `13eb089`'da `np.float32` (f4) yazar → kanonik sürüm bu dosyaları üretemez; kesin sürüm bilinmez | WT NPZ header okuması (pure-python, bu oturum): `psi_history` shape `(81,N,N,N)` dtype `<f8`,16 array; CAN kz diff hunk-2: `dtype=float`→`np.float32` (CAN `67cc59bb…cea3`) |
| 5 | KZ raporu canonical durumu: "kanonikte bulundu, yedek2 byte-equal" (bulunuş-ötesi tam kanıt yoktu) | KZ raporu: **byte-equal VERIFIED iki uç + manifest satırı üçlü doğrulama** | GH `contents?ref=13eb089` → `358c899ddf13bd324e7a6e41722c68e5a3adc613d0d71e56d70e0556f6c55f59` = WT aynı; CAN manifest satırı aynı hash |
| 6 | FINAL_SUMMARY canonical durumu: (v1.0.1'de MATCH setine dahil edilip edilmediği net değildi) | FINAL_SUMMARY: **MATCH (byte-equal) —17/23 setinin17. elemanı** | GH `contents?ref=13eb089` → `b4d2468aa2830f69da05248f30f6bad97e6a9485db9e3a69399913f09b804f6c` = WT; `diff` = **0 satır** |
| 7 | ACCEPTANCE-canonical hash kaydı: **`5beef500…`** (önceki faz raporu) | DÜZELTME: ACCEPTANCE@`13eb089` = **`290a5afe94d3af7e22abc6e621ae924f895aaaba00bbd413458b93644236d1b0`** (blob `7c623b81a076cd68dcdc75d30791f779221c3e59`,270.022 B); önceki kayıt hatalı (muhtemelen yedek3'un kendi hash'iyle karıştırıldı) | GH `contents` `.sha` alanı = yerel `git hash-object` aynı (indirme bütünlüğü); `diff` WT↔CAN = **21 satır** (önceki fazın21'iyle tutarlı → içerik kaydı doğru, hash kaydı hatalı) |
| 8 | test-canonical hash kaydı: **`967a928c…`** (önceki faz raporu) | DÜZELTME: test@`13eb089` = **`29053782bbe9f47406d2106ff6a2467f4b543bebc708358c7cc03542c7bf83e5`** (blob `a37895fa25927c641c63bb76260902af236508d3`,15.420 B) | GH `contents` `.sha` = yerel blob-sha1 eşit; `diff` WT↔CAN = **92 satır** (önceki fazın92'siyle tutarlı) |
| 9 | LOCAL manifest satır-karşılaştırması: "yapılmıştı" (Faz0F); bu oturumun başında **NOT RECORDED** görülmüştü (sanılan kanıt kaybı) | **YAPILDI (sonuçlu):** LOCAL manifest = worktree `reports/SHA256SUMS_2026-12-18.txt` (29 satır, `f1132881623e18cdaa3f5921a77e0bed61823c988c6b4bd41343bb4b873e3885`) — **içerik worktree'de duruyor, kaybolmadı**; kanonik `reports/SHA256SUMS_2026-12-18.txt` (213 hash satırı, `138567ea…159`) ile karşılaştırma: **13/29 satır birebir aynı;10 satır farklı-hash** (plan `d22e82f7`↔`2b734ee0`;8 JSON pre-loss↔yeniden-üretim; `PTUM_INTEGRATED_LAYER_AUDIT` `73e82a95`↔`881ddd31`); **6 satır kanonikte yok** (`main.tex`, `requirements-ci.txt`, `ptum_gate5_consistency_audit.py`, `tests/test_ptum_gate5_consistency_audit.py`, `ptum_gate5_kz_stage1.py`, `tests/test_ptum_gate5_kz_stage1.py`) | Kaynak: WT `sha256sum` + GH `contents?ref=13eb089` + satır-bağımlılaştırma (bu oturum) |
| 10 | Worktree hash kayıtları:16-hane önekler | **Tam64-hane SHA256'lar** bu oturumda sabitlendi (§5 defteri) | `sha256sum` (WT, bu oturum) |
| 11 | JSON "kanonik-bulunuşu ≠ yedekte-bulunuşu" (Faz0G.1 ifadesi) | Aynen korundu; ek açıklama: yedek-kopyalar batch-1'de kanonik-manifest-hash'leriyle **birebir** çıktı, sonra yedek silindi → byte-eşitlik kaydı batch-1 çıktısında | Batch-1 (05:34)8 JSON hash çıktısı = CAN manifest satırları (yukarıdaki tam hash listesi) |
| 12 | #2/#4/#13 durumları | **Aynen korundu** (PARTIALLY_UNKNOWN / LINEAGE_UNRESOLVED); ek kanıt: mevcut-içerik ucu `9ada298d`'de pinlendi, özgün köken sorusu kapanmadı | §3, v1.0.2 raporu + bu changelog satır13 |
| 13 | (yeni satır)8 JSON lineage: "üretim commiti bilinmiyor" (tek-düz) | **PARTIAL:** mevcut içerik `9ada298d`'de eklendi/kanonikle sabit; özgün (pre-loss) içerik kayıp (yalnız LOCAL-manifest hash'leri `ebb47610…` ailesi); #2/#4/#13 historical-origin **PARTIALLY_UNKNOWN korunur** | GH `contents?ref=9ada298d` → `db7a57c16e3fef13…`/`4c421b5e31a6f0be…`/`9477f19080fa8c76…` = kanonik; `ref=c52c686d` → dosya YOK; LOCAL satırları: WT `reports/SHA256SUMS_2026-12-18.txt` (`f1132881623e18cd…`) |
| 14 | (yeni satır) Kanonik manifest yolu/satır sayısı belirsizdi | `reports/SHA256SUMS_2026-12-18.txt` (ref `13eb089`),220 satır =3 yorum + **213 hash satırı**, `138567ea…159`; PRE_LOSS kanıt dosyası `reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt` kanonikte MEVCUT ve hash'i binding ile birebir: `8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318` (157 satır,16.661 B) | GH `contents?ref=13eb089` (bu oturum) |

## Değişmeyenler (beyan)

- Content object identification: **23/23 RESOLVED** — değişmedi.
- Canonical identity: **17/23 MATCH** — değişmedi (içindekiler yeniden doğrulandı; FINAL'ın MATCH olduğu gerekçelendirildi).
- Yeni bilimsel sonuç/kanıt iddiası: **yok**. Yeni hesaplama: **yok**. Stage-2/3 hüküm: **yok**.
- Binding'ler (erratum `0.9779`, manifest koşulu, Faz0A koruma, PR #36 merge-yasağı, Gate/Stage durumları): **dokunulmadı**.

## Ortam olayları (bu changelog'un bağlamı)

| Olay | Zaman (UTC) | Kanıt |
|---|---|---|
| Ortam yeniden-provizyon (tek pack, eski objeler yok, yedek/kanonik dizinler yok) | 2026-12-23 05:14 | `git reflog`: clone+checkout tek kayıt; `fsck` unreachable=0 |
| Batch-1 başlangıç doğrulaması PASSED (23/23 hash + kanonik commit + PR) | 2026-12-23 05:34 | Batch-1 çıktısı |
| `evidence_backup_faz0A_2026-12-22/` **silindi** (dış süreç) | ~05:35–05:47 arası | Batch-1'de okunabiliyordu (hash çıktıları); sonrasında `ls/find` = yok; bu oturumda silme komutu çalıştırılmadı |
| `numpy` modülü yok (yeni ortam) | bu oturum | `ModuleNotFoundError` → NPZ header'ları pure-python (`zipfile`+`struct`+`ast`) okundu |

*— Changelog v1.0.2 sonu —*
