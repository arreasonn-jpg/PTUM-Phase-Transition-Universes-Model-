# O4.1 §6 — Bağımsız Doğrulama

**Paket:** `validation/v2.7.3_mathieu_floquet_audit/`
**JSON:** `O41_INDEPENDENT_VERIFICATION.json`
**Etiket:** rota B `ANALYTICALLY_DERIVED`; rota C, D `MATHEMATICALLY_PROVEN`/`NUMERICALLY_SUPPORTED_ONLY`; rota E `NUMERICALLY_SUPPORTED_ONLY`; rota F `ANALYTICALLY_DERIVED`

Bu belge, O4'ün sonuçlarını **ana türetimden farklı bir matematiksel rotayla** yeniden elde eder. Altı rota kullanıldı; üçü ana türetimden gerçekten bağımsızdır (C, D, F), biri kısmen (B, yalnız saf-kuartik limitte), biri yalnız sayısal doğrulama olarak (E).

**Sentetik testler fiziksel kanıt değildir.** Bu belgedeki hiçbir hesap bir PTUM parametre setini evrimleştirmez; `NUMERICALLY_SUPPORTED_ONLY` etiketi bunun için vardır ve hiçbir yerde yükseltilmemiştir.

---

## 1. Rotalar ve bağımsızlık durumu

| Rota | Ne yapar | Ana türetimden bağımsız mı | Ne kanıtlar |
|---|---|---|---|
| **A** | O4'ün virial türetimi (denklemi `ψ` ile çarp, periyot ortalaması) | — (referans) | — |
| **B** | Saf-kuartik tam eliptik `cn` çözümü + eliptik integraller | yalnız `Q → ∞` limiti için evet | `R = 1`, `w = 1/3` |
| **C** | Gerçek 4-D sağ tarafın sayısal türevi (Jacobian) + tam artık | evet (türev, sembolik manipülasyon değil) | lineer operatör ve blok-üçgensellik |
| **D** | Monodromi matrisi / Floquet teorisi | evet (karakteristik polinom değil, transfer matrisi) | büyüme hızı ve kararlılık |
| **E** | Sentetik yörünge entegrasyonu, ölçüm | türetim olarak hayır, sayısal doğrulama olarak evet | özdeşliklerin sayısal geçerliliği, `w` konvansiyonu |
| **F** | Yayımlanmış satırların yeniden okunması | evet (dış ölçüm, kod çalıştırmadan) | özdeşliklerin gerçek veriyle uyumu |

---

## 2. Rota B — tam eliptik çözüm (saf kuartik limit)

`V = ¼λ_ψψ⁴` için `ψ̈ = −λ_ψψ³` denkleminin **tam** çözümü:

```
ψ(t) = A cn(Ωt, m),   Ω = A√λ_ψ,   m = ½
```

`cn`, Jacobi eliptik kosinüsü (modül `m = 1/2`). Bir tam periyot `4K(m)/Ω` üzerinden **periyodik yamuk** kuralıyla ortalanmış:

| nicelik | ölçülen | beklenen | fark |
|---|---|---|---|
| denklem artığı | 8.1e-16 | 0 | — |
| `⟨K⟩` | 0.1666666666667 | — | — |
| `⟨V₄⟩` | 0.0833333333333 | — | — |
| `R_vir` | 0.9999999999999997 | 1 | **3.3e-16** |
| `w_exc` | 0.3333333333333332 | 1/3 | **1.1e-16** |

**Neden bağımsız:** bu çözüm virial teoremi kullanmaz. Ölçek değişmezliği (`ψ → sψ`, `t → t/s`) doğrudan `w = 1/3` verir; `⟨ψ̇²⟩ = λ_ψ⟨ψ⁴⟩` ise eliptik fonksiyonların kesin integral özdeşliğidir (`⟨sn²dn²⟩ = ⟨cn⁴⟩ = 1/3`).

**Sınırı:** yalnız `Q → ∞` (saf kuartik) limitinde konuşur. Sonlu `Q`'da hiçbir şey söylemez; bu yüzden rotalar C–F gereklidir.

**Sayısal not (kayıt):** ilk sürümde ortalama `np.mean` ile alınmıştı ve `R` sapması `7.5e-4` çıkıyordu. Sebep, periyodik bir fonksiyonun uç noktalarının `np.mean`'de tam ağırlık alması (hata mertebesi `1/N = 2.5e-4`). Periyodik yamuk kuralına geçilince sapma 3.3e-16'ya indi. **Bu bir yöntem hatasıydı, özdeşliğin hatası değildi**; kayıt altına alınmıştır.

---

## 3. Rota C — Jacobian ve tam artık

İki alt-rota, `LINEER_PERTURBASYON_O41.md` §1.2'de ayrıntılı:

| Alt-rota | Yöntem | Sonuç |
|---|---|---|
| A (türev) | 4-D sağ tarafın merkezi fark Jacobian'ı, `ψ_b = 0`, 3 nokta | `J[ψ,ψ̇]=1`, `J[ψ̇,ψ]=−m_eff²`, `J[ψ̇,ψ̇]=−3H`, ψ→Φ blokları `0` |
| B (artık) | yeniden kurulan satırın kaynağa tam eşitliği, 5 nokta (`ψ_b ≠ 0` dahil) | `max_rel_residual = 0.0` |

**Neden bağımsız:** türev alma, O4'ün yaptığı sembolik manipülasyondan farklı bir işlemdir; kaynak koddaki *gerçek* ifadeyi kullanır, O4'ün yazdığı denklemi değil.

**Sınır:** `ψ_b ≠ 0`'da sonlu-fark rotası float64'te temsil edilemez (sinyal/çözünürlük `2.2e-5`, §1.2'deki tanı). Bu yüzden artık rotası eklenmiştir. Bu bir *bulgu* olarak kayıtlıdır: 19 mertebe yayılan boyutlu artığın türevlenmesi, ölçekleme yapılmadan mümkün değildir.

---

## 4. Rota D — Monodromi / Floquet

`MATHIEU_FLOQUET_O41.md` §4'te ayrıntılı. Bağımsızlığın kanıtı iki katmanlı:

1. **Bilinen analitik sınırlar:** `q = 0`'da `|tr M| = 2|cos π√a|` 8 noktada birebir tutuyor; birinci rezonans dili `a ≈ 1 ± |q|` içinde `O(q²)` genişliğiyle bulunuyor. Konumu bilinmeyen bir yapıyı "bulmuş" olmak, kodun doğru çalıştığının bağımsız kanıtıdır.
2. **Ölçek bağımsızlığı:** `μ_Floquet` ile sabit-katsayılı tachyon üssü `√|a|` oranı `0.910–1.000`; `q → 0`'da tam `1`. Bu, iki farklı yöntemin (transfer matrisi vs. karakteristik polinom) aynı sayıyı vermesi demektir.

**Sonuç:** kararsızlık 45/45 noktada var; `a < 0` bölgesinde evrensel. O4'ün "bant yok ⇒ kararsızlık yok" okuması çürütüldü.

---

## 5. Rota E — sentetik yörünge

`ψ̈ = −m_eff²ψ − λ_ψψ³`, `m_eff² = −1`, `λ_ψ = 1` (boyutsuz). Genlikler `A = 0.5, 1, 2, 3, 5`; `DOP853`, `rtol=1e-13`; ortalama **dönüm noktalarıyla sınırlanmış çift sayıda yarım çevrim** üzerinden (sınır terimi `[ψψ̇]` iki uçta da kaybolsun), integraller 20001 örnekte yamuk kuralı.

| A | `Q` | `y` | `\|R − (1−1/Q)\|` | `\|w_raw − 1/(3−4/Q)\|` | `\|w_shifted − (Qy−1)/(3Qy−4y+1)\|` | `\|w_shifted − w_raw-formül\|` |
|---|---|---|---|---|---|---|
| 0.5 | 1.1568 | 0.8259 | 2.4e-15 | 3.4e-14 | 8.8e-15 | **2.1043** |
| 1.0 | — | — | — | — | — | — (tam durağan nokta, aşağıdaki not) |
| 2.0 | 2.8752 | 1.7296 | 2.3e-14 | 1.1e-14 | 1.4e-14 | 0.1802 |
| 3.0 | 6.5325 | 4.0391 | 1.3e-14 | 6.2e-15 | 6.3e-15 | 0.0222 |
| 5.0 | 18.2077 | 11.3585 | 5.6e-13 | 2.6e-13 | 2.6e-13 | 0.0024 |

(en büyük değerler: `R` 5.57e-13, `w_raw` 2.56e-13, `w_shifted` 2.57e-13, kayma kaynaklı fark **2.1043**)

**`A = 1.0` satırı — kayda değer:** `ψ = 1 = ψ_min`, `ψ̇ = 0` noktası **tam durağan noktadır** (`ψ̈ = −m²ψ − λψ³ = 1−1 = 0`). Dönüm noktası yoktur, pencere kurulamaz; modül bunu `TOO_FEW_TURNING_POINTS` olarak kaydeder, sayı uydurmaz. Bu, kuyu dibinin gerçekten sabit nokta olduğunun bağımsız kanıtıdır.

**Üç okuma:**

1. `R = 1 − 1/Q` ve `w` özdeşlikleri, kendilerini kullanmayan bir yörüngede `1e-13` doğrulukla tutuyor.
2. **Kodun konvansiyonu** (`w_shifted`) kendi formülüyle `1e-13` içinde uyuşuyor, `y → ∞` formülünden ise `2.10`'a kadar ayrılıyor. Yani `w`'nun iki argümanlı olması bir yorum değil, ölçümdür.
3. Genlik büyüdükçe (`y` büyüdükçe) kayma küçülüyor ve `y → ∞` formülüne yaklaşılıyor — beklenen davranış.

**Sınır:** bu bir *doğrulama*, *türetme* değildir. Yörünge virial teoremine uyar çünkü her sınırlı periyodik yörünge uyar; test, özdeşliklerin kodda doğru uygulandığını gösterir, doğru olduklarını değil. Etiket `NUMERICALLY_SUPPORTED_ONLY`.

---

## 6. Rota F — yayımlanmış satırlar

Kaynak: `reports/ptum_work_package_verification_2026-12-10.json`, `wp8_parameter_regime_sensitivity.rows`.

| Satır | `Q` | `R` ölçülen | `1−1/Q` | fark | `w` ölçülen | `1/(3−4/Q)` | fark |
|---|---|---|---|---|---|---|---|
| (1e56, seed 5) | 10.65106 | 0.90607 | 0.90610 | 3e-5 | 0.37363 | 0.38103 | **0.0074** |
| (1e56, seed 1) | 1.0004 | 0.0001 | 0.0006 | 5e-4 | −0.0933 | −1.0005 | — (rejim dışı) |
| (1e56, seed 0.1) | 1.139 | 0.1221 | 0.1221 | 6e-7 | −0.0677 | −1.9550 | — (rejim dışı) |

- `R` yeniden üretimi: en büyük sapma **9.3e-5** (dört-satır yuvarlama mertebesi).
- `w` yeniden üretimi: kuartik satırda **0.0074 (%2.0)**, ve bu fark **tam olarak** potansiyel kaydırma sabitinden geliyor: ters çözüm `y = 6.63574` ile `w = 0.37363` (tam).
- `Q ≈ 1` satırlarında `1/(3−4/Q)` ıraksar ve karşılaştırma anlamsızdır; bunlar raporlanmış ama yorumlanmamıştır.

**Kabul belgesi aralıkları** (`PTUM_10_OF_10_ACCEPTANCE.md:15`): `Q 10.65–11.07`, `R 0.9061–0.9096`, `w 0.3722–0.3736`. `Q`'dan türetilen `R` aralığı `0.90610–0.90967` — **belge aralığının içinde**. `Q`'dan türetilen `w` aralığı `0.3790–0.3810` — belge aralığının `0.0054–0.0074` **üstünde**; fark yine kaydırma sabitidir.

---

## 7. Uyuşmazlık listesi (tam)

Bu denetimde bulunan **tüm** uyuşmazlıklar, hiçbiri gizlenmeden:

| # | Uyuşmazlık | Büyüklük | Sınıf | Durum |
|---|---|---|---|---|
| 1 | O4: "gereksinim ≤ 5" / ölçülen | 5 vs **18.26** | O4'ün kaba sınırı | düzeltildi (C1) |
| 2 | O4: "pompa asla bağlayıcı değil" / gerçekçi alt tahmin | 3 satırda marj **negatif** | kapsam daralması | `UNRESOLVED` (C2) |
| 3 | `H` konvansiyonu | **%16.1** (en dar satır) | konvansiyon | düzeltildi (C3) |
| 4 | O4: "`a<0` ⇒ bant yok ⇒ kararsızlık yok" | niteliksel | **yanlış ifade** | düzeltildi |
| 5 | O4: `w = 1/(3−4/Q)` kodun formülü | **%2** | **konvansiyon** | tam çözüldü |
| 6 | O4: `T_w` daha güçlü / gerçekte daha zayıf | sıralama | türetim | düzeltildi |
| 7 | `q > 2`'nin iki okuması (ön-kayıt vs kod) | 2 kat | uyuşmazlık kaydı | O4'te de vardı, maddi değil |
| 8 | O4: "2% w sapması hareketli minimumdan" | açıklama yanlış | türetim | düzeltildi (#5 ile aynı kök) |

**Bulunamayan:** O4'ün yayımladığı `R` satırları, `G` aralığı (1.436–141.78), `H_c/m_Φ = 0.4007`, `ρ_A = 0.9952`, pencere sayıları (5.86e-6 … 1853.3) — hepsi yeniden üretildi, sapma yok.

---

## 8. Neyin kanıtlanmadığı (dürüstlük bölümü)

1. **Kuantum tohumlu büyüme** — hiçbir rota bunu ele almaz; kodda kuantum tohumu yoktur. `UNRESOLVED`.
2. **Aşırı-sönümlü köşede pompa yeterliliği** — yörünge gerektirir; kampanya yasak. `UNRESOLVED`.
3. **Sentetik testlerin fiziksel anlamı** — yok. `NUMERICALLY_SUPPORTED_ONLY`.
4. **`ψ_excitation_potential`'ın fiziksel uygunluğu** — bu denetim konum almaz; yalnızca `w`'nun `Q`'nun tek değerli fonksiyonu olmadığını kanıtlar.
5. **`y`'nin ızgara üzerindeki dağılımı** — ölçülmedi (P01 çıktılarının yeniden üretimini gerektirirdi). `UNRESOLVED`.

---

## 9. Etiketler

| Rota / alt-sonuç | Etiket |
|---|---|
| B: eliptik çözümle `R=1`, `w=1/3` | `ANALYTICALLY_DERIVED` |
| C: Jacobian ve artık | `MATHEMATICALLY_PROVEN` |
| D: monodromi, `a<0` evrensel kararsızlık | `MATHEMATICALLY_PROVEN` (analitik) + `NUMERICALLY_SUPPORTED_ONLY` (18 nokta) |
| D: bant konumu | `NUMERICALLY_SUPPORTED_ONLY` |
| E: sentetik yörünge | `NUMERICALLY_SUPPORTED_ONLY` |
| F: yayımlanmış satır yeniden üretimi | `ANALYTICALLY_DERIVED` |
| `w` konvansiyon çözümü | `MATHEMATICALLY_PROVEN` |
| C1/C2/C3 düzeltmeleri | `ANALYTICALLY_DERIVED` / `UNRESOLVED` |
