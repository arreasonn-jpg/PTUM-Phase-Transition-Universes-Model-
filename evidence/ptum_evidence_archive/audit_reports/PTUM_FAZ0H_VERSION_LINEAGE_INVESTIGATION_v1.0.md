> **STATUS: RECONSTRUCTED_FROM_PRIOR_AUDIT_CONTEXT**
> Bu dosya, ~10:51 (2026-12-23) ortam yeniden-provizyonunda silinen önceki sürümün **oturum bağlamından yeniden yazılmış** kopyasıdır; orijinal tarihsel dosyanın byte-eşdeğeri olduğu KANITLANMAMIŞTIR ve tarihsel orijinal olarak sunulmaz. Yeniden-öncesi bilinen hash: `a2d879adc6ad2fa9db1e4c86b1ea563df760c702789e6430283a4c1dbfd9aa9e` (Faz0G.3 kayıt değeri). İşaret eklendikten sonraki hash arşiv künyesinde kayıtlıdır.

# PTUM Faz 0H.1 — Version & Lineage Investigation **v1.0**

- **Tarih:** 2026-12-23 (UTC).
- **Kapsam:** Kanonik `13eb089`'dan plan+kz (ve tamamlayıcı dosyalar) GitHub API **GET-only** ile indirildi; worktree legacy ile diff'lendi ve C2/C3/D/E/F uygulandı. Bu aşama **salt-inceleme**tir: git yazımı yok, worktree değişikliği yok, test/simülasyon yok, ortam onarımı yok, PR #36 merge yok, Gate5/Stage-5 değişikliği yok, fiziksel doğrulama yok.
- **Kapsam sınırı (binding):** Stage-2/3 kapsam-aşan hüküm verilmez; eksik alan tahmin edilmez → `NOT RECORDED`; yedek kurulumu **başlatılmaz** (yalnız kaynak-önerisi kaydedilir).
- **Çıktı dizini (repo-dışı):** `/home/user/PTUM_AUDIT_OUTPUT/`.

---

## §0 Başlangıç doğrulaması — **PASSED** (2026-12-23 05:34)

| Kontrol | Sonuç | Kanıt |
|---|---|---|
| HEAD | `55668f07e88dc146673e8d9e011117c0bd94ac4b` | `git rev-parse HEAD` |
| git status | **17 satır** (8 M + 9 ??) | `git status --porcelain` (brief'in beklediği17 ile aynı) |
| Worktree kanıt dosyaları | **23/23 hash-doğrulandı** (Faz0F değerleriyle aynı) | Batch-1 `sha256sum` çıktısı (05:34) |
| Kanonik commit erişilebilir | `13eb089f2946a9405150947c343149a053447550` var, tarih 2026-12-22T18:16:42Z | GH `commits/13eb089` |
| PR #36 | **open**, `merged_at=null`, head=`13eb089f2946`, base=main | GH `pulls/36` |
| Git yazımı / worktree değişikliği | **0 / 0** (tüm dosya mtime'ları 05:14:53 = provisioning) | `stat` + `git reflog` (yalnız 05:14 clone+checkout) |

**Not (oturum-içi ortam olayı):** Batch-1'de var olan `evidence_backup_faz0A_2026-12-22/` dizini ~05:35–05:47 arasında (bu oturumun araçlarıyla değil, dış bir süreçle) silinmiştir. Etkisi §4/§6'da; raporlar bu kaybı `NOT RECORDED` olarak işler, onarmaz.

---

## §1 Kanonik erişim envanteri (GH GET-only, bu oturum)

| İndirilen (ref=`13eb089…`) | Byte | SHA256 (tam) |
|---|---|---|
| `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` | 18.575 | `2b734ee073bfbd9e489d6672868b9ae154f38a43851edb8b0a71fd0b8833a0d1` |
| `ptum_gate5_kz_stage1.py` | 41.102 | `67cc59bb13a23dde4ce233e9e25c84f79ea39a664afe627747f7a079dfc6cea3` |
| `reports/SHA256SUMS_2026-12-18.txt` (kanonik manifest; ref `13eb089`) | 23.441 (220 satır =3 yorum + **213 hash satırı**) | `138567ea215fa5ef3a5335dfdc460233c0d609589b520983bc0c57f45d942159` |
| `PTUM_10_OF_10_ACCEPTANCE.md` | 270.022 | `290a5afe94d3af7e22abc6e621ae924f895aaaba00bbd413458b93644236d1b0` (blob `7c623b81a076…`) |
| `FINAL_SUMMARY.md` | 10.648 | `b4d2468aa2830f69da05248f30f6bad97e6a9485db9e3a69399913f09b804f6c` |
| `PTUM_CLAIM_BOUNDARY.md` | 159.434 | `76bb27c8d4e48ed07c450eada1396c1a8ec5679bce3b64f0dc9d2166e02a7fdb` |
| `tests/test_ptum_gate5_kz_stage1.py` | 15.420 | `29053782bbe9f47406d2106ff6a2467f4b543bebc708358c7cc03542c7bf83e5` (blob `a37895fa2592…`) |
| `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md` | 9.077 | `358c899ddf13bd324e7a6e41722c68e5a3adc613d0d71e56d70e0556f6c55f59` |
| 8 summary JSON (`reports/kz_stage1/`) | 11.192–24.701 | manifest satırlarıyla birebir (§4) |
| `reports/kz_stage1/` ağaç envanteri (git/trees recursive) | 15 dosya | git-sha'lar manifest sha256'larıyla tutarlı (§4) |
| Geçiş ölçümleri (plan/kz/test @14 commit) | — | §5 zincir tabloları |

Bütün istekler `gh api` GET; POST/PUT/PATCH yok.

---

## §2 C2 — Plan diff'i (legacy → kanonik)

### §2.1 Sayı doğrulaması

- `diff <(kanonik) <(worktree) | grep -c '^[<>]'` = **141** (kanonik taraf127 + worktree taraf14) — önceki ortamın141'i ile **birebir aynı** ✓.
- Unified diff (`-U1`): **2 hunk** — `@@ -47,6 +47,54 @@` (durum-bloğu) ve `@@ -160,12 +208,77 @@` (Stage-3 bloğu). Worktree dosya11.979 B / kanonik 18.575 B.

### §2.2 Hunk sınıflandırması (brief'in6 kategorisi)

**Hunk-1 (Status bloğu; ~+48/−6):**
- **Evidence provenance:** "DESIGN COSTED — awaiting approval" → "EXECUTED + ANALYZED — PARTIAL (user-accepted)";21 çalıştırma, protokol parmak-izi `65caa222`, τ_c/τ_Q/sarı-makine sayıları, "raw NPZ/summaries lost in the 2026-12-18 workspace reset — REGENERATED" kayıp-yeniden-üretim anlatısı, "13,14,15 superseded" satırının "pre-loss transcription error, corrected 2026-12-18" düzeltmesi.
- **Experiment matrix:** yürütülen merdiven (L16×N{16,24,32,48,64} + L{16,24,32}N48 hacim-kolu), tohumlar **11/12/13** (+3×N64 olasılık-kolu).
- **Acceptance criteria:** "Verdict: PARTIAL (7-item checklist:6 met, convergence item partial)".
- **Editorial:** özgün tasarım bloğu "Design record below — retained as history" olarak korunur (silinmez, yeniden-etiketlenir).
- **Scientific design:** tasarım-niyeti korunmuş; **tasarım değerleri hunk-2'de kırpılıyor** (aşağıda).

**Hunk-2 (Stage-3 bloğu; ~+65/−12):**
- **Experiment matrix:** yürütülen tablo (A/APC/B grupları, B0–B4, PC17/PC100, tohum11/12/13, L24N48/N36,45 çalıştırma).
- **Numerical parameters:** ε_dom,min = `7.856523459032295×10²⁸ GeV³`, ΔV=2ε·vev, giriş `bias_over_mu3=ε/μ³`, PC seviyeleri (0.5/1/2/10 ε_dom) — yürütülen-matris parametreleri.
- **Acceptance criteria:** "Acceptance mapping (user's7) — all met, see report §6".
- **Evidence provenance:** sonuç başlıkları (R_A=1±4.0×10⁻⁵, PC1006/6 f10,0/6 neg0,45/45, resid ≤4.8×10⁻¹7), rapor göstergesi `reports/PTUM_GATE5_STAGE3_2026-12-18.md`, maliyet kaydı.
- **Editorial:** "Historical design note (pre-approval sketch)" — özgün tasarım maddeleri özetlenerek taşınır.

### §2.3 Bilimsel içerik ekleyen/çıkaranağır (C2 sorusunun cevabı)

- **EKLEYEN:** Her iki hunk da kanonik tarafa **bilimsel sonuç metni** ekler (Stage-2 sonuçları hunk-1'de, Stage-3 sonuçları hunk-2'de). Bunlar **Stage-2/3 kapsamıdır → bu rapor bunları doğrulamaz, yalnız sınıflandırır** (binding).
- **ÇIKARAN:** Hunk-2, özgün2D-tarafı bias-tasarım enumerasyonunu metinden çıkarır: `1.57e-8 μ³`, `2.8e-8 μ³`, ara onluklar `1e-6 / 1e-4 / 1e-2 μ³` ve özgün bariyer-paragrafı wording'i; yerine "same intent" özetli (`Historical design note`) ve fonksiyon adıyla (`_cusp_epsilon_max_over_mu3`) bariyer-kontrolü taşınır. **Sonuç: kanonik metinde bu beş sayısal tasarım değeri artık listelenmiyor** (niyet korunuyor, sayısal enumerasyon kayboluyor) — kayıt dışı bırakılmaz, burada işaretlenir.
- **DEĞİŞTİRMEYEN:** Tasarım bloğu hunk-1'de tarihsel-kayıt olarak korunur; barrier-intact koşulunun anlamı korunur.

---

## §3 C3 — KZ diff'i (15 satır,6 ölçüt)

### §3.1 Ölçüt-1: Sayı doğrulaması
`diff | grep -c '^[<>]'` = **15** (kanonik12 + worktree3) ✓; **2 hunk**: `@@ -545,5 +545,14 @@` (9 ek/3 sil) ve `@@ -713,3 +722,3 @@` (1/1). Önceki ortamın15'i ile aynı ✓.

### §3.2 Ölçüt-2: Etkilenen kapsam
Her iki hunk da **yalnız `run_kz_stage1` fonksiyonu içinde** (`def run_kz_stage1` satır473). Diff'te **RHS solver, initial conditions, seed seçimi, tau-grid, quench, bias satırları YOK**.

### §3.3 Ölçüt-3: Hunk-1 (settled penceresi) — sayısal etki
- Eski: `settled = slice(int(0.8 * variance.size), None)` → yeni: mutlak `tau_grid ∈ [16.0, 20.0]` maskesi (+pencere boşsa eski kurala fallback) +5 satır açıklama yorumu ("Verified 2026-12-18 … reproduces the accepted Stage-2 tau_form rung means … fraction-of-array slice drifted to tau ~17.5 on (0,40) runs").
- **Stage-1 verisi için kanıtlanmış etki = YOK:** Stage-1 NPZ'leri `tau=(81,), [0,20], adım2` (bu oturum header okuması). `int(0.8×81)=64` ↔ `tau[64]=16.0`, `tau[80]=20.0` → eski dilim indeks64..80 = yeni maske indeks64..80 → **birebir aynı indeks kümesi**, aynı `late_vev_sq`. (Yorum satırı da bunu "exactly the old last-20% slice" diye belgeliyor.)
- `(0,40)` matrislerde etki farklı olurdu; **Stage-1'de (0,40) çalıştırması yok** (7 NPZ tamamı [0,20]).

### §3.4 Ölçüt-4: Hunk-2 (dtype float→float32) — NPZ üretim etkisi
- `psi_history=np.asarray(result["psi"], dtype=float)` → `dtype=np.float32`. Bu, **NPZ'ye yazılan `psi_history` dizisinin arşiv-tipini** değiştirir (f64→f32).
- **Mevcut7 NPZ'de `psi_history` = `<f8`** (bu oturum, pure-python header okuması; shapes `(81,N,N,N)`, N∈{8,12,16}).
- **Mantıksal sonuç (kanıt):** kanonik `13eb089` kodu bu dosyaları **üretemezdi** (f4 yazardı) → **kanonik-sürüm-üretici hariç tutuldu** (negatif kanıt). Bu, "kanonik worktree'den farklı kod" teyidi olup **kesin üretici sürümü kanıtlamaz**: eski `dtype=float` (worktree `b6b57572…`) ile uyumlu, fakat başka eski sürümler de uyumlu → **üretici = NOT RECORDED / UNKNOWN** (kural: kanıtlanamıyorsa UNKNOWN; aynı şema ≠ aynı kod sürümü).
- Mevcut dosyalar üzerinde **geriye-dönük sayısal etki: YOK** (kanonik kod hiç çalışmadı).

### §3.5 Ölçüt-5: Tohum/IC etkisi
**YOK.** Diff'te seed/regeneration_key/IC satırı yok; JSON'ların `regeneration_key` alanları (seed=11/11/11/11/11/12/13, n, L=8.0, φ_i, φ̇_i) değişiklikten etkilenmez.

### §3.6 Ölçüt-6: Toplam hüküm (kanıtla)
- **Mevcut Stage-1 kanıt gövdesinde (7 NPZ +8 JSON + KZ raporu) sayısal değişiklik: YOK — kanıtlandı** (hunk-1 indeks-eşitliği; hunk-2 üretim-hiç-çalışmadı; hunk'lar Stage-2 sonrası eklenmiş: yorum satırı "accepted Stage-2 tau_form rung means" referansı → canonical kz, Stage-1 *çalıştırılmasından* sonra yazılmış).
- **Üretici kod sürümü: UNKNOWN / NOT RECORDED** (JSON'da alan yok, NPZ'de alan yok; yalnız kanonik-sürüm hariç-tutma kanıtı var).
- Her iki değişiklik de **raporlama/ölçüm-katmanındadır**; çözücü/IC/tohum-simitine dokunmaz.

---

## §4 D — Alan çıkarımı (7 NPZ + 8 JSON + KZ raporu + manifest)

### §4.1 NPZ (7) — metadata-only (bu oturum; hesaplama/simülasyon yok)

| Dosya | git-sha (tree@13eb089,12h) | Byte | SHA256 (manifest=WT) | tau | psi_history | Üretici-alanı |
|---|---|---|---|---|---|---|
| quench_start_1p10 | `dda78d68` | 1.107.923 | `4680c0d3…e780` | (81,) f8 [0,20] | (81,12,12,12) **f8** | **NOT RECORDED** |
| quench_velocity_-0p1 | `ed24854c` | 1.099.873 | `7d2e10b4…1527` | aynı | (81,12,12,12) f8 | NOT RECORDED |
| resolution_N12 | `8760a499` | 1.104.434 | `ca9e26d7…df97` | aynı | (81,12,12,12) f8 | NOT RECORDED |
| resolution_N16 | `dd935df1` | 2.596.026 | `3c9ebd5c…602c` | aynı | (81,16,16,16) f8 | NOT RECORDED |
| resolution_N8 | `31d02184` | 333.314 | `1ac3947b…9170` | aynı | (81,8,8,8) f8 | NOT RECORDED |
| seed_12 | `6511edf0` | 1.099.406 | `d2778375…6154a` | aynı | (81,12,12,12) f8 | NOT RECORDED |
| seed_13 | `37f97d7a` | 1.101.080 | `5fff52f5…e58f7` | aynı | (81,12,12,12) f8 | NOT RECORDED |

- 16 anahtar (örnek N8): `H_over_mu, Phi_final, Phi_initial, Phi_mean, Phi_variance, field_history_stride, pressure_total, psi_final, psi_history, psi_initial, psi_mean, psi_variance, rho_total, scale_factor, tau, wall_area_density_over_mu` — **seed/kod/sürüm alanı yok**.
- Toplam7 dosya = **8.442.056 byte** (KZ raporu "~8.4 MB" ifadesiyle tutarlı).
- **NPZ↔JSON bağlantısı:** JSON `raw_output_path = reports/kz_stage1/<label>.npz` → **yalnız yol referansı** (hash değil) → bağlantı **PARTIAL**; iki uçun hash'i ayrı ayrı kanonik manifestte (**kimlik VERIFIED, bağ PARTIAL**).

### §4.2 Summary JSON (8) — alan çıkarımı (kanonik metin, bu oturum)

| JSON | Byte | seed | regeneration_key | raw_output_path | code/git/producer/version alanları |
|---|---|---|---|---|---|
| quench_start_1p10 | 22.804 | 11 | `seed=11\|n=12\|L=8.0\|phi_i=1.1\|phidot_i=0.0` | var | **hepsi NOT RECORDED (anahtar yok)** |
| quench_velocity_-0p1 | 24.566 | 11 | `…phi_i=1.05\|phidot_i=-0.1` | var | NOT RECORDED |
| resolution_N12 | 23.484 | 11 | `…n=12…phi_i=1.05` | var | NOT RECORDED |
| resolution_N16 | 24.701 | 11 | `…n=16…` | var | NOT RECORDED |
| resolution_N8 | 21.647 | 11 | `…n=8…` | var | NOT RECORDED |
| seed_12 | 23.796 | 12 | `seed=12\|n=12…` | var | NOT RECORDED |
| seed_13 | 23.191 | 13 | `seed=13\|n=12…` | var | NOT RECORDED |
| stage1_pilot_summary (pilot) | 11.192 | 11 (rows[]) | **NOT RECORDED** (üst düzeyde yok) | **NOT RECORDED** | NOT RECORDED |

- Ortak alanlar: `schema=ptum.gate5_kz_stage1`, `schema_version=1`, `stage=1`; solver `rtol=1e-07`, `atol=1e-09`, `field_history_stride=1`; `policy.bias_over_mu3=0.0`.
- **Orijinal-çalıştırma üretici sürümü hiçbir JSON'da yok → NOT RECORDED (tahmin yok).** Mevcut-içerik ucu: **`9ada298d`'de eklendi** (önceki commit `c52c686d`'e dosya yok; o commit'te hash'ler = kanonik — bu oturum gh ölçümü; commit mesajı "recover the8 lost Stage-1 summary JSONs from NPZ" = yeniden-üretim). #4/#13 (seed_12/seed_13): mevcut içerik kanonikte doğrulandı; **özgün (pre-loss) içerik kayıp, historical-origin bilinmiyor → PARTIALLY_UNKNOWN / LINEAGE_UNRESOLVED korunur; "üretildi" hükmü verilmez** (yeniden-üretim-olayı tarihsel-köken sorusunu kapatmaz).
- Kanonik ağaçta JSON byte'ları = indirilen byte'lar = manifest satırları (üçlü tutarlılık ✓).

### §4.3 KZ raporu (`reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md`,9.077 B, `358c899d…55f59`)

- **İki uç byte-equal ✓** (WT = GH@13eb089 = manifest satırı — üçlü doğrulama).
- İçerik-alanları: Stage-1 kabul durumu ("acceptance met, one measured limitation"),7/7 oluşum, τ_c/τ_Q/τ_form tablosu, enerji kalitesi (≤9.0e-17), `regeneration_key` tekrar-üretim iddiası,9 maddelik kontrol listesi (8 ✓ +1 "not established: box-saturated").
- **Üretim-alanı:** raporda `commit/sha256/producer/generated_by` alanı **YOK** (tam metin taraması, bu oturum); "SHA256 in the manifest" ifadesi manifest'e işaret eder, kendini/üretim-anını kanıtlamaz → **üretici-commit NOT RECORDED**.

### §4.4 Manifest

- **Kanonik (indirilen):** `reports/SHA256SUMS_2026-12-18.txt` (ref `13eb089`),23.441 B, **220 satır =3 yorum başlığı +213 hash satırı**, SHA256 `138567ea215fa5ef3a5335dfdc460233c0d609589b520983bc0c57f45d942159`. Satırlar: plan (`2b734ee0…`), KZ raporu (`358c899d…`),7 NPZ +8 JSON (§4.1/§4.2 hash'leri), Stage-2/3 NPZ/JSON'lar, FINAL, vb. → **manifest, dosyaların `13eb089`'daki kimliklerini kanıtlar; üretim parametresini/üretim-commitini KANITLAMAZ (binding).**
- **LOCAL manifest:** worktree `reports/SHA256SUMS_2026-12-18.txt` (29 hash satırı, tam SHA256 `f1132881623e18cdaa3f5921a77e0bed61823c988c6b4bd41343bb4b873e3885`) — Faz0A yedeğinin kaynağı; **içerik worktree'de mevcut** (önceki "kayıp" değerlendirmesi düzeltilmiştir).
- **Satır-karşılaştırması (bu oturum, YAPILDI):** LOCAL29 satırın **13'ü kanonikte birebir aynı**; **10'u farklı-hash**: plan (`d22e82f7…`↔`2b734ee0…`),8 JSON (pre-loss `ebb47610…` ailesi ↔ yeniden-üretim `db7a57c1…` ailesi), `reports/PTUM_INTEGRATED_LAYER_AUDIT_2026-12-10.md` (`73e82a95…`↔`881ddd31…`); **6 satır kanonikte yok**: `main.tex`, `requirements-ci.txt`, `ptum_gate5_consistency_audit.py`, `tests/test_ptum_gate5_consistency_audit.py`, `ptum_gate5_kz_stage1.py`, `tests/test_ptum_gate5_kz_stage1.py`. İki manifest **farklı belgelerdir** (29 vs213 satır) — byte-equal DEĞİLDİR.
- **PRE_LOSS kanıt dosyası (binding, doğrulandı):** kanonik `reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt` mevcut; SHA256 `8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318` (157 satır,16.661 B) — binding değeriyle **birebir**;8 Stage-1 JSON satırı **içermez** (özgün JSON içerikleri hiçbir manifestte yok → kalıcı kayıp).

---

## §5 E — Bağlantı matrisi

Durumlar: **VERIFIED / PARTIAL / NOT RECORDED / UNRESOLVED / NOT APPLICABLE**. (#4/#13 için unresolved süresince "üretildi" VERIFIED'ı verilmez.)

| Nesne | WT↔CAN içerik | Bağlantı durumu | Üretim/üretici bağı | Not |
|---|---|---|---|---|
| plan | FARKLI (141 satır) | **PARTIAL** — git-zinciri uçları-pinlenmiş VERIFIED (`6ef96322→…→13eb089`); WT-içerik (`d22e82f7`) hiçbir git-ağaçında yok → WT→git halkası **UNRESOLVED** | n/a (doküman) | Kanonik uç `2b734ee0…` |
| kz | FARKLI (15 satır) | **PARTIAL** — git-zinciri VERIFIED (`6ef96322=2736d372→…→13eb089=67cc59bb`); WT (`b6b57572`) git'e hiç girmedi → halka **UNRESOLVED** | n/a | C3 §3 |
| test_kz | FARKLI (92 satır) | **VERIFIED** — WT = git-e-eklenen ilk içerik (`6ef96322…9723bb9f`,4 uç); iki geçiş pinlendi (`a14464e4`, `9ada298d`); kuyruk `13eb089` | n/a | Zincir eksiksiz |
| 7 NPZ | **EŞİT** (manifest+tree+WT) | **VERIFIED** (kimlik, iki uç) | **UNRESOLVED** (üretici-sürüm; kanonik-kod hariç) | JSON↔NPZ bağ: **PARTIAL** (yol ref.) |
| 8 JSON | **EŞİT** (yedek↔kanonik, batch-1) | **VERIFIED** (kimlik); mevcut-içerik lineage **PARTIAL** (`9ada298d`'de eklendi) | **PARTIAL** — orijinal üretim NOT RECORDED; yeniden-üretim-commiti `9ada298d` VERIFIED; özgün içerik kayıp | WT'de yok → WT-uçu **NOT APPLICABLE** |
| KZ raporu | **EŞİT** (358c899d, üçlü) | **VERIFIED** | **NOT RECORDED** (üretim-commiti) | İçerik sabit → geçiş yok |
| FINAL_SUMMARY | **EŞİT** (diff=0) | **VERIFIED** | n/a | |
| ACCEPTANCE | FARKLI (21 satır) | **PARTIAL** (içerik-diff bu oturumda teyit; önceki-faz hash-kaydı düzeltildi) | n/a | Kanonik `290a5afe…` |
| CB | FARKLI (11 satır) | **PARTIAL** (diff teyitli; kanonik hash ilk kez bu oturumda) | n/a | Kanonik `76bb27c8…` |
| LOCAL manifest (WT `reports/SHA256SUMS_2026-12-18.txt`) | FARKLI (farklı belge) | **VERIFIED** — karşılaştırma YAPILDI (13/29 aynı,10 farklı,6 kanonikte yok; §4.4) | **UNRESOLVED** (özgün-içerik bağlamı) | Hash `f1132881623e18cd…` |
| Stage-2/3 NPZ/JSON (manifest'te ~70 satır) | WT'de yok | **NOT APPLICABLE** (23-dosya kapsamı dışı; hüküm yok) | — | Kapsam sınırı |
| #2 / #4 / #13 özet satırı | kanonik uçta VAR (mevcut içerik `9ada298d`'de pinli) | **PARTIALLY_UNKNOWN** (historical-origin) | **UNRESOLVED** (özgün üretim) | "üretildi" VERIFIED'ı verilmez; mevcut-içerik-üretimi ≠ tarihsel-köken |

---

## §6 F — Kararlar (yalnız kanıtla)

### §6.1 Dosya-bazlı karar tablosu

| Dosya | WT hash-doğrulama | Kanonikte? | Byte-equal? | Lineage çözümlü mü? |
|---|---|---|---|---|
| plan | ✓ `d22e82f7…de3c` | ✓ `2b734ee0…a0d1` | ✗ (141 satır) | **Kısmen** — git-içerik zinciri ✓; WT-içerik halkası ✗ |
| kz | ✓ `b6b57572…f019` | ✓ `67cc59bb…cea3` | ✗ (15 satır) | **Kısmen** — aynı gerekçe |
| test_kz | ✓ `5883cb65…ffc0c` | ✓ `29053782…83e5` | ✗ (92 satır) | **EVET** (her iki geçiş + uçlar pinli) |
| 7 NPZ | ✓ (batch-1 + bu oturum) | ✓ (manifest+tree) | **EVET** | **HAYIR** — üretici-sürüm NOT RECORDED (kanonik hariç) |
| 8 JSON | WT'de yok | ✓ (manifest+indirme) | yedek↔kanonik **EVET** (batch-1) | **Kısmen** — mevcut içerik `9ada298d`'de pinli; özgün içerik-kökeni **HAYIR** (kayıp) |
| KZ raporu | ✓ `358c899d…55f59` | ✓ (GH+manifest) | **EVET** | **EVET** (içerik sabit); üretim-commiti NOT RECORDED |
| FINAL | ✓ `b4d2468a…04f6c` | ✓ (GH, diff=0) | **EVET** | **EVET** |
| ACCEPTANCE | ✓ `56be3754…0a8b` | ✓ `290a5afe…d1b0` | ✗ (21 satır) | **Kısmen** (diff teyitli; eski hash-kayıtları düzeltildi) |
| CB | ✓ `187f5557…c723` | ✓ `76bb27c8…7fdb` | ✗ (11 satır) | **Kısmen** |
| LOCAL manifest | ✓ `f1132881623e18cd…` (WT dosyası) | farklı belge (`138567ea…`) | ✗ | karşılaştırma **VERIFIED** (13/29 aynı,10 farklı,6 kanonikte yok); özgün-içerik bağlamı UNRESOLVED |

### §6.2 Yedek yeniden-kurulumu — **kaynak-önerisi (KURULMAZ)**

- **Kaynak:** GitHub API, ref `13eb089f2946a9405150947c343149a053447550`.
- **Zaman:** kanonik commit anı **2026-12-22T18:16:42Z** (kanonik uç); Faz0A yedek-capture'ı (2026-12-22) artık fiziksel olarak yok.
- **Yöntem (öneri kaydı):** ≤1 MB dosyalar `contents` API; NPZ'ler (>1 MB — N16 =2.596.026 B) `git/blobs/<git-sha>` API veya `raw` uçları (contents API1 MB'da keser). Bütünlük çapası: kanonik manifest `138567ea…159` (213 hash satırı, her satır sha256).
- **Geri getirilemeyen (gerçek kalıcı kayıp):** yalnız8 **özgün (pre-loss) summary JSON'un içeriği** (hash'leri LOCAL manifestte korunur: `ebb47610aa21…`, `1a969bf2c32c…`, `9b79480947e7…`, `d2ba0d8b6758…`, `c2fa25a0c019…`, `0e2999a0f9bb…`, `4b967a4cfaca…`, `56e41b616d12…`); içerikleri hiçbir manifestte/commit'te/yedekte yok. Yedek-dizin kopyalarının (plan/kz/ACCEPTANCE/NPZ/KZ-raporu/LOCAL-manifest) **içerikleri geri getirilebilir** (worktree/kanonik kaynaklardan); silinmesi yalnız-Faz0A-yakalama-kanıtını götürdü (batch-1 hash kayıtları korunur).
- **Bu rapor kurulum BAŞTIRMADI, başlattırmaz** (binding). Öneri yalnız kayıt amaçlıdır.

---

## §7 Son durum doğrulaması (bu aşamanın sonunda)

| Öğe | Durum | Kanıt (bu oturum) |
|---|---|---|
| HEAD | `55668f07e88dc146673e8d9e011117c0bd94ac4b` — **değişmedi** | `git rev-parse` + reflog (yalnız 05:14) |
| git status | **17 satır** — worktree kanıtı değişmedi (mtime 05:14:53) | `git status --porcelain`, `stat` |
| PR #36 | **open**, `merged_at=null`, head=`13eb089f2946` — **merge edilmedi** | GH `pulls/36` GET |
| Gate 5 | **NOT MET** (ACCEPTANCE@13eb089'da107 "NOT MET" satırı) — **değişmedi** | GH contents GET |
| Stage-5 | **CLOSED** (STAGE5_CLOSURE@13eb089, satır79 "Kapanış: …CLOSED"; satır181 "Genel Gate 5: NOT MET") — **değişmedi** | GH contents GET |
| Git yazımı / worktree değişikliği / test / simülasyon | **0 / 0 /0 /0** | araç-kayıtları |
| GitHub erişimi | **yalnız GET** | tüm `gh api` çağrıları |
| Bu aşama Gate5'i MET yapar mı? / Stage-5'i açar mı? / fiziksel doğrulama mı? | **HAYIR / HAYIR / HAYIR** | brief koşulu, ihlal yok |

---

## §8 Nihai rapor biçimi (bu çalışmanın teslim başlıkları)

### 1. Tamamlananlar
- Başlangıç doğrulaması PASSED (HEAD/status/23 hash/kanonik commit/PR).
- C2: plan diff **141 satır /2 hunk** yeniden doğrulandı; her hunk6 kategoride sınıflandırıldı; bilimsel içerik ekleyen (Stage-2/3 sonuç metinleri — hüküm yok) ve çıkarılan (bias-tasarım sayısal enumerasyonu `1.57e-8/2.8e-8/1e-6/1e-4/1e-2`) maddeler kayda alındı.
- C3: kz diff **15 satır /2 hunk** /6 ölçüt; settled-değişikliği Stage-1 verisi için **etkisizliği kanıtlandı** (indeks eşitliği64..80); dtype değişikliği **kanonik-kodüreticisini hariç tuttu** (f8 vs f32); mevcut kanıt-gövdesinde sayısal etki **YOK**, üretici-sürüm **UNKNOWN**.
- D:7 NPZ +8 JSON + KZ raporu + manifest alan çıkarımı (`NOT RECORDED` kuralı uygulandı; tahmin yok) + LOCAL-manifest satır-karşılaştırması (13/29 aynı,10 farklı,6 kanonikte yok) + PRE_LOSS hash doğrulaması (`8c4c6266…e318` = binding).
- E: bağlantı matrisi tamamlandı (§5).
- F: dosya-bazlı kararlar + yedek yeniden-kurulum **kaynak-önerisi** (kurulmadı).
- Üç rapor yazıldı: `…v1.0.2`, `…CHANGELOG_v1.0.2`, `…0H…v1.0` (repo-dışı).

### 2. Kısmen tamamlananlar
- plan/kz lineage: git-içerik zinciri uçları-pinli; **worktree-içerik→git halkası çözülmedi** (dosyalar git'e içerik-değişmiş halde girdi).
- ACCEPTANCE/CB lineage: diff teyitli; önceki-faz hash kayıtları düzeltildi; ara-commit halkaları tek-tek çekilmedi.
- LOCAL manifest satır-karşılaştırması: **kanıt kaybı nedeniyle NOT RECORDED**.

### 3. Kalanlar
- #2/#4/#13 köken-soruları (**LINEAGE_UNRESOLVED / PARTIALLY_UNKNOWN** — bu aşamada çözülmedi, çözülmesi de beklenmiyor).
- NPZ/JSON **orijinal-üretici** kod sürümü (NOT RECORDED — yeni kanıt olmadan kapalı kalır);8 JSON'un **özgün (pre-loss) içeriği** kayıp (yalnız LOCAL-manifest hash'leri var).
- Stage-2/3 kapsamı: hiçbir hüküm üretilmedi (kapsam dışı).
- Kurulum/onarım/merge/kapı-değişikliği: **yapılmayacak** (binding).

### 4. Kritik Tutarsızlıklar
1. **Önceki-faz hash kayıtları2 dosyada hatalı:** ACCEPTANCE-kanonik `5beef500…` → gerçek `290a5afe…`; test-kanonik `967a928c…` → gerçek `29053782…` (diff sayıları21/92 tutarlı → içerik kayıtları doğru, hash kayıtları hatalı).
2. **Kanıt kaybı (düzeltildi):** `evidence_backup_faz0A_2026-12-22/` oturum-içi silindi (dış süreç) — LOCAL manifest **içeriği worktree'de duruyordu, karşılaştırma yapıldı** (13/29 aynı,10 farklı,6 yok); gerçek kalıcı kayıp =8 özgün pre-loss JSON içeriği. Ayrıca önceki-faz2 hash kaydı hatalı (satır1).
3. **Ortam-içi önceki-kayıt/ölçüm gerilimleri:** Faz0F "test@5cb5856=967a928c" kaydı vs bu oturum `a37895fa` ölçümü (bkz.1) — bu oturumun doğrudan API ölçümleri esas alındı.
4. (Bilgi) Worktree'de `reports/kz_stage1/` altında summary JSON'ları **hiç bulunmadı** (JSON'lar yalnız kanonik/yedektedir) — worktree-eksikliği değil, baştan-böyle.

### 5. Kanıt Zinciri Matrisi (özet)
plan: `d22e82f7`→(git yok)→`03277244@6ef96322`→`6784a586@d5362e10`→`2b734ee0@9723bb9f…13eb089` ·
kz: `b6b57572`→(git yok)→`2736d372@6ef96322`→`67cc59bb@d5362e10…13eb089` ·
test: `5883cb65@6ef96322…9723bb9f`→`e47fc4da@a14464e4`→`a37895fa@9ada298d…13eb089` ·
NPZ/JSON: `WT/yedek = kanonik manifest = kanonik ağaç` (byte-equal) · üretici: NOT RECORDED ·
KZ raporu/FINAL: `WT = kanonik@13eb089` (byte-equal) ·
ACCEPTANCE/CB: `WT ≠ kanonik` (21/11 satır) · manifest: `29 satır ≠ 213 hash satırı`, karşılaştırma **VERIFIED** (13/29 aynı,10 farklı,6 kanonikte yok) ·8 JSON: pre-loss (`ebb47610…`, içerik kayıp) → yeniden-üretim `9ada298d` (`db7a57c1…`) → `13eb089`.

### 6. Sonuç + Sonraki Adım
- **Sonuç:** Faz 0H.1, kanıt-kapsamı içinde **tamamlandı**: plan141/kz15 diff doğrulandı ve sınıflandırıldı, alan çıkarımı `NOT RECORDED` disipliniyle yapıldı, bağlantı matrisi ve kararlar yalnız kanıtla verildi; **hiçbir kapı değiştirilmedi** (Gate5 NOT MET, Stage-5 CLOSED, PR #36 OPEN, HEAD sabit).
- **Sonraki Adım (öneri, başlatılmaz):** (a) kullanıcı onayıyla kanonik `13eb089`'dan repo-dışı yedeği yeniden-kur (kaynak+zaman §6.2); (b) #4/#13 köken-soruları için yeni kanıt (üretim-logu/CI kaydı) sağlanana kadar LINEAGE_UNRESOLVED'ı koru; (c) önceki-faz raporlarındaki hatalı2 hash kaydı için erratum-notu (kullanıcı onayıyla).

*— Faz 0H.1 raporu v1.0 sonu —*
