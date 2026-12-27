# O4.1 §5 — P01 Eşiklerinin Cebirsel Uzlaştırılması

**Paket:** `validation/v2.7.3_mathieu_floquet_audit/`
**JSON:** `O41_CRITERIA_ALGEBRA.json`, `O41_INDEPENDENT_VERIFICATION.json`
**Etiket:** iç içelik `MATHEMATICALLY_PROVEN`; `R`/`w` özdeşlikleri `ANALYTICALLY_DERIVED`; `w` konvansiyon çözümü `MATHEMATICALLY_PROVEN`; `y`'nin ölçülmemesi `UNRESOLVED`

**Bu belge ön-kayıt dosyasına dokunmaz.** `P01_PREREGISTRATION_v1.0.json` yalnızca okundu; SHA256'sı denetim öncesi ve sonrası aynıdır (`e384e6f1…375d`), eşik bloğunun hash'i kayıtlı değerle eşleşir (`fd233d2b…05ef`). Hiçbir eşik değiştirilmedi, hiçbir eşik önerilmedi.

---

## 1. Normalleştirmeler — tek tek

### 1.1 `Q` (task-1)

```
Q = λ_ψ⟨ψ⁴⟩ / ⟨|m_eff²|ψ²⟩         (compute_quartic_dominance, yarım çevrim başına)
```

`ψ_min² = |m_eff²|/λ_ψ` olduğundan

```
Q = ⟨ψ⁴⟩ / (ψ_min²⟨ψ²⟩)
```

**`λ_ψ` burada sadeleşir** — bu, §6'nın konusudur. Minimum değeri `1.0`, çünkü `⟨ψ⁴⟩ ≥ ⟨ψ²⟩²` ve sınırlı yörüngede `⟨ψ²⟩ ≥ ψ_min²` (kuyu dibinde eşitlik).

### 1.2 `q` (gate-7)

```
q = (¼⟨s⁴⟩) / (½|η|⟨s²⟩) = ½ · λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩ = Q/2
```

**`q = Q/2` tam olarak.** Minimum değeri `0.5`. İki normalleştirme aynı alan konfigürasyonunda ölçüldüğü için oran sabittir.

### 1.3 `q > 2` — iki okuma

| Okuma | Kriter | `Q` cinsinden | Kaynak |
|---|---|---|---|
| A (gate-7 metni) | `⟨V₄⟩ > 2⟨\|V₂\|⟩` | `Q > 4` | ön-kayıt gerekçe metni, `ptum_gate7_nogo_audit` `q_dom > 2.0` |
| B (task-1 sınıflandırıcı) | `½Q > 1` | `Q > 2` | `ptum_task1_simulation.classify_outcome: 0.5*Q_final > 1.0` |

Fark tam iki katıdır ve **maddi değildir**: `T_vir` (`Q > 10`) ve `T_w` (`Q > 8.84 … 10.22`) her iki okumada da `T1`'i gerektirir. `T1` hiçbir zaman bağlayıcı kriter değildir. Bununla birlikte **uyuşmazlık kaydedilmiştir**: ön-kayıt, uygulayan koddan farklı bir normalleştirme alıntılar.

---

## 2. `R_vir` özdeşliği

Kod: `R_vir = ⟨K⟩/(2⟨V₄⟩)`. `A = λ_ψ⟨ψ⁴⟩`, `B = |m_eff²|⟨ψ²⟩` olsun.

**Virial özdeşliği.** Hareket denklemi `ψ̈ = −m_eff²ψ − λ_ψψ³`'ü `ψ` ile çarpıp bir tam periyot (veya dönüm noktalarıyla sınırlanmış çift sayıda yarım çevrim) üzerinden ortalayalım. `⟨ψψ̈⟩ = [ψψ̇] − ⟨ψ̇²⟩` ve sınır terimi dönüm noktalarında (`ψ̇ = 0`) kaybolur:

```
−⟨ψ̇²⟩ = −⟨m_eff²ψ²⟩ − λ_ψ⟨ψ⁴⟩
```

`m_eff² = −|m_eff²|` olduğundan `−⟨m_eff²ψ²⟩ = +B`. Dolayısıyla

```
⟨ψ̇²⟩ = A − B      ⇒   ⟨K⟩ = ½(A − B),   ⟨V₄⟩ = ¼A
R_vir = ⟨K⟩/(2⟨V₄⟩) = ½(A−B)/(½A) = (A−B)/A = 1 − 1/Q
```

**Pozitiflik kontrolü:** `A > B` (yani `Q > 1`) gereklidir; `Q < 1`'de `R < 0` olur ve kriter fiziksel anlamını yitirir — bu, §6'daki geçersizlik bölgesidir.

**`R = 1 − 1/Q` — kesin.** Sabit terim içermez, `ψ_min`'a duyarlı değildir. Yayımlanmış satırlarda sapma `9.3e-5`'tir (yuvarlama mertebesi).

**Eşik:** `|R−1| < 0.10 ⟺ 1/Q < 0.10 ⟺ Q > 10.00`. Kesin ve tek değişkenli.

---

## 3. `w` özdeşliği — O4'ün formülü kodun formülü değil

Kod `psi_excitation_potential`:

```python
raw_potential        = 0.5*m_eff_sq*psi² + 0.25*lambda_psi*psi⁴
shifted_double_well  = 0.25*lambda_psi*(psi² − psi_min_sq)²
return np.where(m_eff_sq < 0, shifted_double_well, raw_potential)
```

`m_eff² < 0` dalında potansiyel **kuyu dibinden** ölçülür. Bu, sabit bir `C/4` terimi ekler:

```
V_exc = ¼λ_ψψ⁴ − ½|m_eff²|ψ² + ¼C ,    C = |m_eff²|²/λ_ψ  (kuyu derinliği)
```

Ortalamalar (`A`, `B` yukarıdaki gibi):

```
⟨K⟩  = ½(A − B)
⟨V⟩  = ¼A − ½B + ¼C
w    = (⟨K⟩ − ⟨V⟩)/(⟨K⟩ + ⟨V⟩) = (¼A − ¼C)/(¾A − B + ¼C)
```

`Q = A/B` ve `y = ⟨ψ²⟩/ψ_min² = A/(CQ)` tanımlarıyla:

```
w = (Qy − 1)/(3Qy − 4y + 1)
```

### 3.1 Limitler ve kontroller

| Durum | ifade | değer |
|---|---|---|
| `y → ∞` (genlik ≫ kuyu derinliği) | `w = 1/(3 − 4/Q)` | O4'ün formülü |
| `Q → ∞` (her `y`) | `w → 1/3` | saf kuartik |
| `y = 1` (alan kuyu dibinde) | `w = 1/3` (tüm `Q`) | dejenere |
| `Q → 4/3` (`y` büyük) | `w → +∞` | özdeşlik fiziksel değil |

**Sayısal doğrulama** (`O41_INDEPENDENT_VERIFICATION.json → numeric_orbit`): sentetik yörüngede `w_shifted` ölçümü ile `(Qy−1)/(3Qy−4y+1)` arasındaki en büyük fark **2.6e-13**; `y → ∞` formülüyle fark **2.10**'a kadar çıkar. Tam eliptik çözümde `w = 1/3` sapması **1.1e-16**.

### 3.2 Yayımlanmış satırın çözümü — O4'ün %2 sapması

| nicelik | değer |
|---|---|
| yayımlanmış `Q` | 10.65106 |
| yayımlanmış `w` | 0.37363 |
| yayımlanmış `R` | 0.90607 |
| O4'ün tek-argümanlı formülü | 0.38103 |
| fark | **0.0074 = %2.0** |
| ters çözümden `y` | **6.63574** |
| `w(Q, y)` | **0.37363** (tam) |
| `|R − (1−1/Q)|` | 9.3e-5 |

**Sonuç:** O4'ün "2% w kayması, hareketli minimumdan kaynaklanan sistematik" açıklaması **yanlıştır**. Kayma, potansiyelin kuyu dibinden ölçülmesinin sabit terimidir ve `R`'de bu terim olmadığı için `R` etkilenmez. Bu, O4'ün açıklayamadığı tek sayısal uyuşmazlıktı ve burada **tam olarak** kapatılmıştır (`MATHEMATICALLY_PROVEN`).

### 3.3 Eşik ve ikinci argüman

`|w − 1/3| < 0.05` koşulu, `y → ∞` limitinde `Q > 10.222` verir (O4'ün sayısı). Ama sonlu `y`'de:

| `y` | gerekli `Q*` | `w(Q=10.65)` |
|---|---|---|
| `∞` (1e12) | 10.222 | 0.3810 |
| 100 | 10.130 | 0.3805 |
| 20 | 9.761 | 0.3786 |
| 10.65 | 9.356 | 0.3764 |
| **6.64** (yayımlanmış satır) | **8.838** | **0.3737** |
| 3 | 7.148 | 0.3648 |
| 1 | tüm dalda sağlanır | 0.3333 |

**`y` raporlanmaz.** P01 çıktıları `Q`, `R`, `w` verir; `⟨ψ²⟩` ve `ψ_min²` ayrı ayrı verilmez. Dolayısıyla `w` kriteri, ön-kayıtın tanımladığı istatistiğin (`Q`) bir fonksiyonu **değildir** — sessiz bir ikinci argümana bağlıdır. Bu `UNRESOLVED` bir eksikliktir: `y`'nin ızgara üzerindeki dağılımı bu denetimde ölçülmedi (ölçmek P01 çıktılarının yeniden üretimini gerektirirdi ve kampanya yasak).

---

## 4. Kriterler eşdeğer mi, iç içe mi, bağımsız mı?

### 4.1 Eşdeğerlik

- `T_vir` ⟺ `Q > 10.00` (kesin).
- `T_w` ⟺ `Q > Q*(y)`; `Q*` tek değerli bir fonksiyon değil, `y`'ye bağlı.
- `T1` ⟺ `Q > 2` (kod) veya `Q > 4` (metin).
- **İki kriter eşdeğer değildir**; `T_w`'nun eşiği `y`'ye bağlı olduğu için `T_vir` ile ancak bir `y` değeri *varsayılarak* karşılaştırılabilir.

### 4.2 İç içelik

```
T1 (Q>2 veya Q>4)  ⊂  T_vir (Q>10)  ⊂  T_w (Q>Q*(y))
                     ↑ doğru: Q>10 ⇒ Q>4 ⇒ Q>2
                                  ↑ y < 18.2 için Q*(y) < 10, yani T_vir ⇒ T_w
```

`Q*(y) = 10` sınırı `y = 18.2`'de geçilir. Yayımlanmış satırlar `y ≈ 6.64` verdiği için ızgarada **`T_w` zayıftır**, `T_vir` bağlayıcıdır. O4 bunu ters yazmıştı (`y → ∞` formülü `Q > 10.22` verdiği için `T_w`'yi daha güçlü saymıştı). Düzeltme, etiket `MATHEMATICALLY_PROVEN`.

`y > 18.2` rejimi (kuyuya göre çok geniş yörüngeler) `T_w`'yi bağlayıcı yapardı; ızgarada böyle satır yok.

### 4.3 Bağımsızlık

**Bağımsız kriter sayısı: 1** (`Q`). Üç kriter de `Q`'nun (ya da `Q` ve `y`'nin) fonksiyonudur. "Üç bağımsız kriter" ifadesi yanlıştır; doğrusu "tek istatistik, iki farklı banda bölünmüş".

---

## 5. `λ_ψ` iptali nereden geliyor?

```
Q = λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩,   ψ_min² = |m_eff²|/λ_ψ
⇒ Q = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)
```

`λ_ψ` sadeleşir; `λ_ψ` ölçülebilir büyüklüklere yalnızca `ψ_min` üzerinden girer. Aynı iptal `R` ve `w`'de de olur (ikisi de `Q` ve `y`'nin fonksiyonu). Sonuç:

> **Hiçbir P01 kriteri `λ_ψ`'yi sınayamaz.** Izgaranın `λ_ψ ∈ {0.01, 0.1, 1}` ekseni T1–T3 için görünmezdir: aynı `Q` ve `y` ile üç farklı `λ_ψ` aynı sonucu verir. Bu, ızgaranın `λ_ψ` ekseninin bilimsel olarak *boş* olduğu anlamına gelir (bir duyarlılık taraması olarak değeri ayrı bir sorudur).

---

## 6. Kriterlerin geçersiz olduğu bölgeler

| Kriter | Geçersiz olduğu yer | Neden |
|---|---|---|
| `T1` | `ψ_min = 0`, yani `\|Φ\| ≥ Φ_c` | `Q` tanımsız (`0/0`), kuyu yok |
| `T1` | `Φ → Φ_c`, sabit genlik | `Q` ıraksar; kriter otomatik sağlanır, bilgi taşımaz |
| `T_vir` | `Q ≲ 4` | `R = 1−1/Q` negatife gider, virial oran fiziksel değil |
| `T_vir` | kuvvetli zamana-bağlı `m_eff²` | sınır terimi `[ψψ̇]` kaybolmaz |
| `T_w` | `m_eff² > 0` | kod ham potansiyeli kullanır; `ψ_min = 0`, `y` tanımsız; `w = (⟨K⟩−⟨V₂⟩)/(⟨K⟩+⟨V₂⟩)` |
| `T_w` | tam yarım çevrim yok | `0/0` |
| `T_w` | `y` raporlanmamış | kriter tek başına `Q`'dan hesaplanamaz |
| üçü birden | sıfır-tohum kolu (`ψ ≡ 0`) | hepsi `0/0`; birincil kol analitik olarak boş |

---

## 7. Ön-kayıtla ilgili tutum

- Eşikler **değiştirilmedi**, önerilmedi, yeniden kalibre edilmedi.
- "`q > 2` iki okumaya sahiptir" bir *uyuşmazlık kaydıdır*, düzeltme önerisi değildir.
- `w`'nun ikinci argümanı bir *eksiklik kaydıdır*; kapatılması yeni bir ön-kayıt sürümü gerektirir ve bu görevin kapsamı dışındadır (`UNRESOLVED`).
- Ön-kaydın *tamamlanmış* olması bilimsel *doğrulanmış* olması demek değildir; bu belge yalnızca cebirsel tutarlılığı denetler.

---

## 8. Etiketler

| Alt-sonuç | Etiket |
|---|---|
| `q = Q/2` | `MATHEMATICALLY_PROVEN` |
| `R = 1 − 1/Q` | `MATHEMATICALLY_PROVEN` |
| `T_vir ⟺ Q > 10` | `MATHEMATICALLY_PROVEN` |
| `w = (Qy−1)/(3Qy−4y+1)` (kod konvansiyonu) | `MATHEMATICALLY_PROVEN` |
| `y → ∞` limitinin O4 formülünü vermesi | `MATHEMATICALLY_PROVEN` |
| yayımlanmış satırda `y = 6.6357` ile `w`'nun tam çıkması | `NUMERICALLY_SUPPORTED_ONLY` |
| iç içelik ve `T_w`'nin zayıflığı | `MATHEMATICALLY_PROVEN` |
| `λ_ψ` iptali | `MATHEMATICALLY_PROVEN` |
| `y`'nin ızgara dağılımı | `UNRESOLVED` |
| `q > 2`'nin iki okuması | uyuşmazlık kaydı (etiket gerekmez: olgu) |
