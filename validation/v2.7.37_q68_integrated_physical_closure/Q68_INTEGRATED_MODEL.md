# Q68 — Bütünleşik Modelin Yeniden Kuruluşu

## Kanonik eylem (main.tex, L^(0): konservatif pre-reheating kesiti)
Metrik: düz FRW, ds²=−dt²+a²(t)dx², imza (−,+,+,+), indirgenmiş Planck M_Pl=2.435×10¹⁸ GeV.

- **Φ (yakıt)**: ℒ_fuel=−½(∂Φ)²−V_eff(Φ),
  V_eff=V₀(1−e^{−λ_ΦΦ²/M_Pl²}) + CW toplamı.
- **ψ (aktivatör/proxy)**: ℒ_act=−½(∂ψ)²−½m_ψ²(αΦ²/E_th²−1)ψ²−(λ_ψ/4)ψ⁴.
  m_eff²(Φ)=m_ψ²(αΦ²/E_th²−1); eşik Φ_c=E_th/√α.
- **χ (DM adayı)**: ℒ_DM=−½(∂χ)²−½m_χ²χ²−g_DM χ²Φ_res².
- **Φ_res (DE)**: ℒ_DE=−½(∂Φ_res)²−W(Φ_res).
- **Tam eylem (makalede yazılı, sayısal evrimi yok)**: ℒ_full=ℒ^(0)+ℒ_SM^(0)+ℒ_rh,
  ℒ_rh=−(ψ/Λ)𝒪_SM−½g_ψH ψ²H†H.

Alan denklemleri (Φ,ψ), Friedmann ve sektör T_μν'leri S1 sembolik motorunda eylemden
yeniden türetildi; A/B enerji bölünmeleri ve Q terimleri özdeşlik düzeyinde doğrulandı
(QB−QA=dU/dt, QΦB=−QB).

## ψ gerçekten neyi temsil ediyor?
ψ "fiziksel bir parçacık türü" olarak değil, **eşik-sonrası tachyonik aktivasyonu
temsil eden proxy mod** olarak tanımlı: (i) ψ⃗=0 homojen arka planı tam bir klasik
çözüm ama m_eff²<0 bölgesinde kararsızdır; (ii) ψ'nin soğurma sonrası w=1/3
"proxy-akışkan radyasyonu" davranışı ancak kuartik baskın rejimde geçerlidir ve
kanonik yokuşta bu rejim sağlanmamaktadır (Q57/S4); (iii) ψ→SM akışı için operatörler
yazılı ama parametreleri tanımsızdır. Dolayısıyla ψ'den **bağımsız iddialar**
(tek-alan arka plan, MS spektrumları, CW küçüklüğü) ψ yorumundan etkilenmez;
ψ'ye bağlı iddialar (ΔN_fluid, Ω_χ, T_rh) ise tanımsız parametrelere dayanır.

## Denklem envanteri (kaynak → geçerlilik → uygulama)
| Bileşen | Kaynak | Geçerlilik | Q68 uygulaması |
|---|---|---|---|
| HJ arka plan sistemi | ℒ_fuel+Friedmann | ψ=0 kesiti | S2 (DOP853, kozmik-zaman çapraz kontrol 7×10⁻¹¹) |
| Eşik koşulu m_eff²<0 | ℒ_act kütle terimi | tanım gereği | S2 kesişim analizi |
| MS skaler/tensör | lineer pertürbasyon | SR + ψ=0 arka planı | S3 (N̄ değişkeni, WKB IC'ler) |
| ψ modları | lineer δψ_k | homojen arka plan | S5 (adyabatik IC 0/1/2) |
| CW V_eff | 1-ilmek ψ döngüsü | m_eff²>0; tachyonik bölgede Im kısmı kararsızlık | S6 |
| RG betalar | 2-alan 1-ilmek | polinom kesme (boyut-6+ yok) | S1 Machacek–Vaughn |
| Reheating | ℒ_rh operatörleri | parametreler tanımsız | S7 (NOT COMPUTABLE + uzantı sınırları) |

Boyutsal tutarlılık: [U_Φψ]=4, [m_eff²]=2, [Q⁰]=5, [z]=[GeV] (ERR-01 düzeltmesiyle).
Z_2 simetrileri: Φ→−Φ, ψ→−ψ (dim-5 operatör Z_2'yi ψ'de kırar; makale bunu not eder).
