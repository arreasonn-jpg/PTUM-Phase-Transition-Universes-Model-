# Nihai Araştırma Kararı (Q57)

## 1. Birincil karar

> **`CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT`**

Kanonik PTUM'da Φ ile ψ arasında **açık ve doğrudan** bir etkileşim terimi vardır ve bu terimden
türetilen enerji aktarım akımı kapalı formda yazılabilir. Ancak bu kanal:

1. **korunumludur** (dissipatif değildir): `Q_Φ^0 + Q_ψ^0 = 0`;
2. kanonik yokuş boyunca **ters işaretlidir**: ψ sektörü enerji kaybeder;
3. **ψ=0'da tam olarak etkisizdir**: doğal eşik-sonrası başlangıç koşulunda kanal hiç devreye girmez;
4. kuartik etkinleşme için gereken uyarma enerjisinin yalnızca `~1e-3`'ünü sağlayabilir
   (`8.8e-4`, kritik seed mertebesinde).

## 2. İkincil sınırlamalar

| etiket | kapsam |
|---|---|
| `INSUFFICIENT_CANONICAL_INPUTS` | kuantum seed genliği, `Λ`, `g_ψH`, `C_f`, `E_th` nokta değeri |
| `TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED` | kuantum mod üretimi (`δψ_k`) ve ψ→SM akışı |

## 3. Kullanılmayan etiketler ve gerekçeleri

| etiket | neden kullanılmadı |
|---|---|
| `CANONICAL_TRANSFER_CHANNEL_IDENTIFIED` | Kanalın **varlığı**, Φ enerjisinin ψ'ye aktarıldığı anlamına gelmez; işaret ve yön bunu desteklemiyor |
| `NO_DIRECT_CANONICAL_TRANSFER_CHANNEL` | Doğrudan operator **vardır** (`U_Φψ`); yokluk iddiası yanlış olurdu |
| `INDIRECT_TRANSFER_ONLY` | Kanal doğrudan (potansiyel) terimdir, dolaylı değil |
| `NUMERICALLY_UNRESOLVED` | Klasik homojen kesitte sonuçlar çözülmüş ve 3 çözücü/3 tolerans/3 ızgara ile doğrulanmıştır |

## 4. Araştırma sorularının yanıtları

| soru | yanıt |
|---|---|
| Hangi Lagrangian terimi? | `U_Φψ = (α m_ψ²/(2E_th²)) Φ²ψ²` (boyut-4, `α` boyutsuz) |
| İşareti ve büyüklüğü? | `Q_ψ^0 = +(αm_ψ²/E_th²)Φψ²Φ̇`; kanonik yokuşta **negatif**. Tepe `|Q| ~ 1.15e64 GeV⁵`, `|∫Q dt| ~ 7e51 GeV⁴`, `η ~ -2.5e-11` |
| Hangi dinamik koşullarda? | `ψ ≠ 0`, `Φ̇ ≠ 0`, ψ'nin anlık minimumdan sapması, `|Φ| < Φ_c` (tachyonik bölge) |
| ψ genliğini ne kadar artırır? | **Artırmaz.** Genlik tachyonik büyüme ile artar ve `ψ_0,loc(Φ) = |m_eff|/√λ_ψ` ile sınırlıdır (`Φ→0` için `7.09ψ_0`) |
| Kuartik koşulları sağlar mı? | **Hayır.** Kanonik ölçekli seedlerde `R₄ ≈ 0.33`, `w ≈ 0`; alan anlık minimumu izler |

## 5. Kuartik etkinleşme iddiası

**Bu pakette kuartik etkinleşme İDDİA EDİLMEMİŞTİR.** Aktarım kanalının varlığı ile kuartik
etkinleşmenin gerçekleşmesi **ayrı iddialardır** ve ayrı tutulmuştur. Kuartik salınım (`R₄ > 0.5`,
`w → 1/3`) yalnızca `|ψ_init| ≳ 200ψ_0` gibi **kanonik olmayan** seedlerle ve kontrol amacıyla
görülmüştür.

## 6. QFA bağlantısı

* `3H_c/(2μ) = 4.285825` **birebir** yeniden üretildi (`8.3e-16` göreli fark).
* Kanalın Hubble oranı üzerindeki etkisi `|Q|/(Hρ_Φ) ≤ 1.5e-8` → QFA'nın sönüm kararı
  **kanaldan bağımsızdır**.
* QFA'nın `THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION` kararı **korunur ve güçlenir**.
* Q57, QFA'nın açık bıraktığı "aktarım kanalı modellenmedi" boşluğunu kapatmıştır.

## 7. Kapsam uyarısı

Bu karar **kanonik, homojen, klasik iki-alan kesiti** için geçerlidir. İnhomojen/kuantum dinamik,
SM reheating ve 3B nonlineer evrim yapılmamıştır. Sonuç bu nedenle **"tüm parametre uzayında
imkânsız"** anlamına **gelmez**; yalnızca incelenen kanonik kesitte geçerlidir.

## 8. Sonraki tek araştırma görevi

> **`Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES`**

Gerekçe: ψ'nin sıfırdan farklı seed'i kanonik olarak **hesaplanmamıştır** (main.tex:723-742
doğrusal mod denklemi mevcut, homojen kod bunu evrimiyor). Q57'nin gösterdiği tek eksik halka
budur: kanal var, enerji var, kapasite yeterli mertebede — ama ψ'ye **ilk genliği** verecek
mekanizmanın genliği kanonik olarak belirlenmemiştir. Q58 bu genliği `δψ_k` mod denkleminden
(kanonik, yeni katsayı atamadan) hesaplamalıdır.

**Q56 durumu:** ERTELENMELİ — Q57 sonucu, Q56'nın varsayacağı kuartik arka planı desteklemiyor.
