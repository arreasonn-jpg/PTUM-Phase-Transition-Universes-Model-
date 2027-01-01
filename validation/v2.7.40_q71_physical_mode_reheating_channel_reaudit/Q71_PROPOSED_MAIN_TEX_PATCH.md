# Q71 — Önerilen main.tex Düzeltmeleri (ayrı dosya; main.tex değiştirilmedi)

Bu dosya Q70 öneri dosyasındaki Λ-yönü düzeltmesini tekrar etmez; onun
üzerine **Q71'e özgü** değişiklikleri listeler. Uygulama kullanıcıındır.

## P1. ℒ_rh / 𝒪_SM kanal toplamları (main.tex ~2140–2165)

Mevcut metindeki koherent girişim formları (`|C_d − C_u*|²`,
`|C_u − C_d*|²` içeren Γ^(3) ifadeleri) kaldırılmalı; kütlesiz limitte
çapraz terim trace ile sıfırdır (Q71_T5). Önerilen yerine geçen ifade:

```
Γ^(3) = m_osc³/(1536π³Λ²) · [ 12 Tr(C_d†C_d) + 12 Tr(C_u†C_u) + 4 Tr(C_e†C_e) ]
```

gerekçesi: nötr down/up kanalları 2N_c|C|², charged kanallar
N_c(|C_d|²+|C_u|²) iki kez, leptonlar 4|C_e|²; kütleli girişim
`+4m₁m₂Re(C_dC_u)` terimi ~10⁻²¹ bastırılmış olduğundan atılır (istenirse
dipnot). Dalitz faktörü κ₁=1/(1536π³) korunur.

## P2. Kırılmış faz Σ tanımına N_c notu (main.tex ~2165)

`Σ = Σ_f N_c(|c^S_f|² + |c^P_f|²)` tanımının kuarklarda N_c=3 ile
iki-cisim genişliğine de uygulandığını açıkça yazın; tek flavor
benchmarkında `C_d=1 ⇒ Σ=3`. (Q70 tek-Σ=1 benchmarkı bu nedenle yanlıştı.)

## P3. δψ büyüme ve β_k sayıları (varsa main.tex mod/üretim bölümü)

Q70'den gelen sayılar (büyüme ~10⁷–10⁸, β² değerleri) **kullanılmamalı**.
Yerine (Q71, λ=0.02, τ=H_*t):
- Doğru değişken: δψ_k = u_k/a, a(endpoint)=1; `at=aH/(a_*H_*)` ölçek
  faktörü değildir — sembolik uyarı kutusu önerilir.
- Büyüme: |δψ(τ=80)|/|δψ(endpoint)| ~ ×10⁸ (kc=0.001 için 1.1×10⁸);
  mutlak |δψ(endpoint)| ~ 3×10⁻⁷ GeV (kc=0.001).
- β dili: "parçacık sayısı" yerine **sonlu-zaman adyabatik işgal sayısı**;
  asimptotik out-basis yoktur (ω²_τ→−(mψ/H_*)²). ω²_τ≤0 modları için
  sayı tanımsızdır (sıfır değildir).
- Lineer rejim cümlesi (varsa): "bare varyans teşhisi τ≈20–40 arasında
  ψ_min'i aşar (renormalize varyans hesaplanmamıştır)" sınırlamasıyla.

## P4. Yukawa kısıtı paragrafı (yeni; 𝒪_SM sonrası)

`δY_f = (ψ₀/Λ)C_f`, ψ₀=mψ/√λ_ψ. İptalsiz senaryoda
`|C^f_ij| ≤ √(y_i y_j)Λ/ψ₀`; universal C=1 bu senaryoda fiziksel
benchmark değildir. İptal senaryosu ayrı varsayım olarak etiketlenmelidir.

## P5. BBN / g_* dili (main.tex ~2140 çevresi)

- Λ üst sınırı: `Λ ≤ 4.885×10¹⁹√Σ GeV` (Q70 düzeltmesiyle aynı yönde;
  Q71 bağımsız yeniden doğruladı).
- g_*(T) tek değerle değil epoch tablosuyla (10.75 @4 MeV … 106.75
  @≥160 GeV).
- "Γ=H → termalizasyon" cümlesi varsa: Γ=H yalnızca T_rh tanımıdır;
  termalizasyon kanıtı değildir, kanonik g_ψH yokken NOT COMPUTABLE.

## P6. Reheat sıcaklığı sunumu (varsa tablo/sayılar)

Kanonik T_rh sayısı **yazılmamalı** (NOT COMPUTABLE). Desen bazlı değerler
verilecekse (Λ, C_f) koşulu ve rejim öz-tutarlılığı (kırılmış/kırılmamış)
her satırda belirtilmeli. Q70 universal T_rh(unbroken)=8.22×10¹² GeV
yerine W=84 ile 1.88×10¹³ GeV (Λ=10¹⁴, koşullu) — ancak universal desen
Yukawa altında geçersiz olduğundan örnek olarak bile kullanılmamalı.

---
*Değişiklikler öneridir; main.tex bu pakette değiştirilmedi (sınır (9)).*
