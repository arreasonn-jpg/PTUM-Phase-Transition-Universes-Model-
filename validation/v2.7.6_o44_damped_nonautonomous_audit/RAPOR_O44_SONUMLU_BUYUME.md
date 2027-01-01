# O4.4 — Sönümlü, Non-Otonom Büyüme ve Enerji Aktarımı Denetimi

**Araştırma sorusu.** PTUM'un mevcut denklemleriyle, Hubble sönümü ve zamana bağlı katsayılar dahil
edildiğinde, **hangi koşullarda gerçek sonlu zamanlı büyüme ve fiziksel enerji aktarımı mümkündür?**

**Başarı ölçütü.** Büyümeyi göstermek değil; (a) büyümenin **mümkün**, (b) büyümenin **bastırılmış**,
(c) **net enerji aktarımının var**, (d) mevcut araçlarla **karar verilemez** olduğunu birbirinden ayırmak.

| | |
|---|---|
| Paket | `validation/v2.7.6_o44_damped_nonautonomous_audit/` |
| Modül | `code/ptum_o44_damped.py` (tek dosya, `numpy`/`scipy`/`sympy`) |
| Çalışma süresi | ~247 s (tek komut, `exit 0`) |
| Yapıtlar | 11 dosya + manifest (`SHA256_MANIFEST_O44.json`) |
| Bağımsızlık | O4/O4.1/O4.2/O4.3 kodundan **hiçbir import yok**; yalnızca dondurulmuş ön-kayıt **değerleri** girdi |
| Değişmezler | Gate 5/6/9 `NOT MET`, Gate 8 `PARTIAL`, Stage-5 `CLOSED`, P01 `NOT STARTED`; PR #36 açık, PR #37 taslak |

**Kaynak doğrulaması.** O4, O4.1, O4.2, O4.3 paketlerinin dört sha256 manifesti ve P01 v1.0 ön-kaydı
(`e384e6f1…`) denetlendi: **0 uyuşmazlık** (`O44_IMMUTABILITY.json`). Kaynak denklemler
(`ptum_task1_simulation.py`, salt-okunur) yeniden okundu: ψ satırı `ψ̈+3Hψ̇+m_eff²ψ+λ_ψψ³=0`,
`m_eff² = m_ψ²(Φ²/Φ_c²−1)`, `H² = ρ_tot/3M_Pl²`, `Ḣ = −(Φ̇²+ψ̇²)/(2M_Pl²)`. **Kaynak çelişkisi
bulunmadı**; O4.3'te belgelenen `V_c`/`H` metin–kod uyuşmazlığı devralındı ve tekrar çözülmedi.

---

## 1. Yönetici özet — dört kategori

| Kategori | O4.4 sonucu |
|---|---|
| **(a) Büyüme mümkün** | 8 satırda **kesin alt sınır** gerekliliği aşıyor (`G_lower = 5.59 – 86.00` vs `req = 0.991 – 4.445`). Mekanizma: pencere içinde Φ sürtünmeyle enerjisini kaybeder, `H` 2–4 mertebe düşer, tachyon **etkin biçimde sönümsüz** kalır |
| **(b) Büyüme bastırılmış** | 1 satırda kesin üst sınır gerekliliğin altında (`G_upper = 1.06 < req = 12.50`); ayrıca 5 geometride pencere arka plan periyodundan kısa olduğu için tachyon **hiç açılmaz** (`G_exact = −1.16`, yani genlik azalır) |
| **(c) Net enerji aktarımı** | İniş fazında `Q = ½ṁ²ψ² < 0`: enerji ψ'den **dışarı**. Tam pencerede `ṁ²>0` kesri `0.45` → **seküler net aktarım yok**. Genlik büyümesi enerji aktarımı **değildir** |
| **(d) Karar verilemez** | Satır düzeyinde **0**. Ama üç yapısal karar-verilemezlik kaydedildi: (i) doğrusal teori waterfall sonrasını izleyemez (`G_nl = 1.96`), (ii) Ön-kayıtlı gereklilik yapısal olarak "hayır" diyemez (§7), (iii) ψ geri tepkisi ve bozunum kanalları denetlenmedi |

---

## 2. A denetimi — sönümün kaldırılması ve enerji evrimi

**Sonuç (kanıtlanmış).** `ψ = a^(−3/2)χ` dönüşümü denklemi sönümsüz osilatöre çevirir:

```
χ̈ + Ω²(t) χ = 0,    Ω² = m_eff² − (3/2)Ḣ − (9/4)H² = m_eff² + (3/4)(Φ̇²+ψ̇²)/M_Pl² − (9/4)H²
```

Üç terimin işaretleri **ayrı ayrı**: `m_eff²` Φ_c'de işaret değiştirir; `−(9/4)H²` **her zaman ≤ 0**;
`−(3/2)Ḣ` **her zaman ≥ 0**. İleri ve geri yön sembolik olarak `True`; iki analitik arka planda sayısal
uyum `1.45e−12` ve `9.95e−12`.

**Eşik.** Tachyonun sönümle nötralize edilmesi `m_ψ ≲ 1.5H` demektir (yavaş yuvarlanma sınırında).

**Enerji.** `dE_ψ/dt = −3Hψ̇² + ½ṁ²ψ²` (kuvartikle `−λ_ψψ³ψ̇`). `m_eff²<0` iken `E_ψ` **belirsizdir** ve
pencerenin **%91.9**'unda negatiftir; fiziksel enerji olarak kullanılamaz. Büyüme sınırları **pozitif
belirli** `W = κ₀²ψ² + ψ̇²` normuyla türetildi ve `W`'nin fiziksel enerji olmadığı açıkça yazıldı.

Ayrıntı: `SONUM_KALDIRMA_O44.md`, `ENERJI_EVRIMI_O44.md`.

## 3. B denetimi — rejimler ve yöntem seçimi

| Rejim | Koşul | PTUM'da |
|---|---|---|
| Tam periyodik → Floquet | `m²(t+T)=m²(t)` **ve** `H(t+T)=H(t)` | **imkânsız**: `Ḣ = −Φ̇²/(2M²) ≤ 0` ⇒ `H` kesin azalan |
| Yavaş değişen → adyabatik | `ε_adiab = max m_Φ/|Ω| ≪ 1` | 15 geometrinin **hiçbirinde** geçerli değil (`ε = 1.72 – 344`) |
| Genel non-otonom → log-norm + temel matris | geri kalan her durum | 6 geometri; 9 geometri alt-periyot (donmuş katsayı) |

Bir periyotta `lnH` değişimi salınım yapan satırlarda **1.16 – 1.61** (`H` %68–80 değişir) → periyodik
kabul edilemez. Hiçbir yerde **yerel Floquet üssü kampanya büyümesi olarak sunulmadı**.
Ayrıntı: `PERIYODIK_VE_NONAUTONOMOUS_O44.md`.

## 4. C denetimi — beş nicelik, beş soru

Temsili satır `(V₀, m_ψ, λ_ψ) = (1e63, 1e13, 0.01)`:

| Nicelik | Değer |
|---|---|
| genlik `ln|ψ(T)|/|ψ(0)|` (muhasebe, 6 e-kat) | **2.71** |
| durum normu (muhasebe) | **2.98** |
| sektör enerjisi oranı `E_ψ(T)/E_ψ(0)` | **−2427** (negatif) |
| genlik (tam pencere, temel matris) | **134.35** |
| durum normu (tam pencere) | **135.51** |
| `ψ̇` (tam pencere, `ψ̇₀` tohumu) | **105.15** |

`|ψ|` büyürken `E_ψ`'nin azaldığı aralık: **5185 / 6000**. `E_ψ` kimliği bağıl `1.01e−13` doğrulukla sağlandı.

**Büyümenin ayrıştırılması** (`G_both = 135.21`):

| Bileşen | Değer | Yorum |
|---|---|---|
| yalnız kütle modülasyonu (sabit `H`) | 118.10 | modülasyon üssü **azaltır** |
| yalnız `H` bozunumu (sabit `m²`) | 138.49 | `H`'nin düşmesi üssü **artırır** |
| ikisi birlikte | 135.21 | net etki |
| O4.2 kapısı (sabit `H`, en kötü `m²`) | 121.36 | karşılaştırma |

**Beş sorunun yanıtı:**

1. **Sönüm tek başına büyümeyi ne zaman bastırır?** `γ(H,|m²|)·T < req` olduğunda; aşırı sönüm limitinde
   `γ = |m²|/(3H)`, yani koşul `|m²| < 3H·req/T`. Sönüm `γ`'yi **hiçbir zaman sıfırlamaz** (sentetik S6).
2. **Zamana bağlı `m_eff²` sönüme rağmen net büyüme verebilir mi?** Evet, iki ayrı yolla: (i) `H`'nin kendisi
   pencere içinde düşer → sönüm **geçicidir**; (ii) `m²` işaret değiştirir → kararlı aralıklar `−3H/2`
   sönmesi, tachyonik aralıklar `+γ` üretir. Net büyüme tachyonik aralığın baskın olmasını gerektirir
   (ölçülen görev oranları `0 → 0.9998`).
3. **Periyodik pompalama ile negatif kütle kararsızlığı nasıl ayrılır?** Pompalamanın **eşiği** vardır:
   `1.5H > εω₀/4` ise üstel büyüme tamamen kaybolur (sentetik S3: oran 9 → `G = −55.8`; oran 36 → `−56.2`);
   negatif kütlenin eşiği yoktur (`γ>0` her sonlu `H` için). PTUM satırlarında tachyonik kanal baskındır
   (`m²<0` zamanın %99.6–99.98'i).
4. **Sonlu zamanlı büyüme için alt/üst sınırlar?** Üst: `G ≤ min_{κ₀}sabit ∫½(−3H+√(9H²+(κ₀−m²/κ₀)²))dt`
   (Grönwall, periyodiklik gerekmez). Alt: `Ω² ≤ −κ² < 0` aralığında `G ≥ κΔτ − 1.5∫H dt − ln2`
   (Sturm karşılaştırması). Sayısal: satırlarda `G_lower = 5.59–86.00 ≤ G_exact ≤ G_upper = 136.0–137.0`.
5. **Hangi ek koşullar büyümeyi gerçek enerji aktarımı yapar?** İki koşul: (a) `ṁ² ≠ 0` (yoksa `Q ≡ 0`),
   (b) `∫Q dt > 3∫Hψ̇²dt`. Ölçüm: muhasebe penceresinde `∫Q/∫3Hψ̇² = −0.394` → **koşul sağlanmıyor**.

Ayrıntı: `ENERJI_EVRIMI_O44.md`, `O44_ENERGY.json`.

## 5. D denetimi — açık satırlar

21 satır denetlendi (5 birincil geometri × 3 `λ_ψ` + 2 tamamlayıcı geometri × 3 `λ_ψ`):

| Karar | Sayı |
|---|---|
| `RESOLVED_GROWTH` | **8** |
| `RESOLVED_NO_GROWTH` | **1** |
| `CONDITIONALLY_RESOLVED` | **0** |
| `UNRESOLVED` | **0** |
| `INVALID_BACKGROUND` | **12** |

Ayrıntı ve satır satır gerekçe: `UNRESOLVED_SATIRLAR_O44.md`.

## 6. E denetimi — sentetik kontroller

Altı önceden bildirilmiş sistem; hiçbiri PTUM fiziği değil. Kapalı form doğrulaması `1.2e−15 – 2.5e−15`;
Mathieu birinci mertebe `%0.16`; quench tam (`0` hata); log-norm sınırı **hiç ihlal edilmedi**; adyabatik
kestirimin geçerlilik eşiği `ε ~ 1` olarak ölçüldü. Ayrıntı: `SENTETIK_KONTROLLER_O44.md`.

---

# Zorunlu kapanış bölümleri

## Tamamlananlar

1. `ψ = a^(−3/2)χ` dönüşümü sembolik olarak iki yönde kanıtlandı; `Ω²`'nin üç teriminin işareti ayrı ayrı
   gösterildi (`MATHEMATICALLY_PROVEN`).
2. `dE_ψ/dt` türetildi (kuvartik dahil), `E_ψ`'nin belirsizliği kanıtlandı ve negatiflik oranı ölçüldü
   (%91.9).
3. Pozitif belirli `W` normu tanımlandı; **keyfî `H(t)`, `m²(t)` için geçerli** log-norm (Grönwall) üst
   sınırı kanıtlandı ve `κ₀` optimizasyonunun tam olarak `γ(H,|m²|)`'yi verdiği gösterildi.
4. Sturm karşılaştırması ile **kesin alt sınır** türetildi ve varsayımları (hizalanmış tohum, tek negatif
   aralık, %1 `κ_min` payı) kaydedildi.
5. Wronskian karşılıklılığı (`∝ a^(−3)`) kanıtlandı: ikinci büyüyen mod yok.
6. Beş nicelik (genlik, `ψ̇`, durum normu, sektör enerjisi, net aktarım) ayrı ayrı hesaplandı ve
   birbirinden ayrıştığı sayılarla gösterildi; enerji kimliği `1e−13` bağıl doğrulukla sınandı.
7. `Q = ½ṁ²ψ²` bağımsız olarak yeniden türetildi (işaret sözleşmesi dahil); `Q`'nun işaretinin tamamen
   arka plana ait olduğu (`sign Q = sign ṁ²`) kanıtlandı.
8. PTUM arka planının tam periyodik olamayacağı kanıtlandı → Floquet dışlandı; adyabatik parametre
   15 geometri için ölçüldü (`1.72 – 344`) → adyabatik okuma dışlandı.
9. 21 satır iki taraflı kesin sınırlar ve temel matris ile karara bağlandı: 8 büyüme, 1 bastırılmış,
   12 geçersiz, 0 kararsız.
10. 15 geometrinin tamamı için bağlam tablosu üretildi (`CONTEXT_ONLY`).
11. Altı sentetik kontrolle yöntemler doğrulandı; sınır ihlali yok.
12. Dondurulmuş paketlerin ve P01 v1.0'ın dokunulmazlığı sha256 düzeyinde doğrulandı; değişmezlik
    (zaman ölçekleme, `κ₀` ızgara yakınsaması, tohum bağımsızlığı, gerekliliğin `λ_ψ` monotonluğu) sınandı.
13. 16 iddia altı etiketle kaydedildi; hiçbiri `RETRACTED` almadı.

## Kalanlar

1. **8 `CONTEXT_ONLY` geometri** için temel matris hesaplanmadı (yalnızca sınırlar var:
   `(1e55,1e11)`, `(1e55,1e13)`, `(1e58,1e11)`, `(1e58,1e13)`, `(1e61,1e13)`, `(1e61,1e15)`, `(1e63,1e15)`,
   `(1e64,1e15)`). Bunların bir kısmı `G_lower` ile `req` arasında kalıyor (`(1e58,1e11)`: `0.63` vs `5.60`;
   `(1e61,1e13)`: `0.02` vs `6.75`).
2. **ψ geri tepkisi** (`U_int` ve `ρ_ψ`'nin `H`'ye katkısı) denetlenmedi; satır kararları buna koşullu.
3. **Doğrusal olmayan (kuvartik) evrim** waterfall sonrası hiç çözülmedi.
4. `E1`/`E2` iddiaları (`UNRESOLVED`) çözülmedi.
5. `T_c` muhasebe penceresi (tam pencerenin %4.9'u) dışında enerji muhasebesi yapılmadı — sayısal taşma
   nedeniyle; alternatif (log-ağırlıklı integral) uygulanmadı.
6. Riccati yolu kullanılmadı (salınımda kutup); gerekçe kayıtlı ama alternatif bir kutupsuz formülasyon
   denenmedi.

## O4.3'e göre düzeltilen sonuçlar

| # | O4.3'teki durum | O4.4 sonucu | Dayanak |
|---|---|---|---|
| 1 | Beş sönüm-baskın geometri "çözülmemiş" | Beş geometrinin **8 geçerli satırı** `RESOLVED_GROWTH`, 7'si `INVALID_BACKGROUND` | `O44-11`, `UNRESOLVED_SATIRLAR_O44.md` |
| 2 | `G_upper` sabit `H = H_pot` ile | Zamanla değişen `H` ile kesin hesap: `41.52 → 136.33` (G1), `4.54 → 136.18` (G2), `1.44 → 136.15` (G4) | `O44-12` |
| 3 | Global `duty = 0.91` çarpanı (ilk çevrimden) | Pencere ortalaması `0.9995 – 0.9998`: genlik `Φ_c`'nin altına düştüğü için tachyon **sürekli** açık. `duty` çarpanı terkedildi; noktasal `γ(t)` kullanıldı | `O44_ROWS.json`, sentetik S5 |
| 4 | "Tachyon her zaman açık" varsayımı (C6, geri çekilmiş) | Doğrulandı: alt-periyot pencerelerde görev oranı **0**, tachyon hiç açılmaz (`G_exact = −1.16`) | `O44_ROWS.json` |
| 5 | Gereklilik `req = ln(ψ₀/floor)` "anlamlılık" ölçütü | Yapısal olarak **"hayır" diyemez**: `m_ψT = 141.78` vs `req ≤ 18.26` → 38 geçerli satırın **hiçbirinde** `insufficient` yok | `criterion_assessment` |
| 6 | Waterfall eşiği tanımsız | `G_nl = ln(ψ_min/ψ₀) = 1.96` tanımlandı — **fiziksel**, pencere sözleşmesinden bağımsız | `O44-14` |
| 7 | `E_ψ` "sektör enerjisi" olarak raporlanıyordu | `E_ψ` belirsiz ilan edildi (%91.9 negatif); büyüme sınırları pozitif belirli `W` ile türetildi | `O44-4` |
| 8 | Adyabatik/Mathieu okuması | `ε_adiab = 1.72–344` → **geçersiz**; Mathieu `A`, `q` yalnızca yerel kestirim olarak anlamlı | `O44-9`, `PERIYODIK_…§3` |

**Geriye dönük dokunulmadı:** O4.2/O4.3 dosyaları, sayıları, etiketleri değiştirilmedi; yukarıdakiler
**O4.4'ün kendi** sonuçlarıdır ve ayrı pakette durur.

## Çözülen unresolved satırlar

| Geometri | `λ_ψ` | Karar | Kesin alt sınır | Gereklilik |
|---|---|---|---|---|
| `(1e61, 1e11)` | 0.01 | `RESOLVED_GROWTH` | 86.00 | 2.142 |
| `(1e61, 1e11)` | 0.1 | `RESOLVED_GROWTH` | 86.00 | 0.991 |
| `(1e63, 1e13)` | 0.01 / 0.1 / 1 | `RESOLVED_GROWTH` | 5.59 | 4.445 / 3.293 / 2.142 |
| `(1e64, 1e13)` | 0.01 / 0.1 / 1 | `RESOLVED_GROWTH` | 61.88 | 3.293 / 2.142 / 0.991 |
| `(1e58, 1e15)` | 1 | `RESOLVED_NO_GROWTH` | — (üst sınır 1.06) | 12.504 |

## Hâlâ unresolved satırlar

| Öğe | Neden |
|---|---|
| `E1` — "Φ_c, tek-alan yörüngesinin `ε_H = 1` uç noktasıdır" | Tanım gereği `ε_H(Φ_c) = 1` olması ispatlanmadı; O4.3 ölçümü `ε_H(Φ_c) = 2.017` (kod) / `2.036` (metin). O4.4 bu ölçümü yeniden üretmedi, yalnızca pencerenin %61'inde `ε_H > 1` olduğunu ölçtü (`eps_H_above_1_fraction`) |
| `E2` — "ön-kayıt metni ile kod aynı `V_eff`'i kullanır" | Matematiksel değil belgesel bir sözleşme sorunu; O4.4 kod sözleşmesini kullanır ve farkı kaydeder |
| 8 `CONTEXT_ONLY` geometri | Temel matris hesaplanmadı (Kalanlar #1) |
| Satır kararlarının ψ geri tepkisine koşullu olması | `O44-11` etiketi `CONDITIONALLY_SUPPORTED` |

**Hiçbir satır `UNRESOLVED` etiketi almadı**; yukarıdaki "hâlâ açık" öğeler satır değil, ifade/model
düzeyindedir.

## Geçersiz arka planlar

İki ayrı geçersizlik koşulu tanımlandı ve ayrı ayrı raporlandı:

| Koşul | İfade | Etkilenen satır | Sayı |
|---|---|---|---|
| `seed_below_quantum_floor` | `ψ₀ < H_pot/(2π)` — klasik tohum normalizasyonu geçersiz | G1-`λ=1`, G2×3, G4×3 | 7 |
| `waterfall_energy_exceeds_phi_sector` | `|V_min| ≥ ρ_Φ` — waterfall enerjisi Φ sektörünü aşar, tek-alan arka planı sonucu taşıyamaz | S1×3, S2-`λ=0.01,0.1` | 5 |

**Toplam 12 satır** `INVALID_BACKGROUND`. Ayrıca alt-periyot pencerelerde (5 geometri) arka plan geçerli
ama **tachyon pencere içinde hiç açılmıyor** — bu geçersizlik değil, pencere tasarımı sorunudur ve
§"Açık problemler"e taşındı.

## Fiziksel enerji aktarımına ilişkin sonuç

1. `Q = ½ṁ²ψ²` **tek** sektörler-arası kanaldır; `Q>0` ψ'ye giriş demektir (işaret sözleşmesi kayıtlı).
2. İniş fazında `ṁ² < 0` ⇒ `Q < 0` ⇒ enerji ψ'den **Φ sektörüne** akar; genlik bu sırada büyür
   (tachyonik kütle kazancı, aktarım değil).
3. Tam pencere boyunca `ṁ²>0` kesri `0.45` (temsili satır) → işaret dönüşümlü, **seküler net aktarım yok**.
4. Muhasebe penceresinde `∫Q dt / (3∫Hψ̇²dt) = −0.394` → aktarım terimi sönüm kaybını **karşılamıyor**;
   `∫Q > 3∫Hψ̇²` koşulu **sağlanmıyor**.
5. Dolayısıyla: **PTUM'un bu satırlarında genlik büyümesi fiziksel enerji aktarımı değildir.** Büyüme,
   zamana bağlı kütlenin (tachyonik fazın) ürettiği doğrusal kararsızlıktır; enerji bilançosu sönüm
   tarafından yönetilir.
6. `E_ψ` negatif olduğu için "ψ sektörünün enerjisi arttı" ifadesi bu rejimde **tanımsızdır**.

## Matematiksel sınırlar

1. **Doğrusal teori waterfall'u çözemez.** Geçerlilik tavanı `|ψ| < √(|m²|/λ_ψ) = |ψ_min|` waterfall
   minimumunun ta kendisidir; üstelik bu tavan yalnızca `G_nl = 1.96` e-kat uzaktadır. `G = 136` gibi bir üs
   "136 e-kat büyüme" demek **değildir**; yalnızca "minimuma ulaşılır" demektir.
2. **Log-norm sınırı sabit norm gerektirir.** `κ₀ = κ₀(t)` seçilirse noktasal `∫γ` kestirim olur; teorem
   olmaz. Bu yüzden `G_adiabatic_opt` ayrı alanda ve **kestirim** olarak etiketlidir.
3. **Kararlı dalda sınır zayıftır.** `m²>0` için `inf μ = 0`; spektral sönme `−3H/2 ± √(9H²/4−m²)` daha
   hızlıdır ama sistem non-normal olduğu için tek sabit norm bunu yakalayamaz.
4. **Modülasyon sınırı gevşetir.** `m²` güçlü modüle olduğunda tek `κ₀` yetersizdir (ör. `(1e55,1e15)`:
   sınır `1.06`, gerçek `−1.16`).
5. **Alt sınır tek aralık içindir.** Aralıklar birleştirilirse kesinlik kaybolur; birleşik değer
   `CONDITIONALLY_SUPPORTED` olarak ayrı tutuldu.
6. **Ön-kayıtlı gereklilik yapısal olarak tek yönlüdür.** `T = 20/μ_scale` ⇒ `m_ψT = 141.78` sabit,
   `req ≤ 18.26` ⇒ "hayır" dalı erişilemez. Bu bir matematiksel sınırdır, hesap hatası değildir.

## Açık problemler

1. ψ geri tepkisi: `U_int = ½m_ψ²Φ²ψ²/Φ_c²` ve `ρ_ψ`'nin `H`'ye katkısı; `|V_min|/ρ_Φ` oranı geçerlilik
   sınırına yaklaşan satırlarda (S2-`λ=1`: `0.514`) karar değişebilir.
2. Kuvantik evrim: `λ_ψψ³` ile waterfall sonrası dinamiği ve `ψ`'nin `ψ_min` çevresindeki salınımı.
3. Pencere tasarımı: `T`, arka plan periyoduna göre mi tanımlanmalı? Alt-periyot pencerelerde kararlar
   anlamsızlaşıyor (5 geometri).
4. Gereklilik tanımı: "anlamlılık" yerine fiziksel gözlenebilir (waterfall tamamlanması, `|ψ_min|`'ye
   ulaşma süresi) kullanılmalı.
5. Bozunum kanalları (`ψ → ...`) hiç modellenmedi; enerji bilançosu bu yüzden kapalı değil.
6. `E1`/`E2` sözleşme sorunları.
7. Tam-pencere enerji muhasebesi için sayısal olarak kararlı bir formülasyon (log-ağırlıklı integral veya
   Riccati-benzeri kutupsuz değişken).

## Sonraki araştırma adımı

**Öneri: O4.5 — "Waterfall tamamlanmasının fiziksel ölçütü ve pencere sözleşmesi".** Gerekçe: O4.4'ün
sonuçlarının zayıf halkası büyüme üssü değil, **ölçüt ve pencere tanımı**dır. Somut adımlar:

1. Gerekliliği `G_nl = ln(ψ_min/ψ₀)` ve waterfall tamamlanma süresi `t_sat ≈ G_nl/γ` olarak yeniden tanımla;
   ön-kayıt v1.1 **açılmadan** yalnızca analitik olarak belgele.
2. Pencereyi `T = max(20/μ_scale, N·periyot)` olarak iki rejimde raporla (`N = 3, 10`) ve kararların
   pencereye duyarlılığını ölç.
3. Tek-alan arka planına ψ geri tepkisini ekle (ortalama alan, homojen) ve `|V_min|/ρ_Φ ≈ 0.5` satırında
   kararın değişip değişmediğini sına.
4. Kuvantik terimle `ψ_min` çevresindeki salınımın enerji bilançosunu kapat.

**Bu adım P01 değildir**; P01 başlatılmamıştır ve ön-kayıt v1.0 değişmemiştir.

## Mühendislik olgunluğu

**Seviye: yüksek (ölçülebilir, tekrarlanabilir).**

| Ölçüt | Durum |
|---|---|
| Tek komutla tekrar üretim | `python code/ptum_o44_damped.py` → ~247 s, `exit 0` |
| Determinizm | sabit tohum yok, rastgelelik yok; `H`/`m²` ön-kayıtlı BK'dan deterministik |
| Yapıt bütünlüğü | 11 dosya `SHA256_MANIFEST_O44.json`; kendi kendini yeniden üretir |
| Girdi dondurma | 4 paket manifesti + P01 v1.0 sha256 → 0 uyuşmazlık |
| Bağımsızlık | O4.x importları yok (test ile denetlenir) |
| Değişmezlik testleri | zaman ölçekleme `1.6e−16`, `κ₀` ızgarası analitik optimuma üstten yakınsıyor, tohum bağımsızlığı, `λ_ψ` monotonluğu |
| İki bağımsız sayısal yol | temel matris (`DOP853`) vs `expm` çarpımı — 21/21 satırda uyum |
| Hata yönetimi | sembolik özdeşlik, sınır ihlali, manifest kayması → `exit 1` |

**Eksikler:** tam-pencere enerji muhasebesi yok; 8 geometri `CONTEXT_ONLY`; modül süresi ~4 dk (CI için
kabul edilebilir ama hızlı geri bildirim için uzun).

## Bilimsel doğrulama olgunluğu

**Seviye: düşük–orta (yalnızca matematiksel iç doğrulama; fiziksel doğrulama yok).**

| Ölçüt | Durum |
|---|---|
| Matematiksel kanıt | 9 `MATHEMATICALLY_PROVEN` ifade (dönüşüm, enerji kimliği, sınırlar, Wronskian) |
| Analitik türetme | 2 `ANALYTICALLY_DERIVED` (periyodikliğin imkânsızlığı, doğrusal tavan = waterfall eşiği) |
| Sayısal yeniden üretim | 3 `NUMERICALLY_REPRODUCED` (kapı–kesin farkı, aktarım işareti, sentetik doğrulama) |
| Bağımsız veri | **yok**: hiçbir gözlem, deney veya literatür karşılaştırması kullanılmadı |
| Model varsayımları | tek-alan FRW, homojen, bozunum yok, ψ geri tepkisi yok → sonuçlar bunlara **koşullu** |
| Gate durumu | Gate 5 `NOT MET`, Gate 6 `NOT MET`, Gate 8 `PARTIAL`, Gate 9 `NOT MET`; Stage-5 `CLOSED` |
| P01 | `NOT STARTED`; ön-kayıtlı eşikler değişmedi |

**Yorum.** O4.4 matematiksel olarak sağlam ve tekrarlanabilir, fakat **fiziksel olarak doğrulanmamıştır**:
sonuçlar PTUM'un kendi denklemlerinin doğrusal analizine aittir; geri tepki, kuvantik evrim ve bozunum
kanalları yoktur. Mühendislik olgunluğu ile bilimsel doğrulama olgunluğu **tek bir yüzdeye indirgenmemiştir**;
ikisi ayrı ve farklı seviyelerdedir.
