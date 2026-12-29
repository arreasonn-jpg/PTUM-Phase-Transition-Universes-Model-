# Tam Bosonik Boyut-5 Operatör Bazısı (Q50)

Kaynak: `Q50_OPERATOR_SPACE.json`, `Q50_REDUCTION.json`, `Q50_SYMMETRY_CP.json`.

---

## 1. Araştırma sorusu

ψ (gerçek gauge-singlet skaler) ve SM bozonlarından kurulabilecek **bütün** bağımsız,
gauge-invariant, Lorentz-skaler, boyut-5 operatörler hangileridir ve kaç tanedir?

## 2. Kullanılan kaynaklar

`main.tex`: ψ tanımı `2210` ("The four PTUM scalars Φ, ψ, χ, Φ_res are real (1,1,0) gauge singlets"),
temsiller `2199–2206`, alan şiddetleri `2240–2244`, `D_μH` `2236–2238`, `V_H` `2250`,
boyut tablosu `2350–2357`. Alan boyutları: `[ψ]=[H]=1`, `[F]=2`, `[D]=1`, `[Λ]=1`.

## 3. Matematiksel yöntem

Boyut-5, tek ψ içeren bir terim için kalan **boyut 4** yapı {H, F, D} ile kurulur. Sistematik ayrıştırma:

```
boyut-5 = ψ(1) x [ boyut-4 yapi ]
        | (d psi)(2) x [ boyut-3 yapi ]
        | coklu-psi (psi^3 H^dag H, psi^5)
```

Boyut-4 bozonik gauge-invariant yapılar: `(H†H)²`; sekiz alan-şiddeti çifti; iki Higgs-türev yapısı
`(DH)†DH`, `H†D²H`. Boyut-3 gauge-invariant yapı: `H†D_μH` (tek başına Hermitik değil → akım + türev).

## 4. Operatör bazının sonucu

### 4.1 Ham liste (off-shell): **15**

| ID | Operatör | Sınıf | Boyut |
|---|---|---|---|
| D5-A1 | `ψ(H†H)²` | A | 5 |
| D5-B1…B8 | `ψG²`, `ψGG̃`, `ψW²`, `ψWW̃`, `ψB²`, `ψBB̃`, `ψWB`, `ψWB̃` | B | 5 |
| D5-C1 | `ψ(D_μH)†D^μH` | C | 5 |
| D5-C2 | `∂_μψ ∂^μ(H†H)` | C | 5 |
| D5-C3 | `∂_μψ J^μ`, `J^μ=i(H†D^μH−(D^μH)†H)` | C | 5 |
| D5-C4 | `ψ□(H†H)` | C | 5 |
| D5-M1 | `ψ³H†H` | M | 5 |
| D5-M2 | `ψ⁵` | M | 5 |

### 4.2 IBP sonrası: **14**

`C4 = TD − C2` (§5). Dolayısıyla C4 bağımsız değildir.

### 4.3 EOM sonrası = fiziksel bağımsız: **11**

`C1, C2, C3` hareket denklemiyle `A1` ve alt-boyut `ψH†H` üzerine taşınır (§5, ayrı rapor).
Kalan: **9 tek-ψ + 2 çoklu-ψ**.

| # | Operatör | CP | ψ-paritesi | Hermitik |
|---|---|---|---|---|
| 1 | `ψ(H†H)²` | + | tek | evet |
| 2 | `ψG²` | + | tek | evet |
| 3 | `ψGG̃` | − | tek | evet |
| 4 | `ψW²` | + | tek | evet |
| 5 | `ψWW̃` | − | tek | evet |
| 6 | `ψB²` | + | tek | evet |
| 7 | `ψBB̃` | − | tek | evet |
| 8 | `ψWB` | + | tek | evet |
| 9 | `ψWB̃` | − | tek | evet |
| 10 | `ψ³H†H` | + | tek | evet |
| 11 | `ψ⁵` | + | tek | evet |

**Toplam: 11 bağımsız operatör** (7 CP-even, 4 CP-odd).

### 4.4 Neden başka sınıf yok?

- **Sıfır-ψ boyut-5 bozonik operatör yoktur**: `(H†H)²` boyut 4, `(H†H)³` boyut 6.
- **ψ-çift boyut-5 yoktur**: ψ² (2) + H†H (2) = 4; ψ² + F² = 6.
- **ψ-tek, üç ve beş ψ** dışında kombinasyon: ψ³ (3), ψ⁴ (4); `ψ³H†H` = 5 ✓, `ψ⁵` = 5 ✓.
- **F·D·H** (2+1+1 = 4) tek H ile adjoint singlet kurulamaz → yok. İki H ile boyut 5 aşılır.
- **Bianchi/dual indirgeme**: `F̃·G̃ = F·G` ve `F̃·G = F·G̃` (N3) ⇒ dört karışık/dual kombinasyon
  2 boyuta iner (N4, artık `8.9e-16`).

## 5. Sayısal/cebirsel doğrulama

| Kontrol | Sonuç |
|---|---|
| N0 tüm boyutlar = 5 | 11/11 ✓ |
| N2 LaTeX indeks dengesi | 32 operatör, hepsi ✓ |
| N3 `F̃·G̃=F·G`, `F̃·G=F·G̃` | sapma `0.0` ✓ |
| N4 karışık sektör rank = 2 | artık `8.9e-16` ✓ |
| N9 mükerrer yok | 15/15 tekil ✓ |
| N10 hepsi ψ-tek | ✓ |
| N12 liste aritmetiği | 15−1=14, 14−3=11 ✓ |

## 6. Fiziksel yorum

11 operatörün hiçbiri `main.tex`'te yazılmaz (yokluk taraması 15 kalem, hepsi 0). Fiziksel olarak:

- `ψ(H†H)²` — Higgs portalının boyut-5 uzantısı; EW faz geçişinde ψ'ye bağlı ek skaler kuvvet.
- `ψF²` — ψ'nin gauge bozonlarına ağaç düzeyinde çift üretim kanalı (Λ bastırmalı).
- `ψFF̃` — CP-odd; kaynağın pseudoskalar bileşeniyle aynı simetri sınıfı.
- `ψWB`, `ψWB̃` — elektrozayıf karışım; yalnızca adjoint çifti ile gauge-invarianttır (N11).
- `ψ³H†H`, `ψ⁵` — ψ→−ψ kırıldığı için yasak değildir; ψ'nin kendi sektörünün boyut-5 düzeltmeleri.

## 7. Sınırlamalar

1. Kapsam: ψ + SM bozonları, **sabit metrik**. Eğrilik operatorleri (5 aday) ve diğer PTUM skalerleri
   (6 aday) kapsam dışıdır; eğrilik dahil edilirse karar `PARTIAL_BOSONIC_DIM5_BASIS` olur.
2. `ψH†H` (boyut 3) bazda ayrı tutulmazsa 11 **bağımsız değildir**.
3. **Katsayı yok**: hiçbir `c_i`, hiçbir Wilson katsayısı atanmadı.
4. İzin verilen bir operatörün fiziksel olarak **aktif** olduğu iddia edilmez.

## 8. Karar

Kapsam içi baz **kapalıdır**: **11** bağımsız operatör. Bu bir matematiksel kapsam kararıdır
(`COMPLETE_BOSONIC_DIM5_BASIS`), fiziksel gerçekleşme kararı değildir.

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — 11 üyeli baz için bir-ilmek ön koşulları.

---

## Tamamlananlar

- 15 ham aday, sınıf/boyut/gauge/Lorentz/CP/ψ-paritesi/Hermitiklik alanlarıyla numaralandırıldı.
- Üç liste (15 / 14 / 11) ve geçişler yazıldı.
- "Neden başka sınıf yok" argümanı boyut ve temsil sayımıyla verildi.
- Dual özdeşlikler sayısal olarak doğrulandı; karışık sektörün 2 boyutlu olduğu kanıtlandı.

## Kalanlar

- Katsayılar (11 adet): yok.
- Eğrilik ve diğer-skaler sektörleri: kapsam dışı.
- Alt-boyut karışım katsayısı: yok.

## Bilimsel karar

`COMPLETE_BOSONIC_DIM5_BASIS` (kapsam içi, 11 operatör); katsayılar hakkında iddia yok.

## Mühendislik/nümerik olgunluk (%)

%95.0 (paket geneli; yalnızca mühendislik/sembolik/numerik doğrulama düzeyi).

## Fiziksel tamamlanma (%)

%0.0.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`.
