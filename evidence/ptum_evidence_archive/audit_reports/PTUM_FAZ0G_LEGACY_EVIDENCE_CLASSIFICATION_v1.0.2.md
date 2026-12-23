> **STATUS: RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT**
> Bu dosya, ~10:51 (2026-12-23) ortam yeniden-provizyonunda silinen önceki sürümün **oturum bağlamından yeniden yazılmış** kopyasıdır; orijinal tarihsel dosyanın byte-eşdeğeri olduğu KANITLANMAMIŞTIR ve tarihsel orijinal olarak sunulmaz. Yeniden-öncesi bilinen hash: `2d152f8f747096db300e15028b4980d6fc33b3a37019415ed2f76a1655e9ff82` (Faz0G.3 kayıt değeri). İşaret eklendikten sonraki hash arşiv künyesinde kayıtlıdır.

# PTUM Faz 0G — Legacy Evidence Classification **v1.0.2**

- **Tarih:** 2026-12-23 (UTC), Faz 0G.2 + 0H.1 oturumu.
- **Önceki sürüm:** `…v1.0.1` (Faz 0G.1); bu sürüm yalnız **terminoloji ve sınıflandırma tutarlılığı** getirir.
- **Kapsam sınırı (binding):** Yeni bilimsel sonuç, yeni kanıt iddiası, yeni hesaplama **YOKTUR**. Yalnız dört kavramın ayrımı ve mevcut kanıta göre sınıflandırma güncellenmiştir. Stage-2/3 kapsam-aşan hüküm verilmez.
- **Kanıt bütünlüğü:** Her iddia altında kaynak + SHA256 verilmiştir. Hash'ler bu oturumda doğrudan ölçülmüştür (işaretli istisnalar hariç).

---

## §1 Dört kavramın tanımı ve ayrımı (binding)

| # | Kavram | Tanım | Kapsam |
|---|---|---|---|
| K1 | **Content object identification** | "Bu nesne (dosya) var mı, içeriği nedir, hash'i nedir?" — worktree ve/veya kanonik ref üzerinde fiziksel-varlık sorusu | 23 kanıt dosyası |
| K2 | **Historical content origin** | "Bu içeriğin kaynağı/üretimi tarihsel olarak nerede ve ne zaman?" — üretim anı, üreten commit/ortam | yalnızca tarihsel köken; hash'den türetilmez |
| K3 | **Version lineage** | "İçerik hangi commit/sürüm zincirinde hangi halden hangi hale geçti?" — geçişlerin kanıtlanmış olması | dosya-içerik zaman serisi |
| K4 | **Canonical identity** | "Worktree içeriği kanonik `13eb089` içeriğine byte-equal mi?" — tek soru, iki uç | worktree ↔ `13eb089f2946a9405150947c343149a053447550` |

**Ayrım kuralı:** K1'in çözülmesi K2/K3'ü çözmez; K4'ün "eşit olmaması" K1'i çürütmez; K2'deki "üretici bilinmiyor" K4'e zarar vermez. (Faz 0G.1'den kalıcı.)

---

## §2 Kavram-bazlı durum (v1.0.2)

### K1 — Content object identification: **23/23 RESOLVED** (değişmedi)

Worktree dosyaları bu oturumda yeniden hash-doğrulanmıştır (kaynak: `sha256sum`, repo kökü, HEAD `55668f07e88dc146673e8d9e011117c0bd94ac4b`; dosya mtime'ları 2026-12-23 05:14:53 = provisioning anı, sonrasında değişiklik yok).

| Dosya (worktree) | SHA256 (tam) | Kanonik `13eb089` SHA256 (tam) | K1 |
|---|---|---|---|
| `FINAL_SUMMARY.md` | `b4d2468aa2830f69da05248f30f6bad97e6a9485db9e3a69399913f09b804f6c` | aynı (`gh api contents`) | RESOLVED |
| `PTUM_10_OF_10_ACCEPTANCE.md` | `56be3754839d75b93eeaab5c8b69aafc80f2af9fadc046d63ec35cba84010a8b` | `290a5afe94d3af7e22abc6e621ae924f895aaaba00bbd413458b93644236d1b0` | RESOLVED |
| `PTUM_CLAIM_BOUNDARY.md` | `187f5557776cbd38e73e5884110f832cad214a994a0e6e0a77d67cb061e3c723` | `76bb27c8d4e48ed07c450eada1396c1a8ec5679bce3b64f0dc9d2166e02a7fdb` | RESOLVED |
| `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` | `d22e82f77f8f1edaa75e54e8a61792b274272f5eb7faae7b9f405ad90c19de3c` | `2b734ee073bfbd9e489d6672868b9ae154f38a43851edb8b0a71fd0b8833a0d1` | RESOLVED |
| `ptum_gate5_kz_stage1.py` | `b6b57572343732e987983e0ac55b37ce994c88de2dc76b16bcdd48603c65f019` | `67cc59bb13a23dde4ce233e9e25c84f79ea39a664afe627747f7a079dfc6cea3` | RESOLVED |
| `tests/test_ptum_gate5_kz_stage1.py` | `5883cb65d66cf0e6c3a56f3f8ca77720e603dc244f370f714440bbfbc44ffc0c` | `29053782bbe9f47406d2106ff6a2467f4b543bebc708358c7cc03542c7bf83e5` | RESOLVED |
| `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md` | `358c899ddf13bd324e7a6e41722c68e5a3adc613d0d71e56d70e0556f6c55f59` | aynı (`gh api` + kanonik manifest satırı) | RESOLVED |
| `reports/PTUM_EPSILON_TO_DELTA_V_CONVERSION_CHECK_2026-12-18.md` | `05431001e89fd17641583320a3c830d95b9059e87e0f7a45982b304d4d5a004f` | (kanonikte mevcut; bu oturumda ayrıca karşılaştırılmadı) | RESOLVED |
| `reports/kz_stage1/*.npz` (7 dosya) | aşağıda §2-D | kanonik manifest satırlarıyla **birebir aynı** | RESOLVED |
| `reports/kz_stage1/*.summary.json` (7) + `stage1_pilot_summary.json` | worktree'de **yok** (hiç bulunmadı); kanonik + manifest mevcut | aşağıda §2-D | RESOLVED (kanonik uç) |

NPZ SHA256 (kanonik manifest = worktree, bu oturumda çift uç doğrulandı; kaynak: kanonik manifest `138567ea215fa5ef3a5335dfdc460233c0d609589b520983bc0c57f45d942159` + worktree `sha256sum`):
`quench_start_1p10` `4680c0d3601ca0a0a5f7e11805ffccbd1938b8a36a48dd3657e2a0ba9138e780` ·
`quench_velocity_-0p1` `7d2e10b4402bb91ab8483a1669cb1b234aed5633cb3a20c3a6aa4c84db8e1527` ·
`resolution_N12` `ca9e26d79295c6e8487875868caf5a43172927a89ff38db8b6bf97edd26edf97` ·
`resolution_N16` `3c9ebd5ca721375f969405adfef63f2db637f216ddb10f32d0a4c84bd35f602c` ·
`resolution_N8` `1ac3947b1bc9e7dc5081216a5552873633f80c78b0cd7eef70edcafa78d69170` ·
`seed_12` `d2778375bf4b8c2779762d72d1f86f045e58a9ae945aa874ebc6e2111766154a` ·
`seed_13` `5fff52f5993ef28168bf9437debca1d81dfa23eaf40bfd5030c60cf430ee58f7`.

JSON SHA256 (kanonik manifest; bu oturumda `gh api contents` ile indirilip yeniden hash'lendi, birebir aynı):
`quench_start_1p10.summary.json` `db7a57c16e3fef13930d3ccc0a93f66f45da383ccef7a39945d46167aa8393b2` ·
`quench_velocity_-0p1.summary.json` `e86074f039d13fe60cbc687ed65c49305f6227b53eab7cb9343fef8aa81f6194` ·
`resolution_N12.summary.json` `f6b8d099520901c2885c53cd4d844c1e510c35ed6d4cd58d66ba444622de0c37` ·
`resolution_N16.summary.json` `040463d16f16409ada03b2e94be0a62c352c567c39c77ea8b0a2e9789cdc293e` ·
`resolution_N8.summary.json` `96a16d2bb964db399c02893055a1d6bc9e41f3109ad43634501a4653ee5981a8` ·
`seed_12.summary.json` `4c421b5e31a6f0be62672fdf6a0245e399d1e446505590a80b3a6b80687eba52` ·
`seed_13.summary.json` `9477f19080fa8c76c3f2647a369d7a0ff10dccd7c0b0e6556db3ef7cb0121301` ·
`stage1_pilot_summary.json` `59666657ab77516ef181cc6c2e61c6051efc5b2cb350a20e8a23fb50f8e25652`.

### K2 — Historical content origin: **kısmen belirsiz** (değişmedi; alanlar netleştirildi)

- **Bilinen kökenler:** KZ raporu Stage-1 çalışmasının kendi raporudur (içerik referansları: plan Stage-1,7 test, `reports/kz_stage1/` çıktıları; kaynak: rapor tam metni, worktree, SHA256 `358c899d…55f59`). JSON'lar `regeneration_key` (seed|n|L|φ_i|φ̇_i) ve solver alanları (rtol=1e-07, atol=1e-09, field_history_stride=1) taşırlar (kaynak: kanonik JSON metinleri, §2-D).
- **Bilinmeyen kökenler (kısmen belirsiz, genişletilmez):**
  - **#2** (`resolution_N8.summary.json`): oluştuğu commit bilinmiyor — kanonik manifest satırı üretim anını kanıtlamaz.
  - **#4/#13** (`seed_12/seed_13.summary.json`): hangi commit'te/kod sürümünde üretildiği bilinmiyor. Durum: **LINEAGE_UNRESOLVED / PARTIALLY_UNKNOWN korunur** (v1.0.1'deki ifade aynen geçerli; bu oturum yeni köken kanıtı üretmedi).
  - **7 NPZ + 8 JSON + KZ raporu üreten kod sürümü:** JSON'larda `code_hash/git_commit/commit/producer/script/generated_by/version` anahtarlarının **tamamı yok** (kaynak: kanonik JSON metin anahtarı taraması, bu oturum) → **NOT RECORDED**. NPZ'lerde seed/kod alanı yok (kaynak: pure-python NPZ header okuması, bu oturum:16 array, anahtar listesi mevcut, üretim-alanı yok).
  - **8 JSON'un iki içerik-kuşağı (bu oturumun yeni kanıtı):** yerel `reports/SHA256SUMS_2026-12-18.txt` (= LOCAL manifest, tam SHA256 `f1132881623e18cdaa3f5921a77e0bed61823c988c6b4bd41343bb4b873e3885`,29 satır) **özgün (pre-loss) JSON hash'lerini** korur: `quench_start ebb47610aa21…`, `quench_velocity 1a969bf2c32c…`, `N12 9b79480947e7…`, `N16 d2ba0d8b6758…`, `N8 c2fa25a0c019…`, `seed_12 0e2999a0f9bb…`, `seed_13 4b967a4cfaca…`, `pilot 56e41b616d12…`. **Özgün JSON içerikleri kayıptır** (kanonik `SHA256SUMS_2026-12-18_PRE_LOSS.txt` = `8c4c6266…e318`,157 satır, bu dosyaları içermez). Mevcut kanonik JSON'lar NPZ'den **`9ada298d` commit'inde yeniden üretilmiştir** (commit mesajı "recover the8 lost Stage-1 summary JSONs from NPZ" + bu oturum ölçümü: o commit'te `db7a57c1…`/`4c421b5e…`/`9477f190…` = kanonik; önceki commit `c52c686d`'e dosya yok). → Mevcut-içerik lineage'ı VERIFIED@`9ada298d`; **özgün köken bilinmiyor → #2/#4/#13 PARTIALLY_UNKNOWN değişmez** ("üretildi" hükmü verilmez).

### K3 — Version lineage (v1.0.1 → v1.0.2 **kanıtla güncellendi**)

Kural: "yeni kanıt yoksa LINEAGE_UNRESOLVED". **Faz 0H.1 yeni kanıt üretmiştir** (GitHub API GET-only, her geçiş uçları bu oturumda ölçülmüştür). Durumlar:

| Dosya | v1.0.1 durumu | **v1.0.2 durumu** | Kanıt (geçiş noktaları, gh API GET) |
|---|---|---|---|
| plan | LINEAGE_UNRESOLVED | **VERIFIED (uçlar-pinlenmiş)**; worktree-içerik halkası ayrı not edildi | worktree içeriği `d22e82f7…` git ağaçlarına hiç girmedi (untracked); git-içerik zinciri: `6ef96322`=`0327724409824e09…` → `fd64e604`=`03277244…` → `d5362e10`=`6784a5869bbf1f41…` → `9723bb9f`=`2b734ee073bfbd9e…` → `5cb5856d`=`2b734ee0…` → `13eb089`=`2b734ee073bfbd9e489d…`. Geçişler `d5362e10` ve `9723bb9f`'te pinlendi (komşu commit ölçümü). `9723bb9f…13eb089` arası uçlar eşit; ara commit'ler tek tek çekilmedi (mesaj kayıtları docs/CI/packaging). |
| kz | LINEAGE_UNRESOLVED | **PARTIAL** | git-içerik zinciri: `6ef96322`=`2736d37227bf3845…` → `fd64e604`=`2736d372…` → `d5362e10`=`67cc59bb13a23dde…` → `9723bb9f`=`67cc59bb…` → `5cb5856d`=`67cc59bb…` → `13eb089`=`67cc59bb13a23dde4ce…`. **Unresolved halka:** worktree içeriği `b6b57572…` hiçbir commit'te yok; dosya `6ef96322`'de (içerik zaten değişmiş halde) git'e eklendi → worktree-içerik→git-içerik geçişi kanıtlanamaz. |
| test_kz | (v1.0.1'de ayrı satır yoktu; "test canonical=…" kayıtları vardı) | **PARTIAL (geçişler-pinlenmiş)** | worktree=`5883cb65d66cf0e6…` = git içeriği `6ef96322`/`fd64e604`/`d5362e10`/`9723bb9f` (4 uç, gh, birebir) → **geçiş 1: `a14464e4`** (blob `e47fc4da08b8`) → `d9b52852`/`f7ca891c`/`c52c686d`=`e47fc4da…` → **geçiş 2: `9ada298d`** (blob `a37895fa25927c641c63bb76260902af236508d3`) → `5d18f265`/`03cd8551`/`fcfa2fb6`/`d42073e2`/`5cb5856d`/`13eb089` = `a37895fa…` (sha256 `29053782bbe9f47406d2…`). Zincir eksiksiz pinlendi. |
| 7 NPZ | LINEAGE_UNRESOLVED | **LINEAGE_UNRESOLVED (üretici-sürüm)** | içerik-özdeşliği VERIFIED (manifest+tree) ama üreten kod sürümü NOT RECORDED; kanonik kod hariç tutuldu (§2-C). |
| 8 JSON | LINEAGE_UNRESOLVED | **PARTIAL** | Mevcut içerik ucu: **`9ada298d`'de eklendi** (o commit'te `db7a57c1…`/`4c421b5e…`/`9477f190…` = kanonik; önceki commit `c52c686d`'e dosya yok — bu oturum gh ölçümü) → çıkış-uç VERIFIED; **özgün (pre-loss) içerik kayıp** (yalnız LOCAL-manifest hash'leri: `ebb47610…` ailesi) → özgün-köken UNRESOLVED. #2/#4/#13 historical-origin **PARTIALLY_UNKNOWN korunur** (manifest satırı üretim anını kanıtlamaz; kural: manifest ≠ üretim). |
| KZ raporu / FINAL | LINEAGE_UNRESOLVED | **VERIFIED (byte-equal iki uç)** | worktree = kanonik `13eb089` (bu oturumda gh GET ile hash-eşitliği); içerik değişmedi → geçiş yok. |
| manifest (29 satırlık LOCAL) | LINEAGE_UNRESOLVED | **karşılaştırma VERIFIED (13/29 aynı,10 farklı,6 kanonikte yok); özgün-içerik bağlamı LINEAGE_UNRESOLVED** | LOCAL = worktree `reports/SHA256SUMS_2026-12-18.txt` (`f1132881623e18cd…`); yedek-dizin kopyası silindi ama içerik worktree'de (bkz. §4 olay kaydı düzeltmesi). |

### K4 — Canonical identity: **17/23 MATCH** (değişmedi; bu oturumda yeniden doğrulandı)

- **MATCH (byte-equal,17):** 7 NPZ + 8 JSON + KZ raporu + `FINAL_SUMMARY.md`.
  - NPZ/JSON: worktree(yedek)/kanonik manifest hash eşitliği (kaynak: kanonik manifest `138567ea…`, bu oturum) + kanonik ağaç git-sha eşitliği.
  - KZ raporu: `gh api contents …13eb089` → `358c899d…55f59` = worktree (bu oturum) + manifest satırı aynı.
  - FINAL: `gh api contents …13eb089` → `b4d2468a…04f6c` = worktree; `diff` = **0 satır** (bu oturum).
- **FARKLI (6):** plan (141 satır diff), kz (15), test_kz (92), ACCEPTANCE (21), CB (11), manifest (29 satırlık LOCAL ≠ 213 hash satırlık kanonik — farklı belgeler).

---

## §3 Kısmen-belirsiz ifadelerin korunması (binding)

- **#2:** "`resolution_N8.summary.json` hangi commit'te oluştu bilinmiyor; kanonik manifest satırı yalnız dosyanın `13eb089` ağacında bulunduğunu kanıtlar, üretim anını değil." → **PARTIALLY_UNKNOWN**.
- **#4/#13:** "`seed_12/seed_13.summary.json` hangi commit'te/kod sürümünde üretildiği bilinmiyor." → **LINEAGE_UNRESOLVED / PARTIALLY_UNKNOWN**. Bu oturumda kanonik uçta bulunuş doğrulandı; **köken çözülmedi**. #4/#13 için "üretildi" hükmü **verilmez**; `seed_list`/`regeneration_key` varlığı üretim-öncesi-parametre kanıtıdır, üretim-commiti kanıtı değildir.
- JSON NPZ yolunu gösterir (`raw_output_path`) → **yol göstergesi sürüm kanıtı değildir** (binding).

## §4 Değişiklik kapsamı beyanı

- Bu sürümde **hiçbir dosya değiştirilmedi, hiçbir sonuç üretilmedi**. Yalnız sınıflandırma metni güncellendi.
- Yeni bilimsel iddia: **YOK**. Yeni hesaplama: **YOK**. Stage-2/3 kapsamı: **aşılmadı**.
- **Oturum-içi olay (dış süreçle kanıt-kopyası kaybı; içerik kaybı sınırlı):** `evidence_backup_faz0A_2026-12-22/` dizini, brief başlangıç doğrulamasından (2026-12-23 05:34,23/23 hash OK) sonra ~05:35–05:47 arası **dış bir süreç tarafından silinmiştir** (bu oturumun araçlarıyla hiçbir yazma/silme yoktur; `git reflog` yalnız 05:14 clone+checkout gösterir). **Düzeltme (bu oturumun sonraki bulgusu):** LOCAL manifest'in **içeriği worktree'de duruyor** — `reports/SHA256SUMS_2026-12-18.txt` (29 satır, `f1132881623e18cdaa3f5921a77e0bed61823c988c6b4bd41343bb4b873e3885`) = Faz0A yedeğinin kaynağı → **satır-karşılaştırması YAPILDI** (13/29 aynı,10 farklı,6 kanonikte yok; bkz. changelog satır9). Silen kaybı = yedek-in-çift-kopyaları (plan/kz/ACCEPTANCE/JSON/NPZ/KZ-raporu): bunların içerikleri worktree ve/veya kanonikte mevcut (batch-1 hash kayıtları korunmuştur). **Gerçek kalıcı içerik kaybı yalnız8 özgün (pre-loss) JSON'dur** (hash'leri LOCAL manifestte korunuyor; içerikleri hiçbir kaynakta yok).
- Önceki-faz hash kayıtlarından ikisi bu oturumun doğrudan ölçümüyle çelişti (ACCEPTANCE-kanonik `5beef500…` iddiası → gerçek `290a5afe…`; test-kanonik `967a928c…` iddiası → gerçek `29053782…`); diff sayıları (21/92) tutarlı olduğundan **içerik kayıtları doğru, hash kayıtları hatalıdır** yorumu raporlanır (v1.0.2 changelog satır7-8).

## §5 Kaynak defteri (bu raporun kanıt kaynakları)

1. Repo worktree, HEAD `55668f07e88dc146673e8d9e011117c0bd94ac4b` — `sha256sum` (bu oturum).
2. GitHub API GET `repos/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/contents/…?ref=13eb089f2946a9405150947c343149a053447550` — indirilmiş içerik + `sha256sum` (bu oturum).
3. Kanonik manifest (indirilen): `reports/SHA256SUMS_2026-12-18.txt` (ref `13eb089`), SHA256 `138567ea215fa5ef3a5335dfdc460233c0d609589b520983bc0c57f45d942159` (23.441 B;220 satır =3 yorum +213 hash satırı).
4. GitHub API GET `git/trees/13eb089?recursive=1` (ağaç envanteri; `reports/kz_stage1/`15 dosya:7 NPZ +7 summary + pilot).
5. GitHub API GET `contents/…?ref=<commit>` geçiş ölçümleri: `6ef96322`, `fd64e604`, `d5362e10`, `9723bb9f`, `a14464e4`, `d9b52852`, `f7ca891c`, `c52c686d`, `9ada298d`, `5d18f265`, `03cd8551`, `fcfa2fb6`, `d42073e2`, `5cb5856d` (plan/kz/test blob sha1 + içerik sha256; JSON `9ada298d`/`c52c686d`).
6. Batch-1 başlangıç doğrulaması çıktısı (2026-12-23 05:34; yedek dizin silinmeden önce;23 dosya hash'i).
7. LOCAL manifest: worktree `reports/SHA256SUMS_2026-12-18.txt` (29 satır, `f1132881623e18cdaa3f5921a77e0bed61823c988c6b4bd41343bb4b873e3885`) + satır-karşılaştırma çıktısı (bu oturum:13/29 aynı,10 farklı,6 kanonikte yok).
8. PRE_LOSS kanıt dosyası: kanonik `reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt` → `8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318` (157 satır) — binding ile birebir.
9. NPZ header okuması (pure-python, bu oturum) + KZ raporu tam metin okuması (bu oturum).

*— Sürüm v1.0.2 sonu —*
