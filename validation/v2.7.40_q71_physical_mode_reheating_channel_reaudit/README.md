# Q71 — Fiziksel Mod Değişkeni ve Reheating Kanal Denetimi

Q70'in iki fiziksel sonucunun (post-endpoint δψ büyümesi/parçacık sayısı
tanımlanabilirliği; boyut-5 operatörün kırılmış/kırılmamış EW fazlardaki
genişlikleri) bağımsız motorla, doğru kanonik değişken ve açık kanal
türetimiyle yeniden denetimi. Baz commit: `91b36fc` (Q70). Q70 paketi
salt-okunurdur; Q71 onu import etmez, yalnız karşılaştırır.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `code/ptum_q71_engine.py` | Bağımsız motor (T0–T7, 24 kontrol) |
| `evidence/Q71_T0_PROVENANCE.json` | Soy, PR/CI durumu, Q70 SHA doğrulaması |
| `evidence/Q71_T1_VARIABLE.json` | a vs aH sembolik düzeltmesi, endpoint değerleri |
| `evidence/Q71_T2_MODES.json` | 41 mod: fiziksel δψ, NF normalizasyonu, Wronskian drift/κ, bare varyans tablosu, sonlu-zaman n_k sınıflandırması, uzun-zaman altkümesi |
| `evidence/Q71_T5_CHANNELS.json` | Açık Dirac-trace çapraz terim testleri, Dalitz 1/48, kanal tablosu |
| `evidence/Q71_T6_BENCHMARKS.json` | Aynı-Wilson Γ₂/Γ₃ benchmarkları (7 desen × 3 Λ), Yukawa oranları, Λ_max(Σ) |
| `evidence/Q71_T7_THERMAL.json` | g_*(T) çapaları, termalizasyon NOT COMPUTABLE, collect-only=3264 |
| `evidence/Q71_CHECKS.json` | 24/24 motor kontrol listesi |
| `Q71_EXECUTIVE_REPORT.md` | Türkçe yönetici raporu |
| `Q71_MODES_REPORT.md` | Değişken/normalizasyon/Wronskian/varyans/β türetimleri |
| `Q71_CHANNELS_REHEATING_REPORT.md` | Kanal matrisi, girişim testi, benchmarklar, Yukawa, termal |
| `Q71_CHAIN_MATRIX.json` | K1–K7 (Q68 kimlikleri) + K3a/K3b/K6a alt-kimlikleri, NR |
| `Q71_ERROR_GAP_REGISTER.json` | ERR-Q71-01..04 (Q70 hataları), GAP-Q71-01..06 |
| `Q71_PROPOSED_MAIN_TEX_PATCH.md` | main.tex için ayrı öneri (main.tex değişmedi) |
| `Q71_TEST_RESULTS.json` | Motor/test/regresyon sayıları ve ana sonuçlar |
| `Q71_SHA256SUMS` | Paket bütünlüğü |

Testler: `tests/test_ptum_q71_physical_mode_reheating_channels.py` (24 test).
Regresyon: 3287 passed / 1 skipped (Q70 bazı 3263p/1s + 24).

## Ana düzeltmeler (özet)

1. Q70'in `at` değişkeni `aH/(a_*H_*)`'dir; "δψ"si gerçek/h idi ve türev
   dönüşümü `(1−ε)` kullanıyordu. Doğru: δψ=u/a_phys (a_phys(endpoint)=1),
   türev `(u'−u)/a`. Mutlak normalizasyon NF=exp(1.5·Nb_end) ile düzeltildi.
2. Q70'in `|C_d−C_u*|²` girişimleri kütlesiz trace'de sıfırdır; doğru toplam
   `W=12Tr(C_d†C_d)+12Tr(C_u†C_u)+4Tr(C_e†C_e)`. Tek-down Σ=3 (N_c dahil).
3. Asimptotik out-basis yoktur (ω²_τ→−(mψ/H_*)²); β ancak sonlu-zaman
   adyabatik işgal sayısı olarak, ω²>0 modlarında raporlandı (τ80: 8/41).
4. Kanonik T_rh ve termalizasyon NOT COMPUTABLE; universal C=1 Yukawa
   altında fiziksel benchmark değildir.

## Çalıştırma

```
.venv_q68/bin/python validation/v2.7.40_q71_physical_mode_reheating_channel_reaudit/code/ptum_q71_engine.py
.venv_q68/bin/python -m pytest tests/test_ptum_q71_physical_mode_reheating_channels.py -q
```

Sınırlar: PR #36 OPEN/unmerged; PR #37 OPEN/DRAFT; Gate 5 NOT MET;
Stage-5 CLOSED; P01 NOT STARTED; önceki Q paketleri ve main.tex değişmez.
