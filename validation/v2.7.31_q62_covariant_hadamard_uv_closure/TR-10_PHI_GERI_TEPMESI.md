# TR-10 PHI GERI TEPMESI: KAPANIS MATRISI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 10.1 Halka durumlari

| halka | durum | var olan | eksik | birim |
|---|---|---|---|---|
| 1. <psi^2>_ren tanimi | `CONDITIONALLY_ESTABLISHED` | Motor A/B ile Lambda^2 katsayisi ve c0 penceresi olculdu | sonlu yeniden normalizasyon kosulu (kanonik degil) | [mu^2] |
| 2. Phi kuantum kaynagi (delta m^2_eff) | `PARTIAL` | c kanonik (main.tex); <psi^2>_ren kosullu | durum secimi (B0-B5) ve mu_R | [mu^2] |
| 3. Phi enerji transferi | `NOT_ESTABLISHED` | kaynak terimi buyuklugu olculdu (S8) | renormalize stres-tensoru kapanisi | [mu^4] |
| 4. Arka plan geri tepmesi | `BACKREACTION_NOT_ESTABLISHED` | rho_ren ve p_ren kosullu olarak hesaplandi | kanonik karsi-terim degerleri + durum kosulu | [mu^4] |
| 5. Buyukluk mertebesi | `CONDITIONALLY_CLOSED` | Q61: 1e-13; Q62: kucuk oran TEK BASINA ihmal gerekcesi DEGIL | kaynak etkisinin dogrudan olcumu | [-] |
| 6. Gecerlilik bolgesi | `PARTIAL` | Q61: N~1.75'te kesme gridini asiyor; Q62'de pencere N_ref=1 | yuksek N'de tam kapsama | [-] |
| 7. Sonuc: geri tepme iddiasi | `BACKREACTION_NOT_ESTABLISHED` | yapisal zincir yazildi | renormalize <T_munu>_ren kapanisi (CONDITIONALLY_RENORMALIZED_SCHEME_DEPENDENT) | [-] |

## 10.2 Karar

**BACKREACTION_NOT_ESTABLISHED**

Gerekce: renormalize stres-tensoru kapanisi yok; kucuk rho_ren/rho_bg orani tek basina ihmal gerekcesi olarak KULLANILMADI

## 10.3 Yapilmayan cikarimlar

- rho_ren/rho_bg ~ 1e-13 (Q61) TEK BASINA 'geri tepme ihmal edilebilir' gerekcesi olarak kullanilmadi: kaynak teriminin alan denklemine etkisi ayri olculmelidir ve renormalize stres-tensoru kapanisi olmadan bu olcum anlamli degildir.
- Zincirin 1. ve 2. halkasi (psi^2_ren tanimi ve delta m_Phi^2 kaynagi) KOSULLU olarak kuruldu; 3. halkadan itibaren kapanis yok.

Kanit: evidence/Q62_BACKREACTION_MATRIX.json (sha256 40426247bb04d3b2...)
