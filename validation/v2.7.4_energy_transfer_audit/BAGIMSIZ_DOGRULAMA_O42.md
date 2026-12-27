# O4.2 — Bağımsız Doğrulama: Hamiltonian, Wronskian/Monodromi ve Süreklilik Rotaları

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 7 (farklı yoldan bağımsız doğrulama; sentetik kontrollerin fiziksel doğrulama gibi
sunulmaması)
**Etiket:** `MATHEMATICALLY_PROVEN` (Wronskian özdeşliği) · `NUMERICALLY_SUPPORTED_ONLY` (sayısal artıklar)
**Kaynak JSON:** `O42_INDEPENDENT_VERIFICATION.json`

## 1. Rotalar

| rota | ne yapar | ana türetmeden gerçekten bağımsız mı |
|---|---|---|
| A (ana) | lineer denklemi çözüp üssü okur | — (referans) |
| B (Hamiltonian) | kuadratik Hamiltonian'ı varyasyonla türetir, kaynak terimini bulur | **evet**, terim terim muhasebe yerine varyasyonel |
| C (Wronskian) | sönümlü denklemde Liouville özdeşliği; `z`'de lineer çözüm **yok** | **evet**, çözüm gerektirmez |
| D (süreklilik) | kaynak kodun gerçek sağ tarafıyla sektör denklemleri | **evet**, benim cebirim yerine kodun kendisi |

## 2. Rota C: Wronskian / monodromi

Sönümlü denklem için `W = x₁ẋ₂ − x₂ẋ₁` ve `Ẇ = −3H W`, dolayısıyla bir Φ-periyodu başına **çarpanların
çarpımı** `e^{−3H T_Φ}` ve genlik sönümü `√(çarpan) = e^{−3H T_Φ/2}` olur. Bu, hiçbir çözüm gerektirmez:

| V₀ (GeV⁴) | m_ψ (GeV) | H/m_Φ | çarpan çarpımı | genlik (çarpımdan) | genlik (formülden) | özdeşlik artığı |
|---|---|---|---|---|---|---|
| 1e+58 | 1e+11 | 0.400676 | 5.247647e-04 | 0.022907744169 | 0.022907744169 | 1.0e-17 |
| 1e+64 | 1e+13 | 0.400676 | 5.247647e-04 | 0.022907744169 | 0.022907744169 | 1.0e-17 |
| 1e+61 | 1e+11 | 0.400676 | 5.247647e-04 | 0.022907744169 | 0.022907744169 | 1.0e-17 |

Sayısal olarak da kurulan tek bir Mathieu çifti (`a = -0.7483`, `q = -0.367`, `H/m_Φ = 0.400676`):
çarpanlar `0.005807` ve `3.944556`, çarpımları `0.022907744169`;
beklenen `0.022907744169`; göreli artık **4.54e-14**. Aynı çiftin
Wronskian'ı `W(0) = 1`'den `W(son) = 0.022907744169`'ye iner.

Bu rotanın değeri şurada: **çözüm gerektirmez**, yalnızca katsayı fonksiyonunu bilir. Bu yüzden ana
türetmedeki hiçbir yaklaşıklığı miras almaz.

## 3. Rota B: Hamiltonian

H_δ = ½δψ̇² + ½m_eff²δψ²   (the raw, unshifted quadratic Hamiltonian)

    dH_δ/dt = −3Hδψ̇² + ½(dm_eff²/dt)δψ²

the first term is expansion (always a loss); the second is the exchange with Φ, whose sign is set by the sign of dm_eff²/dt. While the tachyon deepens, dm_eff²/dt < 0 and the perturbation's raw energy decreases even as its amplitude grows

I = H_δ/ω with ω² = |m_eff²| would be conserved for slow variation; here d ln|m_eff|/dt ~ m_Φ is not slow compared with the growth rate, so I is not conserved and no invariant-based shortcut exists

m_eff² < 0 makes the quadratic Hamiltonian unbounded below; a growing tachyon mode is the field rolling off a maximum, i.e. lowering its own energy density

Bu rota, `ENERJI_AKTARIMI_O42.md` §4'teki aynı sonuca **farklı bir yoldan** varır: sektör sürekliliğini
yazmadan, yalnızca kuadratik Hamiltonian'ı `δψ` ve `δψ̇`'ye göre türeterek kaynak terimini bulur. İki rotanın
aynı terimi vermesi, o terimin cebir hatası olmadığının en güçlü kanıtıdır.

## 4. Rota D: süreklilik (kaynak kodun kendisiyle)

- `dρ_ψ/dt + 3H(ρ_ψ + p_ψ) = +Q`
- `dρ_Φ/dt + 3H(ρ_Φ + p_Φ) = −Q`
- `dρ_total/dt + 3H(ρ_total + p_total) = 0 (identically)`



Süreklilik artıkları: ψ sektöründe **0.0e+00** (cebirsel özdeşlik),
toplamda **1.5e-08** (kayan nokta). Bu rota aynı zamanda `Q`'nun
`½(dm_eff²/dt)ψ²` biçiminde olduğunu kaynak kodun kendi `waterfall_transfer_rate` çıktısıyla karşılaştırır;
göreli fark **0.0**.

## 5. Sentetik kontrol uyarısı (madde 7'nin şartı)

the Wronskian numerical check integrates a prescribed Mathieu coefficient, not a PTUM parameter set. It confirms the implementation; it is not physical evidence

Buradaki tüm entegrasyonlar **öngörülmüş** katsayı fonksiyonları üzerindedir: Mathieu denkleminin
`(a, q)` çiftleri ve bir sönümlü osilatör. Hiçbir PTUM parametre seti evrimleştirilmemiştir. Dolayısıyla:

- Yeşil geçen bir Wronskian testi, **kodun doğru olduğunu** gösterir, evrenin davranışını değil.
- Hamiltonian rotası cebirsel bir özdeşliği doğrular; fiziği doğrulamaz.
- Süreklilik artıkları sayısaldır ve büyüklük mertebesi `1e-9`'dur; bu, çift duyarlığın sınırına yakındır.

## 6. Yine de neden değerli

Üç rota **birbirinden farklı matematik** kullanır (varyasyon, Liouville, sağ taraf muhasebesi) ve aynı üç
ifadeye varır:

    Q = ½(dm_eff²/dt)ψ²,    dH_δ/dt = −3Hδψ̇² + ½(dm_eff²/dt)δψ²,    Π çarpan = e^{−3H T_Φ}

Bu ifadelerin üçünün de bağımsız olarak çıkması, "cebir hatası" olasılığını büyük ölçüde düşürür. Bu,
fiziksel doğrulama değil, **iç tutarlılık**tır ve öyle etiketlenmiştir.

## 7. Bu belgenin kanıtlamadığı şeyler

- Hiçbir rota, modelin evreni betimlediğini göstermez.
- Wronskian rotası yalnızca genlik sönümünü sabitler; üssün **işaretini** tek başına belirlemez.
- Hamiltonian rotası `m_eff² < 0` bölgesinde "enerji" sözcüğünün alttan sınırlı olmadığını gösterir; bu,
  enerji aktarımı ifadesinin neden dikkatli kullanılması gerektiğinin matematiksel nedenidir.
- Süreklilik rotası, arka planın çözülmüş olduğunu varsayar; çözülmüş bir arka plan bu pakette **yoktur**
  (tek nokta değerlendirmeleri vardır).
