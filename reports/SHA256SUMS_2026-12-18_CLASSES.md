# SHA256 manifest sınıflandırma defteri — 2026-12-19 (v2: Stage-1 kurtarması dahil)

Bu defter `reports/SHA256SUMS_2026-12-18.txt` (yeniden üretilen manifest) ile
`reports/SHA256SUMS_2026-12-18_PRE_LOSS.txt` (korunan kayıp-öncesi envanter) arasındaki
her dosyanın sınıfını belgeler. Manifest fazı7 adım (kullanıcı onayı) sırasıyla uygulanır.

## Koruma beyanı (adım1)

- PRE_LOSS dosyası **byte-identical** kopyadır, hiçbir koşulda yeniden yazılmaz:
  sha256 `8c4c62667029d547fa214fd4aa9ee575d142a331562945048d3d809b4f5ae318`.
- Bu hash üç yerde aynı: çalışma ağacı, `git show f7ca891:…` ve PRE_LOSS kopyası.
- Git geçmişi de aynı içeriği taşır (`d5362e1`..`f7ca891`): çift yedek.

## Dayanıklılık olayı (2026-12-19 re-provision) — şeffaflık kaydı

- Oturum başında workspace re-provision ile HEAD tabana (`55668f0`) döndü,
  remote-tracking ref silindi, çalışma ağacı stage-1 dönemi içeriğine regres oldu.
-157 satırlık manifest o an çalışma ağacında **29 satır** stage-1 sürümüne dönmüştü;
  gerçek157-satır sürüm git geçmişinde track'li olduğu için `fetch + reset --hard FETCH_HEAD`
  ile eksiksiz geri alındı (kayıp yok). Doğrulanmış reçete dördüncü kez çalıştı.
- **Kayıp → kurtarılan:** `reports/kz_stage1/` özet JSON'ları (8 dosya) hiç commit'lenmemişti
  ve re-provision öncesi diskte yoktu. Orijinal hash'leri `6ef9632` sürümündeki29-satır
  manifestte korunur. **2026-12-19'da NPZ'lerden yeniden üretildi** (sınıf R, aşağıdaki
  tablo; betik `rebuild_stage1_summaries.py`, rapor tablosuna karşı14+ gate + phase-2).
  Orijinal dosyalar hiçbir koşulda geri gelmez — yeniden inşa orijinal KANITI DEĞİLDİR.

## Sınıf özet

| Sınıf | Adım | Anlamı |
|---|---|---|
| **O** | Orijinal | PRE_LOSS ile hash **aynı** — dosya değişmemiş orijinal çıktı |
| **A** | Tashih edilmiş | Yol PRE_LOSS'ta var, hash farklı — bilinçli kurtarma revizyonu |
| **R** | Yeniden inşa |76 özet JSON (68 Stage-2/3 +8 Stage-1) NPZ'den yeniden üretildi;
|  |  | **orijinal çıktı değildir**; her dosyanın `reconstruction.provenance` alanı kanıtıdır |
| **N** | Yeni | Envanter sonrası eklenen kurtarma araçları (rebuild script'leri + matris dokümanı) |
| **LOST** | Kayıp özgün | Orijinal dosyalar hiçbir koşulda geri gelmez — hash'leri yalnız tarihi kayıt |

Toplam yeni manifest girdisi: **213** (O=86, A=3, R=76, N=48); eksik yol: 0.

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
Kaynak sütunu: Stage-2/3 = PRE_LOSS (157); Stage-1 = `git show 6ef9632:reports/SHA256SUMS_2026-12-18.txt` (29).

| Dosya | Öncesi (orijinal, referans) | Şimdi (yeniden inşa) | Kaynak |
|---|---|---|---|
| `reports/kz_stage2/L16N16_s11.summary.json` | `a514dd01d565b733…` | `74e8158ee01d5ba4…` | PRE_LOSS |
| `reports/kz_stage2/L16N16_s12.summary.json` | `4a0a938a42ca03e9…` | `4b7b8ce2a833e9f9…` | PRE_LOSS |
| `reports/kz_stage2/L16N16_s13.summary.json` | `b542c3c28f3f3774…` | `1bd6dc10cdef5ab5…` | PRE_LOSS |
| `reports/kz_stage2/L16N24_s11.summary.json` | `45ae323aeaa2a228…` | `d2d548b7b308001a…` | PRE_LOSS |
| `reports/kz_stage2/L16N24_s12.summary.json` | `723200b26d8d2d63…` | `07de49cd4d4db4c3…` | PRE_LOSS |
| `reports/kz_stage2/L16N24_s13.summary.json` | `c0d310412a214200…` | `f0bbbe3819aee376…` | PRE_LOSS |
| `reports/kz_stage2/L16N32_s11.summary.json` | `a51ac030be47aeb3…` | `cc5a72b58fe6af5f…` | PRE_LOSS |
| `reports/kz_stage2/L16N32_s12.summary.json` | `d506d5e499ad4213…` | `713f87a4c51b6480…` | PRE_LOSS |
| `reports/kz_stage2/L16N32_s13.summary.json` | `00c2fb1ac889aa29…` | `b76ab968552405cd…` | PRE_LOSS |
| `reports/kz_stage2/L16N48_s11.summary.json` | `79563a4c3ac9b0b8…` | `a0fb52693b5d9f7a…` | PRE_LOSS |
| `reports/kz_stage2/L16N48_s12.summary.json` | `5802d21e67e2bfa2…` | `06764df646643acd…` | PRE_LOSS |
| `reports/kz_stage2/L16N48_s13.summary.json` | `811640cb6556fd53…` | `f13573af6fda4ab9…` | PRE_LOSS |
| `reports/kz_stage2/L16N64_s11.summary.json` | `86da43136e24ac42…` | `2946d4cc4e59e4ad…` | PRE_LOSS |
| `reports/kz_stage2/L16N64_s12.summary.json` | `dcc2c0b4b5a6084e…` | `0ad7fcfdd8c316eb…` | PRE_LOSS |
| `reports/kz_stage2/L16N64_s13.summary.json` | `dde332088a3a7d49…` | `44ff72c143bad95a…` | PRE_LOSS |
| `reports/kz_stage2/L24N48_s11.summary.json` | `83c0c44b695818a8…` | `a57dbda45993a2b3…` | PRE_LOSS |
| `reports/kz_stage2/L24N48_s12.summary.json` | `b634919908b62c86…` | `a9e442ec94b127f0…` | PRE_LOSS |
| `reports/kz_stage2/L24N48_s13.summary.json` | `c45afe600959f2c2…` | `73b8cbfa8dfa28c2…` | PRE_LOSS |
| `reports/kz_stage2/L32N64_s11.summary.json` | `b5a87e75a14de73c…` | `93dfab192567c287…` | PRE_LOSS |
| `reports/kz_stage2/L32N64_s12.summary.json` | `cb2932ebad7b04e4…` | `c3e40fb4efc73df5…` | PRE_LOSS |
| `reports/kz_stage2/L32N64_s13.summary.json` | `374a026a8ad2f906…` | `4c29e54cfeee0475…` | PRE_LOSS |
| `reports/kz_stage2/stage2_matrix_summary.json` | `f820fce7f36d82d9…` | `4b46ecb285962089…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC100_s11_n36.summary.json` | `56592009db65ebe9…` | `4f89df2cc55f9016…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC100_s11_n48.summary.json` | `ae1d972dae3b572b…` | `e652ac8b6d24fa03…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC100_s12_n36.summary.json` | `8184636da639ddaa…` | `24e04896e091c833…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC100_s12_n48.summary.json` | `b49194368f148870…` | `bfccd2fab16b6fe9…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC100_s13_n36.summary.json` | `74a63bede2ca90e0…` | `d0803c4b7ccfd9ff…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC100_s13_n48.summary.json` | `edf3717495d31fcf…` | `65fe7ba73ee2510a…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC17_s11_n36.summary.json` | `b2b611375faf77bd…` | `5824abf4195a2e30…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC17_s11_n48.summary.json` | `c4c59f327bb55b6d…` | `1bdcd76ad7a16b45…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC17_s12_n36.summary.json` | `8242450826d9ab59…` | `ddd2daf3b642a7da…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC17_s12_n48.summary.json` | `9795d83856caf1e4…` | `2663b3925c465169…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC17_s13_n36.summary.json` | `d008e3e20c1a2406…` | `e254179bc2500114…` | PRE_LOSS |
| `reports/kz_stage3/APC_PC17_s13_n48.summary.json` | `672a4e4e0e3838ee…` | `fd10ec598fda58e4…` | PRE_LOSS |
| `reports/kz_stage3/A_B0_s11_n36.summary.json` | `0eebf7177319eec1…` | `d22340870173161e…` | PRE_LOSS |
| `reports/kz_stage3/A_B0_s11_n48.summary.json` | `0435620f5cc65677…` | `354c65f936ca6dcc…` | PRE_LOSS |
| `reports/kz_stage3/A_B0_s12_n36.summary.json` | `5f5a23559ecc2e85…` | `04feb759afabd48e…` | PRE_LOSS |
| `reports/kz_stage3/A_B0_s12_n48.summary.json` | `6e17b6607ffdcec1…` | `2d4f4ef3a8d89978…` | PRE_LOSS |
| `reports/kz_stage3/A_B0_s13_n36.summary.json` | `31f6a64d8d4348b6…` | `b6810fcb80e36214…` | PRE_LOSS |
| `reports/kz_stage3/A_B0_s13_n48.summary.json` | `e914749a33fcc39d…` | `c98122ccf27f7b08…` | PRE_LOSS |
| `reports/kz_stage3/A_B1_s11_n48.summary.json` | `84a16479bd20388b…` | `adc6dedfbc5bda44…` | PRE_LOSS |
| `reports/kz_stage3/A_B1_s12_n48.summary.json` | `aef8087a353f131a…` | `631e97f5839bda70…` | PRE_LOSS |
| `reports/kz_stage3/A_B1_s13_n48.summary.json` | `55a6a95903f394d6…` | `ad695b9445e144de…` | PRE_LOSS |
| `reports/kz_stage3/A_B2_s11_n36.summary.json` | `bd17e739579bd5e4…` | `968ef4111174c132…` | PRE_LOSS |
| `reports/kz_stage3/A_B2_s11_n48.summary.json` | `12cf5c31e0394ad2…` | `f19b4c5b667b450e…` | PRE_LOSS |
| `reports/kz_stage3/A_B2_s12_n36.summary.json` | `ee99b7bfb86a31be…` | `c423e92221c887b0…` | PRE_LOSS |
| `reports/kz_stage3/A_B2_s12_n48.summary.json` | `211e9fb2aecadf55…` | `3cff923d3375d7a6…` | PRE_LOSS |
| `reports/kz_stage3/A_B2_s13_n36.summary.json` | `b2fa58e9f41fcfb5…` | `aa66e8703bee7aeb…` | PRE_LOSS |
| `reports/kz_stage3/A_B2_s13_n48.summary.json` | `0d53fc5a1de41532…` | `694eb84e540d1445…` | PRE_LOSS |
| `reports/kz_stage3/A_B3_s11_n48.summary.json` | `edda332515022037…` | `987b397feb5a1573…` | PRE_LOSS |
| `reports/kz_stage3/A_B3_s12_n48.summary.json` | `826be7490512ede9…` | `47449fd7148303d0…` | PRE_LOSS |
| `reports/kz_stage3/A_B3_s13_n48.summary.json` | `ca241f071087dfcd…` | `f837d2c2cdd34a23…` | PRE_LOSS |
| `reports/kz_stage3/A_B4_s11_n48.summary.json` | `5b0154924db0ac9a…` | `1843023fb37fad9d…` | PRE_LOSS |
| `reports/kz_stage3/A_B4_s12_n48.summary.json` | `443af06157ee5850…` | `596aedee07cb90d9…` | PRE_LOSS |
| `reports/kz_stage3/A_B4_s13_n48.summary.json` | `7492b6271f3cc462…` | `4a7395c3b33766fb…` | PRE_LOSS |
| `reports/kz_stage3/B_B0_s11_n48.summary.json` | `76c6089a3bbc087c…` | `dd8ab9cc2c437688…` | PRE_LOSS |
| `reports/kz_stage3/B_B0_s12_n48.summary.json` | `245f7239fec0c3ed…` | `7f49709741884fb1…` | PRE_LOSS |
| `reports/kz_stage3/B_B0_s13_n48.summary.json` | `6f3c8f67825b6a53…` | `60c36a041f1ae48a…` | PRE_LOSS |
| `reports/kz_stage3/B_B2_s11_n48.summary.json` | `c0f71d1b84c1c706…` | `dfb520aacb86e85b…` | PRE_LOSS |
| `reports/kz_stage3/B_B2_s12_n48.summary.json` | `b444c071c058ef2d…` | `71dc3681b644c966…` | PRE_LOSS |
| `reports/kz_stage3/B_B2_s13_n48.summary.json` | `eb15c6f4f4103133…` | `8d85dfef79f49ec5…` | PRE_LOSS |
| `reports/kz_stage3/B_B4_s11_n48.summary.json` | `33a809369c734e2b…` | `601a3a14d6bc789b…` | PRE_LOSS |
| `reports/kz_stage3/B_B4_s12_n48.summary.json` | `97adba86785b8b4d…` | `06baf1f11058a5ad…` | PRE_LOSS |
| `reports/kz_stage3/B_B4_s13_n48.summary.json` | `2ce2e5d48669a351…` | `7807758c2a01bd14…` | PRE_LOSS |
| `reports/kz_stage3/B_PC100_s11_n48.summary.json` | `57e0de0ecfa7d444…` | `8ace58544d2a9a0d…` | PRE_LOSS |
| `reports/kz_stage3/B_PC100_s12_n48.summary.json` | `4debd00d47ee5f57…` | `319876fcee8d0c84…` | PRE_LOSS |
| `reports/kz_stage3/B_PC100_s13_n48.summary.json` | `bc65e8fbbca59f9b…` | `3ac3080802ca1d63…` | PRE_LOSS |
| `reports/kz_stage3/stage3_matrix_summary.json` | `470ae6baaa75fc51…` | `687057d6f71e54fc…` | PRE_LOSS |
| `reports/kz_stage1/quench_start_1p10.summary.json` | `ebb47610aa2191d2…` | `db7a57c16e3fef13…` | git@6ef9632 |
| `reports/kz_stage1/quench_velocity_-0p1.summary.json` | `1a969bf2c32cb7b0…` | `e86074f039d13fe6…` | git@6ef9632 |
| `reports/kz_stage1/resolution_N12.summary.json` | `9b79480947e7f762…` | `f6b8d099520901c2…` | git@6ef9632 |
| `reports/kz_stage1/resolution_N16.summary.json` | `d2ba0d8b67580f76…` | `040463d16f16409a…` | git@6ef9632 |
| `reports/kz_stage1/resolution_N8.summary.json` | `c2fa25a0c0195636…` | `96a16d2bb964db39…` | git@6ef9632 |
| `reports/kz_stage1/seed_12.summary.json` | `0e2999a0f9bb4e5b…` | `4c421b5e31a6f0be…` | git@6ef9632 |
| `reports/kz_stage1/seed_13.summary.json` | `4b967a4cfaca5f4d…` | `9477f19080fa8c76…` | git@6ef9632 |
| `reports/kz_stage1/stage1_pilot_summary.json` | `56e41b616d121514…` | `59666657ab77516e…` | git@6ef9632 |

## N sınıfı (envanter sonrası yeni)

| Dosya | sha256 | Açıklama |
|---|---|---|
| `rebuild_stage2_summaries.py` | `5bd98a07c5ad8e7c…` | Stage-2 özet yeniden inşa betiği |
| `rebuild_stage3_summaries.py` | `2e2c1696e88e4200…` | Stage-3 özet yeniden inşa betiği |
| `fixup_stage2_summary.py` | `989eed77e065fd84…` | Stage-2 düzeltme betiği |
| `reports/PTUM_JSON_RECOVERY_MATRIX_2026-12-18.md` | `4feb7fd7b5ed8065…` | Saha-sınıflandırma matris dokümanı (§1.3/§1.4, §4.3, §5, §6, §7) |
| `reports/PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md` | `d0d1f965e5d97c3e…` | Stage-4 geometrik kalibrasyon tasarım dokümanı (donmuş tanımlar + estimator) |
| `reports/kz_stage4/synthetic_plane_evidence.json` | `dcc55b9c1db87cad…` | Stage-4 sentetik kanıt: düzlem JSON |
| `reports/kz_stage4/synthetic_sphere_evidence.json` | `954af9e193433964…` | Stage-4 sentetik kanıt: küre JSON |
| `reports/kz_stage4/synthetic_cylinder_evidence.json` | `be97b4152980846b…` | Stage-4 sentetik kanıt: silindir JSON |
| `reports/kz_stage4/synthetic_invariance_evidence.json` | `4675df1abebce642…` | Stage-4 sentetik kanıt: değişmezlik JSON |
| `reports/kz_stage4/SYNTHETIC_VALIDATION_REPORT_2026-12-19.md` | `d8f68513019e72d5…` | Stage-4 sentetik doğrulama raporu (MD) |
| `reports/kz_stage4/SHA256SUMS` | `2bec8ece86df32e1…` | Stage-4 sentetik kanıt paketi SHA256SUMS |
| `ptum_stage4_stage1_feasibility.py` | `211ad372989820d5…` | Stage-1 geriye dönük fizibilite koşucusu (salt-okunur, aynı frozen estimator) |
| `reports/kz_stage4/stage1_retrospective_records.json` | `868986d54a183dfd…` | Stage-1 geriye dönük fizibilite ham kayıt JSON (kaynak SHA-256'ları + pencere agregeleri + kapılar) |
| `reports/kz_stage4/STAGE1_RETROSPECTIVE_FEASIBILITY_2026-12-19.md` | `85ca0574888b2022…` | Stage-1 geriye dönük fizibilite raporu (MD; hüküm: non_convergence, pilot merdiveni için bağlayıcı) |
| `ptum_stage4_pilot.py` | `ffce5912988bf96d…` | Stage-4 bias=0 pilot koşucusu (18 koşuluk matris + G-A1/A2/X1/D1 saf kapı fonksiyonları) |
| `reports/kz_stage4/pilot_records.json` | `b1b109c2d5d863f7…` | Stage-4 pilot ham kayıt JSON (kaynak SHA-256'ları + pencere agregeleri + kapılar + hükümler) |
| `reports/kz_stage4/PILOT_BIAS0_REPORT_2026-12-19.md` | `75f357877823e3e7…` | Stage-4 bias=0 pilot raporu (MD; Q1/Q2/Q3 + rung-davranış notu + Stage-1 bit-for-bit cross-check) |
| `ptum_stage4_estimator_diag.py` | `62dfeb8fe1cd8f82…` | Adım-4 estimator teşhis koşucusu (E1–E5 süpürmeleri; estimator'lere salt-okunur erişim) |
| `reports/kz_stage4/estimator_diag_evidence.json` | `220597728b02922b…` | Adım-4 teşhis ham kanıt JSON (temiz/gürültü/orientation/saf-gürültü/slab süpürmeleri + pilot referansı) |
| `reports/kz_stage4/ESTIMATOR_RECONCILIATION_2026-12-19.md` | `12470e16fa8352c9…` | Adım-4 estimator mutabakat raporu (MD; E1–E5 hükümleri, estimator değiştirilmedi) |
| `reports/PTUM_STAGE4_LARGE_VOLUME_PILOT_DESIGN_2026-12-20.md` | `865a039a1e3a661e…` | Adım-5 büyük-hacimli pilot tasarım-eki (matris, kapı merdivenleri, doku ölçümleri — veriden önce dondu) |
| `ptum_stage4_texture_diag.py` | `7fbbfd1346c68b7e…` | Adım-5 doku tanısal koşucusu (duvar desteği + spektrum + kontrast; KAPI DEĞİL) |
| `tests/test_ptum_texture_diag.py` | `981e1b04a8a3e451…` | Doku ölçümü karakterizasyon testleri (6; R_wall sınırlaması çivilenmiş) |
| `ptum_stage4_largevol_pilot.py` | `8e00f806e3715af5…` | Adım-5 büyük-hacimli matris koşucusu (kapılar Adım-3'ten import, merdivenler yeni) |
| `tests/test_ptum_largevol_runner.py` | `6c46be6808d9b827…` | Büyük-hacimli koşucu yapı testleri (5; L8 yok, dx=0.5 sabit, eşikler donmuş) |
| `reports/kz_stage4/texture_diagnostics.json` | `f22f11891b9805a1…` | Doku tanısal kanıt JSON (sentetik çapalar + H1 testi + metrik sınırlaması) |
| `reports/kz_stage4/largevol_records.json` | `700c49f0dc0dd5e3…` | Adım-5 ham kayıt JSON (15 koşu + kapılar + cross-check + doku profilleri) |
| `reports/kz_stage4/LARGE_VOLUME_PILOT_REPORT_2026-12-20.md` | `fc0c04840e779df5…` | Adım-5 raporu (MD; G-A2 stable, G-X1 converged, cross-check 0) |
| `reports/PTUM_STAGE4_FINAL_WINDOW_VERIFICATION_DESIGN_2026-12-20.md` | `d6218898e767af08…` | Adım-6 Final-penceresi doğrulama tasarımı (veriden önce dondu; V1–V6 + sınıf kuralları) |
| `ptum_stage4_final_verify.py` | `d0bda4791014699b…` | Adım-6 salt-okunur doğrulayıcı (simülasyon yok; kapı matematiği import) |
| `tests/test_ptum_final_verify.py` | `a5138d90d45ca43f…` | Adım-6 testleri (14; saf fonksiyon + kayıt-entegrasyonu) |
| `reports/kz_stage4/final_verify_evidence.json` | `cfc98fe3ab6d8d00…` | Adım-6 ham kanıt JSON (V1–V6 + tutarlılık + non-claims) |
| `reports/kz_stage4/FINAL_WINDOW_VERIFICATION_2026-12-20.md` | `8314373dc42c5a79…` | Adım-6 raporu (MD; Final aday sınıfı, box-lock ayrımı, Gate 5 NOT MET) |
| `reports/PTUM_STAGE4_GD1_INTERPRETATION_DESIGN_2026-12-21.md` | `05c1df5c50a1578e…` | Adım-7 G-D1 yorumlama tasarımı (araştırma sorusu + A–E eksen dondurma, kanıt-katmanları) |
| `ptum_stage4_gd1_interpret.py` | `31a27505e96a5667…` | Adım-7 ayrıştırıcı (salt-okunur; yeni simülasyon matrisi YOK; E1–E5 yeniden-kullanım) |
| `tests/test_ptum_gd1_interpret.py` | `36f0f98645e41178…` | Adım-7 testleri (13; donmuş sınıf kuralları + npz-içi olmayan entegrasyon) |
| `reports/kz_stage4/gd1_interpret_evidence.json` | `b1286bda7fa32b87…` | Adım-7 ham kanıt JSON (A–E eksenleri + kanıt-katmanları + non-claims) |
| `reports/kz_stage4/GD1_INTERPRETATION_2026-12-21.md` | `5eaa596829f52950…` | Adım-7 raporu (MD; H_res unsupported / H_tex supported / H_def unsupported) |
| `reports/PTUM_STAGE4_BOXLOCK_SPLIT_DESIGN_2026-12-21.md` | `a197275eda467c5e…` | Adım-8 box-lock/sonlu-hacim tasarımı (analiz-öncesi dondu; A1–A4 sınıf eşikleri) |
| `ptum_stage4_boxlock_split.py` | `5748c8178c8dd202…` | Adım-8 ayrıştırıcı (salt-okunur; yeni simülasyon YOK; L=8 merdiven dışı) |
| `tests/test_ptum_boxlock_split.py` | `5d7d3ca01afc4455…` | Adım-8 testleri (11; donmuş sınıf kuralları + L=8 dışlama + kanıt-katmanları) |
| `reports/kz_stage4/boxlock_evidence.json` | `2d97a52ed86f4957…` | Adım-8 ham kanıt JSON (A1–A4 + kanıt-katmanları + non-claims) |
| `reports/kz_stage4/BOXLOCK_SPLIT_2026-12-21.md` | `e5a771271b40caea…` | Adım-8 raporu (MD; A1 tracks/A2 box_scaled/A3 volume_converged/A4 finite_volume_limited) |
| `reports/PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md` | `b711861dc32da528…` | Adım-9 Stage-5 kapanış sprinti tasarımı (analiz-öncesi dondu; 9A–9E kuralları + kapı hükümleri) |
| `ptum_stage5_closure.py` | `eeecfdf0d2dd7bc5…` | Adım-9 ayrıştırıcı (salt-okunur; yeni simülasyon YOK; T1–T5/B1–B5/C1–C6/D1–D7) |
| `tests/test_ptum_stage5_closure.py` | `d46d68d5094edb8a…` | Adım-9 testleri (25; donmuş sınıf kuralları + kanıt-katmanları + kapı tablosu) |
| `reports/kz_stage4/stage5_closure_evidence.json` | `f228ef7e841b41ad…` | Adım-9 ham kanıt JSON (envanter + kanıt defteri + 8-kapı tablosu) |
| `reports/kz_stage4/STAGE5_CLOSURE_2026-12-21.md` | `fc1cdc4e6f4ddd63…` | Adım-9 nihai bilimsel rapor (Stage-5 kapanışı; annihilation NOT MET) |

## LOST özgün hash'ler (8 Stage-1 özeti) — orijinal dosyalar kayıp, yeniden inşa edildi

Aşağıdaki hash'ler **kayıp özgün dosyaların**ıdır (kaynak: `git show 6ef9632:reports/SHA256SUMS_2026-12-18.txt`).
Dosyaların kendisi hiçbir koşulda geri gelmez; yerlerini R sınıfı yeniden inşa dosyaları aldı

| Kayıp özgün dosya | Özgün hash (6ef9632) |
|---|---|
| `reports/kz_stage1/quench_start_1p10.summary.json` | `ebb47610aa2191d2…` |
| `reports/kz_stage1/quench_velocity_-0p1.summary.json` | `1a969bf2c32cb7b0…` |
| `reports/kz_stage1/resolution_N12.summary.json` | `9b79480947e7f762…` |
| `reports/kz_stage1/resolution_N16.summary.json` | `d2ba0d8b67580f76…` |
| `reports/kz_stage1/resolution_N8.summary.json` | `c2fa25a0c0195636…` |
| `reports/kz_stage1/seed_12.summary.json` | `0e2999a0f9bb4e5b…` |
| `reports/kz_stage1/seed_13.summary.json` | `4b967a4cfaca5f4d…` |
| `reports/kz_stage1/stage1_pilot_summary.json` | `56e41b616d121514…` |

## Kapsam notu

- Yeni manifest = PRE_LOSS kapsamı (157 yol) + kullanıcı kapsam uzantısı (48 varlık)
  + kurtarılan8 Stage-1 özeti = 213 girdi.
- Stage-1/2/3 NPZ'ler (7+21+51) O sınıfı olarak manifestte; hepsi git'te track'li.
- Eski29-satır manifestin daha geniş kök kapsamı (main.tex, requirements-ci.txt, gate5 audit
  kodu, stage-1 test'leri) bu manifestte taşınmadı; bu dosyalar git'te track'li olduğundan
  bütünlükleri git tarafından zaten korunur.

## Bütünlük ≠ özgünlük uyarısı (adım4 bağlayıcı)

Bu manifestteki hash'ler dosyaların **şu anki bütünlüğünü** kanıtlar. R ve A sınıfı dosyalar için
**orijinal deney çıktısı olduklarını KANITLAMAZ** — kanıt her JSON'un kendi
`reconstruction.provenance` alanındadır (`original_json_available: false`).
Gelecekte yeniden üretim: `rebuild_stage1_summaries.py` / `rebuild_stage2_summaries.py` /
`rebuild_stage3_summaries.py` (sınıf kuralları: `reports/PTUM_JSON_RECOVERY_MATRIX_2026-12-18.md`).

## Doğrulama (adım5) — GEÇTİ (v8,193 girdi)

1. `sha256sum -c reports/SHA256SUMS_2026-12-18.txt` → **193/193 OK, exit 0**.
2. Ayrı python doğrulayıcısı → `SECOND-READ-v2-PASS entries=193 O=86 A=3 R=76 N=28 pre=157`: 
   küme denklemi (yeni = PRE_LOSS ∪ N ∪ Stage-1-8), PRE_LOSS byte-identical
   (`8c4c6266…`), Stage-2/3 R orijinal zinciri PRE_LOSS'ta, Stage-1 R zinciri
   `git show 6ef9632:…`, defter her R yolunu içeriyor.

## Test sonucu (adım6) — GEÇTİ (v8)

- Tarih: 2026-12-20 · Komut: `pytest tests/ -q` · Sonuç: **594 passed,3 skipped**
  (367.05s) — sentetik T1–T7 (+12), pilot kapı/faz-kural (+11), estimator
  teşhis (+8), doku tanısal (+6) ve büyük-hacimli koşucu (+5) testleri
  dahil; PRE_LOSS değişmedi (`8c4c6266…`).
- Adım5 (büyük-hacimli bias=0 pilot,15 koşu): **G-A2 volume_arm STABLE**
  (uç L12→L24: Formation %0.24 / Early %5.7 / Final %9.5 — hepsi ≤%15),
  **G-X1 converged** (Final adım %4.5), G-A1 resolution **not_converged**
  (Formation %34.5 en-ince — doku-baskın pencere, E5 mekanizması; Early
  %33.9; Final kapı-matematği geçiyor ama G-D1 bağlantısı engelliyor),
  G-D1 band2.04 (doku-kaynaklı, coarea/link ayrı raporlandı); **cross-check
  6/6 max|Δ|=0** (yeniden-kullanılan arşivler Adım-3 ile bit-birebir);
  yeni kademelerde **15/15 misfire yok** (L≥16 ağ sürdürülebilir);
  box-lock L24'te de sürüyor (ξ_spec/L=0.784 — G-B1, asla ölçek kanıtı);
  doku profili: Formation f_high0.972/kontrast1.62 (H1 deseni yeniden).
- Adım3 (bias=0 pilot):18 koşu bitti — G-A1 not_converged (Formation %51 /
  Final %85 en-ince adım), G-A2 not_stable (Final uç %21), G-X1 not_converged
  (Final %82), G-D1 band2.07 (dx→0 ile kapanmıyor); resolution kolunda
  N48 üç seed'de de + N24/s11 + N32/s13 oluşum-kuralı misfire (homojen
  tek-faz sonlanış, raporun rung-davranış notunda ifşa edildi); cross-check
  Stage-1'e bit-for-bit (0.0).
- Adım4 (estimator mutabakat, E1–E5): estimator'ler DEĞİŞTİRİLMEDİ
  (bağlayıcı kural) — düz-yüzeylerde ikisi de aynı analitik A/V'ye
  yakınsıyor (n≥32: link ≤%3.6, coarea ≤%5.5), fark doku-kaynaklı:
  saf-gürültü sınırı link/coarea=3.32, pilot Formation ortalaması2.97
  (n=18) hemen altında; keskin duvarda link tam, coarea docstring'inde
  ilan ettiği gibi eksik ölçüyor; yönlendirme = tanım ve ham ölçüm
  korunur, biri diğerine uydurulmaz.
- Kayıp-kurtarma (2026-12-20): transient `pilot_npz/` provizyon kaybı
  sonrası18/18 arşiv donmuş protokolle yeniden üretildi ve **SHA-256
  birebir** orijinallerle doğrulandı; kapı/hüküm/cross-check değişmedi;
  çift-sınıflandırma (`validity_first` + `*_first` agregeler) kayıtlara
  eklendi (kullanıcı talimatı).
- Kanıt paketi: `reports/kz_stage4/SHA256SUMS` **28/28 OK** (4 sentetik
  JSON + sentetik rapor + geriye dönük kayıt/rapor + pilot kayıt/rapor +
  estimator teşhis kanıt/rapor + doku tanısal JSON + büyük-hacimli
  kayıt/rapor + Adım-6 doğrulama kanıt/rapor + Adım-7 G-D1
  kanıt/rapor + Adım-8 box-lock kanıt/rapor + Adım-9 Stage-5
  kapanış kanıt/rapor); üretici
  `ptum_stage4_synthetic_evidence.py` kapıları yeniden doğrular.
- Adım2 (Stage-1 NPZ geriye dönük fizibilite):7 NPZ salt-okunur (SHA-256
  kayıtta), aynı estimator,4 pencere ayrı; hüküm **non_convergence**
  (G1 en ince adım2/3 pencerede fail, G3 dual-area0/15 fail, G2 tek kutu
  n/a, Late-coarsening donmuş koruyucuyla6/7 null) — ayrı dosyalarda,
  pilot sonuçlarıyla asla birleştirilmez; `xi_eff` hesaplanmadı.


## Doğrulama + test (adım7) — GEÇTİ (v9, 198 girdi)

1. `sha256sum -c reports/SHA256SUMS_2026-12-18.txt` → **198/198 OK, exit 0**.
2. Ayrı python doğrulayıcısı → `SECOND-READ-v2-PASS entries=198 O=86 A=3 R=76 N=33 pre=157`:
   küme denklemi (yeni = PRE_LOSS ∪ N ∪ Stage-1-8), PRE_LOSS byte-identical
   (`8c4c6266…`), Stage-2/3 R orijinal zinciri PRE_LOSS'ta, Stage-1 R zinciri
   `git show 6ef9632:…`, defter her R yolunu içeriyor.
3. `reports/kz_stage4/SHA256SUMS` → **16/16 OK** (Adım-6 kanıt/rapor eklendi).

- Tarih: 2026-12-20 · Komut: `pytest tests/ -q` · Sonuç: **608 passed, 3 skipped**
  (192.89s) — Adım-6 doğrulama testleri (+14: merdiven/korelasyon/sınıf-önceliği/
  durum etiketleri/non-claims + kayıt-entegrasyonu) dahil; PRE_LOSS değişmedi
  (`8c4c6266…`).
- Adım6 (Final-penceresi geometrik doğrulama, salt-okunur — YENİ SİMÜLASYON YOK):
  V1 coarea/link AYRI merdivenleri bağımsız yeniden-hesap = saklı kapılarla
  **max|Δ|=0** (global band 2.043 birebir); V2 R_curv↔ξ_spec zayıf monotone
  ilişki (Final |Spearman ρ|<0.35 — iki ölçek ayrı alan olarak korunur);
  V3 sınıf tablosu: **Final → C_wall/xi_geom/R_curv/coarea/link
  `volume_converged`, xi_spec `box_locked`**; Formation/Early `texture_arm`,
  Late `no_data`; V4 C_wall normalizasyon denetimi iç-tutarlılık
  **1.79e-16 ≤ 1e-12 PASS**, npz SHA 15/15, merdivenler saklı hükümle
  max|Δ|=0, **kozmolojik normalizasyon OPEN**; V5 katsayı dağılımı her
  satırda `candidate_not_calibrated` (Final) / texture-arm etiketi —
  dağılım ≠ kalibre katsayı; V6 non-claims (R_curv annihilation yarıçapı
  DEĞİL, H1 yalnız tanısal, Gate 5 = NOT MET).
- Bağlayıcı kararlar (kullanıcı 2026-12-18) uygulandı: H1 = "güçlü biçimde
  desteklenen tanısal hipotez"; Formation/Early = ayrı doku araştırma kolu
  (silinmedi); Final = aday, "nihai fiziksel kalibrasyon" DENMEDİ (G-D1 +
  box-lock açık); fiziksel katsayı kalibrasyonuna aceleyle geçilmedi.

## Doğrulama + test (adım8) — GEÇTİ (v10, 203 girdi)

1. `sha256sum -c reports/SHA256SUMS_2026-12-18.txt` → **203/203 OK, exit 0**.
2. Ayrı python doğrulayıcısı → `SECOND-READ-v2-PASS entries=203 O=86 A=3 R=76 N=38 pre=157`:
   küme denklemi (yeni = PRE_LOSS ∪ N ∪ Stage-1-8), PRE_LOSS byte-identical
   (`8c4c6266…`), Stage-2/3 R orijinal zinciri PRE_LOSS'ta, Stage-1 R zinciri
   `git show 6ef9632:…`, defter her R yolunu içeriyor.
3. `reports/kz_stage4/SHA256SUMS` → **18/18 OK** (Adım-7 G-D1 kanıt/rapor eklendi).

- Tarih: 2026-12-21 · Komut: `pytest tests/ -q` · Sonuç: **621 passed, 3 skipped**
  (189.28s) — Adım-7 G-D1 yorumlama testleri (+13: donmuş sınıf kuralları,
  C_wall ikiz-identitesi, npz-içi olmayan entegrasyon, kanıt-katmanları)
  dahil; PRE_LOSS değişmedi (`8c4c6266…`).
- Adım7 (G-D1 fiziksel yorumlama, YENİ SİMÜLASYON MATRİSİ YOK): araştırma
  sorusu (doku mu, çözünürlük+definition mı?) A–E eksenleriyle ayrıştırıldı.
  **Eksen A** (L=16 dx merdiveni): band dx→0 ile KAPANMIYOR — tüm
  pencereler `dx_flat` (Final r=0.68, Formation r=1.06); saklı
  `band_by_rung` ile bağımsız ayna **max|Δ|=0**. **Eksen B** (dx=0.5,
  27 hücre): dual_diff–f_high **Spearman ρ=+0.910** → `texture_coupled`;
  contrast ρ=−0.441; sıralama testi 0/15 (sistemik ters-küpleme, donmuş
  kural korunarak raporlandı). **Eksen C** (E1–E5 yeniden-kullanım):
  temiz profiller n≥48'de |link/coarea−1| ≤ %3 → `clean_profile_bias`
  YOK; gürültü merdiveni s=0→4: oran 1.01→2.06; saf-gürültü limiti 3.32;
  bimodal-slab temiz1.34–1.55 / gürültülü ~1.00. **Eksen D**: C_wall
  estimator-seçimi sistematik — Final link/coarea=2.03 (görev-kapısı
  coarea-tabanlı KALDI; karşı-olgusal bloklar `sensitivity_not_a_gate`).
  **Eksen B matrixi (dondurulmuş imzalar):** **H_res=unsupported,
  H_tex=supported, H_def=unsupported** — fark doku-aktivasyonlu
  estimator-definition hassasiyeti; kalibrasyon DEĞİL, kazanan ilanı YOK.
- Kanıt-katmanları (kullanıcı 2026-12-21, binding): Tier-1 taşınan
  bütünlük (18/18 + 203/203 + PRE); Tier-2 YEREL npz — Adım-6 zaman
  doğrulama kaydı **15/15** (`final_verify_evidence.json`) kendi kanıt
  statüsünde KORUNDU, CI yeşili ham npz'yi yeniden doğrulamaz; Tier-3 CI
  = arşivsiz checkout'ta kod/test.
- Re-provision (2026-12-21): sandbox `55668f0`-a sıfırlandı → `git fetch`
  + `reset --hard origin/…` ile `eb3e939` kurtarıldı; /tmp+venv yeniden
  kuruldu; tüm bütünlük kontrolleri (18/18, 198/198→v10 203/203, PRE)
  kurtarma sonrası yeniden geçti. `pilot_npz/` local-only yitti (Tier-2
  absent; Adım-6 15/15 kaydı commit'li kanıt olarak duruyor) — Adım-7
  arşivsiz çalışır (tasarım gereği).
- CI (Adım-7, tier-3 kayıt): `50755031510` **completed success** (11m10s,
  `gh run list` ile doğrulandı) — arşivsiz checkout'ta kod/test; ham npz
  yeniden-doğrulaması DEĞİL (Tier-2 ayrı, yukarıda).

## Doğrulama + test (adım9) — GEÇTİ (v11, 208 girdi)

1. `sha256sum -c reports/SHA256SUMS_2026-12-18.txt` → **208/208 OK, exit 0**.
2. Ayrı python doğrulayıcısı → `SECOND-READ-v2-PASS entries=208 O=86 A=3 R=76 N=43 pre=157`:
   küme denklemi (yeni = PRE_LOSS ∪ N ∪ Stage-1-8), PRE_LOSS byte-identical
   (`8c4c6266…`), Stage-2/3 R orijinal zinciri PRE_LOSS'ta, Stage-1 R zinciri
   `git show 6ef9632:…`, defter her R yolunu içeriyor.
3. `reports/kz_stage4/SHA256SUMS` → **23/23 OK** (Adım-8 box-lock kanıt/rapor eklendi).

- Tarih: 2026-12-21 · Komut: `pytest tests/ -q` · Sonuç: **632 passed, 3 skipped**
  (167.87s) — Adım-8 box-lock/sonlu-hacim testleri (+11: donmuş sınıf
  kuralları, L=8 dışlama, kanıt-katmanları) dahil; PRE_LOSS değişmedi
  (`8c4c6266…`).

## Adım-8 — Box-lock ve sonlu-hacim etkisinin ayrıştırılması (2026-12-21)

- Donuk araştırma sorusu: Final penceresindeki geometrik kararlılık, spektral
  box-lock'tan bağımsız olarak gerçek bir fiziksel ağ ölçeğine karşılık
  geliyor mu? (Tasarım analiz-öncesi dondu: `PTUM_STAGE4_BOXLOCK_SPLIT_DESIGN_2026-12-21.md`.)
- Binding: `k_peak = k_min` / on-fundamental asla ölçek kanıtı DEĞİL;
  ayrışma olmaması açık bir sonlu-hacim sınırlamasıdır, başarısızlık DEĞİL;
  L=8 merdivenden tamamen çıkarıldı; yeni fiziksel iddia YOK; C_wall bu kapı
  kapanmadan kozmolojik kesin-kalibre katsayı sayılmaz; yeni simülasyon YOK.
- **A1** (L12→16→24, dx=0.5): Early/Final `k_peak/k_min` = 1.276/1.276/1.276
  → `tracks_fundamental` (k branch'i kilitli değil; ξ branch'i kilitli);
  k_peak `dx_invariant` (L16 N32/48/64 = 0.5011 sabit) → box-lock
  discretization artefaktı değil; Formation non-monotone + dx_sensitive →
  `inconclusive` (doku kolu, raporlandı, asla yükseltilmedi).
- **A2**: ξ_spec/L = 0.784/0.784/0.784 (Early/Final) → `box_scaled`
  (kural: max/min ≤ 1.25); L24'te bile fiziksel pencereye (≤0.75) düşmüyor.
- **A3** (yan-yana): R_curv L12/16/24 = 0.9821/0.9435/0.9510 (Final),
  endpoint %3.2 → `volume_converged`; tüm pencerelerde curvature
  box-lock fracs 0/0/0 → `curvature_unlocked`; Adım-6 R_curv merdiven
  sürekliliği **max|Δ| = 0** (kod/veri sürekliliği, ayrı ölçüm).
- **A4** (birleşik hüküm, donmuş şablon): Final = **`finite_volume_limited`**
  (tracks_fundamental ∧ box_scaled) — geometrik uzunlular sabit fiziksel
  ölçekte kurulu (volume-converged + curvature unlocked); spektral korelasyon
  uzunluğu KURULMADI → açık sonlu-hacim sınırlaması.
- **Cevap:** geometric lengths: established at fixed physical scale;
  spectral correlation length: NOT established — explicit finite-volume
  limitation. Yeni katsayı yok; C_wall kozmolojik kalibrasyona kapalı;
  **Gate 5 = NOT MET**.
- Kanıt-katmanları: Tier-1 = kz **23/23** + manifest **v11 208/208** + PRE;
  Tier-2 = Adım-6 **15/15** kendi statüsünde (mevcut makine 0/15,
  `absent_local_only`); Tier-3 = CI success (arşivsiz; aşağıdaki).
- CI (Adım-8, tier-3 kayıt): `50775963355` **completed success**
  (`gh run list` ile doğrulandı) — arşivsiz checkout'ta kod/test; ham npz
  yeniden-doğrulaması DEĞİL (Tier-2 ayrı, yukarıda).

## Doğrulama + test (adım10) — GEÇTİ (v12, 213 girdi)

1. `sha256sum -c reports/SHA256SUMS_2026-12-18.txt` → **213/213 OK, exit 0**.
2. Ayrı python doğrulayıcısı → `SECOND-READ-v2-PASS entries=213 O=86 A=3 R=76 N=48 pre=157`:
   küme denklemi (yeni = PRE_LOSS ∪ N ∪ Stage-1-8), PRE_LOSS byte-identical
   (`8c4c6266…`), Stage-2/3 R orijinal zinciri PRE_LOSS'ta, Stage-1 R zinciri
   `git show 6ef9632:…` manifesti, defter her R yolunu içeriyor.
3. `reports/kz_stage4/SHA256SUMS` → **28/28 OK** (Adım-9 Stage-5 kapanış
   kanıt/rapor eklendi).

- Tarih: 2026-12-21 · Komut: `pytest tests/ -q` · Sonuç: **657 passed, 3 skipped**
  (169.43s) — Adım-9 Stage-5 kapanış testleri (+25: donmuş sınıf kuralları,
  T1–T5/B1–B5/C1–C6/D1–D7, kapı tablosu, canlı kanıt-katmanları) dahil;
  PRE_LOSS değişmedi (`8c4c6266…`).

## Adım-9 — Stage-5 Final Closure Sprint (2026-12-21)

- Tek kapanış sprinti (9A→9E); yeni araştırma başlığı AÇILMADI, Adım-10/11
  AÇILMADI; yeni simülasyon YOK (D7 kuralı: `not_required`); tasarım
  analiz-öncesi dondu (`PTUM_STAGE5_CLOSURE_SPRINT_DESIGN_2026-12-21.md`).
- **9A (T1–T5):** T1 üçlü → `disjoint_scales` (ξ_geom~0.02, R_curv~0.96,
  ξ_spec~13.6 — üç aile ayrı, birleşik uzunluk YOK); T2 link/coarea
  rejimleri pencere başına `unreliable`, span 1.69 → `bounded_systematic`
  (kapılar değişmedi); T3 topolojik gösterge envanteri 45 koşuluk npz'den
  (neg0 = tek topolojik test, operasyonel; av*/f10 hacim-kesir oranı);
  T4 box-lock koşul×pencere: **0/45 kullanılabilir** (L=8 matrixte yok);
  T5 geometri↔topoloji = `not_evaluable` (`no_joint_record`).
- **9B:** Formation/Early kolu KAPATILDI (dx_flat + A/V %32.7 dx-dependent
  notu; temiz=reliable, saf-gürültü=unreliable; kalibrasyon dışı liste;
  H1 `diagnostic_only`/0-of-18 korundu; H_tex ≠ H1).
- **9C:** C_wall boyutsuz ✓, a(t) istasyonelliği pencere-bazında
  (Final stationary, Early drifting, genel kural `drifting`), eligible-span
  1.93 (>1.2), R_curv·H_ann=3.6e-10 `scale_separated`, V4 OPEN →
  **KARAR: `frozen_uncalibrated`** + 3 yeniden-açma koşulu (üçüncü seçenek
  kullanılmadı).
- **9D:** D1 tüm çapaz-kontroller anlaşır (ΔV=2εv, ε_min=7.856e28,
  bound=wall_domination); D2 F(B2)=1.25e-9 → F_c açığı **6.17e8**; D3 C_wall
  yayılımı (Final eligible ±%15): B2 asla karşılamaz (0.10–0.30×), B4
  C_hi'de 1.14× ile zor karşılar — yayılım hükmü çevirmez; D4 tepki eğrisi
  null→eşik→tam, τ(B2)=5.8e10 ≫ 25τ (`beyond_window`); D5 PC100 A/APC
  **6/6 f10, 0/6 neg0** (grup B ayrı); D6 analitik-lattice yapısal çatışma
  yan yana; D7 yeni simülasyon `not_required`. **9D HÜKMÜ: NOT_MET.**
- **Kapı tablosu (8):** Geometrik ölçüm PASS · Spektral box-lock NOT MET ·
  Doku/estimator PASS · Topolojik yapı PASS · C_wall kararı PASS
  (frozen_uncalibrated) · Kozmolojik bias testi PASS · **Annihilation NOT
  MET** · Kanıt paketi PASS. **Genel Gate 5: NOT MET** (değişmedi).
- Kanıt-katmanları: Tier-1 = kz **28/28** + manifest **v12 213/213** + PRE;
  Tier-2 = Adım-6 **15/15** kendi statüsünde (mevcut makine 0/15,
  `absent_local_only`); Tier-3 = CI success (arşivsiz; aşağıdaki).
- CI (Adım-9, tier-3 kayıt): `50787651508` **completed success**
  (`gh run list` ile doğrulandı) — arşivsiz checkout'ta kod/test; ham npz
  yeniden-doğrulaması DEĞİL (Tier-2 ayrı, yukarıda).
