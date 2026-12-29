# Q53 ↔ Q54 Karşılaştırması (16 Satır)

> Q53 paketi **salt okunur**; hiçbir dosyası değiştirilmedi (S1'de 8 paketin hash'i doğrulandı).
> Farklar **sessizce düzeltilmedi**; çözülmeyenler **bilimsel bulgu** olarak kaydedildi.

## 1. Özet

| Sonuç | Değer |
|---|---|
| Karşılaştırılan nicelik | **16** |
| Uyum | **12** |
| Fark | **2** (`SU(2) faktörü`, `γ` işareti) |
| Karşılaştırılamaz | **2** (operatör normalizasyonu; genlik işareti yazımı) |
| Çözülmemiş bulgu | **2** (D1, D2) |

## 2. Uyum sağlanan 12 nicelik

log-diverjan desen sayısı (2), UV-sonlu desen (4), A1 uyumlu desen (6), `a` değerleri `[2,2]`,
kutup katsayısı (12), flavour yapısı `Re tr[C_dY_d†Y_dY_d†]`, renk faktörü (3), kütle bağımsızlığı,
`Z` işareti, kanonik karar, benchmark kararı, tam belirtilmiş kanonik girdi sayısı (1/16).

## 3. Bulgu D1 — `γ` işareti / iç tutarsızlık

| | Q53 | Q54 |
|---|---|---|
| `Z` | `−(12/16π²ε)ReT` | `−(12/16π²ε)ReT` (**aynı**) |
| `γ` | **`−24/(16π²)ReT`** | **`+24/(16π²)ReT`** (C-a) veya `−24` (C-b) |
| Kendi kuralı | `γ = −2Δ` | `γ = ∓2Δ` |

Q53'ün `(Z, γ)` **çifti kendi kuralıyla çelişir**: `Z^{(1)} = −12` ise `γ = −2Δ = +24` olmalıdır.
Tutarlı çiftler: **(C-a)** `Z = −12/ε, γ = +24` veya **(C-b)** `Z = +12/ε, γ = −24`.
**Büyüklük `|γ| = 24` her iki durumda da doğrulanmıştır**; fark **işaret/konvansiyon**
kaynaklıdır ve **çözülmemiş** olarak kaydedilir (Q53 değiştirilmedi).

## 4. Bulgu D2 — ikinci `2`nin kaynağı

| | Q53 | Q54 |
|---|---|---|
| `12 = 2 × 3 × 2` | Dirac `2` × renk `3` × **`ε_{αβ}ε^{αβ} = 2`** | Dirac `2` × renk `3` × **h.c. çifti `2`** |
| SU(2) kontraksiyonu | `2` (izin olarak) | **`1`** (`Σ_α ε_{αβ}ε^{αγ} = −δ_β{}^γ`, iki eksi çarpışır) |
| Çarpım | **12** | **12** (`24 = 2·3·1·2·2`, `/2` operatör norm.) |

Q54, açık indis toplamıyla `ε` kontraksiyonunun `1` verdiğini ve ikinci `2`nin **iki sıralı
desenin (h.c. çifti)** sayısı olduğunu gösterir. **Sayısal sonuç aynıdır**; fark **atıf**
farkıdır → bulgu olarak kaydedilir, düzeltme iddiası **yok**.

## 5. Karşılaştırılamayan 2 nicelik

| Nicelik | Neden |
|---|---|
| Operatör normalizasyonu (`/2`) | Q53 ayrı bir adım olarak raporlamıyor; hattın içinde gizli |
| Genlik işareti yazımı | Farklı işaret zinciri sıralaması; sonuç `−` her ikisinde de aynı |

## 6. Yöntem farkları (bilimsel, sonucu değiştirmeyen)

| Konu | Q53 | Q54 |
|---|---|---|
| Dirac izi | tek motor | **üç bağımsız temsil**, kesirli Gaussian |
| Fermiyon kütleleri | tek `m` | **`m_Q ≠ m_d`** (daha güçlü bağımsızlık testi) |
| İndeks sınıflandırması | A1 uyumlu 6 | **indeks-doğru 4** ile **sıralı 2** ayrıldı |
| Integral | doğrudan | **Feynman parametresiyle** türetildi |
| `24 → 12` | raporlanmıyor | **fonksiyonel türevle** (`∂⁴(H†H)² = 2T`) kanıtlandı |

## 7. Karar

**Bağımsız benchmark doğrulandı** (katsayı 12, flavour yapısı, kütle bağımsızlığı).
**İki atıf/işaret bulgusu açık** ve Q53 paketi değiştirilmedi.
İki-ilmek hesabına geçiş için **Q53'ün bir-ilmek katsayısı artık bağımsız olarak doğrulanmıştır** —
ancak D1 ve D2 konvansiyon seçimiyle kapatılmalıdır (Q53'te düzeltme **yapılmadı**, bu Q54'ün
görevi değildir).
