# O4.7 — Boyut-5 Operatörün Tam Bicimi ve Kaynak Kimliği

**Paket:** `validation/v2.7.12_o47_z2_source_reconciliation/`
**Kaynak:** `main.tex` (sha256 `0d326d5e…7daa`, 6318 satır)
**Makine çıktısı:** `O47_OPERATOR_SOURCE_MAP.json` (19 çapa), `O47_OPERATOR_ANATOMY.json`, `O47_OPERATOR_DERIVATION.json`
**Kapsam:** yeni fizik yok, yeni simülasyon yok, yeni parametre yok, tarama yok. Yalnızca metinde **yazılı olan** ifadeler.

> Bu raporda geçen her denklem, `main.tex` içindeki bir satır aralığına bağlanmıştır. Metinde olmayan bir katsayı, kapsam veya operatör bicimi **tahmin edilmez**; eksik olan `MISSING_INPUT` olarak işaretlenir.

---

## 1. Operatörün tam matematiksel ifadesi

Metinde yeniden ısınma sektörü tek bir hizalama bloğunda verilir (`main.tex:2140–2142`):

```
L_rh = −(ψ/Λ) O_SM − ½ g_ψH ψ² H†H
```

Operatörün kendisi `main.tex:2149–2156`:

```
O_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.
L_(5)_{ψSM} = −(ψ/Λ) O_SM
```

Bu iki satır birlikte, boyut-5 etkileşimin **tek** tanımıdır. Başka bir boyut-5 operatör, ek bir terim veya farklı bir normalizasyon metinde yazılı değildir.

### 1.1 Alan ve türev kuvvetleri

| Öğe | Üs | Dayanak |
|---|---|---|
| ψ (yeniden ısınma alanı) | **1** (yalnızca birinci kuvvet) | `main.tex:2154–2155` |
| Higgs dubleti H | her monomialde **1** (H veya H̃) | `main.tex:2149–2153` |
| Kuark bilineerı (Q̄_L … d_R / u_R) | 1 | aynı |
| Lepton bilineerı (L̄_L … e_R) | 1 | aynı |
| Türev (∂) | **0** — operatör türev içermez | aynı |
| Φ (PTUM'un skaler alanı) | **0** — operatörde Φ yok | aynı |

Φ'nin yokluğu kritik: boyut-5 terim **Φ sektörüne hiçbir şekilde bağlanmaz**. Bu, §4'teki "uzaysal olarak değişen Φ" sorusunun neden "Φ'den bağımsız" yanıtını aldığının kaynağıdır.

### 1.2 `C_f` tanımı, boyutu ve kanonik değeri

- Tanım: `C_{u,d,e}` — **boyutsuz flavor matrisleri** (`main.tex:2157`: "where $C_{u,d,e}$ are dimensionless flavour matrices").
- Tek-flavor, köşegen bazda: `C_{f,ii} = c^S_{fi} + i c^P_{fi}`; kırılmış fazdaki Yukawa'lar `y^S_{ψf} = c^S_{fi} v/(√2 Λ)`, `y^P_{ψf} = c^P_{fi} v/(√2 Λ)` (`main.tex:2162–2169`).
- **Kanonik değer: ATANMAMIŞTIR.** Metin açıkça şunu söyler (`main.tex:2827–2830`): Wilson katsayıları `C_f`, kesme `Λ`, Higgs-portal eşleşmesi `g_ψH`, yoğuşma geçmişi ve rakip non-pertürbatif kanallar **sabitlenmemiştir**; bu nedenle **hiçbir PTUM benchmark değeri atanmaz**.
- Kesme `Λ`: boyut 1 (kütle) (`main.tex:2353`, `[Λ_NP] = 1`); değeri verilmemiştir.

Sonuç: `C_f` ve `Λ` için **sayı yoktur**. Bu pakette hiçbir sayısal değer varsayılmaz veya üretilmez.

### 1.3 Boyut muhasebesi

`dim(O_SM) = 4` (üç bilineer × bir Higgs, türev yok), `dim(ψ) = dim(Λ) = 1` ⇒ `dim(L_(5)) = 1 − 1 + 4 = 4`. Operatör adı ("boyut-5") bu muhasebeyle tutarlıdır (§`O47_OPERATOR_ANATOMY.json`).

---

## 2. Operatör eylemde gerçekten etkin mi?

Üç ayrı soru ayrı ayrı yanıtlanmalıdır; ikisini birbirine karıştırmak O4.6'nın kapsamını yanlış genişletir.

1. **El yazmasının eyleminde yazılı mı?** Evet. `L_rh`, `main.tex:2136–2142`'de "the interaction terms already included … not to be added a second time" ifadesiyle tam eylemin parçası olarak tanıtılır.
2. **O4.6'nın denetlediği skaler sektörde var mı?** **Hayır.** O4.6'nın kanonik skaler Lagrangian'ı `L_PTUM^(0)`'dır; boyut-5 terim orada bulunmaz ve homojen kod Higgs/fermiyon alanlarını evrimleştirmez (`main.tex:2131`).
3. **Etkin mi (yani katsayısı sıfırdan farklı mı)?** **Bilinmiyor.** `C_f = 0` mı değil mi sorusunun yanıtı metinde yoktur (`main.tex:2827–2830`).

Dolayısıyla yazılı durum, §5'teki **M2** durumudur: operatör EFT'de yazılıdır, katsayıları sabitlenmemiştir.

### 2.1 Operatörün sıfırlandığı koşullar

| Koşul | Sonuç | Dayanak |
|---|---|---|
| `C_{u,d,e} = 0` | terim tümüyle yok olur | tanım gereği |
| `Λ → ∞` | operatör dekuple olur | tanım gereği |
| Elektrozayıf simetrik faz, `⟨H⟩ = 0` | her monomial tek H içerdiği için ağaç düzeyinde `⟨O_SM⟩ = 0` | alan içeriği, `main.tex:2149–2153` |
| Higgs ve fermiyonlar dinamik değil ve beklenti değerleri sıfır | kaynak yok | `main.tex:2131` |

Metin bu koşullardan hiçbirinin sağlandığını **beyan etmez**; yalnızca katsayıların sabitlenmediğini söyler.

---

## 3. ψ → −ψ altındaki davranış

| Terim | ψ üssü | ψ → −ψ altında |
|---|---|---|
| `−(ψ/Λ) O_SM` | 1 | **işaret değiştirir (tek)** |
| `−½ g_ψH ψ² H†H` | 2 | değişmez (çift) |
| `L_int^{ψΦ}` (ψ–Φ çapraz etkileşimi) | 2 | değişmez (çift) |

Metnin kendi ifadesi (`main.tex:2177–2184`): boyut-5 fermiyon operatörü **ψ'de tektir** ve bu simetriyi **kırar**; skaler portal ise `ψ ↦ −ψ` altında tek ψ üretimini yasaklar ("by itself, an exact ψ↦−ψ symmetry forbids a single-ψ decay").

Tam EFT'nin Z₂ durumu `main.tex:1085–1098`'de koşullu olarak verilir: simetri, "herhangi bir `C_f ≠ 0` ve SM alanları ile sabit eşleşmeler dönüşmeden bırakıldığında" **açıkça kırılır**; 64 atamalık ikili yük taraması 8 atamanın sıradan Yukawa'yı koruduğunu, **hiçbirinin** etkin ψ-dressed kopyayı korumadığını gösterir. Nesil-bağımlı atama **gösterilmemiştir** (`main.tex:2184–2186`).

**Özet:** operatör etkinse eylem Z₂-simetrik değildir. Operatör etkin değilse (M0) skaler kesim Z₂-simetriktir.

---

## 4. Kırılmış fazdaki eşdeğer bicim

`main.tex:2162–2170`: EWSB sonrası, tek-flavor kütle bazında

```
L_ψf = −ψ f̄ (y^S_ψf + i y^P_ψf γ₅) f ,     y^S_ψf = c^S_fi v/(√2 Λ),  y^P_ψf = c^P_fi v/(√2 Λ).
```

CP-even denge topluluğunda `⟨f̄ i γ₅ f⟩_T = 0` olduğundan ideal-gaz bias'ı yalnızca `y^S` kullanır (`main.tex:2171–2175`). Bu, operatörün **skaler** (γ₅'siz) bir tadpole ürettiğini doğrular; kaynak ψ'de tek, dolayısıyla Z₂-kırıcıdır.

---

## 5. Sonuçlar (bu rapor)

- Operatörün tam bicimi, alan kuvvetleri ve boyutu metinden **eksiksiz** çıkarılmıştır (19 çapa, hepsi token doğrulamasından geçti).
- `C_f`, `Λ`, `⟨O_SM⟩`, `g_ψH` için **hiçbir sayısal değer yoktur**; kanonik değer **atanmamıştır**.
- Operatör ψ'de **tektir**; etkinse Z₂'yi kırar. Etkin olup olmadığı metinden **bilinmez**.
- Operatör Φ içermez ve türev içermez; bu iki gerçek §4'teki kaynak değerlendirmesini belirler.

---

## Kapanış bloğu

**Tamamlananlar**
- `L_rh` ve `O_SM`'in tam bicimi, alan/türev kuvvetleri ve boyut muhasebesi satır numaralı olarak çıkarıldı (`O47_OPERATOR_SOURCE_MAP.json`, 19 çapa; `O47_OPERATOR_ANATOMY.json`).
- `C_f` boyutsuzluğu, `Λ` boyutu ve "kanonik değer atanmamıştır" beyanı kaynağa bağlandı.
- ψ → −ψ paritesi terim bazında tablolandı; tek/çift ayrımı doğrulandı.

**Kalanlar**
- `C_f`, `Λ`, `⟨O_SM⟩`, `g_ψH` ve termal geçmiş değerleri yok (5 `MISSING_INPUT`); M1 sayısal olarak değerlendirilemez.

**Z₂ simetrisi kararı**
- Operatör etkinse **KIRILMIŞ** (ψ¹ terimi); etkin değilse skaler kesimde **TAM**. Yazılı durum M2 olduğundan nihai durum **belirsizdir**.

**ψ = 0 değişmezliği kararı**
- Yalnızca skaler sektörde (M0) **korunur**; tadpole varsa (M1) **kaybolur**; M2'de **karar verilemez**.

**O4.6 kararının durumu**
- `CONDITIONAL_ON_Cf` (bkz. `O46_KARAR_YENIDEN_DEGERLENDIRME_O47.md`).

**CI test kapsamı**
- Bu rapor CI iddiası içermez; ayrıntı `CI_TEST_KAPSAM_DENETIMI_O47.md`.

**Sonraki bilimsel araştırma sorusu**
- `Q47-CF-PROVENANCE` (bkz. `RAPOR_O47_Z2_SOURCE_RECONCILIATION.md` §7).

**Mühendislik/nümerik doğrulama olgunluğu: %89.5** — yalnızca mühendislik ve nümerik doğrulama olgunluğudur; PTUM teorisinin doğruluğu veya fiziksel gerçekliği için bir puan **değildir**.
