# O4.5 — Doğrusal Olmayan Sınır, Fiziksel Geçerlilik ve Sınırlamalar

**Paket:** `validation/v2.7.10_o45_scientific_closure`

---

## 1. Matematiksel eşik

```
G_nl = -0.5 ln(1 - rho^2)
```

| Nicelik | Değer |
|---|---|
| `G_nl` | **1.9585177736258** |
| `ψ₀/ψ_min` | 0.14106735979666 |
| Durum | `MATEMATIK ESIK (fiziksel teshis degil)` |
| Etiket | `MATHEMATICALLY_PROVEN` |

`G_nl` **fiziksel bir teşhis değil**, ψ normalizasyonuna bağlı cebirsel bir eşiktir.
φ tohumu değiştiğinde değişmez; `g → 0` limitinde tanımsızlaşır.

## 2. Üç aşama ayrı tutulur

### 2.1 Doğrusal büyüme — `MATHEMATICALLY_PROVEN`
dogrusal denklemin cozumu; Sturm alt siniri ile G >= kappa dt - (3/2) int H dt - ln 2

> genlik buyumesi != fiziksel buyume

### 2.2 Doğrusal yaklaşımın geçerlilik sınırı — `ANALYTICALLY_DERIVED`
lambda psi^2 ~ 2|m_eff^2| anindan sonra denklem dogrusal degil; kontrol kolunda pencerenin ~%96.8'i bu rejimde

| Ölçüm | Değer |
|---|---|
| Pencerenin doğrusal-olmayan kesri | **96.8%** |
| Derin bölgede `λψ² = 2·abs(m²)` geçişi (`t/T`) | 0.0326 |
| Aynı anda `G` | 2.282 |
| Kuvartik/kuadratik maksimum | 1.86e+116 |

Yani doğrusal rejim pencerenin **yalnızca ilk ~%3'ünde** ve marjinal olarak geçerlidir.

### 2.3 Doğrusal olmayan evrim — `UNRESOLVED`
psi_min sonrasi kuvartik doyum ve iki-alan (A dali) geri tepmesi HESAPLANMADI · Durum: **BILINMIYOR**

## 3. Sınır tanımları ve dejenerelik

D2 ve D3'un ILK gecisleri Phi ~ Phi_c civarinda, m_eff^2 ~ 0 iken olur; orada yerel olcek sifira gider ve gecis zamani cozunur degildir (grid ilk adimi). Bu yuzden fiziksel devir anini D3_deep_region_crossing ve fraction_of_window_nonlinear tasir

| Tanım | İçerik |
|---|---|
| `D1_global_depth` | |psi| = sqrt(m_psi^2/lam) = tam derinlik olcegi; G_nl = -0.5 ln(1-rho^2) = bu esige kadar gereken e-kat sayisi. O4.4.1/O4.4.2 karsilastirmalarinin kullandigi tanim |
| `D2_local_psi_min` | |psi| = sqrt(|m_eff^2(Phi(t))|/lam); Phi, Phi_c'ye yaklastikca m_eff^2 -> 0 oldugu icin bu olcek COKER ve esik ILK adimda gecilir: fiziksel bir devir ani DEGILDIR |
| `D3_quartic_equals_quadratic` | lam psi^2 = 2 |m_eff^2|; dogrusal teshisin bozuldugu nokta. Phi_c gecisi civarinda yine dejenere; DERIN bolgede (|Phi| < 0.5 Phi_c) gercek gecis D3_deep_region_crossing'dedir |

Ölçülen D1 değeri analitik `G_nl` ile **%0.36** içinde uyuşur
(ölçülen 1.9656 / analitik 1.9585).

## 4. Fiziksel geçerlilik tablosu

| Sonuç | Geçerli olduğu alan | Dışında |
|---|---|---|
| `Ω²_A`, `Ω²_B`, enerji özdeşliği | her `H(t)`, `m²(t)` | — |
| Grönwall kümeleri / Sturm sınırı | her `H, m²` (keskin değil) | — |
| `inf μ_W = α(A)` (Set B) | **sabit** katsayılar | değişken katsayıda yalnızca alt sınır |
| `G_nl = −½ln(1−ρ²)` | tam (cebirsel) | `g → 0` |
| Virial `R_Q = ṁ²/(6Hω²)` | `ω² ≫ H²`, ≥ 10 periyot | **PTUM penceresi: tanımsız** |
| `R_Q` sayısal değeri | lineer tanı, `g > 0` | `g = 0`: 0/0 |
| 21 satırın sınıflandırması | verilen IC'ler ve pencereler | başka IC: sınıf değişebilir |
| Doğrusal olmayan son durum | **kapsam dışı** | bu hatta hesaplanmadı |

## 5. Açıkça üretilmeyen iddialar

1. psi_min sonrasinda buyume SURER denmez.
2. Doyum genligi veya son durum (psi_end) iddia edilmez.
3. Geri tepme (psi -> H) ihmalinin gecerli oldugu iddia edilmez.
4. Kuantum tohumlama ile klasik tohum arasinda esdegerlik iddia edilmez.

## 6. Kapı durumu

| Kapı | Durum |
|---|---|
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Gate 9 | **NOT MET** |

Aşama-5 KAPALI · P01 BAŞLAMADI. Bu paket hiçbir kapı durumunu **değiştirmez**.
