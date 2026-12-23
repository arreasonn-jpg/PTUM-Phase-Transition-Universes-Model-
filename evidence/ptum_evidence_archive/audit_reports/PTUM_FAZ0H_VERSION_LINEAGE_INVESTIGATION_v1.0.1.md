# PTUM Faz 0H.1 — Version & Lineage Investigation **v1.0.1**

- **Tarih:** 2026-12-23 (UTC). **v1.0.1 = Faz 0G.3 kalite-kontrol düzeltmeleri** (A: test/source ↔ producer lineage ayrımı; B: f8/f32 kapsamı; C:8 JSON kayıp terminolojisi; D: manifest29 ↔ yedek23 ayrımı; çapraz-rapor tutarlılığı). Önceki sürüm `…v1.0.md` **korunmuştur**.
- **Kapsam:** Kanonik `13eb089`'dan dosyalar GitHub API **GET-only** ile; worktree ile diff; C2/C3/D/E/F. Salt-inceleme: git yazımı yok, worktree değişikliği yok, test/simülasyon yok, ortam onarımı yok, PR #36 merge yok, Gate5/Stage-5 değişikliği yok, fiziksel doğrulama yok.
- **Kapsam sınırı (binding):** Stage-2/3 kapsam-aşan hüküm verilmez; eksik kanıt varsayımla doldurulmaz → `NOT RECORDED`; yedek kurulumu **başlatılmaz** (yalnız kaynak-önerisi).
- **Çıktı dizini (repo-dışı):** `/home/user/PTUM_AUDIT_OUTPUT/`.

---

## §0 Başlangıç doğrulamaları

**Faz0H.1 başlangıcı (2026-12-23 05:34) — PASSED:** HEAD `55668f07e88dc146673e8d9e011117c0bd94ac4b`; status **17** (8 M +9 ??); worktree kanıt dosyaları **23/23 hash-doğrulandı** (batch-1); kanonik commit `13eb089f2946a9405150947c343149a053447550` (2026-12-22T18:16:42Z) erişilebilir; PR #36 open/mergedAt=null; git yazımı0.

**Faz0G.3 başlangıç yeniden-doğrulaması (2026-12-23 ~10:51 sonrası):** ortam ~10:51'de yeniden-provizyone edildi (reflog: clone+checkout); HEAD **aynı** `55668f07…`; status **17 satır, aynı kompozisyon**; worktree kanıt hash'leri örneklemde **aynı** (`FINAL b4d2468a…`, `plan d22e82f7…`, `kz b6b57572…`); PR #36 **open** (`merged_at=null`, head `13eb089f2946`); Gate5 ACCEPTANCE@13eb089 = **107 "NOT MET"**; Stage-5 satır79 **CLOSED** / satır181 **NOT MET** (hepsi GH GET). Önceki rapor dosyaları bu provizyonda silindi → önceki sürümler oturum içeriğinden yeniden oluşturuldu (kanıt-idariası taşımazlar).

---

## §1 Kanonik erişim envanteri (GH GET-only)

| İndirilen (ref=`13eb089…`) | Byte | SHA256 (tam) |
|---|---|---|
| `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` | 18.575 | `2b734ee073bfbd9e489d6672868b9ae154f38a43851edb8b0a71fd0b8833a0d1` |
| `ptum_gate5_kz_stage1.py` | 41.102 | `67cc59bb13a23dde4ce233e9e25c84f79ea39a664afe627747f7a079dfc6cea3` |
| `reports/SHA256SUMS_2026-12-18.txt` (kanonik manifest) | 23.441 (220 satır =3 yorum + **213 hash satırı**) | `138567ea215fa5ef3a5335dfdc460233c0d609589b520983bc0c57f45d942159` |
| `PTUM_10_OF_10_ACCEPTANCE.md` | 270.022 | `290a5afe94d3af7e22abc6e621ae924f895aaaba00bbd413458b93644236d1b0` (blob `7c623b81a076…`) |
| `FINAL_SUMMARY.md` | 10.648 | `b4d2468aa2830f69da05248f30f6bad97e6a9485db9e3a69399913f09b804f6c` |
| `PTUM_CLAIM_BOUNDARY.md` | 159.434 | `76bb27c8d4e48ed07c450eada1396c1a8ec5679bce3b64f0dc9d2166e02a7fdb` |
| `tests/test_ptum_gate5_kz_stage1.py` | 15.420 | `29053782bbe9f47406d2106ff6a2467f4b543bebc708358c7cc03542c7bf83e5` (blob `a37895fa2592…`) |
| `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md` | 9.077 | `358c899ddf13bd324e7a6e41722c68e5a3adc613d0d71e56d70e0556f6c55f59` |
| 8 summary JSON | 11.192–24.701 | manifest satırlarıyla birebir (§4.2) |
| `git/trees/13eb089?recursive=1` | `reports/kz_stage1/`15 dosya | git-sha'lar manifest sha256'larıyla tutarlı |
| Geçiş ölçümleri (plan/kz/test @14 commit + JSON @2 commit) | — | §5 zincirleri |

Bütün istekler `gh api` GET; POST/PUT/PATCH yok.

---

## §2 C2 — Plan diff'i (legacy → kanonik)

### §2.1 Sayı doğrulaması
`diff | grep -c '^[<>]'` = **141** (127 kanonik +14 worktree) — önceki ortamın141'i ile birebir ✓. Unified diff **2 hunk**: `@@ -47,6 +47,54 @@`, `@@ -160,12 +208,77 @@`. WT11.979 B / CAN18.575 B.

### §2.2 Hunk sınıflandırması (6 kategori)
**Hunk-1:** Evidence provenance (EXECUTED status,21 çalıştırma, fingerprint `65caa222`, kayıp-yeniden-üretim anlatısı, "13,14,15 superseded" düzeltmesi) · Experiment matrix (L16×N{16,24,32,48,64} + hacim-kolu, tohum11/12/13,3×N64) · Acceptance criteria ("PARTIAL,7-item:6 met") · Editorial (tasarım bloğu history olarak korunur). **Hunk-2:** Experiment matrix (A/APC/B, B0–B4, PC17/PC100,45 çalıştırma) · Numerical parameters (ε_dom,min=`7.856523459032295×10²⁸ GeV³`, ΔV=2ε·vev, PC seviyeleri) · Acceptance criteria ("user's7 — all met") · Evidence provenance (R_A=1±4.0×10⁻⁵, PC1006/6 f10,0/6 neg0,45/45, rapor göstergesi) · Editorial ("Historical design note").

### §2.3 Bilimsel içerik ekleyen/çıkaranağır
- **EKLEYEN:** Stage-2/3 sonuç metinleri (hunk-1/hunk-2) — **Stage-2/3 kapsamıdır; bu rapor doğrulamaz, yalnız sınıflandırır**.
- **ÇIKARAN:** özgün bias-tasarım sayısal enumerasyonu `1.57e-8`, `2.8e-8`, `1e-6`, `1e-4`, `1e-2 μ³` + özgün bariyer-paragrafı wording'i (yerine özet `Historical design note` + fonksiyon adı `_cusp_epsilon_max_over_mu3`).
- **DEĞİŞTİRMEYEN:** tasarım-niyeti ve barrier-intact anlamı korunur.

---

## §3 C3 — KZ diff'i (15 satır,6 ölçüt)

### §3.1 Ölçüt-1: Sayı
**15** (12+3) ✓; **2 hunk**: `@@ -545,5 +545,14 @@`, `@@ -713,3 +722,3 @@`.

### §3.2 Ölçüt-2: Kapsam
Her iki hunk da **yalnız `run_kz_stage1` içinde** (`def` satır473). Diff'te RHS solver / IC / seed / tau-grid / quench / bias satırları **YOK**.

### §3.3 Ölçüt-3: settled penceresi (hunk-1) — **kapsamı daraltılmış ifade**
- Eski `slice(int(0.8*size),None)` → yeni mutlak `tau∈[16,20]` maskesi (+fallback) +5 satır yorum.
- **Kanıtlanan:** karşılaştırılan `late_vev_sq` değeri için, karşılaştırılan Stage-1 grid'i (`tau=(81,), [0,20]`, adım2) üzerinde eski dilim indeks64..80 = yeni maske indeks64..80 → **o değer ve o grid için** etkisizlik. (`int(0.8×81)=64`; `tau[64]=16.0`; `tau[80]=20.0`; yorum satırı da "exactly the old last-20% slice" diye belgeliyor.)
- **Kanıtlanmayan (genelleme yasak):** diğer kod farklarının, karşılaştırılmayan büyüklüklerin veya **tüm simülasyon sonuçlarının** etkisizliği. `(0,40)` grid'lerinde etki farklı olabilir (yorum satırı bunu belgeliyor); Stage-1'de `(0,40)` çalıştırması yok.

### §3.4 Ölçüt-4: dtype (hunk-2) — **Düzeltme B koşullu ifadesi**
- Kanonik script: `psi_history=…dtype=np.float32` (f4); incelenen7 NPZ: `psi_history=<f8` (shapes `(81,N,N,N)`, N∈{8,12,16}).
- **Kullanılacak sonuç (birebir):**
  > **"NPZ dosyalarının mevcut dtype değerleri, kanonik KZ scriptinin doğrudan ve dönüşümsüz çıktı üreticisi olduğu iddiasıyla uyumsuzdur. Arada bir dtype dönüşümü bulunmadığı ayrıca doğrulanmadıkça üretici sürüm kesin olarak dışlanmış sayılmaz."**
- **Kanıtlanmayan:** NPZ'lerin kesin olarak hangi script tarafından üretildiği; arada dtype dönüşümü/serileştirme adımı bulunup bulunmadığı. → **NPZ producer lineage: UNRESOLVED.**
- Bu bulgu **"sayısal çıktılar kesinlikle değişmedi" şeklinde GENİŞLETİLEMEZ** (bkz. §3.3 kapsam-yasağı).

### §3.5 Ölçüt-5: Tohum/IC etkisi
Diff'te seed/regeneration_key/IC satırı **YOK**; JSON `regeneration_key` alanları (seed=11/11/11/11/11/12/13, n, L=8.0, φ_i, φ̇_i) değişiklikten etkilenmez.

### §3.6 Ölçüt-6: Toplam hüküm (kapsamlı)
- Yalnız §3.3'te tanımlı **karşılaştırılan değer + Stage-1 grid** için etkisizlik kanıtlanmıştır.
- **Üretici kod sürümü: UNKNOWN / NOT RECORDED** (JSON/NPZ'de alan yok); f8/f32 yalnız §3.4 koşullu ifadesini destekler.
- Her iki değişiklik de raporlama/ölçüm katmanındadır; çözücü/IC/tohum satırlarına dokunmaz (diff kapsamı kanıtı).

---

## §4 D — Alan çıkarımı (7 NPZ + 8 JSON + KZ raporu + manifest)

### §4.1 NPZ (7) — metadata-only

| Dosya | git-sha (tree@13eb089) | Byte | SHA256 (manifest=WT) | tau | psi_history | Üretici-alanı |
|---|---|---|---|---|---|---|
| quench_start_1p10 | `dda78d68` | 1.107.923 | `4680c0d3…e780` | (81,) f8 [0,20] | (81,12,12,12) **f8** | **NOT RECORDED** |
| quench_velocity_-0p1 | `ed24854c` | 1.099.873 | `7d2e10b4…1527` | aynı | (81,12,12,12) f8 | NOT RECORDED |
| resolution_N12 | `8760a499` | 1.104.434 | `ca9e26d7…df97` | aynı | (81,12,12,12) f8 | NOT RECORDED |
| resolution_N16 | `dd935df1` | 2.596.026 | `3c9ebd5c…602c` | aynı | (81,16,16,16) f8 | NOT RECORDED |
| resolution_N8 | `31d02184` | 333.314 | `1ac3947b…9170` | aynı | (81,8,8,8) f8 | NOT RECORDED |
| seed_12 | `6511edf0` | 1.099.406 | `d2778375…6154a` | aynı | (81,12,12,12) f8 | NOT RECORDED |
| seed_13 | `37f97d7a` | 1.101.080 | `5fff52f5…e58f7` | aynı | (81,12,12,12) f8 | NOT RECORDED |

16 anahtar (örnek N8): `H_over_mu, Phi_final, Phi_initial, Phi_mean, Phi_variance, field_history_stride, pressure_total, psi_final, psi_history, psi_initial, psi_mean, psi_variance, rho_total, scale_factor, tau, wall_area_density_over_mu` — **seed/kod/sürüm alanı yok**. Toplam **8.442.056 byte**. **NPZ↔JSON:** `raw_output_path` = **yalnız yol referansı** → bağ **PARTIAL**; kimlikler ayrı ayrı manifestte (**kimlik VERIFIED, bağ PARTIAL**).

### §4.2 Summary JSON (8) — alan çıkarımı

| JSON | Byte | seed | regeneration_key | raw_output_path | code/git/producer/version |
|---|---|---|---|---|---|
| quench_start_1p10 | 22.804 | 11 | `seed=11\|n=12\|L=8.0\|phi_i=1.1\|phidot_i=0.0` | var | **hepsi NOT RECORDED (anahtar yok)** |
| quench_velocity_-0p1 | 24.566 | 11 | `…phi_i=1.05\|phidot_i=-0.1` | var | NOT RECORDED |
| resolution_N12 | 23.484 | 11 | `…n=12…` | var | NOT RECORDED |
| resolution_N16 | 24.701 | 11 | `…n=16…` | var | NOT RECORDED |
| resolution_N8 | 21.647 | 11 | `…n=8…` | var | NOT RECORDED |
| seed_12 | 23.796 | 12 | `seed=12\|n=12…` | var | NOT RECORDED |
| seed_13 | 23.191 | 13 | `seed=13\|n=12…` | var | NOT RECORDED |
| stage1_pilot_summary | 11.192 | 11 (rows[]) | **NOT RECORDED** | **NOT RECORDED** | NOT RECORDED |

Ortak: `schema=ptum.gate5_kz_stage1`, `schema_version=1`, `stage=1`; solver `rtol=1e-07/atol=1e-09/stride=1`; `policy.bias_over_mu3=0.0`.

**8 özgün pre-loss JSON (Düzeltme C — birebir sonuç):**
> **Sekiz özgün pre-loss JSON içeriği, denetlenen mevcut kaynaklarda yeniden elde edilemedi. Hash kayıtları korunmuştur. Kanonik JSON'lar `9ada298d` sürümünde NPZ verilerinden yeniden oluşturulmuştur. Bu dosyalar özgün JSON'ların byte-eşdeğeri olarak kabul edilemez.**

Ayrı noktalar: (i) özgün içerik denetlenen mevcut kaynaklarda **bulunamadı** (worktree, kanonik ağaç/manifest, PRE_LOSS, silinen yedeğin batch-1 kaydı); (ii) özgün hash'ler LOCAL manifestte **korunur** (`ebb47610aa21…` ailesi,8 satır); (iii) kanonik JSON'lar `9ada298d`'de NPZ'den **yeniden oluşturuldu** (o commit = kanonik hash'ler; `c52c686d` = dosya yok); (iv) özgün-içerikle byte-eşdeğerlik **kanıtlanmamıştır**. Denetlenmeyen tarihsel depolar için **mutlak hüküm verilmez**. #4/#13: **PARTIALLY_UNKNOWN / LINEAGE_UNRESOLVED korunur; "üretildi" hükmü verilmez.**

### §4.3 KZ raporu (`358c899d…55f59`,9.077 B)
İki uç byte-equal ✓ (WT = GH@13eb089 = manifest satırı). İçerik: Stage-1 kabul durumu,7/7 oluşum, τ_c/τ_Q/τ_form tablosu, enerji ≤9.0e-17,9 madde (8 ✓ +1 box-saturated). Raporada `commit/sha256/producer` alanı **YOK** → **üretici-commit NOT RECORDED** ("SHA256 in the manifest" ifadesi manifest'e işaret eder, üretim-anını kanıtlamaz).

### §4.4 Manifest ve envanter — **Düzeltme D: iki ayrı denetim**

**(D1) Manifest karşılaştırması (29 girdi):**
- LOCAL manifest = worktree `reports/SHA256SUMS_2026-12-18.txt`, **29 hash girdisi**, tam SHA256 `f1132881623e18cdaa3f5921a77e0bed61823c988c6b4bd41343bb4b873e3885`.
- Kanonik `reports/SHA256SUMS_2026-12-18.txt` (ref `13eb089`):220 satır =3 yorum + **213 hash satırı**, `138567ea215fa5ef3a5335dfdc460233c0d609589b520983bc0c57f45d942159`.
- **Sonuç:29 =13 +10 +6** — **13 byte-equal** (aynı yol + aynı hash); **10 içerik-farklı** (plan `d22e82f7…`↔`2b734ee0…`;8 JSON pre-loss↔yeniden-üretim; `PTUM_INTEGRATED_LAYER_AUDIT` `73e82a95…`↔`881ddd31…`); **6 kanonik karşılığı yok** (`main.tex`, `requirements-ci.txt`, `ptum_gate5_consistency_audit.py`, `tests/test_ptum_gate5_consistency_audit.py`, `ptum_gate5_kz_stage1.py`, `tests/test_ptum_gate5_kz_stage1.py`).
- İki manifest **farklı belgelerdir** (29 vs213) — byte-equal DEĞİLDİR.

**(D2) Yedek envanteri (23 dosya — manifest29'dan FARKLI kapsam):**
- Faz0E'de korunan **23 kanıt dosyası** envanteri: **23/23 kaynak-hedef hash eşleşmesi** (Faz0H.1 batch-1,05:34, yedek silinmeden önce yeniden teyit edildi; worktree kanıtları ayrıca bu faz başında örneklemle doğrulandı).
- **Bu kontrol, D1'deki29 girdinin karşılaştırmasıyla AYNI DEĞİLDİR:** farklı dosya kümesi, farklı soru (kayıt-eşitliği vs envanter-bütünlüğü), farklı sayılar (23 vs29;13+10+6≠23 ilişkisi yoktur).

**PRE_LOSS (binding, doğrulandı):** kanonik `reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt` = `8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318` (157 satır,16.661 B) — binding ile birebir.8 Stage-1 JSON satırı **içermez** (özgün JSON içeriği denetlenen manifestlerde yok — §4.2-Düzeltme C).

---

## §5 E — Bağlantı matrisi

Durumlar: **VERIFIED / PARTIAL / NOT RECORDED / UNRESOLVED / NOT APPLICABLE**. (#4/#13 için unresolved süresince "üretildi" VERIFIED'ı verilmez.) **Sütun2 = içerik-bağlantısı; sütun3 = lineage türü etiketi; sütun4 = üretici bağı (test lineage asla burada kullanılmaz).**

| Nesne | WT↔CAN içerik | Lineage etiketi (tür) | Üretici bağı | Not |
|---|---|---|---|---|
| plan | FARKLI (141 satır) | **PARTIAL** (içerik-lineage; uçlar pinli, WT halkası UNRESOLVED) | n/a (doküman) | `d22e82f7…`→`03277244@6ef96322`→`6784a586@d5362e10`→`2b734ee0@9723bb9f…13eb089` |
| kz script | FARKLI (15 satır) | **PARTIAL** (içerik-lineage; WT `b6b57572` git'te yok) | **PARTIAL** (producer: yalnız dolaylı kanıt — schema adı, rapor deliverable beyanı, test) | `2736d372@6ef96322`→`67cc59bb@d5362e10…13eb089` |
| test_kz | FARKLI (92 satır) | **VERIFIED — test/source lineage** (doğrudan commit bağlantısı:4 uç +2 geçiş + kuyruk) | **n/a — NPZ producer kanıtı DEĞİLDİR** | `5883cb65@6ef96322…9723bb9f`→`e47fc4da@a14464e4`→`a37895fa@9ada298d…13eb089` |
| 7 NPZ | **EŞİT** (manifest+tree+WT) | kimlik **VERIFIED**; **producer lineage: UNRESOLVED** (doğrudan üretici commit/hash yok; f8/f32 §3.4 koşulu) | **UNRESOLVED** | JSON↔NPZ bağ: **PARTIAL** (yol ref.) |
| 8 JSON | **EŞİT** (yedek↔kanonik, batch-1) | mevcut-içerik **PARTIAL** (`9ada298d`'de eklendi); özgün-köken UNRESOLVED | orijinal üretim NOT RECORDED; yeniden-üretim `9ada298d` (Düzeltme C) | WT'de yok → WT-uçu **NOT APPLICABLE** |
| KZ raporu | **EŞİT** (`358c899d`, üçlü) | **VERIFIED** (içerik-sabitlik) | **NOT RECORDED** (üretim-commiti) | geçiş yok |
| FINAL | **EŞİT** (diff=0) | **VERIFIED** (içerik-sabitlik) | n/a | |
| ACCEPTANCE | FARKLI (21 satır) | **PARTIAL** (diff teyitli; önceki-faz hash kaydı düzeltildi) | n/a | `290a5afe…` |
| CB | FARKLI (11 satır) | **PARTIAL** | n/a | `76bb27c8…` |
| LOCAL manifest (D1,29 girdi) | FARKLI (farklı belge) | karşılaştırma **VERIFIED** (`29=13+10+6`) | özgün-içerik bağlamı UNRESOLVED | `f1132881623e18cd…` |
| Yedek envanteri (D2,23 dosya) | n/a (envanter-kontrolü) | **VERIFIED** (23/23 kaynak-hedef eşleşme) | n/a | **D1 ile AYRI kapsam** |
| Stage-2/3 NPZ/JSON (~70 satır) | WT'de yok | **NOT APPLICABLE** (kapsam dışı) | — | hüküm yok |
| #2 / #4 / #13 | kanonik uçta VAR (mevcut içerik `9ada298d`'de pinli) | **PARTIALLY_UNKNOWN** (historical-origin) | **UNRESOLVED** (özgün üretim) | "üretildi" VERIFIED'ı verilmez |

---

## §6 F — Kararlar (yalnız kanıtla)

### §6.1 Dosya-bazlı karar tablosu (etiketler tür-belirtili)

| Dosya | WT hash-doğrulama | Kanonikte? | Byte-equal? | Lineage kararı (tür) |
|---|---|---|---|---|
| plan | ✓ `d22e82f7…de3c` | ✓ `2b734ee0…a0d1` | ✗ (141) | **PARTIAL** (içerik-lineage: git zinciri ✓, WT halkası ✗) |
| kz script | ✓ `b6b57572…f019` | ✓ `67cc59bb…cea3` | ✗ (15) | **PARTIAL** (içerik-lineage); **producer: PARTIAL** (dolaylı) |
| test_kz | ✓ `5883cb65…ffc0c` | ✓ `29053782…83e5` | ✗ (92) | **VERIFIED — test/source** (doğrudan commit bağlantısı; producer'a sayılmaz) |
| 7 NPZ | ✓ (batch-1 + bu faz örneklemi) | ✓ (manifest+tree) | **EVET** | **UNRESOLVED — NPZ producer** (doğrudan kanıt yok; §3.4 koşulu) |
| 8 JSON | WT'de yok | ✓ (manifest+indirme) | yedek↔kanonik **EVET** (batch-1) | **PARTIAL** (mevcut içerik `9ada298d`); özgün-köken **UNRESOLVED** (Düzeltme C) |
| KZ raporu | ✓ `358c899d…55f59` | ✓ (GH+manifest) | **EVET** | **VERIFIED** (içerik-sabitlik); üretim-commiti NOT RECORDED |
| FINAL | ✓ `b4d2468a…04f6c` | ✓ (GH, diff=0) | **EVET** | **VERIFIED** (içerik-sabitlik) |
| ACCEPTANCE | ✓ `56be3754…0a8b` | ✓ `290a5afe…d1b0` | ✗ (21) | **PARTIAL** (diff teyitli; hash-kayıt düzeltmesi korunur) |
| CB | ✓ `187f5557…c723` | ✓ `76bb27c8…7fdb` | ✗ (11) | **PARTIAL** |
| LOCAL manifest (D1) | ✓ `f1132881623e18cd…` | farklı belge | ✗ | karşılaştırma **VERIFIED** (`29=13+10+6`); özgün-içerik UNRESOLVED |
| Yedek envanteri (D2) | ✓ **23/23** (batch-1) | — | — | **VERIFIED — ayrı kapsam** (D1 ≠ D2) |

### §6.2 Yedek yeniden-kurulumu — **kaynak-önerisi (KURULMAZ)**
- **Kaynak:** GitHub API, ref `13eb089f2946a9405150947c343149a053447550`; **zaman:**2026-12-22T18:16:42Z.
- **Yöntem (öneri kaydı):** ≤1 MB dosyalar `contents` API; NPZ'ler (>1 MB; N16=2.596.026 B) `git/blobs/<git-sha>` veya `raw` uçları. Çapa: kanonik manifest `138567ea…159` (213 hash satırı).
- **Denetlenen kaynaklarda yeniden elde edilemeyen (Düzeltme C):** yalnız8 özgün pre-loss JSON **içeriği** (hash'leri LOCAL manifestte korunur — §4.2 listesi). Yedek-dizin kopyalarının (plan/kz/ACCEPTANCE/NPZ/KZ-raporu/LOCAL-manifest) içerikleri worktree/kanonikten geri getirilebilir; silinmesi yalnız Faz0A-yakalama-kanıtını götürdü (batch-1 hash kayıtları korunur).
- **Bu rapor kurulum BAŞTIRMADI, başlattırmaz** (binding).

---

## §7 Son durum doğrulaması (Faz0G.3 sonu, ~10:51 sonrası yeniden)

| Öğe | Durum | Kanıt |
|---|---|---|
| HEAD | `55668f07e88dc146673e8d9e011117c0bd94ac4b` — değişmedi | `git rev-parse` + reflog (clone+checkout) |
| git status | **17 satır** (aynı kompozisyon) | `git status --porcelain` |
| Worktree kanıt hash'leri | örneklemde aynı (`b4d2468a…`, `d22e82f7…`, `b6b57572…`) | `sha256sum` |
| PR #36 | **open**, `merged_at=null`, head=`13eb089f2946` | GH `pulls/36` GET |
| Gate 5 | **NOT MET** (107 "NOT MET" satırı@13eb089) | GH contents GET |
| Stage-5 | **CLOSED** (satır79) / genel **NOT MET** (satır181) | GH contents GET |
| Git yazımı / worktree değişikliği / test / simülasyon | **0 /0 /0 /0** (bu faz) | araç kayıtları |
| GitHub erişimi | yalnız GET | tüm `gh api` |
| Gate5 MET? Stage-5 açıldı mı? Fiziksel doğrulama mı? | **HAYIR / HAYIR / HAYIR** | brief koşulu |

---

## §8 Nihai rapor biçimi (Faz0G.3 kapsamı)

### 1. Tamamlananlar
- Üç yeni rapor: `…CLASSIFICATION_v1.0.3.md`, `…CHANGELOG_v1.0.3.md`, `…0H…v1.0.1.md` (önceki sürümler korunarak).
- Düzeltme A: test/source lineage **VERIFIED** (yalnız doğrudan commit bağlantısı), plan **PARTIAL**, KZ script içerik **PARTIAL** / producer **PARTIAL (dolaylı)**, NPZ producer **UNRESOLVED** — hepsi somut kanıtla.
- Düzeltme B: f8/f32 **koşullu** ifadesi birebir uygulandı; genişletilmiş "kesinlikle değişmedi" iddiası kaldırıldı; settled etkisizliği yalnız karşılaştırılan değer+Stage-1 grid kapsamına daraltıldı.
- Düzeltme C:8 özgün JSON için dört-noktalı ihtiyatlı ifade birebir uygulandı; mutlak "kalıcı kayıp/yok" hümleri kaldırıldı.
- Düzeltme D: D1 (`29=13+10+6`) ve D2 (yedek23/23) **ayrı denetim** olarak ayrıldı.
- Çapraz-rapor tutarlılık taraması (§7 brief): RESOLVED/VERIFIED/PARTIAL/UNRESOLVED/LOST/MISSING/producer/lineage/pre-loss/byte-equal/canonical kullanımları bağlamıyla denetlendi; §1'e dört ayrım-maddesi eklendi.
- Son-durum yeniden doğrulaması (§7).

### 2. Kısmen tamamlananlar
- plan/kz içerik-lineage: WT→git halkaları **çözülmedi** (PARTIAL).
- NPZ/KZ-script **producer** lineage: doğrudan kanıt yok → PARTIAL/UNRESOLVED (yeni kanıt olmadan kapanmaz).
- ACCEPTANCE/CB ara-commit halkaları tek-tek çekilmedi.

### 3. Kalan tarihsel belirsizlikler
- #2/#4/#13 özgün köken: **PARTIALLY_UNKNOWN / LINEAGE_UNRESOLVED**.
-8 özgün pre-loss JSON içeriği: denetlenen kaynaklarda yeniden elde edilemedi (hash'ler korunlu).
- NPZ orijinal-üretici sürümü: NOT RECORDED/UNRESOLVED.
- Eski-faz hash kayıtlarındaki2 hata (ACCEPTANCE/test) düzeltildi; arbitraj için özgün yedek kopyalar artık yok (içerik kayıtları diff-21/92 ile tutarlı).

### 4. Raporlar arası tutarlılık
- Üç rapor da aynı etiket sözlüğünü ve §1 ayrım-maddelerini paylaşır; `29=13+10+6` üç raporda aynı; `23/23` ayrı kapsam olarak aynı; Düzeltme B/C cümleleri sınıflandırma + changelog +0H raporunda birebir aynı; NPZ producer = UNRESOLVED, test lineage = VERIFIED (kapsamlı) her yerde aynı.

### 5. Hash ve dosya envanteri
Yeni raporların tam SHA256'ları ve satır sayıları nihai rapor bölümünde (§10) listelenir; korunan önceki sürümler dizinindedir.

### 6. Sonuç + Sonraki Adım
- **Sonuç:** Uzlaştırma tamamlandı; **yeni bilimsel kanıt eklenmedi**; yalnız mevcut kanıtın yorum/sınıflandırma kalitesi artırıldı. Hiçbir kapı değişmedi (Gate5 NOT MET, Stage-5 CLOSED, PR #36 OPEN, HEAD sabit).
- **Sonraki Adım (öneri, başlatılmaz):** (a) NPZ/KZ-producer için tek doğrudan kanıt arayışı: üretim-logu/CI kaydı (varsa); (b) #4/#13 için özgün üretim kaydı sağlanana kadar UNKNOWN korunur; (c) kullanıcı onayıyla kanonik referanstan repo-dışı yedek (§6.2).

*— Faz 0H.1 raporu v1.0.1 sonu —*
