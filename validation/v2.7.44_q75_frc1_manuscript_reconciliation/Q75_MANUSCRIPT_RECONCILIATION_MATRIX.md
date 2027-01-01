# Q75 — Manuscript / PDF Synchronization Matrix (B4) and the Twelve Claims (B3)

Evidence: `Q75_RAW_EVIDENCE/Q75_B4_SYNC_MATRIX.json`,
`Q75_RAW_EVIDENCE/Q75_B3_TWELVE_CLAIMS.json`
Code: `code/ptum_q75_b_audit.py::b3`, `::b4`
`main.tex` sha256 (unchanged throughout): `0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa`

## 1. Synchronization matrix

Columns: `Alan | Mevcut main.tex | Mevcut main.pdf | Q67-Q74 kanıtı | Önerilen işlem`

| Alan | Mevcut main.tex | Mevcut main.pdf | Q67-Q74 kanıtı | Önerilen işlem |
|---|---|---|---|---|
| Friedmann ilişkisi `H²=V/[3M_Pl²(1−X²)]` | toplam biçimde var (~5067); `(1−X²)` biçimi ODE olarak (1600) | 43 sayfalık eski derlemede aynı bölüm | Q67 TR-03; Q74 T1: Friedmann residual ≤ 9×10⁻¹³ | **P1** açık ilişkiyi yaz; `DUPLICATE_OR_ALREADY_PRESENT` |
| `A_s` normalizasyonu ve `ε_*` tanımı | `A_s = V_*/(24π²M_Pl⁴ε_*)` var (1457, 1673, 5065); **`ε_*` hiç tanımlı değil** | PDF daha eski kaynaktan; bu satırların karşılığı teyit edilemedi | Q68 `A_s`; Q69 `ε_*`/pivot; Q73 `V0_MS = 2.6250e64` | **P2** `ε_* = 3X_*²` tanımını ekle; %1.4 `H_*` farkını belirt |
| BBN `Λ` sınırının yönü ve `Σ` tanımı | `H_BBN`, `T_BBN=5 MeV`, `g_*=10.75` (1245); `\|ε_bias\|_req = 7.90e28 GeV³ = 6.49e-11 ε_crit` (1250 civarı) | aynı bölüm, eski derleme | Q70 Friedmann/mode/reheating tutarlılığı | **P3** sınırın **yönünü** yaz; **`Σ` simgesi main.tex'te hiç yok** → kullanılan tanımı ekle |
| `g_*` ve `g_*s` ayrımı | `g_*` 8 yerde (1245, 1248, 2815, 2847, 2850, 2910 …), `g_*s` bir kez (2908, `s_rh`) — **aynı `T_rh` için yan yana** | aynı | Q68/Q70 | **P4** `g_*(T) ≠ g_*s(T)` ayrımını açıkça yaz; 2847–2851'de **sabit** `g_*=100` kullanıldığını belirt |
| Reheating kanallarının EW rejimine göre ayrılması | tek bir `Γ_ψ`; EW eşiği yok | aynı | Q72 4-yollu EW rejim ayrımı | **P5** kanalları EW rejimine göre ayır |
| Üç-cisim genişliği (spinor/isospin sayımı) | `Γ_{ψ→f f̄}` iki-cisim formu var; üç-cisim türetilmemiş | aynı | Q72 spinor/isospin sayımı | **P6** üç-cisim formunu sayımdan türet |
| `Γ = H` bir **tanım**dır | `T_rh ≃ (90/π²g_*)^{1/4}√(Γ_ψ M_Pl)`, `H(T_rh)=Γ_ψ` (2814–2817), koşullu ("if perturbative decay dominates and thermalization is rapid") | aynı | Q72 | **P7** yalnızca hiçbir cümlenin `Γ=H`'yi termalleşme kanıtı saymadığını doğrula — **doğru yazılmış**, `DUPLICATE_OR_ALREADY_PRESENT` |
| Yeniden normalize `⟨ψ²⟩` / `⟨T_μν⟩` **HESAPLANAMAZ** | yok | yok | Q73 R3/R4/R6/R7/R8 `NOT COMPUTABLE`; Q74 T4; Q75 A2/A3 | **P8** "bu eylemle hesaplanamaz" cümlesini ekle (eksik — her iki yerde de) |
| Wronskian: çift ve yüksek hassasiyet | yok | yok | Q72 (50-basamak mpmath) | **P9** yalnızca doğrulama ekinde |
| Yukawa hiyerarşisi bir **ansatz** | Yukawa bölümü var (1090, 1091, 1094); ansatz olduğu yazmıyor | aynı | Q72 | **P10** ansatz olduğunu adlandır |
| EFT norm sınırının dar marjı | yok | yok | Q72 | **P11** dar marjı yaz (her iki yerde de eksik) |
| Backreaction tanıları tam semiklasik çözüm **değildir** | backreaction/semiclassical geçiyor (787, 956, 1522); seviye ayrımı yok | aynı | Q73 backreaction; Q74 T6; Q75 A6 | **P12** seviye 1/2/3 ayrımını yaz |
| PDF kaynakla senkron mu? | `main.tex` son değişiklik **2026-12-10** | `main.pdf` **tek commit**: "ilk commit", **2026-11-12**, 43 sayfa | B1 blob SHA + commit geçmişi + `ModDate` | **PDF KAYNAKTAN ESKİ** (kategori 4) |
| Hangi dal kanonik? | PR #37 dalı: `main.tex` blob `f95d8678…` | PR #36 dalı: `main.pdf` blob `912df3d0…`, 53 sayfa | B1: iki dal **ayrışık** (50 ileri / 69 geri) | **KANONİKLİK KANITLANMADI** (kategori 5); sayfa sayısı kanıt değil |

### Category summary (the six required categories)

| category | count | which rows |
|---|---|---|
| present in source and reflected in PDF | 5 | Friedmann, BBN, `g_*`/`g_*s`, `Γ=H`, Yukawa |
| present in source but not in PDF | — | not decidable: the PDF is older than the source, so every post-2026-11-12 edit is unreflected (this is the honest limit of the check without regenerating the PDF) |
| missing in both | 3 | `⟨ψ²⟩`/`⟨T_μν⟩` not computable; EFT norm margin; Wronskian precision |
| **PDF built from older source** | 1 | the whole PDF (43 pp, `ilk commit`) |
| **canonicality unproven** | 1 | 43 pp (PR #37 lineage) vs 53 pp (PR #36 lineage) |
| belongs only in an appendix / validation report | 1 | Wronskian precision, Q73/Q74 methodology |

**The "present in source but not in PDF" row is deliberately left
undetermined.** Deciding it would require building the PDF, which is forbidden;
the correct statement is that the PDF predates the source.

## 2. The twelve specific claims (B3)

Statuses drawn only from the six-value vocabulary. Locations are 1-based lines
of the current `main.tex`.

| # | claim | status | `main.tex` | finding |
|---|---|---|---|---|
| 1 | `H² = V/[3M_Pl²(1−X²)]` | `DUPLICATE_OR_ALREADY_PRESENT` | 5067, 1600 | the sum form is stated at 5067 and `(1−X²)` appears as an ODE at 1600; the explicit relation is not written out |
| 2 | explicit `ε_*` and scalar amplitude normalisation | `DUPLICATE_OR_ALREADY_PRESENT` | 1457, 1673, 5065 | `A_s = V_*/(24π²M_Pl⁴ε_*)` is present three times, but `ε_*` is **never defined** — this is the actual gap and is carried in P2 |
| 3 | direction of the BBN `Λ` bound and the `Σ` definition | `MANUSCRIPT_CORRECTION_REQUIRED` | 188, 264, 1222, 1226, 1245 | the numeric bound `\|ε_bias\|_req = 7.90e28 GeV³ = 6.49e-11 ε_crit` is given; the **direction** of the bound on `Λ` is not; **the symbol `Σ` occurs 0 times in `main.tex`**, so the definition under which the bound was derived is absent |
| 4 | `g_*(T)` vs `g_*s(T)` | `DUPLICATE_OR_ALREADY_PRESENT` | 1245, 1248, 2815, 2847, 2908 | **both symbols are used side by side for the same `T_rh`** (`ρ_rad` with `g_*`, `s_rh` with `g_*s`) — the distinction is *present*; what must be added is that `g_*(T) ≠ g_*s(T)` and that a **constant** `g_* = 100` is used at 2847–2851 |
| 5 | reheating channels separated by EW regime | `MANUSCRIPT_REQUIRED` | 272, 281, 788 | a single `Γ_ψ`; no EW-regime split |
| 6 | three-body width from spinor / isospin counting | `MANUSCRIPT_CORRECTION_REQUIRED` | 2746, 2805, 2823 | "three-body electroweak-symmetric widths" is mentioned at 2805 but no spinor/isospin derivation is given; the only explicit formula is the two-body `Γ_{ψ→f f̄}` |
| 7 | `Γ = H` is a definition, not a thermalization proof | `DUPLICATE_OR_ALREADY_PRESENT` | 2817 | `H(T_rh)=Γ_ψ` is written as a **definition** at 2814–2817, explicitly conditional on "perturbative decay dominates and thermalization is rapid", and 2801/2811/2877 state the caveats. **This one is already correct** |
| 8 | renormalized `⟨ψ²⟩`/`⟨T_μν⟩` NOT COMPUTABLE | `MANUSCRIPT_REQUIRED` | 682, 3047, 3049 | `⟨ψ²⟩` occurs but there is no renormalization statement; the "not computable" sentence is missing |
| 9 | Wronskian in double vs high precision | `VALIDATION_APPENDIX_ONLY` | 757, 766, 770 | only in the validation appendix; the 50-digit check is the decisive one |
| 10 | Yukawa hierarchy is an ansatz | `MANUSCRIPT_CORRECTION_REQUIRED` | 1090, 1091, 1094 | the assumed structure is not named as an ansatz |
| 11 | narrow margin of the EFT norm bound | `MANUSCRIPT_REQUIRED` | 185, 1072, 1087 | the bound and its narrow margin are not stated |
| 12 | backreaction diagnostics ≠ full semiclassical solution | `MANUSCRIPT_CORRECTION_REQUIRED` | 787, 956, 1522 | the levels 1/2/3 distinction is absent |

**Note on the correction of Q75's own first pass.** Checks 4 and 7 were
initially marked `MANUSCRIPT_CORRECTION_REQUIRED`; reading the actual text showed
that the `g_*`/`g_*s` pair *is* present and that `Γ=H` *is* written as a
conditional definition. Both were corrected to
`DUPLICATE_OR_ALREADY_PRESENT`. This is recorded because the first pass was
wrong and was fixed against the text, not against expectation.

## 3. Where the proposed replacement text goes

**Only in `Q75_PROPOSED_MAIN_TEX_PATCH.md`.** `main.tex` is untouched
(sha256 verified before and after: `0d326d5e…`), and `main.pdf` was never
created, regenerated or overwritten.
