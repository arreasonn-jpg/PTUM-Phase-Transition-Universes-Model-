# Q63 testleri

`tests/test_ptum_q63_semiclassical_closure.py` (depo kokunde, `tests/` altinda)
yalnizca standart kutuphane kullanir; motor calistirilmaz, kanit JSON'lari
okunur.

- Grup A (22 test): yapisal/provenance sozlesmeleri (dosyalar, manifest
  tutarliligi, ASCII, matris deger kumesi, dallanma gunlugu alanlari, yasak
  iddialarin kapali olmasi).
- Grup B (35 test): fizik kontrolleri (analitik Hadamard katsayilari, UV ve Q61
  ussu, sema aileleri ve cL, noktasal ayirma esikleri, korunum merdiveni ve
  Lambda olceklemesi, geri tepme yayilimi, Q62'den farkli karar).

Toplam 57 test. Calistirma:

```
python3 -m pytest tests/test_ptum_q63_semiclassical_closure.py -q
```
