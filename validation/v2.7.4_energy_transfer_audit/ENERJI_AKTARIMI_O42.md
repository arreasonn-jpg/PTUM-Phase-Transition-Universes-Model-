# O4.2 — Enerji Bütçesi: Büyüme Üssü ile Enerji Aktarımı Arasındaki Bağ

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 3 ve 6 (sektör enerjileri, aktarım terimi, korunum, büyüme–enerji bağı, geri tepme)
**Etiket:** `MATHEMATICALLY_PROVEN` (yoğunluklar, aktarım terimi, korunum, büyüme–enerji bağı) ·
`ANALYTICALLY_DERIVED` (geri tepme koşulları) · `NOT_INDEPENDENTLY_VERIFIED` (fiziksel yorum)
**Kaynak JSON:** `O42_ENERGY_TRANSFER.json`, `O42_EQUATIONS.json`

## 1. Sektör tanımları (kaynaktan birebir)

    rho_Phi = 1/2 Phidot^2 + V_eff(Phi),        V_eff = V0 (1 - exp(-lambda_phi Phi^2 / M_Pl^2))
    p_Phi   = 1/2 Phidot^2 - V_eff(Phi)

    rho_psi = 1/2 psidot^2 + 1/2 m_eff^2(Phi) psi^2 + 1/4 lambda_psi psi^4
    p_psi   = 1/2 psidot^2 - 1/2 m_eff^2(Phi) psi^2 - 1/4 lambda_psi psi^4
    m_eff^2(Phi) = m_psi^2 (Phi^2 / Phi_c^2 - 1)

Bu, `ptum_task1_simulation.rho_psi / pressure_psi` ile **ayni** tanimdir: minimumdan arindirilmamis
("raw") potansiyel. Friedmann denklemine giren budur. Kaynak kodda ayrica bir *kaydirilmis* potansiyel
vardir: `psi_excitation_potential` = 1/4 lambda_psi (psi^2 - psi_min^2)^2 ve `w` bunu kullanir. O4.2 bu iki
konvansiyonu ayirir (bkz. `W_Q_UZLASTIRMA_O42.md` §6); burada enerji butcesi **raw** tanimla yazilir, cunku
H'i besleyen odur.

## 2. Aktarim teriminin turetilmesi

psi satirini psidot ile, Phi satirini Phidot ile carpip
`d/dt[1/2 m_eff^2 psi^2] = m_eff^2 psi psidot + 1/2 (dm_eff^2/dt) psi^2` ozdesligini kullaninca, fazladan
terim **budur** ve baska hicbir terim kalmaz:

    d rho_psi/dt + 3H (rho_psi + p_psi) = +Q
    d rho_Phi/dt + 3H (rho_Phi + p_Phi) = -Q
    Q = 1/2 (dm_eff^2/dt) psi^2 = (alpha m_psi^2 / E_th^2) Phi Phidot psi^2
    d rho_top/dt + 3H (rho_top + p_top) = 0     (ozdeslik, ihmal yok)

`Q`'nun kaynak koddaki `waterfall_transfer_rate` ile **birebir** ayni oldugu uc noktada kanitlanmistir
(goreli fark tam olarak 0.0, bkz. tablo). `waterfall_excitation_transfer_rate` ise
`Q - dV_min/dPhi * Phidot`, `V_min = -|m_eff|^4 / (4 lambda_psi)`; onun da goreli farki 0.0'dir. Yani iki
fonksiyon arasindaki fark bir hata degil, bir konvansiyon farkidir ve O4.2 bunu ilk kez kapali bicimde yazar.

### 2.1 Sayisal dogrulama (kaynak kodun kendi sag tarafi ile)

| Phi/Phi_c | psi (GeV) | psidot (GeV^2) | Q (GeV^4) | psi sektoru artigi | Phi sektoru artigi | toplam artik |
|---|---|---|---|---|---|---|
| 0.9 | 1e+12 | 3e+05 | -3.7477e+57 | 0.0e+00 | 1.92e-09 | 1.92e-09 |
| 0.5 | 5e+12 | -2e+06 | -5.2052e+57 | 0.0e+00 | 2.08e-09 | 2.08e-09 |
| 0.2 | -4e+12 | 7e+05 | 1.3325e+56 | 0.0e+00 | 1.49e-08 | 1.49e-08 |

`psi` sektorundeki artik tam sifirdir (cebirsel ozdeslik). `Phi` sektorunde artik 1.5e-08 mertebesindedir
ve tamamen kayan nokta yuvarlamasindan gelir: iki buyuk sayinin farki (`rho_Phi` ~ 1e56, `Q` ~ 1e57). Bu
artik **fiziksel degil sayisaldir** ve `NUMERICALLY_SUPPORTED_ONLY` etiketiyle kaydedilmistir.

## 3. Isaret ne anlama gelir

Yuvarlanma sirasinda `Phidot * Phi < 0` oldugundan `Q < 0`: psi sektoru enerjisini Phi'ye verir, tachyon
derinlesirken. Bu, "psi enerji kazaniyor" ifadesiyle **celismez**, cunku:

- `rho_psi` raw tanimdir ve `1/2 m_eff^2 psi^2` terimi negatiflesir; sektorun toplam yogunlugu **duser**.
- Kuyu tabanina gore *uyarilma* enerjisi `1/4 lambda_psi (psi^2 - psi_min^2)^2` ise **artar**: taban
  duserken alan tabanin ustunde kalir.

Iki buyukluk ayni sey degildir ve O4.2'nin en sik yapilan hatayi engelleyen sonucu budur. Hangi soruyu
sordugunuza gore isaret degisir; bu yuzden `w` (uyarilma) ile `Q` (raw) dogrudan karsilastirilamaz.

## 4. Buyume ussu enerji aktarimi degildir

Lineer buyuyen bir mod icin (`deltapsi` ~ exp(G)):

    Delta rho_delta = rho_delta(0) * (exp(2G) - 1)
    tavan: |V_min| = |m_eff|^4 / (4 lambda_psi) <= m_psi^4 / (4 lambda_psi)

Bu baginti **carpan** ile **kaynak** arasindaki farki yazar: `G` tohum enerjisini carpar, onu yaratmaz.
`rho_delta(0) = 0` ise `Delta rho = 0`, `G = 141.8` olsa bile. Kampanyanin G_ust degeriyle amplifikasyon
faktoru `exp(2 * 141.78) = 1.397e123` olur; bu sayi bir tohumla carpilmadikca hicbir enerji ifade etmez ve
koddaki tek tohum klasiktir.

`deltapsi`'nin geri tepmesi ikinci mertebedir:

    dH_delta/dt = -3H deltapsidot^2 + 1/2 (dm_eff^2/dt) deltapsi^2

Birinci terim her zaman kayiptir (genisleme), ikincisi Phi ile takastir ve isareti `dm_eff^2/dt`'ye baglidir.
Tachyon derinlesirken ikinci terim negatiftir: genlik buyurken **raw** enerji dusebilir. Ayrica `m_eff^2 < 0`
oldugu icin kuadratik Hamiltonian alttan sinirli degildir; buyuyen mod, bir maksimumdan yuvarlanan alanin
kendi enerji yogunlugunu dusurmesidir. Bu yuzden "enerji kazanci" sezgisi burada yanilticidir.

## 5. Geri tepme ne zaman ihmal edilebilir (iki ayri seviye)

**5.1 Perturbasyon seviyesi.** `deltapsi` yogunluga ikinci mertebeden girer; kuantum tabani
`deltapsi ~ H/2pi` ile oran `m_psi^2 / (24 pi^2 M_Pl^2)` olur; grid uzerinde en buyuk deger **7.120e-10**.
Yani bu seviyede geri tepme **her yerde** ihmal edilebilir. Bu, "sabit arka plan" varsayiminin lineer
mertebede mesru oldugunu gosterir.

**5.2 Doyma seviyesi.** Alan kuyuya yerlesirse cekebilecegi enerji `|V_min|`'dir ve sabit arka plan
yaklasimi icin oran `<< 1` olmalidir: `m_psi^4 / (4 lambda_psi * 3 H^2 M_Pl^2)`. Gridde

| olcut | deger |
|---|---|
| satir sayisi | 45 |
| ihlal eden satir | 17 |
| en buyuk oran | 1.298e+08 |
| en kucuk oran | 1.298e-19 |

Ihlal eden satirlarin hepsi yuksek `m_psi` kosesindedir (`m_psi = 1e15` ve bir kismi `1e13`): orada psi'nin
vakum enerjisi `rho_Phi`'yi asar, yani **sabit arka plan varsayimi tutarsizdir** ve o satirlarda cikarilan
hicbir sonuc "arka plan degismez" diye sunulamaz. O4.2 bu satirlari silmez, **isaretler**. Ayrica
`G_alt >= req` cemberinin bu satirlarda yeterlilik *kaniti* olmadigini da not eder: geri tepme buyukse pompa
zaten kendi varsayimini curutmustur.

## 6. Yorum siniri

an energy-transfer statement here is a statement about two classical homogeneous fluids. It is not a particle-production rate, not a reheating temperature, and not a relic density

Bu cumle bir stil tercihi degil, bir sinirdir: O4.2 hicbir yerde "parcacik uretimi", "reheating sicakligi"
veya "kalinti bollugu" demez, cunku kuantum vakum baslangic kosulu kodda yoktur. Klasik homojen iki akiskan
arasindaki enerji takasi hesaplanmistir; evrenin isinmasi hesaplanmamistir.

## 7. Bu belgenin kanitlamadigi seyler

- `Delta rho_delta = rho_delta(0) (exp(2G) - 1)` bir *ust sinir iliskisi* degil, bir tanim bagintisidir;
  `G`'nin kendisi cember icinde kaldigi icin `Delta rho` de cember icindedir.
- 17 satirda doyuma ulasan geri tepme hesaplanmamistir; orada cozum arka planla birlikte yapilmalidir ve bu
  P01'in isidir.
- Sureklilik artiklari sayisaldir; cebirsel ozdeslik yalnizca psi sektoru icin tam olarak gosterilmistir.
- `Q`'nun isareti boyunca sabit degildir: Phi donum noktasinda `Phidot` isaret degistirir, dolayisiyla `Q`
  de isaret degistirir. O4.2 bunu "zaman ortalamasi" olarak yumusatmaz.
