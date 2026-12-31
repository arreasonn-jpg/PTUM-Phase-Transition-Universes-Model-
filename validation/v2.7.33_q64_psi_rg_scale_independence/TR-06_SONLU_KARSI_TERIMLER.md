# TR-06 Sonlu Karsi-Terim Karsilastirmasi (Bolum VII)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Olcek aileleri

| Aile | Tanim | Etiket |
|---|---|---|
| R1 | mu_R = H_ref (sabit referans Hubble olcegi) | CONDITIONAL_SCHEME |
| R2 | mu_R = mu (kanonik kutle olcegi, Q63) | CONDITIONAL_SCHEME |
| R3 | mu_R genel pozitif (grid) | CONDITIONAL_SCHEME |

Aile yayilimi (1-loop CW modeli, mu_R araligi ~20 dekad): psi2 = 1.277804,
rho = 1.289897. Ayni mu_R'de iki farkli sonlu kosul arasindaki goreli fark: 0.018928
(yani mu_R secimi gozlenebiliri BELIRLEMEZ).

## 2. 24 satirlik etiket tablosu

| Nicelik | Aile | Etiket |
|---|---|---|
| psi2_sonlu | R1 | CONDITIONALLY_FIXED |
| psi2_sonlu | R2 | CONDITIONALLY_FIXED |
| psi2_sonlu | R3 | SCHEME_DEPENDENT |
| rho_sonlu | R1 | CONDITIONALLY_FIXED |
| rho_sonlu | R2 | CONDITIONALLY_FIXED |
| rho_sonlu | R3 | SCHEME_DEPENDENT |
| vakum_V0 | R1 | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS |
| vakum_V0 | R2 | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS |
| vakum_V0 | R3 | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS |
| b_alpha | R1 | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS |
| b_alpha | R2 | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS |
| b_alpha | R3 | NOT_COMPUTABLE_FROM_CANONICAL_INPUTS |
| beta_lam | R1 | RG_DERIVED |
| beta_lam | R2 | RG_DERIVED |
| beta_lam | R3 | RG_DERIVED |
| beta_m2 | R1 | RG_DERIVED |
| beta_m2 | R2 | RG_DERIVED |
| beta_m2 | R3 | RG_DERIVED |
| gamma | R1 | RG_DERIVED |
| gamma | R2 | RG_DERIVED |
| gamma | R3 | RG_DERIVED |
| cL | R1 | RG_DERIVED |
| cL | R2 | RG_DERIVED |
| cL | R3 | RG_DERIVED |

## 3. Ayrim (kampanya kurali)

- Beta-fonksiyonlari ve cL: **RG_DERIVED** ve AILE-BAGIMSIZ (mu_R degisse de
  ayni). Bu, "mu_R secmek" ile "sonlu karsi-terimleri belirlemek" arasindaki
  farki somutlastirir.
- Sonlu parcalar (psi^2, rho - rho_vac): R1/R2'de **CONDITIONALLY_FIXED**,
  R3 (genel mu_R) icin **SCHEME_DEPENDENT**.
- Vakum enerjisi ve b_alpha: her ailede
  **NOT_COMPUTABLE_FROM_CANONICAL_INPUTS**. Kanonik metin bu iki buyukluk icin
  girdi saglamaz (TR-01, TR-04).
