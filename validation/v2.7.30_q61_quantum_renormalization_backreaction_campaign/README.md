# v2.7.30 - Q61: Kuantum Renormalizasyon, Korunum ve Geri Tepme Kampanyasi

**Arastirma sorusu.** Kanonik PTUM Phi-psi modeli sonlu, renormalize ve kovaryant
korunan bir psi stres-enerji tensorune ve tutarli bir geri tepme sistemine
ulasabilir mi?

**Cevap: kosullu HAYIR.** Ariyabatik W-serisi gecerlidir (durgun limitte tam,
yuksek-kappa sinirinda yakinsiyor), ancak sonlu mertebe (4) cikarma sonrasi
`rho_ren` kesme ile buyumeye devam eder (us ~ 1.8; ciplak us ~ 3.9). Cikarma
mertebesini 8'e cikarmak sonucu degistirmez: engel izgara/kesme degil, durumun
UV'de kalan subleading yapisidir (`Lambda^2 x O(epsilon^2)`).

## Icerik

| yol | ne |
|---|---|
| `code/ptum_q61_quantum_renormalization.py` | bagimsiz motor (S0-S8) |
| `code/make_reports.py` | JSON kanitindan TR raporlari uretir |
| `evidence/*.json` | 11 kanit dosyasi (tanim/denklem/birim/kaynak/cozumucu/tolerans) |
| `Q61_*_TR.md` | 9 Turkce rapor |
| `SHA256SUMS`, `Q61_MANIFEST.json` | butunluk manifesti (kendini listelemez) |
| `tests/README.md` | paket test dizini (bos dizin git'te tutulmaz) |

Repo kokundeki test dosyasi: `tests/test_ptum_q61_quantum_renormalization.py`.

## Yeniden uretim

```bash
python3 code/ptum_q61_quantum_renormalization.py   # ~3 dk, evidence/ + manifest
python3 code/make_reports.py                       # TR raporlari
python3 -m pytest -q tests/test_ptum_q61_quantum_renormalization.py
```

## Sinirlar

Gate 5/6/9 kapatilmadi, Gate 8 kismi, Stage-5 baslatilmadi, P01 yok. `main.tex`
ve Q47-Q60/QFA paket dosyalari degistirilmedi; onceki kanitlarin uzerine
yazilmadi. Fiziksel parametre uydurulmadi.
