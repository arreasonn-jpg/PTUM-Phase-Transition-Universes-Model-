# Q70 — Friedmann Kimliği ve HJ Faz Uzayı Tekilliği

## 1. Doğru Friedmann bağıntısı
x=Φ/M_Pl, dx/dN=√6 X, ε_H=3X² ⇒ Φ̇=√6 M_Pl H X ⇒ Φ̇²/2=3M_Pl²H²X².
3M_Pl²H²=Φ̇²/2+V ⇒ **H²=V/(3M_Pl²(1−X²))=V/(3M_Pl²(1−ε_H/3))**.
ε_H=1'de (X²=1/3): H²=V/(2M_Pl²) — sonlu. Q69 motorunun kullandığı (1−3X²)
paydası burada sahte ıraksamaya yol açıyordu (repo `ptum_ms_modes.py` başından
beri doğru (1−X²) kullanıyordu; Q69/Q68 motorları sapmıştı).

Nicel etki (λ=0.02, boyutsuz oran H_wrong/H_correct=√[(1−X²)/(1−3X²)]):
- pivotta (ε_H*=1.37×10⁻³): **1.00046** — pivot-ölçekli Q69 sonuçları pratikte etkilenmedi.
- Q69'un durduğu Nb_end−0.05'te (ε_H=0.922): **2.976**.
- Nb_end−0.001'e tarama maksimumu: **19.9**; endpoint'te →∞ (sahte).
HJ yolundan H(N) ile doğrudan kozmik-zaman Friedmann hesabı farkı: max rel **1.9×10⁻¹³**.

## 2. Üç normalizasyon (ε_* belirsizliği gizlenmedi)
`main.tex` ε_*'yi tanımlamıyor (1457/1673/5065'te 3 geçiş, tanım satırı yok);
ε_V 1556'da tanımlı ve A_s denkleminin bağlamı potansiyel-slow-roll tablosudur.
Repo scripti exact-MS rescale kullanır. Üçü de raporlandı (T2 JSON, 8 satır):

λ=0.02 için: ε_V/ε_H=1.0131; ε_H-normalizasyonunda P_R(k_*)/A_s=1.0292.
- (a) ε_V: V0=2.739e64 (V0^¼=1.286e16)
- (b) ε_H (Q69): V0=2.702e64 (V0^¼=1.282e16)
- (c) exact-MS **benchmark**: V0=2.625e64 (V0^¼=1.273e16), H_*/m_ψ=3.621, m_Φ/m_ψ=1.331, m_eff/H_*=2.917

Makalenin kendi tablosundaki V0^¼=1.27×10¹⁶ GeV (λ=0.02, N_*=55) değerine en yakın
normalizasyon exact-MS'tir (repo scriptiyle tutarlı). 8 satırın tamamı JSON'da.

## 3. HJ tekilliği ve faz-uzayı sınıflandırması
s(x)=−dlnV/dx; sembolik limit: **x·s(x)→−2** (x→0⁺), yani s(x)~−2/x.
Sonuçlar:
- HJ sisteminde (0,0) sıradan sabit nokta **değildir**: SR nullcline'ı
  X_SR=s(x)/√6 → −∞ (x→0). Sonlu sabit nokta yok (x'=0 ∧ X'=0 aynı anda sağlanmaz).
- Kozmik zamanda Φ=0 **düzenli** harmonik minimumdur (V≈V0λΦ²/M_Pl²); tekillik
  HJ koordinat artefaktıdır. Post-endpoint çözümü Φ=0'ı τ=4.40'ta (H_* birimi)
  kesip salınır — sayısal kanıt T3'te.
- X=±1 değişmez çizgiler (sabit nokta değil, x'=√6X kayar) — Q69 sınıflandırması korundu.
- SR nullcline ≠ invariant manifold: yörünge-nullcline sapması max 0.281 (λ=0.1).
  Gerçek çekicilik: IC pertürbasyonları (±0.1, ±0.3) ilk 5 efold'da ≥×10 yakınsıyor
  (yerel λ_t=−3(1−X²) göstergesi tam kanıt değil; sayısal yakınsama + sınır korunumu
  (15/15 örnek, |X|≤1) ayrıca sınandı.
- Enflasyon bölgesi |X|<1/√3 ve fiziksel bölge |X|≤1 ayrımı Q69'daki gibi korundu;
  |X_SR|>1 formel noktalar fiziksel çekici sayılmaz (Q69 düzeltmesi geçerli).
