# O4 — Bağımsız Doğrulama Raporu

Kural: **aynı formülü iki kez yazmak bağımsız doğrulama değildir.** Bu belge hangi yolun gerçekten bağımsız
olduğunu, hangisinin olmadığını ve neyin doğrulanmadan kaldığını açıkça yazar.

---

## §1 Üç yol ve gerçek bağımsızlık durumu

| Yol | İfade | Değer (V₀=10⁵⁸, m_ψ=10¹³) | Bağımsız mı |
|---|---|---|---|
| 1 Karakteristik polinom | `λ = ½(−3H + √(9H²+4m²))` | `9.995064761193076×10¹²` | referans |
| 2 WKB / Riccati (`ψ = u a^{-3/2}`) | `√(m² − 9H²/4) − 3H/2` | `9.995064761190730×10¹²` | **HAYIR — cebirsel olarak özdeş** |
| 3 Hamiltonyen / adyabatik değişmez | `A ∝ ω^{-1/2}` | üs **vermez** | **HAYIR — farklı bir nicelik** |

**Yol 1 ≡ Yol 2 kanıtı:**

```
½(√(9H²+4m²) − 3H) = ½(√(4m²−9H²)) − 3H/2 = √(m²−9H²/4) − 3H/2
```

Sayısal doğrulama: fark `−2.44×10⁶`, yani **göreli 2.4×10⁻⁷** (saf kayan nokta). Bu bir *tutarlılık*
kontrolüdür, bağımsız bir türetme değil.

**Yol 3** adyabatik değişmezden genlik ölçeklemesi verir (`A ∝ ψ_min^{−1/2}`, (D18)); üs vermez, bu yüzden
(D6)'nın doğrulaması olarak **kullanılamaz**. S7'de kullanılır, ama orada da tek başına değil.

> **Sonuç: üssün bağımsız türetim sayısı = 1.** Bunu "üç bağımsız yol" diye sunmak yanlış olurdu.

## §2 Gerçekten bağımsız kontrol: sentetik sayısal integrasyon

```
ψ̈ + 3Hψ̇ − m²ψ = 0,   H = 3.2909714916×10⁹ GeV,  m = 10¹³ GeV   (sentetik; PTUM noktası DEĞİL)
DOP853, rtol = 1e-13, atol = 1e-30, [0, 30/m]; log-eğim [20/m, 30/m] penceresinde
```

| Nicelik | Değer |
|---|---|
| Ölçülen üs | `9.995064761193004×10¹²` |
| Formül (D6) | `9.995064761193076×10¹²` |
| **Göreli fark** | **`7.2×10⁻¹⁵`** |

**Neden bu meşru:** hiçbir PTUM parametresi kullanılmıyor, hiçbir P01 satırı entegre edilmiyor; test edilen
şey **kapalı-form kökünün doğruluğudur**. Etiket: `NUMERICALLY_SUPPORTED_ONLY` — *formül için*, model için
değil.

**Neden pencere `[20/m, 30/m]`:** sönümlü dal `e^{−(m+3H/2)t}` ile bastırılır; `t = 20/m`'de kalan katkı
`e^{−20} ≈ 2×10⁻⁹`. Daha kısa pencere ilk denemede `5.5×10⁻⁴` hata verdi (kayda geçti: yöntem seçimi
sonucu değiştirir, bu yüzden pencere ilan edildi).

## §3 Yayımlanmış ölçümlere karşı doğrulama

| Kimlik | Yayımlanmış ölçüm | Kimliğin öngörüsü | Fark |
|---|---|---|---|
| `R = 1 − 1/Q` | `Q = 10.651062`, `R = 0.906074` | `R = 0.906113` | **`3.9×10⁻⁵`** |
| aynı, 10 satır üzerinde | — | maksimum mutlak fark | **`9.3349×10⁻⁵`** |
| `w = 1/(3−4/Q)` | `w = 0.373627` (`Q = 10.651062`) | `w = 0.381031` | `7.4×10⁻³` (**%2** — geçerlilik alanı sınırı) |
| `Q = 1` (izleme) | `Q = 1.000119` (`seed = 1ψ₀`), `1.002287`, `1.000735`, `1.000185`, `1.000036` (yüksek ölçek) | `Q → 1` | mertebe **tam** |
| sıfır tohum ⇒ ölçülemez | yüksek ölçekli 50 satırın 2'si "insufficient oscillation data" | tanımsız `Q` | niteliksel **tam** |

Kaynak: `reports/ptum_work_package_verification_2026-12-10.json` (2026-12-10 tarihli, O4'ten **önce**
yayımlanmış eser) ve `PTUM_10_OF_10_ACCEPTANCE.md:15,1875`. O4 bu dosyaları **yalnızca okudu**.

## §4 Doğrulanmayan şeyler (dürüst liste)

1. **Modelin kendisi.** O4, kodun yazdığı denklemlerin **kendi içinde tutarlı** olduğunu ve yayımlanmış
   ölçümlerle cebirsel olarak uyuştuğunu gösterir; denklemlerin **fiziksel olarak doğru** olduğunu değil.
2. **Kuantum sektörü.** Kodda kuantum kaynağı yok; O4'ün `H/2π` karşılaştırması bir **tahmindir** ve
   `O(1)` belirsizlik taşır.
3. **Uzun zaman davranışı.** `t > 20μ⁻¹` için hiçbir şey doğrulanmadı; S7'nin "quartic faz geçicidir"
   öngörüsü **test edilmedi** (ve test etmek yeni bir kampanya gerektirir — P01'in donmuş kapsamı dışında).
4. **Inhomojen (k≠0) dinamik.** Hiç ele alınmadı; C6'nın "rezonans yok" sonucu **homojen mod** içindir.
   Inhomojen modlarda `ω_k² = k²/a² + ω_ψ²` olduğu için `k`-uzayında bantlar **olabilir**; bu, P04'ün işidir
   ve O4 bu konuda **hiçbir** iddiada bulunmuyor.
5. **Sayısal çözücü davranışı** (DOP853 vs Radau farkı) P01'in işi; O4 yalnızca sentetik denklemde tek bir
   integratör kullandı.

## §5 Bağımsızlık tablosu (özet)

| Kontrol | Bağımsız mı | Neyi doğrular | Etiket |
|---|---|---|---|
| Yol 1 ↔ Yol 2 | ❌ (özdeş) | cebir tutarlılığı | — |
| Yol 3 | ❌ (farklı nicelik) | genlik ölçeklemesi | — |
| Sentetik integrasyon (C7) | ✅ | (D6) kökü, `7.2×10⁻¹⁵` | `NUMERICALLY_SUPPORTED_ONLY` |
| Yayımlanmış `(Q,R)` çiftleri (C8) | ✅ | (D11) kimliği, `9.3×10⁻⁵` | `ANALYTICALLY_DERIVED` + dış ölçüm |
| Yayımlanmış `Q≈1` satırları | ✅ | S5 izleme değeri | `ANALYTICALLY_DERIVED` + dış ölçüm |
| Yayımlanmış sıfır-tohum satırları | ✅ | S1'in sayısal gölgesi | `ANALYTICALLY_DERIVED` |
| Kod üzerinde `psi_ddot = 0.0` (60 nokta) | ✅ | S1, kod düzeyinde | `ANALYTICALLY_DERIVED` |
| `λ_ψ` bağımsızlığı (C9) | ✅ | (D9) | `ANALYTICALLY_DERIVED` |

**Toplam: 6 gerçekten bağımsız kontrol**, hepsi ya sentetik denklem ya da **O4'ten önce yayımlanmış** ölçüm.
Hiçbiri P01 kampanyası gerektirmedi.
