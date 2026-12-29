# O4.5 — Başlangıç Koşulu Matrisi: Birincil Kol vs Kontrol Kolu

**Paket:** `validation/v2.7.10_o45_scientific_closure`

---

## 1. İki kol, iki farklı soru

| | **Birincil P01 kolu** | **Kontrol kolu** |
|---|---|---|
| P01 alanı | `primary_arm_zero_seed` | `control_arm_seeded` |
| `ψ₀` | **0.0** | **1.410674e+13 GeV** |
| `ψ̇₀` | **0.0** | **1.990000e+25 GeV²** |
| `ψ₀/ψ_min` | tanımsız (0) | **0.141067** |
| `Q` | **0.0** | tanımlı |
| `D` | **0.0** | tanımlı |
| `R_Q` | **None → TANIMSIZ (0/0)** | **+0.006184314893** (T_c) |
| Enerji aktarımı tanımlı mı? | **HAYIR** | EVET |
| ψ üretimi kanıtlandı mı? | **HAYIR** | — (tohum dışarıdan verilir) |

Φ tarafı iki kolda **aynıdır**: `Φ₀ = 2.425480e+18 GeV`,
`Φ̇₀ = -4.394028e+30 GeV²`, `H₀ = 1.283481e+12 GeV`,
`ε_H,0 = 0.988368`.

## 2. Birincil kolda ne olur?

`ψ = 0` bir başlangıç değeridir ve klasik denklemin **tek** çözümü `ψ(t) ≡ 0`'dır. Bu nedenle:

```
Q ≡ 0        D ≡ 0        R_Q = 0/0  →  TANIMSIZ
```

Bu bir "sıfır sonuç" değil, **tanımsız bir sorudur**: klasik çerçevede birincil kolda ψ üretimi
mekanizması yoktur. Kuantum tohumlama bu paketin kapsamı dışındadır (`UNRESOLVED`).

## 3. Kontrol kolu birincil kolun limiti midir?

**Hayır.** İki gerekçe:

1. `ψ₀/ψ_min = 0.1411` **sonlu ve büyüktür** (≈ %14); perturbatif bir
   genişleme değildir.
2. `g → 0` limitinde `R_Q` iyi tanımlı bir limite gitmez: `Q ∝ ψ²`, `D ∝ ψ̇²` olduğundan oran
   `0/0` olur. Yani kontrol kolu sonuçları `g = 0` noktasına **sürekli taşınmaz**.

`psi_0 != 0 bir baslangic kosuludur; psi = 0 koluyla ayni cozum degildir ve g -> 0 limitinde R_Q tanimsizlasir (0/0). Kontrol kolu, birincil kolun perturbatif genislemesi DEGILDIR: psi_0/psi_min = 0.1411 sonlu ve buyuktur.`

## 4. O4.4.x sonuçlarının kol ataması

| Paket | Nicelik | Kol | Birincil kola taşınabilir mi? | Gerekçe |
|---|---|---|---|---|
| O4.4 | 21 satirin G_upper / G_lower / requirement | CONTROL | HAYIR | birincil kolda psi = 0 oldugundan psi buyumesi tanimsiz; nicelik psi tohumuna bagli |
| O4.4 | enerji aktarimi ham integralleri (I_Q, D) | CONTROL | HAYIR | psi = 0 => Q = D = 0; oran tanimsiz |
| O4.4.1 | arka plan tutarliligi, dal A/B karsilastirmasi, beta_rho | CONTROL | HAYIR | dal karsilastirmasi psi tohumunun buyuklugune bagli; sonuc 'psi = 0' koluna tasinamaz |
| O4.4.1 | G_nl = -0.5 ln(1-rho^2) | BOTH | HAYIR | cebirsel esik psi normalizasyonuna bagli; g -> 0 limitinde G_nl tanimsizlasir |
| O4.4.1 | Gronwall kumeleri ve infimum (Set A/B/C/D) | BOTH | EVET | katsayi kumeleri uzerine matematiksel ifade; psi baslangic degerine bagli degil |
| O4.4.2 | 21 satirin birlesik VALID/INVALID karari | CONTROL | HAYIR | INVALID gerekceleri psi tohum enerjisi ve psi tohum tabanindan gelir |
| O4.4.2 | 2525.19 cebiri (D_full/D_ref), dal duzeltmesi | BOTH | EVET | psi = 0 dilimi ile psi != 0 dilimi arasindaki katsayi farki; cebirsel |
| O4.4.2 | R_Q(T_c) = +0.006184314893 (rest/slowroll/attractor uclusu) | CONTROL | HAYIR | psi = 0 icin R_Q = 0/0; deger ayrica lineer tani ve pencereye bagli |
| O4.4.3 | kanonik phi tohumu (Phi_dot_0 = -4.394e30 GeV^2) | BOTH | EVET | phi baslangic kosulu iki kolda da aynidir; psi tarafi kollari ayirir |
| O4.4.3 | uc eksen siniflandirmasi (A/B/C) | CONTROL | HAYIR | B ve C eksenleri psi tohumuna bagli; A ekseni phi arka planina bagli |
| O4.4.3 | virial formulunun uygulanamazligi | BOTH | EVET | omega^2 < 0 arka plan ozelligidir; psi tohumundan bagimsiz |
| O4.4.3 | D1/D2/D3 esik tanimlari ve %96.8 dogrusal-olmayan kesir | CONTROL | HAYIR | psi = 0 icin dogrusal olmayan rejim yoktur; kesir psi tohumuna bagli |

**Özet:** 7 satır kontrol koluna, 5 satır
her iki kola (denklem/cebir düzeyi) aittir; **hiçbir nicel sonuç** birincil kola taşınamaz.

Taşınabilen: 4 başlık — Gronwall kumeleri ve infimum (Set A/B/C/D), 2525.19 cebiri (D_full/D_ref), dal duzeltmesi, kanonik phi tohumu (Phi_dot_0 = -4.394e30 GeV^2), virial formulunun uygulanamazligi.

Taşınamayan: 8 başlık.

## 5. Kolların ayırma kuralları

1. R_Q yalnizca kontrol kolunda tanimlidir; birincil kolda 0/0'dir.
2. Kontrol kolu sonuclari 'kanonik fiziksel model' olarak etiketlenemez.
3. Psi tohumuna bagli her nicelik (G, R_Q, kuantum tabani, beta_seed) kontrol koluna aittir; psi = 0 koluna tasinamaz.
4. Phi arka planina ait nicelikler (tohum, eps_H ucu, omega^2 isareti) iki kolda ortaktir.

## 6. Karar

> O4.4 / O4.4.1 / O4.4.2 / O4.4.3 nicel sonuclarinin TAMAMI kontrol kolunun g = 1 noktasina aittir; kanonik birincil kolda psi uretimi veya enerji aktarimi gosterilmemistir

Etiket: `MATHEMATICALLY_PROVEN`.
