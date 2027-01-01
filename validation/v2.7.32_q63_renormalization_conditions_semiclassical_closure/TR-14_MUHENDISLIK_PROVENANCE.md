# Q63 - Muhendislik ve Provenance

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Depo

- Commit: `c1e1826fcbd97d40b948e0cde9c8c6a07b04184d` (Q63 paketi bu commit uzerine eklenmistir)
- Dal: `arena/df1d29e2-ptum-phase-transition-universe`
- Q62 referans commit: `c1e1826`
- CI: bu rapor uretildigi anda kosu tetiklenmemistir; **CI sonucu iddia
  edilmemistir** (atlama != basari kurali).
- Yeni testler: `tests/test_ptum_q63_semiclassical_closure.py` (stdlib, ayri rapor).
- Motor kontrolleri: 55/55 gecti.
- Manifest: `SHA256SUMS` + `Q63_MANIFEST.json` (en son yazilir, kendisini icermez).
- Onceki paket hash denetimi: ok=143, uyusmazlik=0, eksik=0 (5 paket).
- main.tex sha256 prefix: `0d326d5ed388a3bd` (beklenen `0d326d5ed388a3bd`).
- PR #37: DRAFT (degistirilmedi, merge edilmedi). PR #36: OPEN (dokunulmadi).

## Q62 ile iliski

Q62'nin yayimlanmis degerleri referans olarak donduruldu ve bagimsiz olarak
yeniden uretildi (ren8 rho = 0.441406, Q62 = 0.441467). Q62'nin sonucu zorla korunmadi:
Q63'un genel karari **PARTIALLY_CLOSED** iken Q62'ninki CONDITIONALLY_CLOSED idi.
