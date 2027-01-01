# Q68 — Reheating, Termalizasyon ve Enerji Bütçesi (S7)

## Kanonik durum: mekanizma yazılı, parametreler tanımsız
main.tex iki katmanda konuşur:
1. **L^(0) (sayısal olarak evrilen kesit)**: SM eylemi ve pertürbatif reheating
   etkileşimleri açıkça **dışarıda** bırakılır ("not included").
2. **ℒ_full = ℒ^(0)+ℒ_SM^(0)+ℒ_rh (yazılı tam eylem)**: ℒ_rh = −(ψ/Λ)𝒪_SM
   −½g_ψH ψ²H†H operatörlerini ve tam alan denklemlerini verir; metin açıkça
   "specifying the full action does not mean that the SM fields or reheating
   channels have already been numerically evolved" der.

Motor sondaları (S7): operatörler yazılı=TRUE; Λ sayısal değeri=FALSE;
g_ψH sayısal değeri=FALSE; C_f=FALSE; Φ→SM doğrudan bağlaşım=FALSE.
Λ_sc∼10¹⁴–10¹⁵ GeV ifadesi (metin) boyut-5 operatörün saçılma geçerlilik
ölçeğidir, Λ için seçilmiş bir değer değildir.

**Hüküm: T_rh kanonik girdiden HESAPLANAMAZ.** Bu "mekanizma yok" demek değildir
(operatörler yazılı) ve "T_rh=0" demek de değildir. Keyfî Γ eklenmedi.

## Enerji bütçesi (hesaplanabilen kısım)
- ε_H=1 anında kinetik/potansiyel = 1/3, 2/3.
- ψ kuyu derinliği |V_min|=μ⁴/(4λ_ψ)=2.5×10⁵² GeV⁴; V(Φ_c)'ye oranı 4.8×10⁻¹⁰ —
  ψ sektörü, Φ enerjisinin ancak ∼10⁻⁹'unu klasik olarak alabilir (S4 η ile tutarlı).

## Uzantı A/B/C sınırları (ayrı modeller; kanonik sonuç değildir)
- **A (yazılı dim-5 operatör, Λ ve C_f serbest):** EWSB sonrası
  Γ(ψ→ff̄)=Σ_f|C_f|²v²m_osc/(16πΛ²), m_osc=√2 m_ψ=1.41×10¹³ GeV.
  BBN (T_rh≥4 MeV ⇒ Γ≥Γ_BBN=2.25×10⁻²³ GeV) tek-çeşni |C|=1 için Λ≲2.8×10¹⁹ GeV
  verir (zayıf sınır). Λ=10¹⁴ GeV varsayımıyla (illüstratif) Γ=1.7×10⁻¹² GeV,
  T_rh≈1.1×10³ GeV; Λ=10¹⁵ ⇒ T_rh≈1.1×10² GeV. Bunlar **koşullu** değerlerdir.
- **B (yazılı portal, g_ψH serbest):** koherent tahmin Γ∼g²ψ₀²/(64π m_osc) ile
  BBN alt sınırı g_ψH≳8×10⁻¹⁸ (mertebe tahmini, evrim değil).
- **C (YENİ operatör, makalede yok):** doğrudan Φ Yukawa-benzeri Γ=y²m_Φ/(8π)
  için y≳1.2×10⁻¹⁷. Bu, kanonik modelin sonucu olarak **sunulmamaktadır**.

## Termalizasyon
Λ/g/C_f atanmadan termalizasyon hızı (Γ_scatt∼λ²T vb.) ve g_*(T) geçmişi
tanımlanamaz: NOT COMPUTABLE. BBN uyumu ancak Uzantı A/B parametre seçimiyle
koşullu olarak sınanabilir; kanonik modelde T_rh olmadığı için ΔN_fluid ve
Ω_χh² hedefleri türetilemez (fenomenolojik parametre olarak kalır).
