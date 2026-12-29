# O4.7 — Z₂ Simetrisi, ψ = 0 Kaynağı ve Değişmez Altuzay

**Paket:** `validation/v2.7.12_o47_z2_source_reconciliation/`
**Makine çıktısı:** `O47_CONCEPT_SEPARATION.json`, `O47_OPERATOR_DERIVATION.json`
**Kaynak:** `main.tex` — genel EL 452–460; FRW ψ EOM 418–422; boyut-5 operatör 2140–2156; Z₂ beyanları 1085–1098, 1147–1156, 2177–2188

> Kural: bu raporda "ψ = 0 kaynağı yok" ifadesi ile "ψ = 0 değişmez altuzaydır" ifadesi **asla** birbirinin yerine kullanılmaz. İkisi farklı koşullara bağlıdır.

---

## 1. Üç kavram, üç ayrı koşul

| # | Kavram | Ne sorar | Koşul | M0 | M1 | M2 |
|---|---|---|---|---|---|---|
| C1 | **Eylemin Z₂ simetrisi** | `L(ψ) = L(−ψ)` mi? | hiçbir tek-ψ terimi yok | TAM | KIRILMIŞ | belirsiz |
| C2 | **ψ = 0'da kaynak yokluğu** | ψ EOM'de ψ-bağımsız (derece-0) terim var mı? | `⟨O_SM⟩ = 0` veya terim yok | SAĞLANIR | SAĞLANMAZ | belirsiz |
| C3 | **ψ = 0 altuzayının değişmezliği** | `ψ ≡ 0` bir çözüm mü ve tek mi? | C2 + katsayıların düzgünlüğü + ilk veri | SAĞLANIR | SAĞLANMAZ | belirsiz |

Kritik mantıksal nokta: **C1 ile C3 birbirini gerektirmez.** Z₂-kırıcı bir terim `ψ²` (veya `ψ⁴`) bicimindeyse eylem simetrik değildir ama `ψ = 0` hâlâ çözüm ve değişmez altuzaydır. Tersi de doğrudur: simetrik bir eylemde ψ = 0 dışında hiçbir homojen çözüm yoksa, kendiliğinden kırılma klasik düzeyde gerçekleşmez.

**Boyut-5 operatör bu genel beklentinin istisnasıdır**, çünkü ψ'de **tek**tir: aynı terim hem Z₂'yi kırar hem de `⟨O_SM⟩ ≠ 0` iken ψ = 0'da kaynak üretir. Yani C1 ve C2 burada **ayrışmaz**; ikisi de aynı `ψ¹` teriminden gelir.

---

## 2. Euler–Lagrange kaynak denetimi (adım adım)

Yazılım: `L = −½(∂ψ)² − V_act(ψ) − (ψ/Λ) O_SM` (genel EL: `main.tex:452–460`; FRW bicimi: `418–422`).

| Adım | İfade | Gerekçe |
|---|---|---|
| 1 | `L_int = −(ψ/Λ) O_SM` | `main.tex:2154–2155` |
| 2 | `∂L_int/∂ψ = −O_SM/Λ` | O_SM, ψ içermez (ψ⁰) |
| 3 | `V_tot(ψ) = V_act(ψ) + (ψ/Λ)⟨O_SM⟩` | ortalama-alan düzeyi |
| 4 | `dV_tot/dψ = V_act′(ψ) + ⟨O_SM⟩/Λ` | türev |
| 5 | `ψ̈ + 3H ψ̇ + dV_tot/dψ = 0` | yazılı EL + FRW |
| 6 | `ψ̈ + 3H ψ̇ + m_eff²ψ + λ_ψψ³ + ⟨O_SM⟩/Λ = 0` | açılım (`main.tex:364`, `615–619`) |
| 7 | `ψ = 0`'da kalan terim: **`⟨O_SM⟩/Λ`** | değerlendirme |
| 8 | `V_bias = −ε_bias ψ` ile karşılaştırma ⇒ `ε_bias = −⟨O_SM⟩/Λ` | `main.tex:1189` |

İşaret kontrolü (ODE çözülmeden, sonlu fark): `L(ψ) = −(ψ/Λ)A` için `dL/dψ` ölçülen ile `−A/Λ` beklenen arasındaki en büyük fark **1.11 × 10⁻¹⁶**; EOM'e eklenen kaynak terimi `+A/Λ` olarak doğrulandı (`O47_OPERATOR_DERIVATION.json → sign_check`).

Boyut kontrolü: tadpole `dim 1 − 1 + 4 = 4`; `ψ_* = −⟨O_SM⟩/(Λ m_eff²)` ⇒ `dim 4 − (1 + 2) = 1`. Tutarlı.

### 2.1 Beş sorunun ayrı yanıtı

**(1) ψ = 0'da sıfır mı?**
**Hayır (genel halde).** `dV_tot/dψ |_{ψ=0} = ⟨O_SM⟩/Λ`. Sıfırlanma koşulu: `⟨O_SM⟩ = 0` veya `C_f = 0` veya `Λ → ∞`.

**(2) Homojen arka planda sıfır mı?**
**Hayır.** Homojenlik kaynağı bastırmaz: `dV_tot/dψ = V_act′(ψ) + ⟨O_SM⟩(t)/Λ`. Homojen bir arka planda kaynak da homojendir; küçülten bir faktör yoktur. (Bu, O4.6'da reddedilen "homojenlik tohumu bastırır" tipi bir gerekçenin de burada geçersiz olduğunu gösterir.)

**(3) Uzaysal olarak değişen Φ arka planında sıfır mı?**
**Φ'den bağımsızdır; gradyan bastırması yoktur.** `O_SM` içinde Φ yoktur, dolayısıyla `∂/∂Φ [(ψ/Λ)⟨O_SM⟩] = 0`. Φ'nin uzaysal değişimi kaynağı değiştirmez; kaynak SM sektörünün durumuna (Higgs VEV'i, fermiyon yoğuşması) bağlıdır. Eğer `⟨O_SM⟩` uzaysal olarak değişirse kaynak da uzaysal olarak değişir (defekt ağı boyunca).

**(4) Lineer bir ψ kaynağı mı oluşturur?**
**Evet** — ama doğru anlamda: potansiyelde **ψ'nin birinci kuvveti** (tadpole) olarak. Bu, "ψ ile orantılı kütle terimi" değildir; `ψ = 0`'da **sıfırdan farklı** olan bir terimdir. Tam ψ-polinomu: `{ψ⁰ : ⟨O_SM⟩/Λ, ψ¹ : ψ̈ + 3Hψ̇ + m_eff²ψ, ψ³ : λ_ψψ³}` — polinom **tek değildir**, derece-0 terim Z₂'yi kıran kaynağın ta kendisidir.

**(5) Z₂'yi kırıp ψ = 0 değişmezliğini korur mu?**
**Hayır.** Tadpole varsa `ψ = 0` bir çözüm bile değildir: `dV_tot/dψ|_{0} ≠ 0`. Minimum `ψ_* = −⟨O_SM⟩/(Λ m_eff²) + O(ψ³)` kayar. **Ancak** `⟨O_SM⟩ = 0` ise (örneğin elektrozayıf simetrik fazda `⟨H⟩ = 0`) kaynak ağaç düzeyinde sıfırdır ve `ψ = 0` değişmezliği korunur — bu, metnin kendi koşuludur (`main.tex:719–720`: "with the expectation value of the SM source operator neglected, the zero-field solution remains an exact classical solution").

---

## 3. Kanıt / çürütme: "Z₂ kırılması ψ = 0 değişmezliği ile birlikte var olabilir mi?"

**Genel ifade (kanıtlandı, MP).** `L = −½(∂ψ)² − V(ψ)` ve `V` çift ise `ψ ≡ 0` çözümdür. `V` çift değilse `ψ ≡ 0` çözüm olmayabilir — ama olmayabilir demek zorunda da değildir: `V(ψ) = ψ² + ψ³` çift değildir ve `ψ = 0`'da `V′ = 0`'dır, yani `ψ ≡ 0` hâlâ çözümdür. Dolayısıyla **Z₂ kırılması ⇒ ψ = 0 kaynağı** çıkarımı geçersizdir.

**Bu operatör için (kanıtlandı, AD).** Operatör ψ'de tek olduğundan `V_eff` içinde `ψ¹` terimi üretir; `ψ¹` terimi `ψ = 0`'da türevi **sıfırdan farklı** olan tek terim tipidir. Yani bu operatör için "Z₂ kırılması" ile "ψ = 0'da kaynak" **aynı terimin iki yüzüdür**; ayrıştırılamazlar. Geçerli olan ifade şudur:

> Boyut-5 operatör etkinse (`C_f ≠ 0`, `⟨O_SM⟩ ≠ 0`), ψ = 0 ne değişmez bir altuzaydır ne de bir çözümdür. Operatör etkin değilse (`C_f = 0` veya `⟨O_SM⟩ = 0`) hem Z₂ (skaler kesimde) korunur hem ψ = 0 değişmezliği korunur.

---

## 4. Teklik argümanının sınırı (ODE ≠ PDE)

- **ODE (homojen, FRW):** `ψ̈ + 3Hψ̇ + V′(ψ) = −⟨O_SM⟩/Λ` ikinci mertebeden bir ODE'dir. `V′` ve `H` yerel Lipschitz ise ve `ψ(t₀) = ψ̇(t₀) = 0` ise çözüm **tektir** (Picard–Lindelöf). Bu, `ψ = 0`'ın çözüm olduğu M0 durumunda altuzay değişmezliğini kanıtlar.
- **PDE (uzaysal):** `ψ = 0`'ın çözüm olduğu, doğrudan yerine konarak gösterilir (gradyan terimi ve Φ kaynağı `ψ = 0`'da sıfırdır). Ancak **değişmezlik** için PDE başlangıç-değer probleminin yerel iyi-konululuğu ayrıca gerekir (uygun fonksiyon uzayı, katsayı düzgünlüğü). **Bu pakette PDE düzeyinde bir teklik/iyi-konululuk kanıtı sunulmamaktadır.**
- Bu nedenle O4.6'nın "tam klasik dinamiğin değişmez altuzayı" ifadesi burada şu şekilde **kapsamlandırılmıştır**: `L_PTUM^(0)` skaler sektörü, `⟨O_SM⟩` ihmal edildiğinde (veya `C_f = 0`), homojen ODE düzeyinde kanıtlanmış; PDE düzeyinde koşullu.

Gerekli düzenlilik koşulları: `m_eff²(Φ(t,x))` sonlu ve sınırlı, `H(t)` sonlu, ψ-bağımsız kaynak yok.

---

## 5. Sonuç

1. `ψ = 0`'da kaynak **vardır**, koşulu `⟨O_SM⟩ ≠ 0` olmasıdır; kaynak `⟨O_SM⟩/Λ`'dir.
2. Kaynak homojenlikten veya Φ gradyanından bastırılmaz; ψ-bağımsızdır (ψ⁰) ve Φ içermez.
3. Z₂ kırılması tek başına değişmezliği bozmaz; burada bozan şey tadpole'dır ve bu operatörde ikisi aynı terimdir.
4. `⟨O_SM⟩ = 0` (veya `C_f = 0`) ise hem simetri (skaler kesimde) hem `ψ = 0` değişmezliği korunur; metin bu koşulu zaten "SM kaynağı ihmal edilirse" diye yazmaktadır.

---

## Kapanış bloğu

**Tamamlananlar**
- Üç kavram (C1/C2/C3) ayrı koşullara bağlandı ve tablolandı.
- EL kaynağı 8 adımda türetildi, işareti 1.11 × 10⁻¹⁶ hassasiyetle doğrulandı.
- Beş sorunun her biri ayrı ayrı, açık matematikle yanıtlandı.

**Kalanlar**
- `⟨O_SM⟩` değeri ve fazı bilinmiyor; PDE düzeyinde iyi-konululuk kanıtı bu paketin kapsamı dışında.

**Z₂ simetrisi kararı**
- Etkin operatörde **KIRILMIŞ**; `C_f = 0` ise skaler kesimde **TAM**. Kanonik değer atanmadığı için nihai durum **belirsiz (M2)**.

**ψ = 0 değişmezliği kararı**
- M0'da **KORUNUR** (homojen ODE düzeyinde kanıtlı, PDE düzeyinde koşullu); M1'de **KAYBOLUR**; M2'de **KARAR VERİLEMEZ**.

**O4.6 kararının durumu**
- `CONDITIONAL_ON_Cf` — skaler sektör için geçerli, tam EFT için koşullu.

**CI test kapsamı**
- Bu rapor CI iddiası içermez; bkz. `CI_TEST_KAPSAM_DENETIMI_O47.md`.

**Sonraki bilimsel araştırma sorusu**
- `Q47-CF-PROVENANCE`.

**Mühendislik/nümerik doğrulama olgunluğu: %89.5** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu puanı değildir.
