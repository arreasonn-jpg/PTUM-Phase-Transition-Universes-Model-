# O4.2 — `w` ve `Q` Uzlaştırması: Normalleştirmeler, İkinci Argüman ve Üç İddianın Ayrılması

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 5 (q ve Q normalleştirmeleri, w'nun potansiyel referansına bağımlılığı, y dağılımının
neye bağlı olduğu, T_w / T_vir / T3 arasındaki matematiksel ilişki, eşdeğerlik–iç içe geçme–bağımsızlık
iddialarının ayrı ayrı karara bağlanması)
**Etiket:** `MATHEMATICALLY_PROVEN` (cebir) · `ANALYTICALLY_DERIVED` (yayınlanmış satırların üretilmesi)
**Kaynak JSON:** `O42_WQ_RECONCILIATION.json`, `reports/ptum_work_package_verification_2026-12-10.json`

## 1. İki normalleştirme ayrı ayrı tanımlanır

    Q = λ_ψ ⟨ψ⁴⟩ / ⟨|m_eff²| ψ²⟩ = ⟨ψ⁴⟩ / (ψ_min² ⟨ψ²⟩),      ψ_min² = |m_eff²|/λ_ψ
    q = ¼⟨s⁴⟩ / (½|η|⟨s²⟩),        s = ψ/ψ_min,  η = m_eff²

İkisi arasındaki ilişki **tam**:

    q = Q/2.

Dikkat: `λ_ψ` her ikisinden de **düşer** (`ψ_min² = |m_eff²|/λ_ψ`), dolayısıyla `Q`, `R` ve `w` λ_ψ'ye
bağlı değildir. Bu, O4'ün "λ_ψ taraması w'yu değiştirmez" gözleminin cebirsel nedenidir.

## 2. `w` formülü ve ikinci argüman

    w = (Qy − 1) / (3Qy − 4y + 1),        y = ⟨ψ²⟩/ψ_min²

Tek argümanlı O4 biçimi `w = 1/(3 − 4/Q)` bu ifadenin `y → ∞` limitidir; yani **eksik**, hatalı değil.
Eşdeğer yazım: `x = 1/(Qy) = ψ_min⁴/⟨ψ⁴⟩`.

**`y` fiziksel olarak neye bağlıdır?** Yalnızca **genliğin kuyu derinliğine oranına**. Harmonik yörünge
modelinde `ψ ≈ ψ_min + a cos(ωt)`:

    ⟨ψ²⟩ = ψ_min² + a²/2   ⇒   y = 1 + a²/(2ψ_min²)

Yani:

- `y → 1` (küçük genlik): `w → 1/3` **her Q için** — ölçüt dejenere olur.
- `y → ∞` (kuyu tabanı ihmal edilebilir): O4'ün tek argümanlı biçimi geri gelir.
- `y` grid sabiti değildir: büyüyen tohum da, derinleşen kuyu da onu hareket ettirir. P01 `y`'yi
  **raporlamaz**, dolayısıyla T2 ölçütü yayınlanmış çıktıdan doğrulanamaz — bu bir eksiklik olarak kayıtlıdır.

## 3. `T_w`, `T_vir`, `T3` arasındaki matematiksel ilişki

    R ≡ R_vir = 1 − 1/Q        (y'den bağımsız, **tam**)
    T3: |R − 1| < 0.10         ⇔  Q > 10            (tek argüman)
    T2: |w − 1/3| < 0.05       ⇔  Q > Q*(y)         (iki argüman)
    T1: Q > 2 (kod) / Q > 4 (metin)                 (tek argüman, iki okuma)

    Q*(y → ∞) = 10.2222222222,        Q*(y = 6.6357) = 8.832442 < 10

## 4. Üç iddia ayrı ayrı

| iddia | karar | gerekçe |
|---|---|---|
| **Eşdeğerlik** (T2 ≡ T3) | **YANLIŞ** | T3 yalnızca `Q`'nun, T2 ise `(Q, y)`'nin fonksiyonudur; `y → ∞` limitinde bile `Q* = 10.22 ≠ 10` |
| **İç içe geçme** (T1 ⊂ T3 ⊂ T2) | **DOĞRU** (yayınlanmış rejimde) | T3 ⇒ T2, çünkü `Q*(y) < 10` her `y < 18.2` için; yayınlanmış satırlar `y ≈ 6.6` verir |
| **Bağımsızlık** | **YANLIŞ** | Üçü de aynı istatistiğin (`Q` + gizli `y`) eşikleri; bağımsız istatistik sayısı **1** |

İç içe geçmeyi bozacak tek durum `y > 18.2` (kuyudan çok daha geniş bir yörünge) olurdu; grid bu bölgeye
girmez, ama girebilir — bu yüzden "DOĞRU" ifadesi "yayınlanmış rejimde" kaydıyla verilir.

## 5. Yayınlanmış satırların üretilmesi (ikinci argümanın testi)

`reports/ptum_work_package_verification_2026-12-10.json` içindeki `w_final` ve `Q_final` çiftinden `y`
geri çözülür ve `w` yeniden hesaplanır:

| V₀ (GeV⁴) | tohum/ψ₀ | Q | yayınlanmış w | y (geri çözülen) | w (y'den) | x = 1/(Qy) |
|---|---|---|---|---|---|---|
| 1e+64 | 0.001 | 1.0023 | -0.000942 | 0.997709 | -0.000942 | 1.0000 |
| 1e+64 | 0.1 | 1.0007 | -0.000333 | 0.999265 | -0.000333 | 1.0000 |
| 1e+64 | 1.0 | 1.0002 | -0.000114 | 0.999815 | -0.000114 | 1.0000 |
| 1e+64 | 5.0 | 1.0000 | -0.000393 | 0.999964 | -0.000393 | 1.0000 |
| 1e+56 | 0.001 | 1.1842 | -0.100886 | 0.789318 | -0.100886 | 1.0698 |
| 1e+56 | 0.1 | 1.1391 | -0.067735 | 0.847786 | -0.067735 | 1.0355 |
| 1e+56 | 1.0 | 1.0001 | -0.093302 | 0.999831 | -0.093302 | 1.0000 |
| 1e+56 | 5.0 | 10.6511 | +0.373627 | 6.635743 | +0.373627 | 0.0141 |

Kuartik satır için (`Q = 10.651062`, `w = 0.373626740`): `y = 6.635742994`,
`a/ψ_min = 3.3573`, `x = 0.014149`; harmonik yörünge modeli
`x = 0.012128` verir, yani %14.3 fark — büyük
genlikli, harmonik olmayan bir yörünge için beklenen mertebe. `w`, `y`'den **5.6e-17**
mutlak hatayla yeniden üretilir; bu, formülün kendi içinde tutarlı olduğunun kanıtıdır (ve bir fizik testi
değildir).

## 6. Konvansiyon tutarsızlığı (O4.2'nin bulduğu yeni nokta)

the code uses two different ψ potential conventions: rho_psi / pressure_psi use the raw potential ½m_eff²ψ² + ¼λ_ψψ⁴ (which enters H and Einstein's equations), while psi_excitation_potential uses the minimum-subtracted form ¼λ_ψ(ψ² − ψ_min²)² (which enters w). w_exc is therefore the equation of state of the *excitation above the well bottom*, not the equation of state of the ψ sector

T2 tests a diagnostic that does not appear in the Friedmann equation. It can still be a useful regularity indicator for the orbit, but no cosmological statement can be read off it directly

Bu, T1/T2/T3'ün eşik **değerlerini** değiştirmez (ve O4.2 onlara dokunmaz), ama **hangi** ölçütün neyi
ölçtüğünü açıklar: T2, Friedmann denkleminde görünmeyen bir tanılama testidir; yörünge düzenliliği için
yararlı olabilir, kozmolojik bir ifade olarak okunamaz. T3 ise gerçekten Friedmann'a giren `Q`'ya bağlıdır.

## 7. Değişmezler

Ön-kayıt eşik bloğu okunmadı bile: SHA-256'sı kayıtlı değerle eşleşiyor (`O42_INVARIANCE.json`:
`threshold_block_matches_recorded = true`), `thresholds_changed = false`, `preregistration_unchanged = true`.
T1'in kod/metin okuması arasındaki fark (Q>2 vs Q>4) **düzeltilmedi**, yalnızca belgelendi: düzeltmek
ön-kayıt değişikliği olurdu.

## 8. Bu belgenin kanıtlamadığı şeyler

- `y`'nin gerçek değeri yalnızca **ters çözümle** elde edilir; P01 `y`'yi doğrudan raporlamadığı için
  bağımsız bir ölçümü yoktur.
- Harmonik yörünge modeli bir modeldir; %14 fark, modelin ne kadar kaba olduğunun göstergesidir.
- `Q`'nun zaman ortalaması ile sonlu zamandaki değeri aynı şey değildir; yayınlanmış satırlar sonlu zaman
  değerleridir ve `Q*(y)` bu ayrımdan etkilenir.
- Buradaki hiçbir adım yeni bir eşik, yeni bir gate veya yeni bir olgunluk iddiası üretmez.
