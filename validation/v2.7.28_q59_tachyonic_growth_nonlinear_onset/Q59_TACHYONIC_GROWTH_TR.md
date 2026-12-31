# Q59 — Tachyonic Büyüme: Yeniden Türetme, Sözleşmeler ve Mod Haritası

**Kanıt:** `evidence/Q59_BACKGROUND.json`, `Q59_Q58_RECHECK.json`, `Q59_METRICS.json`,
`Q59_TACHYONIC_MAP.json`, `Q59_SCALE_MAPPING.json`
**Kontroller:** `Q59_CONTROLS.json` (C1–C12), `Q59_DIAGNOSTICS.json` (N1–N49)

---

## 1. Neden önce sözleşmeler sabitlenir

Q58'in `163.67 e-kat⁻¹` sayısı, **hangi niceliğin** ölçüsü olduğu belirlenmeden kullanılamaz.
Q59 önce Q58'in **değişkenlerini, birimlerini, zaman koordinatını ve κ tanımını** sabitler; sayıları
kopyalamaz, kendi motoruyla yeniden üretir. Bu bölümün tamamı bu sırayı izler.

### 1.1 Q58'in kullandığı sözleşmeler (doğrulanmış)

| Öğe | Q58/Q59 sözleşmesi | Kanonik kaynak |
|---|---|---|
| Alan değişkeni | `δψ_k` (homojen arka plan üzerinde lineer pertürbasyon) | `main.tex:722-775` |
| Denklem | `δψ̈ + 3Hδψ̇ + (k²/a² + m_eff²)δψ = 0` | `main.tex:722-775` |
| Kanonik değişken | `X = a^{3/2}δψ` | Q58 türetmesi (iki yol) |
| Etkin frekans | `ω_k² = k²/a² + m_eff²` | `main.tex:777-787` |
| Mod frekansı (X için) | `Ω² = k²/a² + m_eff² − 3Ḣ/2 − 9H²/4` | Q58 |
| Kütle terimi | `m_eff² = 2cΦ² − m_ψ²`, `c = αm_ψ²/(2E_th²)` | `main.tex:362-364`, `1478-1483` |
| Zaman koordinatı | `τ = μt` (boyutsuz), `μ = 1.4106735979665894e12 GeV` | QFA/Q57/Q57.1/Q58 ile aynı tanısal prob |
| Ölçek faktörü | `a = e^{N}` normalize; `N = ln(a/a_c)`, eşik geçişinde `N = 0` | `main.tex:777-787` |
| Boyutsuz momentum | `κ = (k/a_c)/μ` | `main.tex:777-787` |
| Hubble | `h = H/μ` (boyutsuz), `N` türevi olarak | — |
| Potansiyel | `V_ψ = ½m_eff²ψ² + (λ_ψ/4)ψ⁴`, `λ_ψ = 0.1` | `main.tex:355-360`, `841` |

**Birim kuralı:** `ω_k²`, `m_eff²`, `μ²` **tümü μ² cinsinden** raporlanır; GeV cinsinden değer
`×μ²` ile elde edilir. `τ` birimi `1/μ`; saniye dönüşümü `ħ = 6.582119569e-25 GeV·s`.
Kontrol **C9** bu birim zincirini sınar (`h(τ_c)/h_c − 1 < 1e-6`, `|m_eff²(τ_c)| < 1e-2`,
`ψ_0/(μ/√λ_ψ) − 1 < 1e-12`).

### 1.2 Kanonik potansiyelin doğrulanması (uydurma yok)

`R_nl` kullanılmadan **önce** kuartik yapı kanonik potansiyele karşı sınanır
(`Q59_NONLINEAR_CRITERION.potential`):

| Test | Sonuç |
|---|---|
| `V_kanonik(Φ,ψ)` vs kodlanan `V = ½m_eff²ψ² + (λ_ψ/4)ψ⁴` (3 genlikte) | göreli fark `8.5e-15 … 1.2e-16` |
| `m_eff²` kanonik ifade vs kodlanan ifade | göreli fark `8.5e-15` |
| `d²V/dψ²` sayısal vs analitik | göreli hata `2.0e-07` |
| `d⁴V/dψ⁴` sayısal vs analitik (`6λ_ψ = 0.6`) | göreli hata `3.2e-05` |

Yani `U_Φψ = cΦ²ψ²` varsayımı **doğrulanmıştır**: `2cΦ²` terimi `m_eff²` içinde birebir yeniden
üretilir, `ψ⁴` katsayısı `λ_ψ/4`'tür. `R_nl` bundan sonra tanımlanır.

## 2. Arka planın bağımsız yeniden üretimi

Motor kendi arka planını çözer (Q58 dosyalarından **değer okumaz**, yalnızca karşılaştırır):

| Nicelik | Q59 değeri |
|---|---|
| `h_i = H_i/μ` | `15.939736` |
| `τ_c` (eşik geçişi, `m_eff²=0`) | `4.700410` |
| `N_c` | `60.327343` |
| `ΔN_toplam` (`τ = 0 → 80`) | `64.0691` |
| `h_end` | `8.81e-03` |
| `m_eff²(Φ_i)/μ²` | `+5881.4128` |
| `m_eff²(τ_end)/μ²` | `−50.2513` |
| İşaret değişimi | `1` |
| `min_t ω_k²/μ²` (κ→0) | `−50.2513` |
| Salınım yarım periyodu | `0.5400` (medyan), kayma `3.23e-2` |
| Salınım genliği (ilk → son) | `0.33229 → 0.00372` (oran `1.12e-2`) |
| `H_c/H_end` | `324.13` |
| Periyodiklik kararı | **`NON_PERIODIC`** |

`m_eff²` eğrisi **tek** işaret değişimi yapar; eşik geçişinden sonra `Φ` salınır ama genliği
sönümler, dolayısıyla `m_eff²` negatif bölgede **kalıcı** olarak kalır (sıfırı yalnızca geçiş
civarında sıyırır: `max|Φ|/Φ_c = 1.00168`).

**Neden bu önemli:** Q58'in "tek işaret değişimi" sonucu doğrulanır; ancak aynı arka plan
**kesinlikli periyodik değildir** (bkz. `Q59_PARAMETRIC_RESONANCE_AUDIT_TR.md`), bu yüzden
tekrarlanan geçişlerden söz edilemez.

## 3. `163.67 e-kat⁻¹` nedir, ne değildir

Q58 metriği **birebir aynı kurallarla** yeniden hesaplandı:

> `rate_max_local_per_efold` = `dln|ψ|/dN` eğrisinin, pencere uzunluğunun %25'i genişliğinde
> hareketli ortalama ile düzleştirilmiş halinin pencere içindeki **maksimumu**; integrasyon
> `|ψ|/|ψ_i| = e⁴⁰` olunca **durdurulur**.

| Sınıflandırma | Karar |
|---|---|
| Anlık hız mı? | **Evet**, ama düzleştirilmiş (hareketli ortalama) |
| Zaman ortalaması mı? | **Hayır** (maksimum alınır) |
| Birikimli üs mü? | **Hayır** — `∫γ dN` değildir |
| Türetilmiş metrik mi? | **Evet** — kesme kuralına bağlı, pencere-duyarlı |

Sonuç: `TRUNCATED_LOCAL_INSTANTANEOUS_RATE`. Q59 değeri **162.684** (Q58: `163.666`), göreli fark
`6.00e-03` → %2 toleransıyla **yeniden üretildi**. Tam pencerede anlık hız çok daha büyüktür
(`802.68 e-kat⁻¹`), çünkü `h → 0` iken `γ ≈ |m_eff|/H` ıraksar. Bu iki sayı **farklı niceliklerdir**
ve hiçbir yerde birbirinin yerine kullanılmaz (bkz. `Q59_INTEGRATED_AMPLIFICATION_TR.md` §2).

**Yeniden üretilmeyen metrik (dürüstlük notu):** Q58'in `rate_per_efold_last_efold` değeri
(κ=1 için `40.01`) Q59'da `414.96` çıkmıştır. Bu, "son e-kat" tanımının başlangıç anına aşırı
duyarlı olmasındandır; Q59 bu metriği **geçerli bir fiziksel nicelik olarak kullanmaz** ve
yeniden üretilmediğini açıkça kaydeder.

## 4. Tachyonic mod haritası (21 κ)

Tanımlar: `ω_k²/μ² = κ²e^{−2N} + m_eff²(N)/μ²`; bant = `ω_k² < 0` olan **ilk bitişik aralık**;
`γ_inst = dln|δψ|/dN`; `G_k = ∫γ dN`. Fiziksel `k` ile comoving `k` ayrımı: `k_comoving = κμa_c`,
`k_fiz = k_com/a`; **yalnızca oranlar** `k/(aH)` kanonik olarak tanımlıdır.

| κ | durum | bant | `min ω²/μ²` | bant süresi (e-kat) | `γ_max` | `γ_ort` (bant) | bant öncesi `G` | bant içi `G` | bant sonrası `G` | toplam `G` |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.001 | OK | var | −50.25 | 3.738 | 802.7 | 402.2 | −18.21 | 527.3 | 0.000 | 509.1 |
| 0.003 | OK | var | −50.25 | 3.736 | 802.7 | 402.2 | −16.55 | 527.3 | 0.000 | 510.8 |
| 0.01 | OK | var | −50.25 | 3.736 | 802.7 | 402.2 | −14.76 | 527.3 | 0.000 | 512.5 |
| 0.03 | OK | var | −50.25 | 3.736 | 802.7 | 402.2 | −13.05 | 527.3 | 0.000 | 514.3 |
| 0.1 | OK | var | −50.25 | 3.736 | 802.7 | 402.2 | −11.23 | 527.3 | 0.000 | 516.1 |
| 0.2 | OK | var | −50.25 | 3.739 | 802.7 | 402.2 | −10.16 | 527.3 | 0.000 | 517.1 |
| 0.3 | OK | var | −50.25 | 3.736 | 802.7 | 402.2 | −9.52 | 527.3 | 0.000 | 517.8 |
| 0.5 | OK | var | −50.25 | 3.735 | 802.7 | 402.2 | −8.74 | 527.3 | 0.000 | 518.5 |
| 0.7 | OK | var | −50.25 | 3.736 | 802.7 | 402.2 | −8.23 | 527.3 | 0.000 | 519.0 |
| 1 | OK | var | −50.25 | 3.731 | 802.7 | 402.2 | −7.68 | 527.3 | 0.000 | 519.6 |
| 1.5 | OK | var | −50.25 | 3.723 | 802.7 | 402.2 | −7.04 | 527.2 | 0.000 | 520.2 |
| 2 | OK | var | −50.25 | 3.711 | 802.7 | 402.3 | −6.64 | 527.1 | 0.000 | 520.5 |
| 3 | OK | var | −50.25 | 3.679 | 802.6 | 402.3 | −6.05 | 526.9 | 0.000 | 520.8 |
| 5 | OK | var | −50.24 | 3.603 | 802.6 | 402.3 | −5.40 | 526.1 | 0.000 | 520.7 |
| 7 | OK | var | −50.22 | 3.503 | 802.5 | 402.4 | −5.01 | 525.0 | 0.000 | 520.0 |
| 10 | OK | var | −50.20 | 3.347 | 802.2 | 402.5 | −4.64 | 522.7 | 0.000 | 518.0 |
| 20 | OK | var | −50.03 | 2.684 | 800.9 | 405.1 | −4.16 | 510.5 | 0.000 | 506.3 |
| 50 | OK | var | −48.85 | 1.786 | 791.3 | 412.0 | −3.87 | 458.9 | 0.000 | 455.1 |
| 100 | OK | var | −44.63 | 1.095 | 756.3 | 415.2 | −3.55 | 352.0 | 0.000 | 348.5 |
| 300 | OK | **yok** | `+0.36` | 0 | 30.7 | — | `+0.12` | 0.0 | 0.000 | 0.1 |
| 1000 | `NO_MEASURABLE_WINDOW` | yok | — | — | — | — | — | — | — | `null` |

**Okunması gereken üç nokta**

1. **Bant vardır ve geniştir:** `κ < 298.926` için `ω_k²` eşik geçişinden hemen sonra negatiftir;
   bant süresi κ arttıkça kısalır (`3.74 → 1.10` e-kat), çünkü büyük `κ` modu daha erken
   `|m_eff²|`'yi yenemez.
2. **Birikimli üs moda neredeyse duyarsızdır:** `κ = 10⁻³…10²` arasında 5 mertebe değişime rağmen
   `G_k = 348.5…520.8`. Bant içi katkı neredeyse sabittir (`≈527`), çünkü geç zaman (`h → 0`)
   bölgesinde `γ` bütün bant modları için aynı işlevi görür. Bu, büyümenin **mod-seçici bir
   rezonans** değil, **arka plan güdümlü** bir tachyonic büyüme olduğunun sayısal işaretidir.
3. **Bant öncesi katkı negatiftir** (`−3.6 … −18.2`): `ω²>0` fazında `h` büyük olduğu için genlik
   sönümlenir. Toplam üs = bant öncesi (negatif) + bant içi (baskın) + bant sonrası (`≈0`).

**κ = 300 ve 1000:** `κ_crit = 298.92578` (`min_t ω_k² = 0`). `κ ≥ κ_crit` için tachyonic bant
**yoktur** ve büyüme de yoktur (`G_k = 0.1`). `κ = 1000` için adiyabatik başlangıç kuralı
(`ω/h ≥ 100`, `ω² > 0`) hiçbir zamanda sağlanmaz → `NO_MEASURABLE_WINDOW`; bu bir **solver hatası
değil**, fiziksel olarak ölçülebilir pencere bulunmadığının kaydıdır (`null` döner, `0` değil).

## 5. Fiziksel ölçek: κ = 100 neye karşılık gelir?

`Q59_SCALE_MAPPING`:

| Nicelik | Değer |
|---|---|
| `μ` | `1.410674e12 GeV` |
| `H_c` | `4.030600e12 GeV` |
| Eşik geçişinde ufuk | `2.481e-13 GeV⁻¹` |
| κ = 100 için `k/(aH)` (geçişte) | `34.999` (ufkun ~35× **içinde**, alt-ufuk) |
| κ = 100 için `k_fiz` (geçişte) | `1.410674e14 GeV` |
| κ = 100 için dalga boyu | `8.789e-30 m` |
| κ = 10⁻³ için `k/(aH)` | `3.50e-04` (ufuk üstü) |

**Eksik ölçek faktörü (kayıt):** Mutlak comoving `k` ve mutlak fiziksel uzunluk için `a_c`'nin
**mutlak normalizasyonu** gerekir; bu kanonik kaynakta **yoktur**
(`NOT_SPECIFIED_IN_CANONICAL_SOURCE`). Bu nedenle yukarıdaki `k_fiz` ve dalga boyu değerleri
`a_c = 1 GeV⁻¹` **referans seçimiyle** verilmiştir ve fiziksel iddia değildir; kanonik olarak
tanımlı olan tek şey **oranlardır** (`k/(aH)`), ki bunlar `a_c`'den bağımsızdır.

## 6. Bu bölümün durumu

- `TACHYONIC_GROWTH_REPRODUCED` — `m_eff²` işaret değişimi, bant varlığı ve Q58 hız metriği
  bağımsız motorla doğrulandı (C5–C8, N4–N8).
- `FINITE_TIME_AMPLIFICATION_QUANTIFIED` — `G_k` her bant modu için hesaplandı (bkz. birikimli
  amplifikasyon belgesi).
- **Değişmeyen:** kuantum üretim ve geri tepme hesaplanamaz; başlangıç genliği kanonik değil;
  Gate 5/6/9 NOT MET, Gate 8 PARTIAL, Stage-5 CLOSED, P01 NOT STARTED.
