# O4 — Pozitif ve Negatif Kontroller

Her kontrol için: **ne**, **beklenen sonuç**, **analitik dayanak**, **hata sınırı** ve **ne kanıtlamaz**.
C1–C5 P01 ön-kaydında zaten ilan edilmiş kontrollerdir (değiştirilmedi); C6–C9 O4'ün eklediği **analitik**
kontrollerdir ve kampanya gerektirmezler.

---

## §1 Tablo

| # | Kontrol | Beklenen | Analitik dayanak | Hata sınırı |
|---|---|---|---|---|
| **C1** | Yayımlanmış düşük-ölçek underdamped **tohumlu** satır (`V₀=10⁵⁶`, `ψ=5ψ₀`, `Φ=0.99Φ_c`) | `Q ≈ 10.65`, `R ≈ 0.9061`, `w ≈ 0.3736` | `R = 1−1/Q` ⇒ `R(10.651) = 0.90611` | kimlik ölçümü `9.3×10⁻⁵` içinde tutuyor |
| **C2** | `V₀=10⁶⁴` sıfır tohum | **sinyal yok**: `Q` tanımsız (`0/0`), sınıflandırma `insufficient oscillation data` | S1 (D4) | tam (özdeşlik) |
| **C3** | Kuplaj kapalı (`α→0`) | `W_pump = 0`; `m_eff² = −m_ψ²` sabit; `Q = 1` (izleme) | S1 + (D9) | tam |
| **C4** | `H=0`, `m_eff²=0` (saf quartic) | `w = 1/3`, `R_vir = 1`, `Q → ∞` | `Q→∞` ⇒ (D11) `R→1`, (D12) `w→1/3` | integratör duyarlılığı |
| **C5** | gate-7 no-go konfigürasyonu (`V₀=10⁶⁰`, kuantum-tohumlu lattice) | `Q → 1`, `w_exc ∈ [−2/3, 0]`, `Q_gate7 = 0.5` | S5: izleme çözümü `Q=1` | yayımlanmış ölçümle uyumlu |
| **C6** | **Mathieu `a`'nın işareti** | `a < 0` (45/45 nokta) | (D14)+(D15): `ρ_A = 0.9952 < √2` | analitik, kesin |
| **C7** | **Büyütme üssü: formül ↔ sayısal** | göreli fark < 10⁻¹² | (D6) | ölçülen `7.2×10⁻¹⁵` |
| **C8** | **Kriter kimlikleri ↔ yayımlanmış ölçüm** | `R = 1−1/Q` | (D11) | mutlak `9.3×10⁻⁵` |
| **C9** | **`λ_ψ` bağımsızlığı** | `Q` iki farklı `λ_ψ`'de aynı | (D9) | tam (cebirsel sadeleşme) |

---

## §2 Kontrollerin ayrıntısı

### C1 — pozitif kontrol (yayımlanmış satır)

**Neden gerekli:** yeni bir analiz hattı, zaten var olan bir sonucu yeniden üretemiyorsa, o hattın
"negatif" çıktıları güvenilmez. Bu yüzden önce **bilinen pozitifi** yakalamak zorundadır.

**Beklenen:** `Q = 10.651062`, `R = 0.906074`, `w = 0.373627` (kaynak:
`reports/ptum_work_package_verification_2026-12-10.json`).
**O4'ün getirdiği ek:** kimlik `R(10.651062) = 0.906113` veriyor ⇒ ölçümle fark `3.9×10⁻⁵`.
**Ne kanıtlamaz:** bu satırın *fiziksel* olarak quartic bir akışkan olduğunu. S8/S7'ye göre bu satır
`ψ_seed/ψ_min(t₀) = 5` olan bir başlangıç yer değiştirmesinin kuyruk ölçümüdür.

### C2 — negatif kontrol (sıfır tohum)

**Beklenen:** hiçbir şey. `Q`'nun paydası `⟨|m_eff²|ψ²⟩ = 0` ⇒ `Q = 0/0`.
**Kritik uyarı:** bu satır **"quartic bölge yok"** diye raporlanamaz; **"ölçülemedi"** diye raporlanmalıdır.
Yayımlanmış kayıt da öyle yapmış ("insufficient oscillation data"). P01'in sınıflandırıcısı bu iki hâli
ayırmazsa, kampanya **tanımsız bir nicelikten "bulunamadı" sonucu** üretir — bu, programın yasakladığı
hatadır. (`O4_VERDICTS.json` → `uninterpretable_consequences`.)

### C3 — pompa kapalı limit

Kuplaj kapatılınca `m_eff²` sabit `−m_ψ²` olur ve Φ ile ψ ayrışır: `W_pump ≡ 0`, ψ sadece kendi çift
kuyusunda izler. **Beklenen:** `Q = 1`, `w → 0`.
**Ne kanıtlar:** "pompa" adı verilen şeyin gerçekten kuplaj terimi olduğunu. Kuplaj kapalıyken de `Q>2`
çıkarsa, sınıflandırıcı başka bir şeyi ölçüyordur.

### C4 — analitik çözümü bilinen limit

`m_eff² = 0`, `H = 0`: `ψ = A cn(Ωt, 1/√2)`, `Ω = A√λ_ψ` (eliptik kosinüs). Kinematik olarak
`⟨ψ̇²⟩ = λ_ψ⟨ψ⁴⟩` ⇒ `R = 1`; `w = 1/3`. **Hata sınırı:** yalnızca integratör/yorumlama.
**Ne kanıtlar:** gözlenebilirlerin *tanımlarının* doğru olduğunu (fiziğin değil).

### C5 — no-go kontrolü

Gate-7'nin yapısal argümanı: minimuma yerleşen alan `Q_gate7 = 0.5` (yani `Q_task1 = 1`) verir; duvarlar
`w = −2/3`, soğuk salınımlar `w → 0`. Yani `w_exc ∈ [−2/3, 0]`, `+1/3` **asla**.
**O4'ün katkısı:** bu "no-go", S5'in (`Q=1` izleme değeri) özel hâlidir; **yapısal** bir sonuçtur, sayısal
bir tesadüf değil.

### C6 — `a < 0` (yeni)

**Beklenen:** 45/45 noktada negatif; `ρ_A = 0.9952` (V₀'dan bağımsız).
**Hata sınırı:** analitik, kesin — tek varsayım Φ salınımının harmonik yaklaşımı ve enerji korunumu (D15).
**Ne kanıtlar:** parametrik rezonansın ızgarada **olmadığını**; "pompa"nın negatif kütle büyümesi olduğunu.
**Ne kanıtlamaz:** uzun zamanlarda (pencere dışında) `a`'nın işaret değiştirmeyeceğini — Φ genliği sönümle
küçüldükçe `ρ_A` **düşer**, yani `a` daha da negatifleşir; bu yönde bir değişim beklenmez.

### C7 — formül ↔ sayısal (yeni)

Sentetik denklem `ψ̈ + 3Hψ̇ − m²ψ = 0`, `H` ve `m` sabit (`H = 3.29×10⁹`, `m = 10¹³` GeV — bir PTUM
noktası **değil**), DOP853, `rtol=1e-13`, `[20/m, 30/m]` penceresinde log-eğim.
**Ölçülen:** `9.995064761193004×10¹²`; **formül:** `9.995064761193076×10¹²`; **göreli fark `7.2×10⁻¹⁵`.**
**Ne kanıtlar:** (D6)'nın doğru olduğunu.
**Ne kanıtlamaz:** modelin doğru olduğunu (denklem, modelin sabit katsayılı bir oyuncak hâlidir).

### C8 — kimlik ↔ yayımlanmış ölçüm (yeni)

`R_predicted(Q)` ile `R_measured` arasındaki maksimum mutlak fark **`9.3349×10⁻⁵`** (10 satır).
**Ne kanıtlar:** (D11)'i ve dolayısıyla T3'ün `Q>10`'a denkliğini.

### C9 — `λ_ψ` bağımsızlığı (yeni)

`Q`'nun tanımında `λ_ψ` sadeleştiği için aynı `ψ(t)` eğrisi iki farklı `λ_ψ` ile **aynı** `Q`'yu verir;
kod üzerinde de öyle (`compute_quartic_dominance` yalnızca `λ_ψ`'yi payda/paydada taşır).
**Sonuç:** `T1`–`T3` ızgaranın `λ_ψ` eksenine **duyarsızdır**; o eksen bu kriterler açısından bilgi taşımaz.

---

## §3 Kontrol → sonuç matrisi

| Kontrol | Hangi sonucu destekler | Hangi sonucu **çürütür** |
|---|---|---|
| C1 | S4, S5 | bir satırın fiziksel quartic akışkan olduğu iddiasını |
| C2 | S1 | T7'nin SUPPORTED dalını |
| C3 | S1, S2 | "pompa kuplaj dışı bir şeydir" iddiasını |
| C4 | S4 | gözlenebilir tanımlarının yanlış olduğu iddiasını |
| C5 | S5 | gate-7'nin sayısal tesadüf olduğu iddiasını |
| C6 | S6, S3 | "P01 hacminde rezonans var" iddiasını |
| C7 | S2 | (D6) kökünün yanlış olduğu iddiasını |
| C8 | S4 | T3'ün bağımsız bir kriter olduğu iddiasını |
| C9 | S5 | `λ_ψ` ekseninin kriterleri ayırt ettiği iddiasını |
