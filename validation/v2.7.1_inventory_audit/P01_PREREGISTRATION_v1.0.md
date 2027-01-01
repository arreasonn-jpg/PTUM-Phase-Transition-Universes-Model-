# P01 ÖN-KAYIT BELGESİ v1.0 — Quartic Baskınlık Hacim Taraması

**Durum:** `DESIGNED_NOT_RUN` · **Kampanya başlatılmadı** · **Hiçbir sonuç üretilmedi**
**Eşik bloğu SHA-256:** `fd233d2befde5952…` (tam değer: `P01_PREREGISTRATION_v1.0.json` →
`threshold_block_sha256`)
**Makine-okunur:** `P01_PREREGISTRATION_v1.0.json`, `P01_PARAMETERS_AND_ACCEPTANCE_SCHEMA.json`
**Kaynak veri (üretilecek):** `validation/v2.8_p01_quartic_volume_scan/`

> Bu belge bir **tasarımdır**. Tamamlanmış olması, P01'in bilimsel olarak doğrulandığı anlamına gelmez.
> Hiçbir eşik, hiçbir sonuç görüldükten sonra seçilmedi; dayanağı olmayan eşik `UNRESOLVED` yazıldı.

---

## 0. Araştırma sorusu, hipotez ve yanlışlayıcılar

**Soru.** PTUM deşarjı, waterfall alanı **tam klasik değişmez noktadan** (ψ = 0, ψ̇ = 0) başladığında —
yani elle tohum verilmeden — ilan edilen parametre hacminin bir yerinde **quartic baskınlığa** ulaşıyor mu?

**H1.** Öyle bir bölge vardır: `-(α m_ψ²/E_th²) Φ² ψ²` kuplaj terimi eşik geçişi sırasında yeterli enerjiyi
pompalar ve ψ'nin anlık minimuma göre *uyarılma* enerjisi quartic-baskın hale gelir
(`q > 2`, `|w_exc − 1/3| < 0.05`, `|R_vir − 1| < 0.10`), sıfır tohumla.

**H0 (yapısal no-go).** `ptum_gate7_nogo_audit.py`'nin kaydettiği sonuç geçerlidir: sıfır tohumdan alan
çift-kuyu minimumlarına yerleşir, `Q → 1/2`, `w_exc ∈ [−2/3, 0]`, ve ilan edilen hacmin hiçbir noktasında
quartic bölge yoktur.

**Neyin sınandığı.** Quartic-baskın bir bölgenin **varlığı** ve kuplajın **gerçekten teslim ettiği enerji**.
Ne quartic akışkanın iyi bir karanlık sektör olduğu, ne lattice/defekt dinamiği.

**Yanlışlayıcılar.**
1. Sıfır tohumlu tek bir ızgara noktası üç kriteri de iki bağımsız integratörde ve iki merdivende
   sağlarsa → H0 o noktada **yanlışlanır**.
2. Tüm ızgara boş **ve** analitik pompa sınırı her hücrede eşiğin altında → H1 **yanlışlanır**.
3. Izgara boş ama sınır yok → **NOT_FOUND**. Bu, H1'in yanlışlanması **değildir**.

**Kuramadığı şeyler.** Homojen olmayan dinamik, defekt ağı, duvar yok olması (P04); relic bolluğu (P09);
bölgenin kuantum çekici olduğu (P05).

---

## 1. Teorik model ve potansiyel

```
V(Φ,ψ) = V₀ (1 − exp(−λ_φ Φ²/(2 M_Pl²))) − ½ m_ψ² ψ² + ¼ λ_ψ ψ⁴ + ½ (α m_ψ²/E_th²) Φ² ψ²
m_eff²(Φ) = m_ψ² (α Φ²/E_th² − 1),      Φ_c = E_th/√α
Φ̈ + 3HΦ̇ + ∂V/∂Φ = 0,      ψ̈ + 3Hψ̇ + ∂V/∂ψ = 0
H² = (ρ_Φ + ρ_ψ + ρ_rad)/(3M_Pl²),      ρ_ψ negatif kırılma-minimumunu açıkça içerir
```

Model, konvansiyon ve eşik **mevcut koddan** alınır (`ptum_task1_simulation.PTUMParameters`,
`ptum_inflation_background`); tarama için **hiçbir terim eklenmez**. Bias (Z₂ kırılması) bu taramada
**açık değildir**: P03/P04'e aittir ve hacim iddiasını ilan edilmiş bir parametreye koşullu hale getirirdi.

## 2. Alan ve metrik konvansiyonları

- Metrik `(−+++)`, uzaysal düz FRW; iki gerçek skaler alan (ψ gerçek Z₂ skaleri — karar D1.1).
- Kanonik kinetik terimler; `V₄ = +¼λ_ψψ⁴`; `m_eff²` eşiğin üstünde pozitif.
- **Enerji ayrımı:** `ρ_exc = K + G + V_exc`, `V_exc` **anlık** kırılma-minimumuna göre. Ham `w = p/|ρ|`
  **kullanılmaz**: `ptum_gate7_nogo_audit.py` sabit kırılma-fazı vakumunun `w_raw ≈ +1` görüneceğini
  gösteriyor. Bu, taramanın en kritik tanım kararıdır ve burada dondurulmuştur.
- `M_Pl = 2.435e18 GeV` (indirgenmiş), `ptum_task1_simulation.M_PL` ile aynı.

## 3. Boyutsal analiz ve birim sistemi

Enerji GeV; zaman içte GeV⁻¹, raporlamada **μ⁻¹**. Dinamik, tüm boyutlu niceliklerin ortak ölçeklenmesi
altında değişmez; bu yüzden tarama boyutsuz formda yapılır
(`ptum_task1_simulation.dimensionless_state_scale_metadata`).

Boyutsuz gruplar: `H(thresh)/μ` (sönüm oranı — Task-1 matrisinde rejim değişimi burada), `V₀^{1/4}/E_th`
(plato–eşik hiyerarşisi), `m_ψ/E_th` (tachyonik bandın darlığı), `λ_ψ`, `λ_φ = 0.02` (sabit).

**Neden önemli:** önceki kanıtlar sabit `(V₀, m_ψ)` noktalarında alıntılanıyor. Bir **hacim** iddiası
ancak boyutsuz gruplarla anlamlıdır; aksi halde koşum listesi olur.

## 4. Sabit ve taranacak parametreler

**Sabit:** `λ_φ = 0.02`, `E_th = 1e16 GeV`, `Φ_c = 0.9862280831209068 M_Pl` (tek-alan ε_H=1 uç noktası),
`α = (E_th/Φ_c)²`.

**Taranan:**

| Parametre | Aralık | Örnekleme | Gerekçe |
|---|---|---|---|
| `V₀ [GeV⁴]` | 1e55 – 1e64 | 5 log nokta: 1e55, 1e58, 1e61, 1e63, 1e64 | 1e58 ve 1e64 Task-1 matrisinin ayırdığı iki rejimi (H≪μ / H~μ) kapsar; 1e63 yayımlanan kritik değere yakın |
| `λ_ψ` | 0.01 – 1.0 | 3 log nokta: 0.01, 0.1, 1.0 | 0.1 benchmark; bir dekad iki yanı quartic penceresinin potansiyelin şekline mi benchmark'a mı ait olduğunu sınar |
| `m_ψ [GeV]` | 1e11 – 1e15 | 3 log nokta: 1e11, 1e13, 1e15 | 1e13 benchmark; uçlar tachyonik kütleyi kaydırırken `m_ψ/E_th`'yi en azından nominal EFT içinde tutar |
| `φ_offset` | 0.01, 0.1 | mevcut taramanın iki değeri | yeni ızgara yayımlanan satırları **içerir** ve karşılaştırılabilir |

## 5. Parametre aralıkları ve örnekleme yöntemi

- Örnekleme **log-düzgün**, adaptif değil. v1.0'da adaptif örnekleme yok: bu, örnekleme yanlılığı
  getirmez, bedeli kaba kapsamdır (ve raporda böyle yazılır).
- Birincil kol: **sıfır tohum** (ψ = 0, ψ̇ = 0), `φ_offset ∈ {0.01, 0.1}`.
- Kontrol kolu: yayımlanan 5×5 tohum ızgarası (`ψ/ψ₀, ψ̇/(μψ₀) ∈ {0, 0.5, 1, 2, 5}`), **birebir**.
- Rastgele sayı **hiç kullanılmaz**: homojen problem deterministiktir; kontrol kolu sayılmış, örneklenmemiştir.

## 6. Hacim ve ızgara boyutları

- **Uzaysal hacim: yok.** Problem homojendir; kutu, lattice, sonlu-hacim sistematisi **yoktur**. Uzaysal
  yakınsama iddiası P04'e aittir.
- **Parametre hacmi:** yukarıdaki 3 boyutlu `(log V₀, log λ_ψ, log m_ψ)` kutusu × `φ_offset` × tohum kolu.
- **Zaman ızgarası:** `t ∈ [0, 20] μ⁻¹`, **4001** çıktı noktası (yayımlanan taramayla aynı; satırlar
  karşılaştırılabilir olsun diye). Merdiven: 1001 / 2001 / 4001 / 8001 / 16001.
- **Satır sayısı:** birincil 5×3×3×2×1 = **90**; kontrol 2×1×1×2×25 = **100**; toplam **190**.
  Kontrol kolunun yayımlanan ızgarayla özdeş olması, bir sınıflandırma değişimini "keşif" değil
  **regresyon** olarak yakalatmak içindir.

## 7. Başlangıç koşulları ve tohum politikası

- `Φ, Φ̇` entegre edilmiş enflasyon yörüngesi üzerinden `Φ = (1+φ_offset)Φ_c` noktasından
  (`state_at_field_value`), `ptum_task1_scan` ile aynı.
- Birincil kolda `ψ = 0, ψ̇ = 0` — **hipotezin kendisi budur**.
- Kontrol kolu: yayımlanan 5×5 ızgara.
- Gelecekte stokastik bir uzantı olursa RNG, tohum ve çekiliş sayısı kaydedilmek zorundadır (v1.0'da yok).

## 8. Çözücü, toleranslar, durdurma koşulları, başarısızlık politikası

- `scipy.integrate.solve_ivp`, **DOP853** birincil, **Radau** bağımsız ikinci yol.
- `rtol = 1e-9`, `atol = 1e-12` (mevcut taramanın varsayılanları, boyutsuz durum ölçeklemesiyle).
  Quartic satırlar için tolerans merdiveni 1e-10 / 1e-11: sınıflandırma toleransla değişmemeli.
- Durdurma: `t_end = 20 μ⁻¹`; erken durma yalnızca son 10 çevrimde `|Δw_exc| < 1e-6` **ve** sınıflandırma
  zaten kesinleşmişse, ve her satırda kayıtla.
- **Başarısızlık:** iş sayacı tükenmesi / sonsuz-olmayan durum / Hamiltonian kısıtının ilan edilen sınırı
  aşması → satır **UNDECIDED**, asla FAILED değil, asla düşürülmez. Bir kez Radau ile yeniden denenir;
  iki deneme de arşivlenir. Farklı integratörler farklı sınıflandırırsa satır **UNDECIDED** (çoğunluk
  oylaması yok). Birincil kolun %10'undan fazlası UNDECIDED ise kampanya **INCONCLUSIVE** raporlanır.

## 9. Birincil ve ikincil gözlenebilirler

**Birincil (üçü birlikte, her biri tek başına yetersiz):**

| Gözlenebilir | Tanım |
|---|---|
| `q` | `⟨V₄⟩/⟨|V₂|⟩`, anlık minimuma göre çevrim ortalaması |
| `w_exc` | `p_exc/ρ_exc`, son 10 çevrim ortalaması |
| `R_vir` | `⟨ψ̇²⟩/(4⟨U_exc⟩)` |

**İkincil:** pompa integrali `W_pump = −∫(αm_ψ²/E_th²)Φ²ψψ̇ dτ`, adyabatik değişmez `J = E_exc/ω(t)`,
sıfır geçişi sayısı, `H/μ`, enerji artığı `|ρ_tot(t)/ρ_tot(0) − 1|`.

**Her gözlenebilir şunlarla birlikte raporlanır:** satır kimliği, sınıflandırıcı sürümü, merdiven seviyesi.

## 10. Önceden belirlenmiş kabul ve ret eşikleri

| # | Eşik | Kural | Durum | Gerekçe |
|---|---|---|---|---|
| T1 | quartic enerji baskınlığı | `q > 2.0` | PRE_EXISTING_CODE | `<V₄> > 2<|V₂|>` zorunlu enerji-baskınlık sınırı; `ptum_gate7_nogo_audit.py` ve kabul matrisi **aynı** eşiği kullanıyor |
| T2 | radyasyon-benzeri durum denklemi | `|w_exc − 1/3| < 0.05` | PRE_EXISTING_CODE | mevcut sınıflandırıcının bandı. Sayısal gerekçe: ≥10 çevrim ve O(1e-9) toleransla çevrim ortalamasının örnekleme hatası ~1e-3; 0.05 bu tabanın ~50 katı, yani toleransla sınırlı olamaz |
| T3 | virial eşbölüşüm | `|R_vir − 1| < 0.10` | ANALYTIC_DERIVED | saf quartic osilatörde `⟨ψ̇²⟩ = 4⟨U⟩` ⇒ oran tam 1; %10, sonlu çevrim penceresi ve `2|V₂|` düzeyindeki kuadratik katkı için ilan edilmiş tolerans |
| T4 | tolerans kararlılığı | sınıflandırma rtol 1e-10 ile 1e-11 arasında değişmemeli | NUMERICAL_RESOLUTION | toleransa bağlı sınıflandırma, fiziğin değil çözücünün özelliğidir |
| T5 | ızgara kararlılığı | sınıflandırma 1001…16001 merdiveninde değişmemeli | NUMERICAL_RESOLUTION | çevrim ortalaması çıktı örneklerinden hesaplanır; merdiven bu hatayı sınırlar |
| T6 | pompa sınırı ↔ eşik | analitik üst sınır, aynı noktada `q = 2` için gereken enerjiyle karşılaştırılır | **UNRESOLVED** | zamanla değişen `m_eff²(Φ(t))` için kapalı-form sınır **henüz yok**. Sınır türetilene kadar boş ızgara sonucu **FALSIFIED değil NOT_FOUND** |
| T7 | karar kuralı | H1 SUPPORTED ⇔ en az bir sıfır-tohumlu nokta üç kriteri iki integratörde ve iki merdivende sağlar; aksi halde NOT_FOUND / FALSIFIED (T6'ya göre) | DESIGN_DECISION | hipotez varoluşsaldır ("bir bölge vardır"); en zayıf varoluş testi tek temiz noktadır. Hacim oranı daha güçlü bir iddia olurdu ve **bilinçli olarak yapılmıyor** |

**Hiçbir eşik sonuç görüldükten sonra seçilmedi.** T1 ve T2 zaten kodda ve kabul matrisinde olan
eşiklerdir (kaynak satırları belgede); T3 analitik özdeşlikten türetildi; T6 gerekçelendirilemediği için
`UNRESOLVED` yazıldı — keyfî bir sayı konmadı.

## 11. Pozitif ve negatif kontroller

| # | Kontrol | Beklenen | Neden |
|---|---|---|---|
| C1 | yayımlanan düşük-ölçek underdamped **tohumlu** satır (V₀=1e58, ψ=ψ₀, ψ̇=5μψ₀) | `q > 2`, `|w_exc−1/3| < 0.05` | yeni hat, zaten var olan bir sınıflandırmayı üretemiyorsa hat yanlıştır ve hiçbir boş sonuç kabul edilemez |
| C2 | baseline V₀=1e64, sıfır tohum | quartic değil; `w_exc → −1` | Task-1 matrisinin çözdüğü overdamped durum |
| C3 | **kuplaj kapatılmış** (α→0, Φ_c sabit) | `W_pump = 0` (yuvarlama düzeyinde) ve quartic nokta yok | pompayı izole eder: pompasız hipotez çökmezse sınıflandırıcı başka bir şey ölçüyor |
| C4 | H = 0, sabit Φ: kesin quartic çift-kuyu osilatörü | `w_exc = 1/3`, `R_vir = 1` (integratör duyarlılığında) | cevabın bilindiği analitik limit; **gözlenebilirleri** sınar |
| C5 | gate-7 no-go konfigürasyonu | `Q → 0.5`, `w_exc ∈ [−2/3, 0]` | no-go'yu çürütecek hattın kendisi no-go'yu üretmelidir |

## 12. Sonlu hacim ve sonlu çözünürlük sistematikleri

| Kaynak | Nasıl sınırlanıyor |
|---|---|
| Çıktı ızgarası | 1001…16001 merdiveni (tüm quartic satırlarda) |
| Çözücü toleransı | rtol 1e-10 / 1e-11 merdiveni |
| Çevrim penceresi | son 5 / 10 / 20 çevrim üzerinden yeniden hesap; sınıflandırma değişmemeli |
| Eşiğe göre başlangıç zamanı | yayımlanan taramayla aynı kurulum; geçiş zamanı satır başına raporlanır; `t_end`'e %1'den yakın geçişler **UNRESOLVED** işaretlenir |
| `Φ_c` belirsizliği | ε_H=1 uç noktası ilan edilen değer; 3 noktalı varyasyonla yayılım sonuçla birlikte raporlanır |
| Örnekleme yanlılığı | adaptif örnekleme yok; bedeli kaba kapsam, kaydı raporda |
| Sınıflandırıcı duyarlılığı | eşikler hash ile donuk; her quartic satırın her eşiğe **uzaklığı** raporlanır (eşiğe yakın satır gizlenmez) |
| **Sonlu hacim** | **yok** — homojen problem; uzaysal yakınsama iddiası yok |

## 13. Bağımsız sayısal doğrulama yöntemi

- **Yol A:** DOP853, kozmik zaman `t` (üretim yolu).
- **Yol B:** Radau, aynı değişken, boyutsuz ölçeklemeyle (farklı mertebe, farklı hata kontrolü).
- **Yol C:** H = 0 limitinde aynı potansiyelin **leapfrog/Verlet** entegrasyonu (Hamiltonyen; enerji
  bilinen semplektik hata düzeyinde korunur).
- **Anlaşması gereken:** sınıflandırma bayrağı ve üç birincil gözlenebilir; her quartic satırda ve
  satırların %10'unda.
- **Farklı olabilecek:** geçiş zamanı (integratör toleransı düzeyinde), `W_pump` değeri (tolerans
  merdiveni düzeyinde).
- **Paylaşılan ve bağımsız OLMAYAN:** potansiyel, parametre ızgarası, sınıflandırıcı tanımı, çevrim
  penceresi. Gerçekten bağımsız bir model implementasyonu bu depoda **yoktur** ve bu iddia edilmiyor.

## 14. Ham veri ve kanıt arşivleme şeması

- Paket: `validation/v2.8_p01_quartic_volume_scan/`
- Satır başına bir JSON: satır kimliği, parametreler, başlangıç koşulları, integratör ayarları,
  sınıflandırma, üç birincil + ikincil gözlenebilirler, bayraklar (`UNDECIDED`, eşiğe yakın), sınıflandırıcı sürümü.
- Profiller: quartic sınıflanan her satır ve her kontrol satırı için zaman serisi NPZ.
- Manifest: her dosyanın SHA-256'sı (kendisi hariç) **+ eşik bloğunun ve sınıflandırıcı betiğin** SHA-256'sı;
  ön-kayıt hash'i kampanya manifestinin **içine** yazılır.
- Değişmezlik: kampanya `validation/v2.1…v2.7`'yi **değiştiremez**; denetim betiği bunu yeniden doğrular.
- Adlandırma: satırlar silinmez, yeniden numaralanmaz; geçersiz kılınan satır kimliğini korur ve
  `superseded_by` alanı kazanır.

## 15. Başarısızlık ve yeniden deneme politikası

Yukarıda §8'de tanımlandı; özet: UNDECIDED kaydı, tek Radau denemesi, çoğunluk oylaması yok, %10 eşiği,
hiçbir satır sessizce düşürülmez, her kesrin paydası tam satır sayısıdır.

**Neden:** proje kuralları yeşil çıktı için testi zayıflatmayı yasaklar; buradaki eşdeğeri temiz bir kesir
elde etmek için zor satırları düşürmektir.

## 16. Ön-kayıt değişiklik yönetimi

- **Dondurma:** eşik bloğu hash'lenir (`fd233d2befde5952…`). Kampanya betiği, yüklenen eşik bloğunun
  hash'i ön-kayıtta kayıtlı olandan farklıysa **çalışmayı reddeder**.
- **Değişiklik:** herhangi bir eşik/aralık/gözlenebilir/kontrol değişikliği yeni bir sürüm (1.1, 1.2 …)
  gerektirir; değişiklik **ilgili koşumdan önce** commit edilir, changelog ne ve neden yazar, önceki sürüm
  ağaçta kalır.
- **Post-hoc:** kampanya başladıktan sonra değişen eşik kampanyayı geçersiz kılar; sonuçlar yine
  raporlanabilir ama **exploratory** olarak ve P01'in ön-kayıtlı statüsü kaybolur.
- **Kim/nerede:** repo'da, dosya + hash + commit olarak. Mesajda değil.

---

## Ek A — Diğer kollara aktarılabilecek çıktılar (henüz girdi olarak KULLANILMAZ)

Altı çıktı, her biri dokuz zorunlu alanla `P01_PREREGISTRATION_v1.0.json` → `outputs_to_other_branches`
içinde: **kaynak veri, üretim yöntemi, parametreler, birimler, sayısal belirsizlik, yakınsama durumu,
bağımsız doğrulama, izin verilen yorum, yasaklanan yorum**.

| Kimlik | Çıktı | Ölçülebilir mi | Şu anki durum |
|---|---|---|---|
| O1 | satır başına quartic sınıflandırma | evet | `TO_BE_MEASURED` |
| O2 | kuplajın eşik boyunca teslim ettiği enerji `W_pump` | evet | `TO_BE_MEASURED` |
| O3 | adyabatik değişmez artığı | evet | `TO_BE_MEASURED` |
| O4 | analitik pompa sınırı | **hayır — türetilecek** | `TO_BE_DERIVED` |
| O5 | yayımlanan 100 satırlık ızgaranın regresyon durumu | evet | `TO_BE_MEASURED` |
| O6 | boyutsuz gruplarda hacim haritası | evet | `TO_BE_MEASURED` |

**Kural:** P01'in kapanış kriterleri karşılanmadan bu çıktıların hiçbiri P02'ye veya başka bir kola
**fiziksel girdi** olarak aktarılmaz. En katı yasak: O1 ve O6'nın "quartic bölge var" diye aktarılması —
bu, P11/P16'nın fiziksel öncülünü doğrulanmamış bir taramaya dayandırır.

## Ek B — Bilinen riskler (özet)

Tam liste: `RISKS_AND_OPEN_DECISIONS_v2.7.1.json`. En yüksek iki risk:

1. **R1 (yüksek):** boş ızgara sonucunun, analitik sınır yokken **çürütme** gibi okunması. Ön-kayıt bunu
   `NOT_FOUND` olarak adlandırıyor ve sınırı önkoşul yapıyor.
2. **R6 (yüksek):** kapı durumunun hâlâ yanlış okunabilmesi (`PTUM_CLAIM_BOUNDARY.md` satır 2066 örneği).
   Bu P20'nin işi; bu denetim yalnızca makine-okunur uzlaştırma dosyasını üretti.
