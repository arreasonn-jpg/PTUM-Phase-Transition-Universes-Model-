# Q68 — Yeniden Üretim Kılavuzu

## Ortam
Python 3.11, numpy, scipy, sympy (repo kökünde `.venv_q68` ile kuruldu; CI'da
`requirements-ci.txt` karşılıklarıyla). Ağ bağımlılığı yok (gh yalnızca S0 PR
durumları için; gh yoksa S0c/S0d "error" olarak işaretlenir, motor durmaz).

## Çalıştırma
```
python3 -m venv .venv_q68 && .venv_q68/bin/pip install numpy scipy sympy pytest
cd validation/v2.7.37_q68_integrated_physical_closure
../../.venv_q68/bin/python code/ptum_q68_engine.py   # ~10 dk; evidence/*.json uretir
```
Not: S7 kanıtı sonradan daraltılmış sondalarla yeniden üretildi
(`s7()` fonksiyonunu S2 JSON'ından çağırarak); motorun tamamı aynı `s7`'yi içerir.

## Girdiler (kanonik, uydurulmamış)
main.tex benchmarkları: M_Pl=2.435e18 GeV, Φ_c=0.986228 M_Pl, α=1.73399e-5,
m_ψ=1e13 GeV, E_th=1e16 GeV, λ_ψ=0.1, A_s=2.10e-10, tab:exactscan Φ_i değerleri.
Parametreler motor sabitleri olarak yazılıdır ve raporlarda kaynak gösterilmiştir.

## Kontroller
- Motor kendi kontrollerini `evidence/Q68_CHECKS.json`'a yazar (31/32; tek FAIL
  önceden var olan Q61–Q63 SHA uyumsuzluğu).
- Testler: `pytest tests/test_ptum_q68_integrated_closure.py` (4 test, ~11 sn).
- Tam regresyon: `pytest tests/` → 3233 passed, 1 skipped.
- Bütünlük: `sha256sum -c Q68_SHA256SUMS` (manifest kendini dışlar).

## Bilinen tuzaklar (Q68'den dersler)
- Mod entegrasyonunda N̄ değişkeni zorunludur; τ (konformal) değişkeninde
  a_*H_* ölçeklemesi yapılmazsa Wronskian/spline hataları sessizce sonuç bozar.
- Başlangıç türevi dönüşümü: u_N̄ = u_τ/ãH̃ (tersi ilk sürümü bozdu; de Sitter
  testi bunu yakaladı — benzer testler S3'te korunur).
