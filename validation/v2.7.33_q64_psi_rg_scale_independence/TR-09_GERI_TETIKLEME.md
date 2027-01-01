# TR-09 Phi Geri-Tetikleme Zinciri (Bolum IX)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Zincir

| Halka | Adim | Girdi | Durum |
|---|---|---|---|
| 1 | psi sektoru <T_munu> | sonlu kosullar (YOK) | KURULMADI |
| 2 | rho_psi, p_psi -> H^2 | rho_psi_ren | KOSULLU (rho_psi_ren Q63: KOSULLU_KAPANDI) |
| 3 | H^2 -> Phi arka plani | H(N) evolasyonu | KURULDU (arka plan) |
| 4 | Phi -> m_eff^2(Phi) -> psi | alpha, m_psi | KURULDU (analitik) |
| 5 | geri besleme <T_munu> | halka 1 | KURULMADI (dongu halka 1'e bagli) |

## 2. Kopuk halka

Halka 1 (psi sektorunun <T_munu>) sonlu kosullara baglidir; bu nedenle
zincir KAPANMAZ. Halka 4 (Phi -> m_eff^2 -> psi) analitik olarak kuruludur ve
kapanmistir; halka 3 (arka plan) da kuruludur. Zincirin tamami kurulmadan
"geri-tetikleme hesaplandi" denmez.

## 3. Kucuk oran uyarisi

rho_psi(vac)/rho_Phi = 1.58314e-15 ; |dH|/H = 6.66134e-16.

Bu kucuk sayilar geri-tetiklemenin ihmal edilebilir oldugunun KANITI DEGILDIR
(kampanya kurali). Kucuk oran, korunum kapanmadan ve halka 1 kurulmadan
"geri-tetikleme yok" sonucunu VERMEZ.

## 4. Dal karari

Dal L (zincir eksik). H1/H2 onerileri: nokta-ayirma penceresi acilmali
(TR-07) ve psi <T_munu> icin Hadamard durumu kanitlanmalidir.
