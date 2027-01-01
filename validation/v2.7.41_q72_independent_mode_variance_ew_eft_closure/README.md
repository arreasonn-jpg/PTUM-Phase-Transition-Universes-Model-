# Q72 — Bağımsız Fiziksel Mod, Varyans, EW Reheating ve EFT Kapanış Denetimi

Q71 sonuçlarının **bağımsız doğrulama motoruyla** denetimi. Q71 motoru,
testleri ve kanıt JSON'ları hesaplama kaynağı olarak kullanılmaz; önceki
paketler salt-okunurdur. Baz: Q71 `341e4bc` (parent Q70 `91b36fc`).

## Dosyalar

| Dosya | İçerik |
|---|---|
| `code/ptum_q72_engine.py` | Bağımsız motor (T0–T8, 30 kontrol): HJ arka plan, R_k MS normalizasyonu, fiziksel mod (q0/rtol taramalı), çift hassasiyet + 50 haneli mpmath post segment, bare varyans (grid/bant taramalı), açık-spinor kanal hesabı, 4'lü EW sınıflandırma, Yukawa matris testleri, EFT normları, g_* aralıkları |
| `evidence/Q72_T0_PROVENANCE.json` | Ancestry, PR durumları, Q71 CI finali (8 success/4 skipped), Q71 SHA yeniden doğrulaması, main.tex hash |
| `evidence/Q72_T1_BACKGROUND.json` | Bağımsız arka plan + exact-MS V0 |
| `evidence/Q72_T2_SYMBOLIC.json` / `Q72_T2_Q0SCAN.json` / `Q72_T2_AUDIT.json` | NF sembolik cebri; q0=100–800 derinlik taraması; rtol taraması; etiketli Q71 denetim karşılaştırması |
| `evidence/Q72_T3_DOUBLE.json` / `Q72_T3_MPMATH.json` | Çift hassasiyet Wronskian driftleri; 50 haneli mpmath driftleri + adım yarıya indirme |
| `evidence/Q72_T4_VARIANCE.json` | Bare varyans tablosu (41 mod), 81-mod yakınsama, τ80 bant ayrışımı, RENORMALIZED_VARIANCE=NOT COMPUTABLE |
| `evidence/Q72_T5_NK.json` | 41 mod sonlu-zaman n_k sınıflandırması + τ≤320 altkümesi + asimptotik ω² |
| `evidence/Q72_T6_CHANNELS.json` | Açık spinor çapraz/toplam testleri, Dalitz analitik+sayısal |
| `evidence/Q72_T7_EW_YUKAWA_EFT.json` | 36 benchmark: Σ,W,Γ₂,Γ₃,T2,T3, EW 4'lü sınıf, geometrik+singular Yukawa, spektral normlar, Λ_eff, E_uni |
| `evidence/Q72_T8_THERMAL.json` | g_*(T) aralıkları, termalizasyon NOT COMPUTABLE, collect-only=3288 |
| `evidence/Q72_CHECKS.json` | 30/30 motor kontrolü |
| `Q72_EXECUTIVE_REPORT.md` | Hüküm tablosu + Tamamlananlar/Kalanlar/Mühendislik/Fiziksel bölümleri |
| `Q72_MODES_REPORT.md` | Bağımsız normalizasyon türetimi, yakınsama |
| `Q72_WRONSKIAN_REPORT.md` | Çift vs 50 haneli Wronskian |
| `Q72_VARIANCE_REPORT.md` | Bare vs renormalize ayrımı, doğrusal rejim dili |
| `Q72_CHANNELS_EW_EFT_THERMAL_REPORT.md` | Kanal spinor türetimi, EW karar matrisi, Yukawa/EFT/termal |
| `Q72_CHAIN_MATRIX.json` | K1–K7 + K3a/K3b/K6a (yeniden değerlendirilmiş), NR-1..7 |
| `Q72_ERROR_GAP_REGISTER.json` | ERR-Q72-01..03 (Q71 kusurları), GAP-Q72-01..06 |
| `Q72_PROPOSED_MAIN_TEX_PATCH.md` | main.tex için ayrı öneri (main.tex değişmedi) |
| `Q72_TEST_RESULTS.json` | Motor/test/regresyon sayıları + ana denetim sonuçları |
| `Q72_SHA256SUMS` | Paket bütünlüğü |

Testler: `tests/test_ptum_q72_independent_closure.py` (31 test; Q71 engine
import etmez, Q71 sayılarını beklenen değer saymaz).
Regresyon: 3318 passed / 1 skipped.

## Başlıca hükümler (özet)

- Normalizasyon (NF, mutlak BD genliği): **VERIFIED** — bağımsız R_k MS +
  fiziksel u değişkeni Q71 sayılarıyla %0.1 içinde.
- Wronskian τ=80: **VERIFIED** (50 haneli mpmath, drift <4×10⁻⁸);
  çift hassasiyet yöntemi τ=80'de NOT MET (iptal sınırı, belgelendi).
- Bare varyans değerleri VERIFIED; renormalize varyans NOT COMPUTABLE.
- Kanal W formülü VERIFIED (açık spinorlar, ikinci yöntem).
- Q71 EW karar ağacı **FAILED** (yapısal): 21/36 benchmark AMBIGUOUS_BRANCH.
- Universal C=1 Yukawa altında reddedildi (iki ansatzta da);
  geometrik sınır etiketi ANSATZ. EFT: belirtilen kriterler geçiyor,
  hiyerarşik marj ince (Λ_eff/m_osc=2.5).
- Kanonik T_rh ve termalizasyon NOT COMPUTABLE. K3/K6 FAILED korunuyor.

## Çalıştırma

```
.venv_q68/bin/python validation/v2.7.41_q72_independent_mode_variance_ew_eft_closure/code/ptum_q72_engine.py
.venv_q68/bin/python -m pytest tests/test_ptum_q72_independent_closure.py -q
```

Sınırlar: PR #36 OPEN/unmerged; PR #37 OPEN/DRAFT; Gate 5 NOT MET;
Stage-5 CLOSED; P01 NOT STARTED; önceki paketler ve main.tex değişmez.
