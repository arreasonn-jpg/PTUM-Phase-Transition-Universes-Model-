# Q68 — Kozmolojik Evrim ve Gözlemsel Bağlantı (S3+S8)

## Erken dönem (kapalı kısım)
n_s^HF bandı 0.95644–0.95991; MS pivot bandı (4 satır) 0.95703–0.95971.
Planck 2018 (0.9649±0.0042) ile: −1.9…−2.0σ (λ=0.1) … −1.2σ (λ=5, HF).
r: 2.0×10⁻⁵–2.2×10⁻² < 0.036 (BK18) tüm satırlarda. Bu, **PTUM'ye özgü** tek
ayırıcı tehdittir: n_s'nin sistematik düşüklüğü bağımsız IC/pivot düzeltmeleriyle
kapanmıyor (S3 hata bütçesi ≤10⁻⁴ mertebesinde) → gelecek n_s ölçümü modeli sınar.

## ΔN_fluid düzeltmesi (bağımlı sonuç değişir)
ρ_rad=ρ_γ[1+(7/8)(4/11)^{4/3}N_eff] tanımından doğru katsayı:
ρ_ψ/ρ_rad = ΔN×0.13424 (ρ_γ'ya göre 0.22711). Makaledeki ΔN/N_eff^std (≈0.3285ΔN)
ρ_rad'a göre **2.446 kat** büyüktür. Sonuç: aynı ρ_ψ kesri için izin verilen
ΔN_fluid 2.45 kat büyür (sınır gevşer). Q67'nin M09 hesabı (0.13428) ile Q68
(0.13424) uyumlu; Q67 TR-09 metnindeki "0.188 / faktör 1.75" ifadesi ikisiyle de
uyumsuzdur (defter kaydı ERR-B).

## Geç dönem / DE
W(Φ_res) viable-bölge payları yeniden-kurma varsayımlarıyla: default %89.8/%95.3
(metin %89.6/%95.1); uç kenarı 2.5→%84.8/%90.1, 4.0→%96.1/%100; kutu genişletme ve
c katsayısı da kaydırır. Bu paylar yörünge/başlangıç koşulu içermez; yazar scripti
değildir. Aynı gözlemsel sonucun ΛCDM'de de elde edilmesi PTUM başarısı sayılmaz —
Q68'de DE için ayırt edici bir öngörü **türetilmedi**.

## CLASS/Cobaya denetimi
`class_patch/` mevcut (ptum_pfd_class_v3.2.0.patch + yamalı dosyalar + loglar).
Repoda CLASS/Cobaya olabilirlik koşusu (veri vektörü + kovaryans + zincirler)
yeniden üretilebilir biçimde **bulunmadı**. Q68 yalnızca (n_s,r) Gaussian özetini
verir; bu CLASS olabilirliği değildir ve gerçek gözlemsel doğrulama iddiası
taşımaz. H₀ için Φ_res alanı bugün ρ_DE'ye ayarlanır; H₀ öngörüsü yoktur.

## Zincir hükmü
K6 (erken→reheating→BBN/CMB→geç) FAIL — ilk kopuk halka reheating parametreleri.
K7 (parametre → sayısal → olabilirlik) PARTIAL — Gaussian özet var, olabilirlik yok.
