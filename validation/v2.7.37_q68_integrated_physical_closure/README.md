# Q68 — PTUM Bütünleşik Fiziksel Kapanış Kampanyası

Paket: `validation/v2.7.37_q68_integrated_physical_closure/`
Motor: `code/ptum_q68_engine.py` (bağımsız; Q47–Q67 motorları import edilmez)
Kanıt: `evidence/Q68_*.json` (S0–S9) + `Q68_CHECKS.json` (31/32; tek FAIL önceden var olan Q61–Q63 SHA uyumsuzluğu, bkz. Q68_S0_PROVENANCE)
Testler: `tests/test_ptum_q68_integrated_closure.py` (4 test) + tam regresyon 3233 passed / 1 skipped

## Sınırlar (korundu)
PR #36 OPEN unmerged · PR #37 OPEN DRAFT · hiçbir PR merge edilmedi · Gate 5 NOT MET ·
Stage-5 CLOSED · P01 başlatılmadı · önceki Q paketleri değiştirilmedi · `main.tex` değiştirilmedi
(önerilen düzeltmeler `Q68_PROPOSED_MAIN_TEX.diff`) · eksik parametre uydurulmadı ·
hesaplanamayan nicelik sıfır yazılmadı · tolerans gevşetilmedi · regresyon korundu.

## Tek cümlelik hüküm
**PTUM'nin tek-alan (Φ) arka plan + pertürbasyon çekirdeği bağımsız olarak kapalıdır;
Φ–ψ enerji aktarımı tanımlıdır ama kanonik yokuşta ψ→Φ yönündedir ve ψ=0'da etkisizdir;
kuantum üretim/renormalizasyon sonlu koşulu, yarı-klasik geri tepme kapanışı ve reheating
kanonik girdiden hesaplanamaz (parametreler tanımsız) — bu yüzden zincirler K3/K5/K6'da
ilk halkada kopar. Yeni bulgu: Φ_c = ε=1 bitişi yalnızca λ=0.02 benchmark satırında
ayarlanmış bir çakışmadır; genel dinamik özellik değildir.**

## Dosyalar
- Yönetici özeti: `Q68_EXECUTIVE_REPORT.md`
- Bütünleşik model: `Q68_INTEGRATED_MODEL.md`
- zincir matrisi: `Q68_CHAIN_CLOSURE_MATRIX.json`
- olgunluk: `Q68_UPDATED_MATURITY_MATRIX.json`
- hata defteri: `Q68_ERROR_GAP_REGISTER.json`
- uzantı önerileri: `Q68_MODEL_EXTENSION_PROPOSALS.md`
- yol haritası (A/B/C programları): `Q68_DEVELOPMENT_ROADMAP.md`
- önerilen main.tex diff: `Q68_PROPOSED_MAIN_TEX.diff`
- tekrarlanabilirlik: `Q68_REPRODUCIBILITY_GUIDE.md`
