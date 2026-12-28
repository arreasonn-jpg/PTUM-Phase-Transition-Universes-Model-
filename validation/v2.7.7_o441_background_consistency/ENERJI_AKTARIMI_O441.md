# Enerji Aktarımı: Hubble Sönümü vs Zamana Bağlı Kütle — O4.4.1 §7

Makine-okunur: `O441_ENERGY.json` (`audit` + `bookkeeping`).

---

## 1. Tanım ve ayrıştırma (sembolik, bağımsız)

`E_ψ ≡ ½ψ̇² + ½m_eff²ψ² + ¼λ_ψψ⁴` ve hareket denklemi `ψ̈ + 3Hψ̇ + m_eff²ψ + λ_ψψ³ = 0` ile:

```
dE_ψ/dt = ψ̇(ψ̈ + m_eff²ψ + λ_ψψ³) + ½(dm_eff²/dt)ψ²
        = −3Hψ̇² + ½(dm_eff²/dt)ψ²
```

**Kuartik terimler tam olarak iptal olur** (`dE_dt_full_equals_linear: true`). Yani:

| Terim | İfade | İşaret |
|---|---|---|
| **Hubble sönümü** | `−3Hψ̇²` | `≤ 0` her zaman (H > 0): saf kayıp |
| **Zamana bağlı kütle** | `Q ≡ ½(dm_eff²/dt)ψ²` | `sign(dm_eff²/dt)`: iki yönlü |

> **O44-3'ün parantezi yanlıştır.** "Kuartik tutulursa `−λ_ψψ³ψ̇` eklenir" ifadesi, `E`'de kuartiği tutup
> hareket denklemini uygulamamakla ortaya çıkar; tutarlı muhasebede bu terim **yoktur**. O4.4.1 bunu
> `KEPT_WITH_CORRECTED_SCOPE` olarak işaretler.

Etiket: `MATHEMATICALLY_PROVEN`.

## 2. `Q` işaret konvansiyonu ve hangi sektörün kaybettiği

**Konvansiyon:** `Q > 0` ⇒ ψ sektörü enerji **kazanır**; `Q < 0` ⇒ ψ sektörü enerji **kaybeder**.

**Sektör atfı.** Etkileşim potansiyeli `U = ½(αm_ψ²/E_th²)Φ²ψ²` `rho_psi`'ye sayılır (`rho_phi`
docstring'i, L201–203), yani `m_eff² = m_ψ²(Φ²/Φ_c² − 1)` tamamen ψ sektörünün potansiyelidir.
`Φ`'nin zamanla değişmesi `E_ψ`'yi *o sektörün içinden* değiştirir:

```
d/dt[½m_eff²ψ²] = ½(dm_eff²/dt)ψ² + m_eff²ψψ̇
```

İkinci terim hareket denklemiyle iptal olur; geriye `Q` kalır. Toplam enerji korunur (FRW'da `−3H(ρ+p)`
dışında kaynak yoktur); tek tek sektörler korunmaz.

**İnfall işareti.** `dm_eff²/dt = 2m_ψ²ΦΦ̇/Φ_c²`. İnfall'de `Φ > 0`, `Φ̇ < 0` ⇒ `dm_eff²/dt < 0` ⇒
`Q < 0` ⇒ **ψ sektörü kaybeder, Φ sektörü kazanır.** `Φ` işaret değiştirdiğinde (`Φ<0`, `Φ̇<0` veya
`Φ>0`, `Φ̇>0`) `Q` işaret değiştirir — bu, aşağıdaki oran probleminin kaynağıdır.

Etiket: `MATHEMATICALLY_PROVEN` (türetim), `NUMERICALLY_REPRODUCED` (işaret gözlemi).

## 3. `−0.394` oranının bağımsız sınaması

O4.4'ün tanımı: temsili satır `(1e63, 1e13, λ=0.01)`, defter penceresi `T_c = 6/γ(H_pot, m_ψ²)`
(`≈ 7.009e-13`, tam pencerenin %4.94'ü), oran `∫Q dt / (3∫Hψ̇² dt)`.

| Nicelik | Değer |
|---|---|
| O4.4'ün raporladığı | `−0.394461` |
| Bu paketin bağımsız değeri | **`+0.048510`** |
| Yeniden üretildi mi? | **HAYIR** |
| Tohum ölçek bağımsızlığı (`ψ→2ψ`) | `5.5e-11` (analitik olarak da beklenen: her iki integral `∝ψ²`) |
| Pencere duyarlılığı (`0.25T_c, 0.5T_c, T_c, 2T_c, 4T_c`) | `−6.811, −0.945, +0.049, −0.142, −0.083` |
| Defter penceresinde `Q>0` oranı | `0.151` (Φ bir kez sıfırı geçiyor) |

**Neden üretilemedi (yapısal, sayısal değil):**

1. `Q` işaret değiştirebilir; pay `∫Q` bu yüzden küçük terimlerin farkıdır.
   **O4.4'ün kendi kaydı bunu doğruluyor:** `Q_positive_fraction` tam pencerede `0.4498`, defter
   penceresinde `0.0`. Yani O4.4'ün seçtiği dilimde `Φ̇` hiç işaret değiştirmemiş; başka bir başlangıç
   konvansiyonunda (bu paket: `Φ = 1.01Φ_c`, `Φ̇ = −V'/(3H)`) dilim farklı bir faza düşer.
2. Oran pencere dilimine göre işaret bile değiştirir (`−6.8 … +0.05`).

**Doğru sonuç:** `−0.394` **uygulamaya ve pencere dilimine özgü** bir sayıdır; fiziksel bir büyüklük
olarak raporlanamaz ve **tek başına enerji korunumunun kanıtı değildir**. Etiket:
`CONDITIONALLY_SUPPORTED` (en iyi hâlde).

## 4. Sağlam olan alternatif ölçüm

Aynı oran, satırların **tam penceresinde** (`T = 20/μ_scale`) hesaplandığında:

| Satır grubu | `∫Q / 3∫Hψ̇²` |
|---|---|
| 8 `RESOLVED_GROWTH` | `\|·\| ≤ 0.015` |
| geçersiz satırlar | `−28.7 … −28.9` |

Yani **tam satır penceresinde zamana bağlı kütle kanalı Hubble sönümü yanında ihmal edilebilir**; `−0.394`
kısa defter diliminin özelliğidir. Bu, O44-13'ün ("genlik büyümesi enerji aktarımı değildir") nicel
destekler.

Not: bu integraller `ψ²` ile ağırlıklıdır, dolayısıyla pencerenin en büyük `|ψ|` ucundan baskındır.

## 5. Ne kanıtlanmış, ne değil

| İfade | Durum |
|---|---|
| `dE_ψ/dt = −3Hψ̇² + Q`, kuartik iptal | `MATHEMATICALLY_PROVEN` |
| İnfall'de `Q < 0` ⇒ enerji ψ'den Φ'ye | `MATHEMATICALLY_PROVEN` |
| Toplam enerjinin korunduğu | FRW süreklilik denklemi düzeyinde doğru, ama **bu oranla kanıtlanmaz** |
| `−0.394`'ün fiziksel anlamı | **yok** — pencere dilimi özelliği |
| `E_ψ`'nin "enerji" olarak adlandırılması | **yasak**: `m_eff²<0` iken işaretsizdir (defter penceresinde %98.7 negatif) |
| ψ sektörünün "şu kadar enerji kaybettiği" | **denemez** — `E_ψ` işaretsiz |
