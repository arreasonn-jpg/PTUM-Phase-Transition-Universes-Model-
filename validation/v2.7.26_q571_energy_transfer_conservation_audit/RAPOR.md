# PTUM — Q57.1: ENERJİ AKTARIMI KORUNUM DENETİMİ (v1.0)

**Paket:** `validation/v2.7.26_q571_energy_transfer_conservation_audit/`
**Denetlenen iddia:** `Q_ψ⁰ = −Q_Φ⁰ = +(αm_ψ²/E_th²) Φ ψ² Φ̇` (Q57, `ENERGY_TRANSFER_DERIVATION.md` §2)
**Kısa yanıt:** İfade **cebirsel olarak doğrudur**, ancak **yalnızca etkin-kütle enerji
bölüştürmesinde (konvansiyon B)** ψ sektörünün kaynağıdır. Ayrılabilir bölüştürmede (konvansiyon A)
ψ kaynağı farklıdır ve fark **tam olarak** `dU/dt`'dir. Bu nedenle ifade "Φ'den ψ'ye enerji akıyor"
diye okunamaz; kanonik yokuşta yön **ψ → Φ**'dir ve bu yön iddiası **konvansiyondan bağımsız değildir**.

---

## 0. Temel ilke

> Etkileşim potansiyelinin türevi, enerji aktarımının **hangi sektörde ve hangi işaretle**
> göründüğünü belirler. **Enerji bölüştürme konvansiyonu açıklanmadan aktarım yönü ilan edilmez.**

Bu paket, Q57'nin hareket denklemlerini **değiştirmedi**; yalnızca enerji muhasebesini, kaynak
terim kimliğini ve işaret/yon konvansiyonunu yeniden türetti.

## 1. Tamamlananlar

### 1.1 Potansiyel ve türevler (S1)

```
U_Φψ = c Φ² ψ² ,   c = α m_ψ²/(2E_th²) = 8.669965e−12  (boyutsuz)
∂U/∂Φ = 2c Φ ψ² = (αm_ψ²/E_th²) Φ ψ²      (main.tex:414 ile aynı)
∂U/∂ψ = 2c Φ² ψ
[m_ψ²(Φ)] = 2 ⇒ m_eff²(Φ) = 2cΦ² − m_ψ²
```

Sayısal türev kontrolü: bağıl hata `< 1e−6`. Alan boyutları `[Φ]=[ψ]=1`, `[c]=0`, `[U]=4`.

### 1.2 İki enerji bölüştürme konvansiyonu (S2)

| | A (ayrılabilir) | B (etkin kütle — Q57) |
|---|---|---|
| `ρ_ψ` | `ψ̇²/2 − m_ψ²ψ²/2 + λψ⁴/4` | `ψ̇²/2 + m_eff²(Φ)ψ²/2 + λψ⁴/4` |
| ayrı `U` | **var** (`ρ_tot = ρ_Φ+ρ_ψ+U`) | **yok** |
| ψ kaynağı | `Q_ψ^A = −2cΦ²ψψ̇` | `Q_ψ^B = +2cΦψ²Φ̇` |
| Φ kaynağı | `−2cΦψ²Φ̇` | `−2cΦψ²Φ̇` (aynı) |
| kaynakların toplamı | `−dU/dt` | `0` |

**Toplamlar aynıdır:** `ρ_tot` ve `p_tot` iki konvansiyonda `≤5e−16` göreli farkla eşit.

**Kritik özdeşlik:** `Q_ψ^B − Q_ψ^A = dU/dt` (cebirsel; S5'te `8e−8` doğrulukla sayısal).

### 1.3 Kovaryant türetim (S3)

```
T_Φ^{μν}, T_ψ^{μν} ;  ∇_μT_ψ^{μν} = −(∂V_ψ/∂Φ)∂^νΦ     (ψ EOM'u ilk terimi yok eder)
B: Q_ψ^ν = −2cΦψ²∂^νΦ ;  ∂^0Φ = −Φ̇ ⇒ Q_ψ^0 = +2cΦψ²Φ̇      ✓ (Q57 ifadesi)
A: Q_ψ^{A,ν} = +2cΦ²ψ∂^νψ
Φ: Q_Φ^ν = +2cΦψ²∂^νΦ = −Q_ψ^ν   (konvansiyondan bağımsız)
```

İşaret zinciri (`∂_0 → ∂⁰`) bağımsız kuruldu; `∇⁰φ = −φ̇` çapası doğrulandı. Kimlikler
**80 basamaklı decimal** aritmetiği ile doğrulandı (float'ta `3HΦ̇` terimi kaynağı ezer).

### 1.4 Yön (S4) ve `ψ = 0` alt-manifoldu

Kanonik yokuşta (`Φ>0, Φ̇<0`): `Q_Φ > 0`, `Q_ψ^B < 0` ⇒ **ψ → Φ** (konvansiyon B).
`ψ = 0` ⇒ tüm kaynaklar **tam sıfır** (Φ çapraz kuvveti dâhil) — main.tex:720 ile uyumlu.

### 1.5 Sayısal doğrulama (S5)

4 seed koşusu + 3 ızgara + 3 çözücü. Kimlik artıkları: `Q_Φ` `1.8e−34`, `Q_ψ^A` `2.9e−17`,
`Q_ψ^B` ve toplamlar `<1e−15`; çıktı ızgarası gradyan artıkları `7.1e−3` (φ), `4.5e−4` (ψ^B),
`1.7e−2` (ψ^A) ve ızgara inceldikçe azalıyor (`1.77e−1 → 2.66e−2 → 2.69e−3`).
Çözücü yayılımı `≤8.1e−13`; ızgara kayması `≤1.1e−6`.

**Referans koşu (`ψ_init = ψ_0`):**

| nicelik | B | A |
|---|---|---|
| `∫Q_ψ dt` [GeV⁴] | `−7.1514e51` | `−6.2469e51` |
| `∫abs(Q_ψ) dt` [GeV⁴] | `1.9642e52` | `8.3160e51` |
| `η_signed` | `−2.4748e−11` | `−2.1618e−11` |
| `eta_abs` | `6.7972e−11` | `2.8778e−11` |
| `ρ_ψ(0)` [GeV⁴] | `+9.9003e48` | `−9.8510e50` |

`ΔU = −9.0444e50 GeV⁴`; `η_B − η_A = ΔU/ρ_Φ(0) = −3.13e−12` ✓.

### 1.6 Bulguların yeniden sınıflandırılması (S6)

Q57'nin 8 kayıtlı değeri **silinmeden** sınıflandırıldı: hepsi **konvansiyon B** değeridir ve
**`≤1e−3`** içinde yeniden üretildi. Yeni A değerleri yanlarına eklendi; A için analitik kapasite
sınırı **`null`** bırakıldı (türetilmedi).

### 1.7 QFA etkisi (S7)

`3H_c/(2μ) = 4.285825362442728` (kayıt `4.2858`), `R₄ = 1/2`, yüksek ölçekli quartic satırı
`0 / 42` — **hiçbiri değişmedi** (`QFA_RESULT_UNCHANGED`).

## 2. Kalanlar

1. **Konvansiyon A için analitik kapasite sınırı** türetilmedi (`null`).
2. **Kuantum seed genliği** (`δψ_k`) ve **ψ→SM akışı** (`Γ_ψ`) kanonik girdi eksikliği nedeniyle
   hesaplanamadı (`Λ, g_ψH, C_f` yok).
3. **İnhomojen/3B ve SM arka planı** kapsam dışı (yeni kampanya **başlatılmadı**).
4. **`dU/dt`'nin işaret analizi** yalnızca klasik yörüngeler üzerinde yapıldı; parametre uzayının
   tamamı taranmadı.
5. **Konvansiyon seçimi fiziksel bir ölçüt değildir**; hangi bölüştürmenin "doğru" olduğu
   gözlemlenebilir bir nicelikle sabitlenmedi (bu bir yorum meselesidir ve bu pakette iddia
   edilmedi).

## 3. Nihai karar

> **`Q57_TRANSFER_TERM_VERIFIED_UNDER_EFFECTIVE_MASS_SPLIT`**
> (birincil; ikincil: `CONVENTION_DEPENDENT_ENERGY_SPLIT`, `DIRECTION_NOT_CONVENTION_INDEPENDENT`,
> `QFA_RESULT_UNCHANGED`)

Denetlenen ifadenin kararı: **`CORRECT_IN_CONVENTION_B__CONVENTION_DEPENDENT_INTERPRETATION`**.

| soru | yanıt |
|---|---|
| Q57'nin enerji aktarım türetimi doğrulandı mı? | **Evet, koşullu**: konvansiyon B'de kaynak terim olarak doğru ve kovaryant tanımla tutarlı; konvansiyon belirtilmeden "aktarım" denemez |
| Kaynak terimi hangi enerji tanımı altında geçerli? | `ρ_ψ^B = ψ̇²/2 + m_eff²(Φ)ψ²/2 + λψ⁴/4` (etkin kütle bölüştürmesi) |
| Φ→ψ yönü kanonik olarak destekleniyor mu? | **Hayır.** Kanonik yokuşta yön ψ→Φ; ayrıca büyük seed kontrolünde A ve B **zıt işaret** verir |
| Aktarım miktarı hesaplanabiliyor mu? | Klasik homojen kesitte **evet** (iki konvansiyon için); kuantum/SM için **hayır** |
| QFA sonucu değişiyor mu? | **Hayır** (`QFA_RESULT_UNCHANGED`) |
| Q58'e geçmek için yeterli matematiksel temel var mı? | **Kısmen** — enerji muhasebesi kesinleşti; Q58'in sorusu (kuantum seed) bu denetimin dışında ve Q58 **başlatılmadı** |

**Kuartik etkinleşme iddia edilmedi.** Kanalın varlığı ile etkinleşme ayrı iddialardır.

## 4. Sonraki araştırma

**`Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES`** — ancak **bu pakette başlatılmadı**.
Q58'e girmeden önce konvansiyonun (A veya B) açıkça sabitlenmesi ve Q58 raporunda her enerji
ifadesinin bu etiketle verilmesi önerilir. **Q56: ERTELENMELİ.**

## 5. Testler (yerel ve CI AYRI)

* **Yerel:** Q57.1 test dosyası **125 passed**; motor iç denetimleri **56/56**;
  tam suite **2473 passed, 1 skipped**.
* **CI:** **DOĞRULANMADI** — en son koşu `52835354778` (queued), önceki dört koşu `cancelled`;
  tamamlanmış başarılı koşu **yok**. Altyapı durumu bilimsel başarısızlıktan ayrı raporlanır;
  kuyrukta bekleyen workflow başarılı sayılmaz.
