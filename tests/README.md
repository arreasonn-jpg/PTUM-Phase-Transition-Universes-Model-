# `tests/` — doğrulama test modülleri (salt okunur)

Bu dizin iki tür test içerir:

1. **Bilimsel regresyon testleri** (ör. `test_ptum_thermal_history.py`, `test_ptum_g6_g8_closure_v2.py`):
   model/çözücü/audit kodunu çalıştırır ve sayısal sonuçları denetler.
2. **Paket doğrulama testleri** (`test_ptum_q47` … `test_ptum_q54`, `test_ptum_o44*`, `test_hc_ratio_arithmetic.py`):
   `validation/v2.7.x_*` paketlerindeki JSON/MD çıktılarını **salt okunur** denetler.

## Paket doğrulama testlerinin sözleşmesi

Bu testler:

* **hiçbir dosya yazmaz**, ana üretim modülünü (`code/ptum_q*.py`) **çalıştırmaz**;
* önceki paketlerin manifestlerini **hash ile** doğrular, hiçbir eski dosyayı değiştirmez;
* paket JSON'larındaki katsayıları **bağımsız bir kod yoluyla** yeniden hesaplayarak karşılaştırır
  (ör. Q53/Q54'te Dirac izleri bağımsız bir temsilde — Dirac tabanı veya Dirac–Pauli — yeniden
  hesaplanır; SU(2)/flavour kontraksiyonları açık indis toplamıyla doğrulanır);
* **kapsam sınırını** test eder: kanonik PTUM kararı ile koşullu benchmark kararı ayrı dosyalarda
  tutulur, benchmark sayıları `numeric_coefficients_for_ptum = 0` ve
  `may_be_reported_as_ptum_result = false` olmadan raporlanamaz.

> **Kapsam uyarısı.** Bu testlerin geçmesi bir PTUM katsayısı, `Z`/`γ`/`β` değeri veya fiziksel
> gerçekleşme **kanıtı değildir**. Yalnızca hesabın ve etiket ayrımının tutarlılığını denetler.

## Çalıştırma

```bash
python -m pytest tests -q                                    # tam suite
python -m pytest tests/test_ptum_q54_independent_reproduction.py -q   # tek paket
```

Not: bazı bilimsel regresyon testleri `validation/v2.7.4_energy_transfer_audit/` altındaki JSON'ları
yeniden üretir (bu bir mutasyondur); tam suite sonrası `git checkout -- validation/v2.7.4_energy_transfer_audit/`
ile geri alınmalıdır.

## İlgili paketler (son zincir)

| paket | test modülü | kapsam |
|---|---|---|
| `v2.7.19_q52_cross_sector_mixing_feasibility` | `test_ptum_q52_*` | seçim kuralları / fizibilite |
| `v2.7.20_q53_explicit_one_loop_amplitude` | `test_ptum_q53_explicit_one_loop_amplitude.py` | açık bir-ilmek genlik, `F_d → A1` |
| `v2.7.21_q54_independent_one_loop_reproduction` | `test_ptum_q54_independent_reproduction.py` | **bağımsız** yeniden üretim + karşıterim denetimi |
