# TR-10 - Butunsel olgunluk matrisi (S9)

Boyutlar: D1 formal turetme, D2 sayisal kapanis, D3 gozlemsel test, D4 bagimsiz uretim

| alan | D1 | D2 | D3 | D4 | toplam | gerekce |
|---|---|---|---|---|---|---|
| F01 fuel alani Phi ve potansiyeli | 3 | 3 | 2 | 3 | 11 | V(Phi) turetildi, 8 satir yeniden uretildi |
| F02 esik kosulu ve Phi_c | 3 | 3 | 1 | 3 | 10 | alpha=E_th^2/Phi_c^2 ve x_end=0.9862 dogrulandi |
| F03 psi proxy alani ve tachyonic buyume | 2 | 1 | 1 | 1 | 5 | denklemler yazili; nonlineer buyume cozulmedi |
| F04 yari-klasik kapanis / geri tepme | 3 | 2 | 1 | 2 | 8 | CW orani 1e-10, adyabatiklik saglandi |
| F05 inflasyon arka plani (exact) | 3 | 3 | 3 | 3 | 12 | tab:exactscan 8/8, n_s/r Planck/BK18 icinde |
| F06 perturbasyonlar (Mukhanov-Sasaki) | 3 | 2 | 2 | 2 | 9 | tilt 3.5-5.7e-4 farki yeniden uretildi |
| F07 CLASS/Cobaya sektoru | 2 | 1 | 1 | 0 | 4 | kod var; olabilirlik karsilastirmasi bagimsiz degil |
| F08 karanlik radyasyon (Delta N_fluid) | 1 | 0 | 1 | 1 | 3 | fenomenolojik parametre; turetme yok |
| F09 karanlik madde (chi) | 1 | 0 | 1 | 0 | 2 | Omega h^2 hedef; relik hesabi yok |
| F10 karanlik enerji (Phi_res) | 2 | 1 | 2 | 2 | 7 | tarama %89.5/%95.0 yeniden uretildi |
| F11 reheating ve sicaklik gecmisi | 1 | 0 | 0 | 0 | 1 | Gamma, dallanma, termalizasyon cozulmedi |
| F12 entropi ve BBN | 2 | 1 | 2 | 2 | 7 | s_0 ve S_tot dogrulandi; T_rh bagli degil |
| F13 domain wall / bias sektoru | 3 | 2 | 2 | 3 | 10 | sigma, H_dom, eps_crit, A_crit dogrulandi |
| F14 lattice / nonlineer dinami | 1 | 0 | 0 | 0 | 1 | lattice denklemleri var; kapanis yok |
| F15 RG / bir-halka | 3 | 2 | 0 | 2 | 7 | beta eslesmesi tam (fark=0); UV tamamlanma yok |
| F16 UV tamamlanma / EFT gecerliligi | 1 | 0 | 0 | 0 | 1 | H/M_Pl<1e-4 saglanir; UV teori yok |
| F17 kararlilik (ghost/gradient) | 2 | 1 | 0 | 1 | 4 | sembolik kosullar var; tam analiz yok |
| F18 provenance / tekrarlanabilirlik | 3 | 2 | 0 | 2 | 7 | 9 paket manifest dogrulandi; Q67 motoru bagimsiz |
| F19 test altyapisi | 2 | 2 | 0 | 1 | 5 | 88 test dosyasi / 2519 fonksiyon; Q67 testleri eklendi |
| F20 falsifikasyon agaci | 3 | 2 | 2 | 2 | 9 | r erisimi 4/8 satir; n_s 1.2-2.0 sigma |
| F21 enerji paylasimi (uclu) | 1 | 0 | 1 | 0 | 2 | 'turetilmis cikti degil' olarak isaretli |

Toplam: 125/252 (49.6%).

Sayisal kapanis (D2) kuresel olarak en zayif boyuttur; en dusuk skorlu alanlar F11 (reheating), F14 (lattice), F16 (UV), F09 (karanlik madde), F21 (enerji paylasimi).
