# Q60 test yerleşimi

Bu depoda paket testleri **depo kökündeki** `tests/` dizininde tutulur (Q58/Q59
ile aynı düzen). Q60 testleri:

```
tests/test_ptum_q60_quantum_state_stress_energy.py     (162 test, stdlib-only)
```

Bu dizin yalnızca yerleşimi belgelemek için vardır; test çalıştırıcısı burada
değil, depo kökünde çalıştırılır:

```bash
python -m pytest -q tests/test_ptum_q60_quantum_state_stress_energy.py
```
