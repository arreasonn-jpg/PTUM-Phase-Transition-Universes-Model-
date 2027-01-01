# CP ve Z₂ Uzlaştırması — Koşullu Sınıflandırma

**Paket:** `validation/v2.7.17_q501_gauge_invariant_basis_correction/`
**Karar:** **`Q50_BASIS_CORRECTED`** · **CP(ψ) metinde TANIMLI DEĞİL** · **Katsayı ataması: 0**

---

## 1. Araştırma sorusu

9 elemanlı düzeltilmiş bazın CP ve `ψ→−ψ` (Z₂) altındaki davranışı nedir? Kanonik metin CP(ψ)'yi
tanımlıyor mu; tanımlamıyorsa hangi koşullu sınıflandırmalar zorunludur? Üç kavram — *gauge izinli*,
*PTUM ek simetrisi izinli*, *Lagrangian'da açıkça bulunan* — birbirine karıştırılmadan nasıl ayrılır?

## 2. Kullanılan kaynaklar

- **main.tex 2171, 2174, 2740** — metindeki **tek** CP geçişleri; hiçbiri `CP(ψ)`'yi tanımlamaz
  (topluluk/genlik bağlamı).
- **main.tex 1085–1089** — "`ψ→−ψ` … explicitly broken when any `C_f ≠ 0`" → Z₂ **açık kırılma** dalı.
- **main.tex 1140–1144** — `ψ_min = ±√(−m_eff²/λ_ψ)`, "Z₂ domain-wall problem" → **kendiliğinden
  kırılma** dalı (vakum simetrik değil).
- **main.tex 2199–2206, 2240–2244** — temsiller ve alan şiddetleri (CP dönüşümleri için).
- **main.tex 356–358** — ψ Lagrangian'ı (ψ'nin gerçek skaler olduğu teyidi).

## 3. Matematiksel yöntem

### 3.1 CP eylemleri (alan bazında)

| Nesne | CP |
|---|---|
| `ψ` (gerçek skaler) | `CP(ψ) = η_ψ ∈ {+1, −1}` — **metinde tanımsız** |
| `H†H` | `+1` |
| `(H†H)²` | `+1` |
| `F_{μν}F^{μν}` | `+1` |
| `F_{μν}F̃^{μν}` | `−1` (dual, `F̃ = ½εF`) |
| `ψ^n` | `η_ψ^n` |

### 3.2 Koşullu dallar

Metin `η_ψ`'yi sabitlemediği için **iki dal** zorunludur:

- **Dal A:** `η_ψ = +1` (ψ CP-even)
- **Dal B:** `η_ψ = −1` (ψ CP-odd)

Her operatör için `CP = η_ψ^(ψ sayısı) × (F² veya FF̃ katkısı)`.

### 3.3 Z₂ dalları

`ψ→−ψ` **tek** kavram değildir; üç ayrı durum kaydedilir:

- **Z1 — tam simetri:** `ψ→−ψ` kesin simetri olarak dayatılır.
- **Z2 — kendiliğinden kırılma:** Lagrangian simetrik, vakum değil (`ψ_vev ≠ 0`, 1140–1144).
- **Z3 — açık kırılma:** `C_f ≠ 0` (1085–1089).

**Kavram ayrımı (üçü karıştırılmaz):**

| Kavram | Anlamı |
|---|---|
| *Gauge izinli* | `SU(3)×SU(2)×U(1)` altında singlet (Q50.1 §2 tablosu) |
| *PTUM ek simetrisi izinli* | ψ-paritesi/Z₂/CP gibi ek koşullara uyan |
| *Lagrangian'da açıkça bulunan* | main.tex'te terim olarak yazılmış |

Bu pakette **hiçbir katsayı fit edilmedi**; koşullu Z₂ kırılması için sayısal parametre atanmadı.

## 4. Sonuçlar

### 4.1 CP — Dal A (`η_ψ = +1`)

| Operatör | CP |
|---|---|
| `ψ(H†H)²` | **even** |
| `ψ G²` | **even** |
| `ψ GG̃` | **odd** |
| `ψ W²` | **even** |
| `ψ WW̃` | **odd** |
| `ψ B²` | **even** |
| `ψ BB̃` | **odd** |
| `ψ³H†H` | **even** |
| `ψ⁵` | **even** |

**6 even / 3 odd** (odd: `GG̃`, `WW̃`, `BB̃`).

### 4.2 CP — Dal B (`η_ψ = −1`)

Her operatörde tek sayıda `ψ` bulunduğundan tüm etiketler **ters** döner:

**3 even / 6 odd** (even: `GG̃`, `WW̃`, `BB̃`; odd: `ψ(H†H)²`, `ψG²`, `ψW²`, `ψB²`, `ψ³H†H`, `ψ⁵`).

> **Not:** Q50'nin "7 even / 4 odd" sayısı tek dal varsayımına ve 11 elemanlı (hatalı) baza aitti.
> Q50.1 bu sayıyı **iki koşullu dal** olarak yeniden verir. `η_ψ` atanmadığı için **tek bir CP
> sayısı ilan edilmez**.

### 4.3 Z₂

| Dal | İzinli operatör sayısı | Durum |
|---|---|---|
| **Z1** tam simetri | **0** | `FORBIDDEN_BY_SYMMETRY` (9'un tamamı ψ-tek) |
| **Z2** kendiliğinden kırılma (`ψ_vev ≠ 0`) | **9** | `ALLOWED_IN_BROKEN_VACUUM` |
| **Z3** açık kırılma (`C_f ≠ 0`) | **9** | `ALLOWED` |

9 operatörün **tamamı** `ψ→−ψ` altında tektir: `Z₂(ψ^n) = (−1)^n`, hepsinde tek sayıda ψ vardır.

### 4.4 Üç kavramın karşılaştırması

| Operatör | gauge izinli | Z1 (tam Z₂) | Z2/Z3 | Lagrangian'da açık |
|---|---|---|---|---|
| 9 operatörün tümü | ✓ | **✗** | ✓ | **hayır** (main.tex'te bu dim-5 terimler yazılı değil) |

Bu tablo, "gauge izinli olmak" ile "modelde bulunmak" arasındaki farkı açıkça korur: 9 operatörün
hepsi gauge-invarianttır, hiçbiri metinde **açıkça** yazılı değildir ve tam Z₂ dayatılırsa hepsi yasaktır.

## 5. Sayısal/cebirsel doğrulama

| ID | Kontrol | Sonuç |
|---|---|---|
| N5 | CP iki dal: A `6/3`, B `3/6` | ✓ (`all_passed = True`) |
| N6 | ψ-paritesi: 9/9 tek | ✓ |
| — | Z₂ dalları: 0 / 9 / 9 | ✓ |
| N3 | hiperyük: tümü 0 (CP/Z₂ ile tutarlı) | ✓ |

> Sınıflandırma **koşulludur**: `η_ψ` ve Z₂ dalı metinden sabitlenmediği için tek bir "kesin" etiket
> verilmedi. Bu bir eksiklik değil, kaynak metnin sessizliğinin doğru kaydıdır.

## 6. Fiziksel yorum

- Dal A'da 3 CP-odd operatör (`GG̃`, `WW̃`, `BB̃`) elektrozayıf bariyogenez ve EDM fenomenolojisinin
  standart CP-odd kaynaklarıdır; dal B'de roller tersine döner.
- `ψ` gerçek ve tek bir skaler olduğundan CP-odd bir fazı yoktur; CP(ψ)'nin işareti **model
  kurulumunun** (potansiyelin) bir seçimidir. Metin bu seçimi yapmadığı için iki dal birlikte
  raporlanır.
- Z₂'nin kendiliğinden kırılması (domain-wall) ψ'nin kozmolojik geçmişini doğrudan etkiler; açık
  kırılma ise `C_f` üzerinden parametrelenir. **Hiçbir sayısal `C_f` atanmadı.**
- Tam Z₂ (Z1) dayatılırsa 9 operatörün tamamı yasaklanır — yani bu sektörün **tümü** Z₂ kırılmasına
  bağlıdır.

## 7. Sınırlamalar

1. `CP(ψ)` metinde tanımlı değildir → tek CP sayısı **yok**; iki dal birlikte geçerlidir.
2. Z₂ kırılmasının büyüklüğü (`C_f`) ve `ψ_vev` değerleri **atanmadı**.
3. CP karışması (operatörlerin ölçek altında CP-eigen durumlar arasında karışması) incelenmedi.
4. Renormalizasyon grubu ile CP fazlarının dönmesi (anormal boyut matrisi) hesaba katılmadı.

## 8. Karar

- **CP:** iki koşullu dal — A `6 even / 3 odd`, B `3 even / 6 odd`; `CP(ψ)` **tanımsız** olarak kayıtlı.
- **Z₂:** üç dal — tam `0`, kendiliğinden `9`, açık `9`. Katsayı fit edilmedi.
- **Genel:** **`Q50_BASIS_CORRECTED`** (CP/Z₂ sınıflandırması baz düzeltmesine bağlı olarak yenilendi).

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — `η_ψ` ve `C_f` sabitlenmeden bir-ilmek CP karışması
hakkında hangi koşulsuz ifadeler kurulabilir? (Ertelenen: `Q51X-DIM7-COMPLETION`.)

---

## Tamamlananlar

- `CP(ψ)`'nin metinde tanımlı olmadığı üç bağımsız geçişle doğrulandı (2171, 2174, 2740).
- İki CP dalı kuruldu: **6/3** ve **3/6**; her operatörün etiketi dallara ayrıldı.
- Z₂ üç dala ayrıldı: tam simetri (0), kendiliğinden (9), açık (9); kaynak satırlarıyla.
- "Gauge izinli / PTUM ek simetrisi izinli / Lagrangian'da açık" üçlüsü tabloda ayrıldı.
- Katsayı veya `C_f` değeri **atamadı** (0 atama).

## Kalanlar

- `η_ψ` ve `C_f` değerleri: metin sessiz → **atama yok**.
- CP karışma matrisi ve RG dönmesi: hesaplanmadı.
- Dim-7 CP yapıları: kapsam dışı.

## Bilimsel karar

CP(ψ) tanımsızdır; CP sınıflandırması **iki koşullu dal** olarak verilir (A 6/3, B 3/6). Z₂'de tam
simetri 9'un tamamını yasaklar; kendiliğinden/açık kırılma 9'unu da izin verir. Karar:
**`Q50_BASIS_CORRECTED`**.

## Mühendislik/nümerik olgunluk (%)

**%96.0** (mühendislik/sembolik düzey; fiziksel gerçekleşme değil).

## Fiziksel tamamlanma (%)

**%0.0** — CP fazı, `C_f`, `ψ_vev` sayısal olarak atanmadı.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` (ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`,
`Q51X-DIM7-COMPLETION`).
