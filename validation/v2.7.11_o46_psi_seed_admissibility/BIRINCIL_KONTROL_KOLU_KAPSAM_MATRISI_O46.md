# O4.6 — Birincil / Kontrol Kolu Kapsam Matrisi

**Kaynak:** `validation/v2.7.10_o45_scientific_closure/O45_ARMS.json` (salt-okunur; değerler
yeniden üretilmedi, yalnızca doğrulandı).

Bu belge **hiçbir yeni fiziksel sonuç üretmez**; O4.5'te kurulan kol ayrımını O4.6 boyunca
korunması gereken bir kural olarak sabitler.

---

## 1. İki kol

### 1.1 Birincil kanonik kol

- `ψ = 0`, `ψ̇ = 0`
- `Q = 0`, `D = 0`
- `R_Q = 0/0` → **tanımsız**
- ψ üretim mekanizması: **gösterilmedi**
- O4.5 ifadesi: "psi hic tohumlanmaz; klasik denklemin tek cozumu psi(t) = 0'dir. Dolayisiyla Q = 0, D = 0 ve R_Q = 0/0. Bu kolda 'psi uretimi' veya 'enerji aktarimi' KANITLANMAMISTIR; kanitlanacak bir sey de yoktur — soru klasik cercevede tanimsizdir."

### 1.2 Pertürbasyon kontrol kolu

- `g = 1`
- `ψ₀/ψ_min = 0.141067359796659`
- `R_Q(T_c) = +0.006184314893`
- Önceki O4.4.x nicel sonuçlarının kapsamı
- Birincil kol ile fiziksel eşdeğerliği **kanıtlanmamış**
- O4.5 ifadesi: "psi_0 != 0 bir baslangic kosuludur; psi = 0 koluyla ayni cozum degildir ve g -> 0 limitinde R_Q tanimsizlasir (0/0). Kontrol kolu, birincil kolun perturbatif genislemesi DEGILDIR: psi_0/psi_min = 0.1411 sonlu ve buyuktur."

## 2. Kapsam tablosu

| Öğe | Birincil kol | Kontrol kolu | Kapsam etiketi |
|---|---|---|---|
| psi_0 | 0.0 | 14106735979665.895 | PRIMARY |
| psi_dot_0 | 0.0 | 1.990000000000003e+25 | PRIMARY |
| g | 0.0 | 1.0 | CONTROL |
| psi_0/psi_min | 0.0 | 0.14106735979665894 | CONTROL |
| Q | 0.0 | tanimli (Q_defined=True) | PRIMARY |
| D | 0.0 | tanimli | PRIMARY |
| R_Q(T_c) | TANIMSIZ (0/0) | 0.006184314892897948 | CONTROL |
| uretim kaniti | YOK | tohum elle verilmis; uretim kaniti DEGIL | BOTH |
| fiziksel esdegerlik | referans | KANITLANMAMIS | BOTH |

## 3. Salt-okunur doğrulama (9 kontrol)

| Kontrol | Sonuç |
|---|---|
| `control_R_Q_frozen` | GEÇTİ |
| `control_g_one` | GEÇTİ |
| `control_not_equivalent` | GEÇTİ |
| `control_ratio_frozen` | GEÇTİ |
| `primary_D_zero` | GEÇTİ |
| `primary_Q_zero` | GEÇTİ |
| `primary_R_Q_undefined` | GEÇTİ |
| `primary_no_production` | GEÇTİ |
| `primary_psi_zero` | GEÇTİ |

**Tümü geçti:** `True`

O4.5'in kendi sayımları (değişmedi): `12` satır;
`BOTH` 5, `CONTROL` 7, `PRIMARY` 0.

## 4. Kurallar

1. Kontrol kolunun (g=1, psi_0/psi_min=0.141067) nicel sonuclari birincil kanonik kola TASINAMAZ.
2. Kontrol kolu bir psi URETIM MEKANIZMASI kaniti degildir: psi_0 bir baslangic kosuludur.
3. Kontrol kolu birincil kolun perturbatif genislemesi degildir (psi_0/psi_min sonlu).
4. Denklem duzeyi (BOTH) ifadeler her iki kolda gecerlidir cunku psi=0'da da ayni denklemler yazilir.

## 5. Bu paketin uyumu

| Kural | O4.6'da nasıl uygulandı |
|---|---|
| Kontrol değerlerini birincil kola taşıma | Hiçbir O4.4.x sayısı O4.6 iddiasında birincil kol sonucu olarak kullanılmadı |
| Kontrol kolunu üretim kanıtı sayma | Kontrol kolu yalnızca "elle verilmiş başlangıç koşulu" olarak anıldı (O46-L22, O46-L23) |
| Denklem düzeyi ifadeleri BOTH sayma | Parite denetimi `DENKLEM_DUZEYI` etiketiyle kaydedildi |
| Yeni nicel sonuç üretmeme | Bu pakette hiçbir ODE/simülasyon/tarama yok (`O46_INVARIANTS.json`) |

**Not:** Kontrol kolu bir ψ üretim mekanizmasının kanıtı olarak kullanılamaz. `ψ₀/ψ_min` sonlu
olduğundan kontrol kolu birincil kolun pertürbatif genişlemesi de değildir.
