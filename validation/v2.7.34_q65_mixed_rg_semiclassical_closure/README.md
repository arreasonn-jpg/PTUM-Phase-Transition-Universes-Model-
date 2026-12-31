# Q65 - Phi-psi karisik sektorun 1-loop RG turetimi ve yari-klasik kapanis

  validation/v2.7.34_q65_mixed_rg_semiclassical_closure/

## Icerik

  code/ptum_q65_mixed_rg.py   bagimsiz motor (S0..S11, 57 kontrol)
  code/make_reports.py        bu README + 17 rapor + SHA256SUMS + manifest
  evidence/*.json             15 makine-okunur kanit dosyasi
  TR-00..TR-16                Turkce ayrintili raporlar (ASCII)
  SHA256SUMS / Q65_MANIFEST.json   butunluk (en son yazilir, kendini dislar)

## Yeniden uretim

  /tmp/q62venv/bin/python code/ptum_q65_mixed_rg.py     # kanit JSONlari
  /tmp/q62venv/bin/python code/make_reports.py           # raporlar + manifest
  /tmp/q62venv/bin/python -m pytest tests/test_ptum_q65_mixed_rg_semiclassical_closure.py

## Ana sonuc

  b_alpha = 1.281320e-17  (TURETILDI)
  b_alpha/alpha = (4h + 6 lambda_Phi - h m_Phi^2/m_psi^2)/(16 pi^2)
  Q64'un 6.1e-6 degeri bir BETA DEGIL, kesilmis ansatz'in fit parametresidir.

## Durum

  RG_CLOSED_VACUUM_OPEN
  Gate 5 NOT MET / Gate 6 NOT MET / Gate 8 PARTIAL / Gate 9 NOT MET
  Stage-5 CLOSED / P01 NOT STARTED  (kampanya hicbir gate'i degistirmedi)
