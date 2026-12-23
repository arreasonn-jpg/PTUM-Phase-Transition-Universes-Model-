# PTUM Test Count Reconciliation v1.0

**Commit:** `aadfd2058dbb11e0308d06f96ecea702f2100da6` (PR #36 head, doğrulandı) · **Makinece kayıt:** `validation/test_count_reconciliation_v1.0.json` (673 nodeid tam gömülü, tekil-izlenebilir)

## Sonuç

| Sayı | Değer | Anlam |
|---|---|---|
| pytest toplanan öğe | **673** | parametrize genişletilmiş, **0 duplicate**,632 temel fonksiyon (15 parametrize fonksiyon →56 öğe;41 genişletme fazlası) |
| toplama-anında atlanan modül | **2** | sympy yok (`requirements-ci.txt`’de bilinçli): `test_ptum_hilbert_tensor_check.py` (2 iç-test) + `test_ptum_spin_connection_check.py` (1 iç-test) — içleri hiç toplanmadı |
| çalışma-anında atlanan | **1** | `test_tracked_ptum_zip_archive_inventory…` (PTUM.zip tracked ağacta yok — koşullu envanter) |
| pytest özeti | **672 passed, 3 skipped** | =673 toplanan (672 P +1 runtime S) +2 toplama-atlaması |
| **Evren** | **675 =673 +2** | **673/675 farkı tamamen2 toplama-anında modül-atlamasıdır** |

## Karşılaştırma

- **v1.0 baseline:**668+3=671 =669 toplanan +2 toplama-atlaması.
- **Independence Audit:**672+3=675 =673 +2; bağımlılık matrisinin `total_tests_classified=673` değeri **gerçek pytest collection ile birebir eşit** (audit §1.3 iddiası doğrulandı).
- **Delta:** +4 yeni test (`test_ptum_independent_convergence.py`) —669→673 toplanan ✓.

## Sonuçlar (§1.4–1.8)

1. **673 vs675:**673 toplanan öğe-evreni;675 = +2 toplama-anında modül-skip (sympy). İkisi de doğru, farklı evren sayıyor.
2. **Her nodeid izlenebilir:** JSON’a gömülü673 nodeid + runtime sonucu eşlemesi (673/673 sonuç satırı,0 eksik/fazla).
3. **Duplicate:**0. **Parametrization:**15 fonksiyon/41 fazladan öğe ayrı kayıtlı.
4. **Maturity etkisi:** test sayısı artışı **tek başına maturity artışı değildir** (kural korunuyor; yeni4 test yalnız bağımsızlık-E4’ü etkiler — `MATURITY_REASSESSMENT_v1.0.md`).
5. **Ortak-uygulama testleri** bağımsız sayılmadı: E4 yeniden-değerlendirmesinde SAME_IMPLEMENTATION_CROSSCHECK sınıfı bağımsız-kontrol olarak **kabul edilmiyor** (audit-v1.0’ın G2/G6 E4 artışları bu ölçütte yeniden sınanacak).
