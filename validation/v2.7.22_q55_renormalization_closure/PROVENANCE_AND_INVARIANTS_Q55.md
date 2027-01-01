# Q55 Provenansı, Değişmezler ve Olgunluk

## 1. Kaynak ve bütünlük

| öğe | değer |
|---|---|
| `main.tex` SHA-256 | kayıtlı, paket içinde tutarlı |
| metin çapaları | **20** doğrulandı (satır + birebir ifade) |
| doğrulanan önceki paket | **9** manifest (Q47–Q54) |
| hash uyuşmazlığı | **0** |
| Q53/Q54 kullanımı | yalnızca **salt okunur** kanıt (kutup katsayısı 12, Z/γ girdileri, 1104/552) |
| yeniden kullanılan önceki kod | **yok** (Q55 bağımsız modül) |

Çapalar (örnek): `main.tex:2141` `g_{\psi H}`; `2149` `\mathcal{O}_{\rm SM}={}`; `2150`
`C_d H d_R`; `2154` `\mathcal{L}_{\psi{\rm SM}}^{(5)}`; `2155` `\frac{\psi}{\Lambda}`; `2250`
`\lambda_H(H^\dagger H)^2`; `2115` `-2\lambda_H(H^\dagger H)H`; `2356` `[\lambda_H]`; `2348`
`[U_Y]`; `2358` dimension-five; `2361` free parameters; `5532` `d=4-\epsilon`; `5543`
`no renormalization scale`; `2096` `\Box\psi`.

## 2. Denetimler (40/40)

| grup | örnek |
|---|---|
| bütünlük | manifest, `main.tex` hash, 20 çapa, 15 ifadelik yokluk/bağlam taraması |
| D1 | 7 adım, `Δ = −p`, `γ = 2p`, kural türetimi, iki yön eşdeğerliği, karar |
| ε | `1/ε` vs `2/ε'`, `Δ' = 2Δ`, değişmezlik, `12` vs `24` |
| normalizasyon | `2T` (16 atama), 24 düzenleme tekliği, eşlenme sabit noktasızlığı, `1104/552` |
| alan | 15 kalem, `n_computed = 0`, `no_zero_substitution` |
| iki-ilmek | 3 sınıf, `L = 2`, 8 alt-divergence, katsayı `null` |
| kararlar | kanonik/benchmark ayrımı, `numeric_coefficients_for_ptum = 0` |
| refah | kod ASCII-only, önceki paketler değişmedi, birleştirme yok |

## 3. Değişmezler

* Gate 5/6/9 = **NOT MET**, Gate 8 = **PARTIAL**, Stage-5 = **CLOSED**, P01 = **NOT STARTED**.
* PR #36 = **OPEN**, PR #37 = **DRAFT**; **hiçbir birleştirme yok**.
* Q47–Q54 **salt okunur**; Q53/Q54 `modified = false`.
* `numeric_assignments_for_ptum = 0`; `benchmark_values_are_ptum_values = false`.
* Fiziksel tamamlanma **%0.0**.

## 4. Olgunluk

| kalem | değer |
|---|---|
| mühendislik/nümerik olgunluk | **%90.0** |
| fiziksel tamamlanma (kanonik) | **%0.0** |
| ağırlık: kanonik `Z/γ/β` | %7 → **0 puan** |
| ağırlık: hesaplanmış iki-ilmek katsayısı | %3 → **0 puan** |

## 5. Sınırlar ve dürüstlük

* Hesaplanmamış hiçbir nicelik `0` yazılmadı: alan `Z`'leri, iki-ilmek katsayısı, `β`, `μ`.
* İki-ilmek sınıf sayımı bir **bacak/döngü sayımıdır**; diyagram gerçekleşmesi denetlenmedi.
* Q53/Q54'teki D1 farkı **sessizce düzeltilmedi**; yalnızca Q55'te ilan edildi.
* `γ = +24/(16π²)ReT` **yalnızca karışım katkısıdır**; tam `γ` için alan `Z`'leri gerekir.
* Benchmark sayıları PTUM sonucu **değildir**.

## 6. Yerel testler ve CI (AYRI raporlanır)

### 6.1 Yerel (sandbox, `/tmp/q53venv`: pytest + numpy/scipy/sympy/mpmath)

| kapsam | sonuç |
|---|---|
| `tests/test_ptum_q55_renormalization_closure.py` | **137 passed** (0 failed, 0 skipped) |
| tam `tests/` suite | **2056 passed, 1 skipped** (5 uyarı, 333.7 s) |
| `v2.7.4_energy_transfer_audit/` mutasyonu | `git checkout --` ile **geri alındı** (temiz ağaç) |
| commit | `62810bf` |

### 6.2 CI (GitHub Actions, workflow run `52746298916`, `headSha 62810bf`)

| iş | sonuç |
|---|---|
| `python-regression` | **success** |
| `latex-build` | **success** |
| `detect-bundled-archive` | **success** |
| `twofield-lattice-classical-smoke` / `-convergence` | success |
| `lattice-uv-cutoff-audit`, `adiabatic-band-convergence-audit`, `prethreshold-mode-grid-audit` | success |
| `scan-*`, `class-cobaya-archive-audit` | **skipped** (tasarım gereği; `PTUM.zip` ağaçta yok) |
| workflow sonucu | **success** |

**Yerel ve CI sonuçları ayrıdır**; ikisi de yeşil olmadan paket başarılı ilan edilmez.
