# Q68 — Gelişim Yol Haritası: A / B / C Programları

## A. Mevcut modelin kapanışı (eylem değişmeden)
| Adım | İş | Önkoşul | Bilimsel kazanç | Başarısızlık kriteri |
|---|---|---|---|---|
| A1 | Sonlu renorm. koşulu seç + ⟨T_μν⟩_ren + korunum testi | Q66 şema aileleri | K4/K5 kapanır | korunum >%1 ihlal |
| A2 | Makale düzeltmeleri (diff) uygula | Q68_PROPOSED_MAIN_TEX.diff | ERR-01…07 kapanır | — |
| A3 | Q61–Q63 tests/README.md manifest yenile | repo işlemi | provenance onarılır | — |
| A4 | Kuantum durum sınıfını kanonikleştir (Hadamard+adyabatik mertebe) | A1 | n_k tanımlılığı | tachyonik bantta tanım verilemezse açıkça NOT COMPUTABLE kalır |

## B. Teorik genişletme (yeni etkileşim/parametre)
| Adım | İş | Önkoşul | Kazanç | Başarısızlık |
|---|---|---|---|---|
| B1 | EXT-A/B parametre ataması + reheating evrimi | A4 | T_rh, ΔN_fluid, Ω_χ türetimi | BBN+CMB aynı parametreyle sağlanamazsa |
| B2 | EXT-C (Φ→SM) alternatifinin A/B ile karşılaştırması | B1 | enerji paylaşımı senaryoları | enflasyon/CW bozulursa |
| B3 | Nonlineer + lattice (Stage-5 kapısı açılmadan YOK) | gate kararı | tachyonik kapanış | — |

## C. Gözlemsel ayrıştırma (yanlışlanabilir öngörüler)
| Öngörü | Değer | Sınayan gözlem |
|---|---|---|
| n_s bandı | 0.956–0.960 (Planck'a −1.2…−2.0σ) | gelecek CMB n_s ölçümü bandı dışlarsa çekirdek yanlışlanır |
| r (λ=0.02) | 0.021 | LiteBIRD/CMB-S4; r<0.01 bulunursa λ=0.02 satırı elenir |
| ΔN_fluid eşlemesi | katsayı 0.13424 ile | BBN+CMB N_eff |
| α_s | ≈−7×10⁻⁴ | gelecek 21cm/CMB running ölçümü (zor) |

Öncelik sırası kampanya kuralınca: matematiksel doğruluk > fiziksel tutarlılık >
bağımsız kanıt > kuantum kapama > sayısal güvenilirlik > gözlemsel sınama > gelişim.
