# Q69 — Önerilen Makale Düzeltmeleri (AYRI ÖNERİ DOSYASI; main.tex DEĞİŞTİRİLMEDİ)

Bu dosya Q69'un bulduğu makale-seviyesi tutarsızlıkların düzeltme önerileridir.
`main.tex` bu kampanyada değiştirilmedi; uygulaması ayrı, gözden geçirilen bir adımdır.

## Q69-P1: A_s — DÜZELTME GEREKMEZ (açık kayıt)
`main.tex`:1456 ve :1671 zaten `A_s ≃ 2.1×10^-9` kullanıyor. Q68'deki
`2.10e-10` hatası yalnızca Q68 motorundaydı; makalede düzeltilecek bir şey yok.
Fiziksel-ölçekli türev sayılar (V0, H_*, m_Φ/m_ψ) makalede geçiyorsa Q68 tablosu
değil Q69_NORMALIZATION_REPORT.md tablosu esas alınmalıdır.

## Q69-P2: ΔN katsayı dili (ERR-adjacent, Q67 TR-09 devamı)
Makalede N_eff/ΔN ifadesi geçiyorsa üç katsayı ayrı yazılmalıdır:
1/N_eff^std = 0.32830 (toplam duyarlılık), fotona göre 0.22711, toplam radyasyona
göre 0.13424. "0.32830/0.13424 = 2.446" oranı ile Q67'deki "0.188/0.13424 = 1.400"
karşılaştırması tek cümlede karıştırılmamalıdır (Q67 TR-09'un 0.188/1.75 ifadesi
kendi içinde tutarsızdır: 0.33/0.134 = 2.46).

## Q69-P3: Faz-uzayı "sabit nokta" dili
Makalede SR koluna atfen "sabit nokta/çekici sabit nokta" deniyorsa düzeltilmelidir:
- X=±1 değişmez çizgilerdir (X'=0) ama sabit nokta değildir (x'=√6X≠0).
- Tek sonlu sabit nokta (0,0)'dır (salınım merkezi).
- SR kolu ancak |X_*(x)|<1 iken fiziksel çekicidir; enine özdeğer −3(1−X_*²).
- |X_*|>1 formel uzantılar fiziksel bölge dışında etiketlenmelidir.

## Q69-P4: ψ=0 değişmezliği ve aktarım dili
ψ=0 alt-manifoldunun değişmezliği nicel koşullarla yazılmalıdır ("her koşulda aktarım
vardır" dili yanlış olur): kanonik yokuşta ψ→Φ akışı ψ≠0 tohumu gerektirir; ψ=0'da
tüm aktarım kanalları tam sıfırdır. Φ–ψ aktarımı reheating/SM aktarımı kanıtı değildir.

## Q69-P5: BBN eşiği ve T_rh statüsü
- 4 MeV eşiğinde g_*≈10.75 kullanılmalıdır (Γ_BBN = 7.13e-24 GeV); 106.75 yalnızca
  yüksek-T rejimi içindir ve T_rh dönüşümünde g_*(T) tablosuyla kullanılmalıdır.
- Boyut-5 BBN koşulu Λ ≳ 4.9e19 GeV (Σ=1): Λ≤M_Pl pratikte kendiliğinden sağlar.
- Λ, g_ψH, C_f sayısal değerleri verilmeden T_rh sayısı **verilmemelidir**
  (NOT COMPUTABLE); uzantı-şartlı Γ formülleri parametrik bırakılmalıdır.
- Higgs portalı Z2-çifttir: tek-parçacık ψ→HH yasağı, koherent salınım genişliği
  Γ=(gψ0)²/(8πm_η) ve ψψ→HH saçılması üç ayrı kanal olarak yazılmalıdır.

## Q69-P6: Tachyonik mod dili
m_eff²<0 bölgesinde mod fonksiyonu tanımsız parçacık sayısına değil, alan
fonksiyonu/büyüme hızına atıfla konuşulmalıdır; "n_k=0" yazılmamalıdır.
