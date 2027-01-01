# O4.4 — Varsayımlar, Geçerlilik Kayıtları ve Yasak Hata Sınıfları

Bu belge her O4.4 sonucu için **geçerlilik kaydı** tutar ve kullanıcı tarafından yasaklanan altı hata
sınıfının nasıl önlendiğini tek tek gösterir.

---

## 1. Sonuç başına geçerlilik kaydı

Her kayıt: denklem · başlangıç koşulları · parametreler · varsayımlar · çözüm aralığı · sayısal hata/tolerans ·
analitik sınır · yaklaşıklık hatası · karşı örnek · geçersizlik koşulu.

### K1 — Sönüm kaldırma özdeşliği (`O44-1`, `SONUM_KALDIRMA_O44.md`)

| Alan | İçerik |
|---|---|
| Denklem | `ψ̈ + 3Hψ̇ + m_eff²ψ = 0`; `ψ = a^(−3/2)χ` → `χ̈ + Ω²χ = 0`, `Ω² = m² − (3/2)Ḣ − (9/4)H²` |
| BK | keyfî `(ψ₀, ψ̇₀)`; sayısal doğrulamada `(0.3, −0.2)` |
| Parametreler | `m² = −0.49`; de Sitter ve madde çağı arka planları (PTUM değil) |
| Varsayımlar | FLRW, `a>0`, kanonik kinetik, `(+,+,+,+)`, doğrusal ψ |
| Çözüm aralığı | `t ∈ [0, 2]` (boyutsuz), `ψ` sıfırdan geçebilir (dönüşüm tekil değil) |
| Sayısal hata | `DOP853`, `rtol=1e−12`, `atol=1e−14`; maks. bağıl fark `1.45e−12` / `9.95e−12` |
| Analitik sınır | yok (özdeşlik) |
| Yaklaşıklık hatası | 0 (kapalı form) |
| Karşı örnek | `Ḣ = 0` de Sitter'de `Ω² = m² − (9/4)H²`: `m_ψ < 1.5H` ise büyüme yok |
| Geçersizlik | `a` sıfırdan geçerse; uzaysal eğrilik varsa |

### K2 — Enerji evrimi kimliği (`O44-3`, `O44-4`)

| Alan | İçerik |
|---|---|
| Denklem | `dE_ψ/dt = −3Hψ̇² + ½ṁ²ψ² (−λ_ψψ³ψ̇)` |
| BK | `(ψ₀, 0)` tohumu; `ψ₀ = √(m_ψ²(1−0.99²)/λ_ψ)` |
| Parametreler | `V₀ = 1e63`, `m_ψ = 1e13`, `λ_ψ = 0.01` |
| Varsayımlar | doğrusal ψ (kuvartik ayrı raporlanır); `W` fiziksel enerji değil |
| Çözüm aralığı | muhasebe penceresi `T_c = 7.01e−13 GeV⁻¹` (tam pencerenin %4.94'ü) |
| Sayısal hata | kimlik kalıntısı bağıl `1.01e−13`; `E_ψ` pencerenin %91.9'unda negatif |
| Analitik sınır | `−3Hψ̇² ≤ 0` kesin; `∫Q dt` işareti `sign(ṁ²)` |
| Yaklaşıklık hatası | tam pencere için muhasebe **yapılmadı**: `|ψ|` `e^{134}` büyüdüğü için `E_ψ` saf sadeleşme gürültüsü olur (açıkça kayıtlı) |
| Karşı örnek | `ψ̇=0`, `ṁ²=0`, `m²<0`: `dE/dt = 0` ama genlik büyür → büyüme ≠ aktarım |
| Geçersizlik | `E_ψ` negatifken "enerji" olarak kullanılırsa |

### K3 — Log-norm (Grönwall) üst sınırı (`O44-5`, `O44-6`)

| Alan | İçerik |
|---|---|
| Denklem | `‖v(t)‖ ≤ ‖v(0)‖ exp(∫μ(κ₀)dt)`, `μ = ½(−3H + √(9H²+(κ₀−m²/κ₀)²))` |
| BK | `(ψ₀, 0)` — bu durumda `‖v(0)‖/κ₀ = ψ₀`, yani sınır **genlik** üzerinedir |
| Parametreler | keyfî `H(t)`, `m²(t)`; `κ₀` sabit, `[0.15, 6]√max|m²|` ızgarasında infimum |
| Varsayımlar | katsayılar reel ve sürekli; norm `W = κ₀²ψ² + ψ̇²` |
| Çözüm aralığı | her satırda tam pencere |
| Sayısal hata | ızgara yakınsaması: 21/41/81 nokta → analitik optimuma **üstten** yakınsama, `1e−3`'ün altında sapma (`O44_INVARIANCE.json`) |
| Analitik sınır | bu sınırın kendisi; hiçbir kontrolde ihlal edilmedi |
| Yaklaşıklık hatası | `m²` güçlü modüle olduğunda gevşek (ör. `(1e55,1e15)`: sınır `1.06`, gerçek `−1.16`) — kayıtlı |
| Karşı örnek | kararlı dalda sınır `0`'dır; spektral sönme daha hızlıdır (non-normal sistem) |
| Geçersizlik | `κ₀ = κ₀(t)` seçilirse teorem olmaz (noktasal `∫γ` yalnızca kestirim) |

### K4 — Sturm alt sınırı (`O44-8`)

| Alan | İçerik |
|---|---|
| Denklem | `G ≥ κ_minΔτ − 1.5∫H dt − ln2` |
| BK | `(ψ₀, 0)` → `χ₀>0`, `χ̇₀>0` (hizalanmış) |
| Parametreler | `Ω² ≤ −κ_min² < 0` sağlanan aralık |
| Varsayımlar | aralık boyunca kesin negatif `Ω²`; `κ_min` %1 güvenlik paylı |
| Çözüm aralığı | en iyi tek negatif aralık (`t_start`, `t_end` JSON'da kayıtlı) |
| Sayısal hata | `κ_min` örnekleme payı %1; aralık sınırları ızgara çözünürlüğünde |
| Analitik sınır | bu sınırın kendisi |
| Yaklaşıklık hatası | aralıklar birleştirilirse kesinlik kaybolur → `G_lower_composite_conditional` ayrı alanda, `CONDITIONALLY_SUPPORTED` |
| Karşı örnek | `Ω²` işaret değiştirirse alt sınır taşınamaz |
| Geçersizlik | hizalanmamış tohum (`ψ̇₀ ≠ 0`) için ifade değişir |

### K5 — Satır kararları (`O44-11`, `UNRESOLVED_SATIRLAR_O44.md`)

| Alan | İçerik |
|---|---|
| Denklem | doğrusal ψ; tek-alan FRW arka planı |
| BK | `Φ₀ = (1+0.01)Φ_c`, `Φ̇₀ = 0`; `ψ` tohumu `(ψ₀,0)` |
| Parametreler | 21 satır (5 birincil + 2 tamamlayıcı geometri × `λ_ψ ∈ {0.01, 0.1, 1}`) |
| Varsayımlar | ψ geri tepkisi yok; homojen; bozunum kanalı yok; `|ψ| < ψ_min` |
| Çözüm aralığı | `T = 20/μ_scale` (satır başına `1.4e−13 … 1.4e−9 GeV⁻¹`) |
| Sayısal hata | iki bağımsız temel matris yolu `1e−3` bağıl içinde uyumlu; sınır ihlali yok |
| Analitik sınır | `G_lower ≤ G_exact ≤ G_upper` her satırda sağlandı |
| Yaklaşıklık hatası | hiçbiri (temel matris "tam"); yaklaşık olan tek şey arka plan modeli |
| Karşı örnek | G4: üs `136` ama satır geçersiz (`ψ₀<floor`) → üs büyüklüğü geçerlilik demek değil |
| Geçersizlik | `ψ₀ < H/(2π)` veya `|V_min| ≥ ρ_Φ` |

### K6 — Sentetik kontroller (`O44-15`)

| Alan | İçerik |
|---|---|
| Denklem | altı önceden bildirilmiş sistem (§`SENTETIK_KONTROLLER_O44.md`) |
| BK | `(1, 0)` |
| Parametreler | sabit, analitik olarak tanımlı |
| Varsayımlar | katsayılar verili; yakınsama mertebesi iddiası yok |
| Çözüm aralığı | `T ∈ [1, 125.7]`, `40` periyoda kadar |
| Sayısal hata | `1.2e−15 … 2.5e−15` (S1/S2), `%0.16` (S3 birinci mertebe), `0` (S5) |
| Analitik sınır | log-norm sınırı; hiç ihlal yok |
| Yaklaşıklık hatası | adyabatik kestirim: `ε≤0.8` için `<1e−3`, `ε≥2` için `1e−2–7e−2` |
| Karşı örnek | S3 `H=0.3, ε=0.2`: pompalama beklenirken sonuç `−55.8` (sönüm baskın) |
| Geçersizlik | **PTUM için kanıt değildir** — her JSON kaydında `note` alanı bunu taşır |

## 2. Yasaklanan altı hata sınıfı — nasıl önlendi

| # | Yasak hata | O4.4'te önlem | Kanıt yeri |
|---|---|---|---|
| 1 | Kısa pencerede Floquet üssü kullanmak | PTUM'da Floquet **hiç kullanılmadı**; tam periyodikliğin imkânsızlığı `Ḣ ≤ 0` ile kanıtlandı; alt-periyot pencereler "donmuş katsayı" olarak sınıflandı | `O44-9`, `PERIYODIK_VE_NONAUTONOMOUS_O44.md §2` |
| 2 | Anlık kararsızlığı net aktarım saymak | `Q` ayrı türetildi; işareti `sign(ṁ²)`; iniş fazında `Q<0` ölçüldü; genlik büyümesi ile aktarım ayrı sütunlarda | `O44-10`, `O44-13`, `ENERJI_EVRIMI_O44.md §5` |
| 3 | Pozitif olmayan enerjiyi fiziksel enerji saymak | `E_ψ` belirsiz ilan edildi, %92 negatif ölçüldü; büyüme sınırları **pozitif belirli** `W` ile türetildi ve `W`'nin fiziksel enerji olmadığı açıkça yazıldı | `O44-4`, `ENERJI_EVRIMI_O44.md §2–3` |
| 4 | Üst sınırdan yeterlilik çıkarmak | Kararlar yalnızca `G_lower ≥ req` iken `RESOLVED_GROWTH`; üst sınır yalnızca `RESOLVED_NO_GROWTH` için kullanıldı; `CONDITIONALLY_RESOLVED` ayrı etiket | `UNRESOLVED_SATIRLAR_O44.md §2–4` |
| 5 | Sönüm atılarak fiziksel büyüme raporlamak | Hiçbir yerde sönümsüz üs fiziksel sonuç olarak sunulmadı; `G_undamped` yalnızca **karşılaştırma** sütunu; kapı değerleri "O4.2 sözleşmesi" olarak etiketli | `O44-12`, `PERIYODIK_VE_NONAUTONOMOUS_O44.md §7` |
| 6 | Sentetik sonucu PTUM kanıtı saymak | Her sentetik kayıtta `note = "synthetic: ... not PTUM physics and not evidence for it"`; sentetik sonuçlar hiçbir satır kararına girmedi | `O44_SYNTHETIC.json`, `SENTETIK_KONTROLLER_O44.md` başlık uyarısı |

Ayrıca:
* **"Yeterli büyüme" ile "fiziksel enerji aktarımı" ayrımı** ana raporda ayrı bölümde tutuldu.
* **O4.2/O4.3 kodundan hiçbir şey import edilmedi**; yalnızca dondurulmuş ön-kayıt **değerleri** girdi olarak
  okundu (`O44_HEADER.json → independence`).
* **Eski kanıta geri dokunulmadı**: O4, O4.1, O4.2, O4.3 paketleri `O44_IMMUTABILITY.json` ile sha256
  düzeyinde doğrulandı (0 uyuşmazlık).

## 3. Sözleşme uyuşmazlıkları (düzeltilmedi, kaydedildi)

| Uyuşmazlık | İçerik | O4.4'te işlem |
|---|---|---|
| `V_c` / `H` metin–kod | O4.3'te belgelenmişti (`1.990321` ve `1.4115` faktörleri) | **devralındı, tekrar çözülmedi**; O4.4 kod sözleşmesini kullanır |
| `ρ` sözleşmesi | `ψ₀`, `T`, `req` `ρ=0.99` ile; ön-kayıtlı BK `Φ₀ = 1.01Φ_c` (`ρ=1.01`) | ikisi de raporlandı; kararlar `req`'ye (O4.2 sözleşmesi) göre, arka plan ön-kayıtlı BK ile |
| `G_nl` yokluğu | O4.2'de waterfall eşiği yoktu | O4.4 `G_nl = 1.96`'yı ekledi; eski sayılar geriye dönük değiştirilmedi |

## 4. Kullanıcı tarafından sabitlenen değişmezler — kontrol

| Değişmez | Durum |
|---|---|
| PR #36 açık, birleştirilmedi | korunur (O4.4 hiçbir PR'ı kapatmaz/birleştirmez) |
| PR #37 taslak | korunur (yalnızca gövde metni eklendi) |
| Gate 5/6/9 NOT MET, Gate 8 PARTIAL, Stage-5 CLOSED | JSON'larda aynen yazılı |
| P01 başlatılmadı, v1.0 değişmedi | `O44_IMMUTABILITY.json → prereg.ok = True` |
| O4/O4.1/O4.2/O4.3 salt-okunur | 4 manifest, 0 uyuşmazlık |
| O4.3'ün 5 satırı bağımsız gerekçe olmadan yeniden sınıflandırılmaz | her satır için iki taraflı sınır + temel matris verildi |
| Yeni Stage-5 simülasyonu / tarama / optimizasyon yok | yalnızca satır başına **tek** ön-kayıtlı iz; tarama yok |
| Sentetik testler yalnızca analitik katsayılarla | altı önceden bildirilmiş sistem |
