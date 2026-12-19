# SHA256 manifest sınıflandırma defteri — 2026-12-19

Bu defter `reports/SHA256SUMS_2026-12-18.txt` (yeniden üretilen manifest) ile
`reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt` (korunan kayıp-öncesi envanter) arasındaki
her dosyanın sınıfını belgeler. Manifest fazı 7 adım (kullanıcı onayı) sırasıyla uygulanır.

## Koruma beyanı (adım1)

- PRE_LOSS dosyası **byte-identical** kopyadır, hiçbir koşulda yeniden yazılmaz:
  sha256 `8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318`.
- Bu hash üç yerde aynı: çalışma ağacı, `git show f7ca891:…` ve PRE_LOSS kopyası.
- Git geçmişi de aynı içeriği taşır (`d5362e1`..`f7ca891`): çift yedek.

## Dayanıklılık olayı (2026-12-19 re-provision) — şeffaflık kaydı

- Oturum başında workspace re-provision ile HEAD tabana (`55668f0`) döndü,
  remote-tracking ref silindi, çalışma ağacı stage-1 dönemi içeriğine regres oldu.
- 157 satırlık manifest o an çalışma ağacında **29 satırlık** stage-1 sürümüne dönmüştü;
  gerçek157-satır sürüm git geçmişinde track'li olduğu için `fetch + reset --hard FETCH_HEAD`
  ile eksiksiz geri alındı (kayıp yok). Doğrulanmış reçete dördüncü kez çalıştı.
- **Gerçek kayıp:** `reports/kz_stage1/*.summary.json` + `stage1_pilot_summary.json` (8 dosya)
  hiç commit'lenmedi ve artık diskte yok (muhtemelen daha önceki workspace reset'lerinden biri).
  Orijinal hash'leri `6ef9632` sürümündeki29-satır manifestte korunur (aşağıda LOST bölümü).
  Bilimsel kayıt stage-1 raporunda (`reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md`) ve
  npz'lerde yaşamaya devam eder; özet JSON'lar npz'den yeniden üretilebilir (gelecek iş).

## Sınıf özet

| Sınıf | Adım | Anlamı |
|---|---|---|
| **O** | Orijinal | PRE_LOSS ile hash **aynı** — dosya değişmemiş orijinal çıktı |
| **A** | Tashih edilmiş | Yol PRE_LOSS'ta var, hash farklı — bilinçli kurtarma revizyonu (neden aşağıdaki tablo) |
| **R** | Yeniden inşa | 68 kayıp özet JSON — NPZ'den yeniden üretildi; **orijinal çıktı değildir**,
|  |  | her dosyanın `provenance.original_json_available=false` alanı kanıtıdır |
| **N** | Yeni | Envanter sonrası eklenen kurtarma araçları (rebuild script'leri + matris dokümanı) |
| **LOST** | Kayıp | DISKTE YOK, git'te yok — hash'leri yalnızca tarihi kayıt (stage-1 özetleri) |

Toplam yeni manifest girdisi: **161** (O=86, A=3, R=68, N=4); eksik yol: 0.

## A sınıfı (tashih edilmiş) — PRE_LOSS hash → güncel hash

| Dosya | Öncesi (PRE_LOSS) | Şimdi | Not |
|---|---|---|---|
| `reports/PTUM_GATE5_STAGE3_2026-12-18.md` | `8a346d39c5c11f82…` | `c86a79904db23343…` | kurtarma revizyonu (9723bb9/d5362e1) |
| `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` | `6784a5869bbf1f41…` | `2b734ee073bfbd9e…` | kurtarma revizyonu (9723bb9/d5362e1) |
| `PTUM_10_OF_10_ACCEPTANCE.md` | `914a6219b61563f9…` | `69598c7b9cb67b13…` | kurtarma revizyonu (9723bb9/d5362e1) |

## R sınıfı (yeniden inşa) — orijinal hash yalnızca referans

Aşağıdaki `Öncesi` hash'leri **kayıp-öncesi orijinal dosyaların** hash'leridir; güncel dosyalar
bunlardan **farklıdır** (yeniden inşa). Yeni manifestte bu yolların hash'leri güncel değerdir —
yani manifest üzerinden `sha256sum -c` geçmek bu dosyaları orijinal KANITLAMAZ.

| Dosya | Öncesi (orijinal, referans) | Şimdi (yeniden inşa) |
|---|---|---|
| `reports/kz_stage2/L16N16_s11.summary.json` | `a514dd01d565b733…` | `74e8158ee01d5ba4…` |
| `reports/kz_stage2/L16N16_s12.summary.json` | `4a0a938a42ca03e9…` | `4b7b8ce2a833e9f9…` |
| `reports/kz_stage2/L16N16_s13.summary.json` | `b542c3c28f3f3774…` | `1bd6dc10cdef5ab5…` |
| `reports/kz_stage2/L16N24_s11.summary.json` | `45ae323aeaa2a228…` | `d2d548b7b308001a…` |
| `reports/kz_stage2/L16N24_s12.summary.json` | `723200b26d8d2d63…` | `07de49cd4d4db4c3…` |
| `reports/kz_stage2/L16N24_s13.summary.json` | `c0d310412a214200…` | `f0bbbe3819aee376…` |
| `reports/kz_stage2/L16N32_s11.summary.json` | `a51ac030be47aeb3…` | `cc5a72b58fe6af5f…` |
| `reports/kz_stage2/L16N32_s12.summary.json` | `d506d5e499ad4213…` | `713f87a4c51b6480…` |
| `reports/kz_stage2/L16N32_s13.summary.json` | `00c2fb1ac889aa29…` | `b76ab968552405cd…` |
| `reports/kz_stage2/L16N48_s11.summary.json` | `79563a4c3ac9b0b8…` | `a0fb52693b5d9f7a…` |
| `reports/kz_stage2/L16N48_s12.summary.json` | `5802d21e67e2bfa2…` | `06764df646643acd…` |
| `reports/kz_stage2/L16N48_s13.summary.json` | `811640cb6556fd53…` | `f13573af6fda4ab9…` |
| `reports/kz_stage2/L16N64_s11.summary.json` | `86da43136e24ac42…` | `2946d4cc4e59e4ad…` |
| `reports/kz_stage2/L16N64_s12.summary.json` | `dcc2c0b4b5a6084e…` | `0ad7fcfdd8c316eb…` |
| `reports/kz_stage2/L16N64_s13.summary.json` | `dde332088a3a7d49…` | `44ff72c143bad95a…` |
| `reports/kz_stage2/L24N48_s11.summary.json` | `83c0c44b695818a8…` | `a57dbda45993a2b3…` |
| `reports/kz_stage2/L24N48_s12.summary.json` | `b634919908b62c86…` | `a9e442ec94b127f0…` |
| `reports/kz_stage2/L24N48_s13.summary.json` | `c45afe600959f2c2…` | `73b8cbfa8dfa28c2…` |
| `reports/kz_stage2/L32N64_s11.summary.json` | `b5a87e75a14de73c…` | `93dfab192567c287…` |
| `reports/kz_stage2/L32N64_s12.summary.json` | `cb2932ebad7b04e4…` | `c3e40fb4efc73df5…` |
| `reports/kz_stage2/L32N64_s13.summary.json` | `374a026a8ad2f906…` | `4c29e54cfeee0475…` |
| `reports/kz_stage2/stage2_matrix_summary.json` | `f820fce7f36d82d9…` | `4b46ecb285962089…` |
| `reports/kz_stage3/APC_PC100_s11_n36.summary.json` | `56592009db65ebe9…` | `4f89df2cc55f9016…` |
| `reports/kz_stage3/APC_PC100_s11_n48.summary.json` | `ae1d972dae3b572b…` | `e652ac8b6d24fa03…` |
| `reports/kz_stage3/APC_PC100_s12_n36.summary.json` | `8184636da639ddaa…` | `24e04896e091c833…` |
| `reports/kz_stage3/APC_PC100_s12_n48.summary.json` | `b49194368f148870…` | `bfccd2fab16b6fe9…` |
| `reports/kz_stage3/APC_PC100_s13_n36.summary.json` | `74a63bede2ca90e0…` | `d0803c4b7ccfd9ff…` |
| `reports/kz_stage3/APC_PC100_s13_n48.summary.json` | `edf3717495d31fcf…` | `65fe7ba73ee2510a…` |
| `reports/kz_stage3/APC_PC17_s11_n36.summary.json` | `b2b611375faf77bd…` | `5824abf4195a2e30…` |
| `reports/kz_stage3/APC_PC17_s11_n48.summary.json` | `c4c59f327bb55b6d…` | `1bdcd76ad7a16b45…` |
| `reports/kz_stage3/APC_PC17_s12_n36.summary.json` | `8242450826d9ab59…` | `ddd2daf3b642a7da…` |
| `reports/kz_stage3/APC_PC17_s12_n48.summary.json` | `9795d83856caf1e4…` | `2663b3925c465169…` |
| `reports/kz_stage3/APC_PC17_s13_n36.summary.json` | `d008e3e20c1a2406…` | `e254179bc2500114…` |
| `reports/kz_stage3/APC_PC17_s13_n48.summary.json` | `672a4e4e0e3838ee…` | `fd10ec598fda58e4…` |
| `reports/kz_stage3/A_B0_s11_n36.summary.json` | `0eebf7177319eec1…` | `d22340870173161e…` |
| `reports/kz_stage3/A_B0_s11_n48.summary.json` | `0435620f5cc65677…` | `354c65f936ca6dcc…` |
| `reports/kz_stage3/A_B0_s12_n36.summary.json` | `5f5a23559ecc2e85…` | `04feb759afabd48e…` |
| `reports/kz_stage3/A_B0_s12_n48.summary.json` | `6e17b6607ffdcec1…` | `2d4f4ef3a8d89978…` |
| `reports/kz_stage3/A_B0_s13_n36.summary.json` | `31f6a64d8d4348b6…` | `b6810fcb80e36214…` |
| `reports/kz_stage3/A_B0_s13_n48.summary.json` | `e914749a33fcc39d…` | `c98122ccf27f7b08…` |
| `reports/kz_stage3/A_B1_s11_n48.summary.json` | `84a16479bd20388b…` | `adc6dedfbc5bda44…` |
| `reports/kz_stage3/A_B1_s12_n48.summary.json` | `aef8087a353f131a…` | `631e97f5839bda70…` |
| `reports/kz_stage3/A_B1_s13_n48.summary.json` | `55a6a95903f394d6…` | `ad695b9445e144de…` |
| `reports/kz_stage3/A_B2_s11_n36.summary.json` | `bd17e739579bd5e4…` | `968ef4111174c132…` |
| `reports/kz_stage3/A_B2_s11_n48.summary.json` | `12cf5c31e0394ad2…` | `f19b4c5b667b450e…` |
| `reports/kz_stage3/A_B2_s12_n36.summary.json` | `ee99b7bfb86a31be…` | `c423e92221c887b0…` |
| `reports/kz_stage3/A_B2_s12_n48.summary.json` | `211e9fb2aecadf55…` | `3cff923d3375d7a6…` |
| `reports/kz_stage3/A_B2_s13_n36.summary.json` | `b2fa58e9f41fcfb5…` | `aa66e8703bee7aeb…` |
| `reports/kz_stage3/A_B2_s13_n48.summary.json` | `0d53fc5a1de41532…` | `694eb84e540d1445…` |
| `reports/kz_stage3/A_B3_s11_n48.summary.json` | `edda332515022037…` | `987b397feb5a1573…` |
| `reports/kz_stage3/A_B3_s12_n48.summary.json` | `826be7490512ede9…` | `47449fd7148303d0…` |
| `reports/kz_stage3/A_B3_s13_n48.summary.json` | `ca241f071087dfcd…` | `f837d2c2cdd34a23…` |
| `reports/kz_stage3/A_B4_s11_n48.summary.json` | `5b0154924db0ac9a…` | `1843023fb37fad9d…` |
| `reports/kz_stage3/A_B4_s12_n48.summary.json` | `443af06157ee5850…` | `596aedee07cb90d9…` |
| `reports/kz_stage3/A_B4_s13_n48.summary.json` | `7492b6271f3cc462…` | `4a7395c3b33766fb…` |
| `reports/kz_stage3/B_B0_s11_n48.summary.json` | `76c6089a3bbc087c…` | `dd8ab9cc2c437688…` |
| `reports/kz_stage3/B_B0_s12_n48.summary.json` | `245f7239fec0c3ed…` | `7f49709741884fb1…` |
| `reports/kz_stage3/B_B0_s13_n48.summary.json` | `6f3c8f67825b6a53…` | `60c36a041f1ae48a…` |
| `reports/kz_stage3/B_B2_s11_n48.summary.json` | `c0f71d1b84c1c706…` | `dfb520aacb86e85b…` |
| `reports/kz_stage3/B_B2_s12_n48.summary.json` | `b444c071c058ef2d…` | `71dc3681b644c966…` |
| `reports/kz_stage3/B_B2_s13_n48.summary.json` | `eb15c6f4f4103133…` | `8d85dfef79f49ec5…` |
| `reports/kz_stage3/B_B4_s11_n48.summary.json` | `33a809369c734e2b…` | `601a3a14d6bc789b…` |
| `reports/kz_stage3/B_B4_s12_n48.summary.json` | `97adba86785b8b4d…` | `06baf1f11058a5ad…` |
| `reports/kz_stage3/B_B4_s13_n48.summary.json` | `2ce2e5d48669a351…` | `7807758c2a01bd14…` |
| `reports/kz_stage3/B_PC100_s11_n48.summary.json` | `57e0de0ecfa7d444…` | `8ace58544d2a9a0d…` |
| `reports/kz_stage3/B_PC100_s12_n48.summary.json` | `4debd00d47ee5f57…` | `319876fcee8d0c84…` |
| `reports/kz_stage3/B_PC100_s13_n48.summary.json` | `bc65e8fbbca59f9b…` | `3ac3080802ca1d63…` |
| `reports/kz_stage3/stage3_matrix_summary.json` | `470ae6baaa75fc51…` | `687057d6f71e54fc…` |

## N sınıfı (envanter sonrası yeni)

| Dosya | sha256 | Açıklama |
|---|---|---|
| `rebuild_stage2_summaries.py` | `5bd98a07c5ad8e7c…` | Stage-2 özet yeniden inşa betiği |
| `rebuild_stage3_summaries.py` | `2e2c1696e88e4200…` | Stage-3 özet yeniden inşa betiği |
| `fixup_stage2_summary.py` | `989eed77e065fd84…` | Stage-2 düzeltme betiği |
| `reports/PTUM_JSON_RECOVERY_MATRIX_2026-12-18.md` | `975b1cbf8f2aaf0e…` | Saha-sınıflandırma matris dokümanı (§1.3/§1.4, §4.3, §5, §6, §7) |

## LOST (diskte/gitte yok) — orijinal hash'ler yalnızca tarihi kayıt

Kaynak: `6ef9632` sürümündeki29-satır manifest (`git show 6ef9632:reports/SHA256SUMS_2026-12-18.txt`).

| Dosya | Orijinal hash (6ef9632) |
|---|---|
| `reports/kz_stage1/quench_start_1p10.summary.json` | `ebb47610aa2191d2…` |
| `reports/kz_stage1/quench_velocity_-0p1.summary.json` | `1a969bf2c32cb7b0…` |
| `reports/kz_stage1/resolution_N12.summary.json` | `9b79480947e7f762…` |
| `reports/kz_stage1/resolution_N16.summary.json` | `d2ba0d8b67580f76…` |
| `reports/kz_stage1/resolution_N8.summary.json` | `c2fa25a0c0195636…` |
| `reports/kz_stage1/seed_12.summary.json` | `0e2999a0f9bb4e5b…` |
| `reports/kz_stage1/seed_13.summary.json` | `4b967a4cfaca5f4d…` |
| `reports/kz_stage1/stage1_pilot_summary.json` | `56e41b616d121514…` |

Toplam LOST: 8 dosya. Bunlar yeni manifestte girdi DEĞİLDİR (dosya mevcut değil).

## Kapsam notu

- Yeni manifest = PRE_LOSS kapsamı (157 yol: raporlar + kz_stage1/2/3 arşivi +2 kök doküman)
  + kullanıcı kapsam uzantısı (3 kurtarma betiği + matris dokümanı) =161 girdi.
- Stage-2/3 NPZ'ler (21+51) ve stage-1 NPZ'ler (7) O sınıfı olarak manifestte; hepsi git'te track'li.
- Eski29-satır manifestin daha geniş kök kapsamı (main.tex, requirements-ci.txt, gate5 audit kodu,
  stage-1 test'leri) bu manifestte taşınmadı; bu dosyalar git'te track'li olduğundan bütünlükleri
  git tarafından zaten korunur.

## Bütünlük ≠ özgünlük uyarısı (adım4 bağlayıcı)

Bu manifestteki hash'ler dosyaların **şu anki bütünlüğünü** kanıtlar. R ve A sınıfı dosyalar için
**orijinal deney çıktısı olduklarını KANITLAMAZ** — kanıt her JSON'un kendi
`provenance`/`reconstruction_status` alanındadır (yoksa: `original_json_available: false`).
Gelecekte yeniden üretim: `rebuild_stage2_summaries.py` / `rebuild_stage3_summaries.py`
(kullanım ve sınıf kuralları: `reports/PTUM_JSON_RECOVERY_MATRIX_2026-12-18.md`).

## Bağımsız ikinci okuma (adım5) — GEÇTİ

İki farklı implementasyon, aynı sonuç:

1. `sha256sum -c reports/SHA256SUMS_2026-12-18.txt` → **161/161 OK, exit 0**
   (`#` başlık satırları araç tarafından destekleniyor).
2. Ayrı python doğrulayıcısı (farklı parse/yol): `SECOND-READ-PASS entries=161 O=86 A=3 R=68 N=4 pre=157`;
   küme denklemi (yeni = PRE_LOSS ∪ N, kesişim boş), PRE_LOSS byte-identical
   (`git show f7ca891:…` == disk, sha `8c4c6266…` sabit), her R yolunun orijinal hash'i
   PRE_LOSS'ta korunuyor, defter her R yolunu ve sayaçları içeriyor.

## Test sonucu (adım6) — GEÇTİ

- Tarih: 2026-12-19 · Komut: `/tmp/ptum-venv/bin/python -m pytest tests/ -q`
- Sonuç: **550 passed, 3 skipped** (235.59s) — re-provision sonrası venv yeniden
  kuruldu (`requirements-ci.txt`, numpy 2.4.6); sonuç kurtarma öncesiyle birebir aynı.

