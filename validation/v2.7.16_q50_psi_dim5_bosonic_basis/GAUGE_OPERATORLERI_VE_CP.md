# Gauge Operatörleri ve CP (Q50)

Kaynak: `Q50_OPERATOR_SPACE.json` (sınıf B), `Q50_SYMMETRY_CP.json`, `Q50_NUMERIC_IDENTITIES.json` (N3–N5, N11).

---

## 1. Araştırma sorusu

ψ × (alan şiddeti çifti) biçimindeki boyut-5 operatörlerin **tam** listesi nedir; (B–W) karışımı
gerçekten gauge-invariant mıdır; CP sınıflandırması nedir?

## 2. Kullanılan kaynaklar

- `main.tex:2199–2206` — temsiller: `Q_L(3,2,1/6)`, `u_R(3,1,2/3)`, `d_R(3,1,−1/3)`, `L_L(1,2,−1/2)`, `e_R(1,1,−1)`, `H(1,2,1/2)`; ψ `(1,1,0)`
- `main.tex:2240–2244` — `G^A_{μν}=2∂_{[μ}G^A_{ν]}+g_sf^{ABC}G^B_μG^C_ν`, `W^I_{μν}=…+gε^{IJK}W^J_μW^K_ν`, `B_{μν}=2∂_{[μ}B_{ν]}`
- `main.tex:2264–2266` — kanonik `−¼G²−¼W²−¼B²` kinetik normalizasyonu
- Yokluk taraması: `\widetilde G`, `\widetilde W`, `\widetilde B`, `\varepsilon^{\mu\nu\rho\sigma}`, `\psi G`, `\psi W`, `\psi B` → **hepsi 0**

## 3. Matematiksel yöntem

Alan şiddetleri: SU(3) adjoint (8), SU(2) adjoint (3), U(1) singlet. Boyut-5 için iki alan şiddeti
(F² boyut 4) gerekir. Gauge-invariant kontraksiyonlar:

```
SU(3): G^A_{munu} G^{A munu}  (delta_AB)
SU(2): W^I_{munu} W^{I munu}  (delta_IJ)
U(1) : B_{munu} B^{munu}
karisik: W^I_{munu} B^{I munu}  (tek yol: adjoint cifti I-I)
dual: Ftilde^{munu} = (1/2) eps^{munu rho sigma} F_{rho sigma}
```

Dual özdeşlikler (`F,G` iki-form, gerçek):

```
Ftilde . Gtilde = F . G        (N3, sapma 0.0)
Ftilde . G      = F . Gtilde   (N3, sapma 0.0)
```

Bu iki özdeşlik, dört dual kombinasyonun ({FG, FG̃, F̃G, F̃G̃}) **2 boyutlu** bir uzay gerdiğini
gösterir (N4, artık `8.9e-16`). Dolayısıyla karışık sektörde bağımsız operatör **2**'dir:
`ψWB` ve `ψWB̃` (`ψW̃B ≡ ψWB̃`).

## 4. Operatör bazının sonucu

**Sekiz gauge operatörü** (hepsi boyut 5, Hermitik, ψ-tek):

| # | Operatör | Gauge yapısı | CP | P | C |
|---|---|---|---|---|---|
| B1 | `ψG^A_{μν}G^{Aμν}` | SU(3) adjoint çifti | + | + | + |
| B2 | `ψG^A_{μν}G̃^{Aμν}` | SU(3) adjoint + ε | **−** | − | + |
| B3 | `ψW^I_{μν}W^{Iμν}` | SU(2) adjoint çifti | + | + | + |
| B4 | `ψW^I_{μν}W̃^{Iμν}` | SU(2) + ε | **−** | − | + |
| B5 | `ψB_{μν}B^{μν}` | U(1) | + | + | + |
| B6 | `ψB_{μν}B̃^{μν}` | U(1) + ε | **−** | − | + |
| B7 | `ψW^I_{μν}B^{Iμν}` | SU(2) adjoint çifti (I-I) | + | + | + |
| B8 | `ψW^I_{μν}B̃^{Iμν}` | SU(2) adjoint + ε | **−** | − | + |

**CP-odd'lar CP-even sınıfına eritilmedi**: 4 CP-odd ayrı satır olarak tutulur.

## 5. Sayısal/cebirsel doğrulama

| ID | Kontrol | Sonuç |
|---|---|---|
| N3 | `F̃·G̃ = F·G` | `0.0` ✓ |
| N3 | `F̃·G = F·G̃` | `0.0` ✓ |
| N4 | karışık sektör rank = 2 | artık `8.9e-16` ✓ |
| N5 | `CP = P·C`, hepsi C-even | 15/15 ✓ |
| N11 | `ψW^IB^I` adjoint kontraksiyonunun SO(3) altında değişmezliği | `0.0` ✓ |
| N2 | Lorentz indeks dengesi (μ,ν çiftleri) | 8/8 ✓ |
| N1 | `Y(W)=Y(B)=Y(G)=0` | `0.0` ✓ |

## 6. Fiziksel yorum

- `ψF²` türü: ψ'nin iki gauge bozonuna ağaç düzeyinde bozunması/üretimi (Λ bastırmalı, boyut-5).
- `ψFF̃` türü: CP-odd; kaynağın `y^P_{ψf}` pseudoskalar bileşeniyle **aynı simetri sınıfında**.
  `main.tex:2171–2174` CP-even termal toplulukta pseudoskalar tek-nokta fonksiyonunun sıfırlandığını
  söyler; bu, CP-odd **operatörlerin** yokluğu anlamına gelmez, yalnızca o toplulukta beklenen değerin
  sıfır olduğunu söyler.
- (B–W) karışımı varsayılmadı: temsil yapısından **türetildi** — tek geçerli kontraksiyon adjoint
  çiftidir (`W` triplet, `B` singlet); `B`'nin SU(2) altında singlet olması nedeniyle başka bir
  invariant yoktur.

## 7. Sınırlamalar

1. `g_s`, `g`, `g'` değerleri metinde **yok** (yalnızca boyut 0 bilgisi).
2. ψ'nin gauge alanlarına katsayıları (`c_{ψG}` vb.) **yok**.
3. Yüksek-derece türevli gauge yapıları (boyut ≥ 6) kapsam dışı.
4. Eğrilik sektöründeki `ψRR̃` benzeri CP-odd yapı bu belgenin dışındadır (kapsam kararı).

## 8. Karar

Gauge sınıfı **8 bağımsız operatör** ile kapanır: 4 CP-even + 4 CP-odd. (B–W) karışımı yalnızca
adjoint çifti ile mümkündür ve sayısal olarak doğrulandı.

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — CP-odd sektörün `γ₅` şemasına bağımlılığı.

---

## Tamamlananlar

- Sekiz gauge operatörü tam listelendi; gauge yapısı, CP/P/C etiketleri verildi.
- Dual özdeşlikler ve karışık sektörün 2 boyutluluğu numerik olarak kanıtlandı.
- (B–W) karışımının gauge-invariance'ı temsil yapısından türetildi (varsayılmadı).
- CP-odd operatörler ayrı tutuldu (eritilmedi).

## Kalanlar

- Katsayılar (`c_{ψG}`, `c_{ψW}`, `c_{ψB}`, karışık): yok.
- Bir-ilmek karışımı ve `γ₅` şeması etkisi: hesaplanmadı.

## Bilimsel karar

Gauge sektörü 8 operatörle kapalı (4 CP-even + 4 CP-odd); katsayı iddiası yok.

## Mühendislik/nümerik olgunluk (%)

%95.0 (paket geneli).

## Fiziksel tamamlanma (%)

%0.0.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`.
