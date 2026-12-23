# PTUM Faz 0G — Legacy Evidence Classification **v1.0.3**

- **Tarih:** 2026-12-23 (UTC), Faz 0G.3 — nihai rapor uzlaştırması.
- **Önceki sürümler:** `…v1.0.1` (Faz 0G.1), `…v1.0.2` (Faz 0G.2+0H.1) — **korunmuştur** (`PTUM_FAZ0G_LEGACY_EVIDENCE_CLASSIFICATION_v1.0.2.md`); bu sürüm onları **ezmez**, yalnız dört düzeltmeyi (A/B/C/D) ve çapraz-rapor tutarlılık düzeltmelerini uygular.
- **Kapsam sınırı (binding):** Yeni bilimsel sonuç, yeni kanıt iddiası, yeni hesaplama **YOKTUR**. Bu sürüm yalnız mevcut kanıtın **yorum ve sınıflandırma kalitesini** artırır. Stage-2/3 kapsam-aşan hüküm verilmez. Eksik kanıt varsayımla doldurulmaz.
- **Kanıt bütünlüğü:** Her iddia altında kaynak + SHA256. Faz0H.1 ölçümleri bu raporun kanıt tabanıdır.

---

## §0 Bu sürümdeki düzeltmeler (özet)

| Düzeltme | Konu | Etkilenen etiket/ifade |
|---|---|---|
| **A** | Test/source lineage ↔ NPZ producer lineage ayrımı | K3 tablosu: test `PARTIAL→VERIFIED` (kapsamlı), plan `VERIFIED→PARTIAL`, NPZ producer `UNRESOLVED` |
| **B** | f8/f32 dtype bulgusunun kapsamı | "kanonik-kod hariç tutuldu" → **koşullu** uyumsuzluk ifadesi; genişletilmiş "kesinlikle değişmedi" yasağı |
| **C** |8 özgün pre-loss JSON kayıp terminolojisi | "kalıcı kayıp/mutlak yok" → **ihtiyatlı** dört-noktalı ifade |
| **D** |29 girdilik manifest ↔23 dosyalık yedek ayrımı | İki ayrı denetim olarak sunulur; `29 =13+10+6` |

---

## §1 Dört kavramın tanımı ve ayrımı (binding)

| # | Kavram | Tanım | Kapsam |
|---|---|---|---|
| K1 | **Content object identification** | "Bu nesne (dosya) var mı, içeriği nedir, hash'i nedir?" — fiziksel-varlık sorusu | 23 kanıt dosyası |
| K2 | **Historical content origin** | "Bu içeriğin kaynağı/üretimi tarihsel olarak nerede ve ne zaman?" — üretim anı, üreten commit/ortam | yalnızca tarihsel köken |
| K3 | **Version lineage** | "İçerik hangi commit/sürüm zincirinde hangi halden hangi hale geçti?" — geçişlerin kanıtlanmış olması | dosya-içerik zaman serisi |
| K4 | **Canonical identity** | "Worktree içeriği kanonik `13eb089` içeriğine byte-equal mi?" | worktree ↔ `13eb089f2946a9405150947c343149a053447550` |

**Ayrım kuralı (pekiştirilmiş, Faz0G.3):**
- **K1'in RESOLVED olması K2'yi RESOLVED yapmazar.** "Dosya var ve hash'i biliniyor" ≠ "içerik tarihsel olarak nerede üretildi biliniyor".
- **K4'ün byte-equal olması üretim geçmişinin aynı olduğunu KANITLAMAZ.** İki uç aynı bytesa, bunların hangi kod-sürümüyle/ortamda üretildiği ayrı sorudur (K2/K3).
- **Bir dosyanın kanonik commit'te bulunması, tarihsel olarak aynı üretici sürümden geldiğini KANITLAMAZ** (manifest/ağaç bulunuşu ≠ üretim-anı; kural: manifest ≠ üretim).
- **Hash'in korunması ≠ dosya içeriğinin korunması** (hash kayıtta, içerik kaynakta olabilir — bkz. §4-C).
- **Test/source lineage ≠ NPZ producer lineage** (bkz. §2-K3).

---

## §2 Kavram-bazlı durum (v1.0.3)

### K1 — Content object identification: **23/23 RESOLVED** (değişmedi; kapsamı K2'ye taşmaz)

Worktree dosyaları Faz0H.1 başlangıcında yeniden hash-doğrulanmıştır (kaynak: `sha256sum`, repo kökü, HEAD `55668f07e88dc146673e8d9e011117c0bd94ac4b`; dosya mtime'ları provisioning anı).

| Dosya (worktree) | SHA256 (tam) | Kanonik `13eb089` SHA256 (tam) | K1 |
|---|---|---|---|
| `FINAL_SUMMARY.md` | `b4d2468aa2830f69da05248f30f6bad97e6a9485db9e3a69399913f09b804f6c` | aynı (`gh api contents`) | RESOLVED |
| `PTUM_10_OF_10_ACCEPTANCE.md` | `56be3754839d75b93eeaab5c8b69aafc80f2af9fadc046d63ec35cba84010a8b` | `290a5afe94d3af7e22abc6e621ae924f895aaaba00bbd413458b93644236d1b0` | RESOLVED |
| `PTUM_CLAIM_BOUNDARY.md` | `187f5557776cbd38e73e5884110f832cad214a994a0e6e0a77d67cb061e3c723` | `76bb27c8d4e48ed07c450eada1396c1a8ec5679bce3b64f0dc9d2166e02a7fdb` | RESOLVED |
| `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` | `d22e82f77f8f1edaa75e54e8a61792b274272f5eb7faae7b9f405ad90c19de3c` | `2b734ee073bfbd9e489d6672868b9ae154f38a43851edb8b0a71fd0b8833a0d1` | RESOLVED |
| `ptum_gate5_kz_stage1.py` | `b6b57572343732e987983e0ac55b37ce994c88de2dc76b16bcdd48603c65f019` | `67cc59bb13a23dde4ce233e9e25c84f79ea39a664afe627747f7a079dfc6cea3` | RESOLVED |
| `tests/test_ptum_gate5_kz_stage1.py` | `5883cb65d66cf0e6c3a56f3f8ca77720e603dc244f370f714440bbfbc44ffc0c` | `29053782bbe9f47406d2106ff6a2467f4b543bebc708358c7cc03542c7bf83e5` | RESOLVED |
| `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md` | `358c899ddf13bd324e7a6e41722c68e5a3adc613d0d71e56d70e0556f6c55f59` | aynı (GH + kanonik manifest satırı) | RESOLVED |
| `reports/PTUM_EPSILON_TO_DELTA_V_CONVERSION_CHECK_2026-12-18.md` | `05431001e89fd17641583320a3c830d95b9059e87e0f7a45982b304d4d5a004f` | (kanonikte mevcut; bu oturumda ayrıca karşılaştırılmadı) | RESOLVED |
| `reports/kz_stage1/*.npz` (7) | §2-D altındaki tam liste | kanonik manifest satırlarıyla birebir | RESOLVED |
| `reports/kz_stage1/*.summary.json` (7) + pilot | worktree'de yok (baştan böyle); kanonik + manifest mevcut | §2-D | RESOLVED (kanonik uç) |

NPZ SHA256 (kanonik manifest = worktree çift-uç; kaynak: manifest `138567ea215fa5ef3a5335dfdc460233c0d609589b520983bc0c57f45d942159` + worktree `sha256sum`):
`quench_start_1p10` `4680c0d3601ca0a0a5f7e11805ffccbd1938b8a36a48dd3657e2a0ba9138e780` ·
`quench_velocity_-0p1` `7d2e10b4402bb91ab8483a1669cb1b234aed5633cb3a20c3a6aa4c84db8e1527` ·
`resolution_N12` `ca9e26d79295c6e8487875868caf5a43172927a89ff38db8b6bf97edd26edf97` ·
`resolution_N16` `3c9ebd5ca721375f969405adfef63f2db637f216ddb10f32d0a4c84bd35f602c` ·
`resolution_N8` `1ac3947b1bc9e7dc5081216a5552873633f80c78b0cd7eef70edcafa78d69170` ·
`seed_12` `d2778375bf4b8c2779762d72d1f86f045e58a9ae945aa874ebc6e2111766154a` ·
`seed_13` `5fff52f5993ef28168bf9437debca1d81dfa23eaf40bfd5030c60cf430ee58f7`.

JSON SHA256 (kanonik manifest + indirme-doğrulaması):
`quench_start_1p10.summary.json` `db7a57c16e3fef13930d3ccc0a93f66f45da383ccef7a39945d46167aa8393b2` ·
`quench_velocity_-0p1.summary.json` `e86074f039d13fe60cbc687ed65c49305f6227b53eab7cb9343fef8aa81f6194` ·
`resolution_N12.summary.json` `f6b8d099520901c2885c53cd4d844c1e510c35ed6d4cd58d66ba444622de0c37` ·
`resolution_N16.summary.json` `040463d16f16409ada03b2e94be0a62c352c567c39c77ea8b0a2e9789cdc293e` ·
`resolution_N8.summary.json` `96a16d2bb964db399c02893055a1d6bc9e41f3109ad43634501a4653ee5981a8` ·
`seed_12.summary.json` `4c421b5e31a6f0be62672fdf6a0245e399d1e446505590a80b3a6b80687eba52` ·
`seed_13.summary.json` `9477f19080fa8c76c3f2647a369d7a0ff10dccd7c0b0e6556db3ef7cb0121301` ·
`stage1_pilot_summary.json` `59666657ab77516ef181cc6c2e61c6051efc5b2cb350a20e8a23fb50f8e25652`.

> **Kapsam notu (Düzeltme A):** Bu tablo **K1 (içerik kimliği)** içindir. `RESOLVED` etiketi bu dosyaların tarihsel kökenini (K2) veya üretici sürümünü **çözmez**.

### K2 — Historical content origin: **kısmen belirsiz** (değişmedi)

- **Bilinen kökenler:** KZ raporu Stage-1 çalışmasının kendi raporudur (kaynak: rapor tam metni, worktree, `358c899d…55f59`). JSON'lar `regeneration_key` (seed|n|L|φ_i|φ̇_i) ve solver alanları (rtol=1e-07, atol=1e-09, stride=1) taşır (kaynak: kanonik JSON metinleri).
- **Bilinmeyen kökenler (kısmen belirsiz, genişletilmez):**
  - **#2** (`resolution_N8.summary.json`): özgün oluştuğu commit bilinmiyor — kanonik manifest satırı üretim anını kanıtlamaz.
  - **#4/#13** (`seed_12/seed_13.summary.json`): özgün üretim bağlamı/kod sürümü bilinmiyor. **LINEAGE_UNRESOLVED / PARTIALLY_UNKNOWN korunur.**
  - **NPZ/JSON/KZ-raporu üreten kod sürümü:** JSON'larda `code_hash/git_commit/commit/producer/script/generated_by/version` anahtarlarının **tamamı yok** → **NOT RECORDED**. NPZ'lerde seed/kod alanı yok (pure-python header okuması:16 array, üretim-alanı yok).
- **8 JSON — iki içerik-kuşağı (Faz0H.1 kanıtı; Düzeltme C ile ihtiyatlı ifade):**
  > **Sekiz özgün pre-loss JSON içeriği, denetlenen mevcut kaynaklarda yeniden elde edilemedi. Hash kayıtları korunmuştur. Kanonik JSON'lar `9ada298d` sürümünde NPZ verilerinden yeniden oluşturulmuştur. Bu dosyalar özgün JSON'ların byte-eşdeğeri olarak kabul edilemez.**
  - (i) Özgün JSON içeriği denetlenen mevcut kaynaklarda (worktree, kanonik ağaç/manifest, PRE_LOSS dosyası, silinen yedeğin batch-1 hash kaydı) **bulunamadı**; (ii) özgün hash kayıtları LOCAL manifestte **korunur** (`ebb47610aa21…`, `1a969bf2c32c…`, `9b79480947e7…`, `d2ba0d8b6758…`, `c2fa25a0c019…`, `0e2999a0f9bb…`, `4b967a4cfaca…`, `56e41b616d12…`); (iii) kanonik JSON'lar `9ada298d`'de NPZ'den **yeniden oluşturuldu** (o commit'te hash'ler = kanonik; önceki commit `c52c686d`'e dosya yok); (iv) özgün içerikle byte-eşdeğerlik **kanıtlanmamıştır**. Denetlenmeyen tarihsel depolar hakkında **mutlak hüküm verilmez**.

### K3 — Version lineage (v1.0.3: Düzeltme A uygulandı)

**Etiket sözlüğü:** `VERIFIED` = doğrudan commit-içeriği bağlantısı ölçülmüş; `PARTIAL` = zincirin bir bölümü pinlenmiş, bir halkası çözülmemiş; `UNRESOLVED` = doğrudan kanıt yok. **Test/source lineage** ile **NPZ producer lineage** ayrı satırlardır; biri diğerinin yerine kullanılmaz.

| Nesne / lineage türü | v1.0.2 | **v1.0.3** | Kanıt (gh API GET, Faz0H.1) |
|---|---|---|---|
| **test/source lineage** (`tests/test_ptum_gate5_kz_stage1.py`) | PARTIAL | **VERIFIED — yalnız doğrudan commit bağlantısı kapsamı** | WT içerik `5883cb65d66cf0e6…` = git içeriği `6ef96322`/`fd64e604`/`d5362e10`/`9723bb9f` (4 uç, birebir); **geçiş1 = `a14464e4`** (blob `e47fc4da08b8`), **geçiş2 = `9ada298d`** (blob `a37895fa25927c641c63bb76260902af236508d3`); kuyruk `5d18f265`…`13eb089` = `a37895fa…` (sha256 `29053782bbe9f47406d2…`). **Bu etiket yalnız test dosyasının commit-içerik-bağlantısını kapsar; NPZ producer lineage kanıtı DEĞİLDİR.** |
| **plan lineage** (içerik zinciri) | VERIFIED (uçlar-pinlenmiş) | **PARTIAL** | Git-içerik zinciri uçları pinli: `6ef96322`=`0327724409824e09…` → `d5362e10`=`6784a5869bbf1f41…` → `9723bb9f`/`5cb5856d`/`13eb089`=`2b734ee073bfbd9e489d6672868b9ae154f38a43851edb8b0a71fd0b8833a0d1`; **çözülmemiş halka:** WT içerik `d22e82f7…` hiçbir git-ağaçında değil (dosya `6ef96322`'de farklı içerikle eklenmiş) → WT→git geçişi kanıtlanamaz. |
| **KZ script içerik-lineage** (`ptum_gate5_kz_stage1.py`) | PARTIAL | **PARTIAL** (korundu) | Git-zinciri: `6ef96322`=`2736d37227bf3845…` → `d5362e10`/`9723bb9f`/`5cb5856d`/`13eb089`=`67cc59bb13a23dde4ce233e9e25c84f79ea39a664afe627747f7a079dfc6cea3`; **çözülmemiş halka:** WT `b6b57572…` hiçbir commit'te yok (dosya içerik-değişerek eklenmiş). |
| **KZ script producer lineage** (script'in NPZ'leri hangi sürümle ürettiği) | (ayrı satır yoktu) | **PARTIAL — yalnız dolaylı kanıtla** | Dolaylı kanıtlar: JSON `schema=ptum.gate5_kz_stage1` (script-adı eşleşmesi), KZ raporu deliverable beyanı (`ptum_gate5_kz_stage1.py` + `tests/…7 tests`), test dosyasının script'i test etmesi. **Doğrudan üretici commit/hash kanıtı YOK** (NPZ/JSON'da üretim-alanı yok) → VERIFIED yapılmaz. |
| **NPZ producer lineage** (7 NPZ'in gerçek üretici sürümü) | LINEAGE_UNRESOLVED | **UNRESOLVED** (korundu; Düzeltme B koşuluyla) | Doğrudan üretici commit/hash kanıtı **yok**. f8/f32 bulgusu yalnız şu iddiayı koşullu olarak güçendirir: "mevcut dtype'lar, kanonik script'in **doğrudan ve dönüşümsüz** çıktı üreticisi olduğu iddiasıyla **uyumsuzdur**" — bkz. §4-B. Test dosyasının commit geçmişi ve NPZ dosya yolu **producer lineage kanıtı değildir**. |
| 8 JSON içerik-lineage | PARTIAL | **PARTIAL** (korundu; Düzeltme C ile ifade edildi) | Mevcut içerik ucu `9ada298d`'de pinli; özgün içerik-kökeni çözülmedi (§2-C). |
| KZ raporu / FINAL içerik-lineage | VERIFIED (byte-equal iki uç) | **VERIFIED** (içerik-sabitlik kapsamı) | WT = GH@13eb089 (`358c899d…55f59` / `b4d2468a…04f6c`); içerik değişmedi → geçiş yok. **Byte-equal-lik üretim-geçmişi eşitliğini kanıtlamaz** (K1 notu). |
| manifest (29 satır LOCAL) | karşılaştırma VERIFIED; özgün-içerik bağlamı UNRESOLVED | **aynen korundu** | §4-D. |

> **Düzeltme B — kesin ifade (NPZ producer satırı için bağlayıcı):**
> **"NPZ dosyalarının mevcut dtype değerleri, kanonik KZ scriptinin doğrudan ve dönüşümsüz çıktı üreticisi olduğu iddiasıyla uyumsuzdur. Arada bir dtype dönüşümü bulunmadığı ayrıca doğrulanmadıkça üretici sürüm kesin olarak dışlanmış sayılmaz."**
> Ayrıca: `settled` değişikliğinin etkisizliği yalnız karşılaştırılan değerler + ilgili Stage-1 grid'i için geçerlidir; diğer kod farkları veya tüm sonuçlar için genelleme **yapılmaz**.

### K4 — Canonical identity: **17/23 MATCH** (değişmedi)

- **MATCH (byte-equal,17):** 7 NPZ + 8 JSON + KZ raporu + `FINAL_SUMMARY.md` (kaynaklar §1 tablosu + manifest; FINAL `diff=0`).
- **FARKLI (6):** plan (141 satır), kz (15), test_kz (92), ACCEPTANCE (21), CB (11), manifest (29 ≠213 hash satırı — farklı belgeler).
> **K4 notu:** MATCH = iki uçtaki byte'lar eşit. **Üretim geçmişi/üretici sürüm hakkında hüküm vermez** (K2/K3 ayrıdır).

---

## §3 Kısmen-belirsiz ifadelerin korunması (binding)

- **#2:** özgün oluştuğu commit bilinmiyor; manifest bulunuşu ≠ üretim-anı → **PARTIALLY_UNKNOWN**.
- **#4/#13:** özgün üretim bağlamı bilinmiyor → **LINEAGE_UNRESOLVED / PARTIALLY_UNKNOWN**; "üretildi" hükmü **verilmez**; `regeneration_key`/`seed_list` üretim-öncesi-parametre kanıtıdır, üretim-commiti kanıtı değildir.
- JSON `raw_output_path` → **yol göstergesi sürüm kanıtı değildir** (binding).

## §4 Değişiklik kapsamı beyanı

- Bu sürümde **hiçbir kanıt dosyası değiştirilmedi, hiçbir sonuç üretilmedi**. Yalnız sınıflandırma/terminoloji metni güncellendi. **Yeni bilimsel kanıt eklenmedi.**
- **Ortam olayı (kayıt):** Faz0H.1 raporları bu faz başlangıcından önce (~10:51) ortamın yeniden-provizyonuyla silinmiş; önceki sürümler oturum içeriğinden **birebir yeniden oluşturulmuştur** (koruma amaçlı; `PTUM_FAZ0G_…_v1.0.2.md`, `…CHANGELOG_v1.0.2.md`, `PTUM_FAZ0H_…_v1.0.md`). Yeni kanıt iddiası taşımazlar.
- Önceki-faz hash kaydı düzeltmeleri (ACCEPTANCE `290a5afe…`, test `29053782…`) aynen korunur (v1.0.2 changelog satır7-8).

## §5 Kaynak defteri

Faz0H.1 raporunun §5 kaynak defteri aynen geçerli (worktree `sha256sum`; GH `contents`/`git/trees` GET; geçiş ölçümleri `6ef96322`…`5cb5856d` + JSON `9ada298d`/`c52c686d`; batch-1 çıktısı; LOCAL manifest `f1132881623e18cd…`; PRE_LOSS `8c4c6266…e318`; NPZ header + KZ raporu tam metin okumaları). Bu sürüm **yeni kanıt toplamadı**; yalnız mevcut kanıtı yeniden sınıflandırdı.

*— Sürüm v1.0.3 sonu —*
