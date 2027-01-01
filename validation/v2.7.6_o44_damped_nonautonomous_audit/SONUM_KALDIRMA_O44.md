# O4.4 — A1: Sönümün Kaldırılması (`ψ = a^(−3/2) χ`)

**Kapsam.** Bu belge yalnızca A1 denetimini belgeler: sönümlü dalga denkleminin sönümsüz bir osilatöre
dönüştürülmesi, dönüşümün iki yönlü doğrulanması ve `Ω²` içindeki üç terimin **işaretlerinin ayrı ayrı**
gösterilmesi. Kaynak: `O44_A_DAMPING.json`.

**Etiket:** `MATHEMATICALLY_PROVEN` (sembolik özdeşlik + iki bağımsız analitik arka planda sayısal doğrulama).

---

## 1. Denetlenen denklem

Projenin kullandığı satır (kaynak `ptum_task1_simulation.py`, `background_equations`, ψ bileşeni; burada
aksiyon terimlerinden yeniden yazılmıştır):

```
ψ̈ + 3 H ψ̇ + m_eff²(Φ) ψ + λ_ψ ψ³ = 0
m_eff²(Φ) = m_ψ² (Φ²/Φ_c² − 1)
```

Doğrusal analiz `λ_ψ ψ³` terimini düşürür. Bu düşürmenin geçerli olduğu aralık:

```
λ_ψ ψ² ≪ |m_eff²|   ⟺   |ψ| ≪ √(|m_eff²|/λ_ψ) ≡ |ψ_min|
```

Yani doğrusal teori ancak `|ψ| < |ψ_min|` olduğu sürece geçerlidir. Bu sınır O4.4'ün merkezî sonuçlarından
biridir (bkz. §5 ve ana rapor, "Matematiksel sınırlar"): doğrusal teorinin geçerlilik tavanı, waterfall
minimumunun kendisidir.

## 2. Dönüşüm ve sonuç

`ψ = a^(−3/2) χ` konur, `ȧ/a = H`, `ä/a = Ḣ + H²` kullanılır. Türevler:

```
ψ̇ = a^(−3/2) (χ̇ − (3/2) H χ)
ψ̈ = a^(−3/2) (χ̈ − 3 H χ̇ − (3/2) Ḣ χ + (9/4) H² χ)
```

Yerine koyup `a^(−3/2)` sadeleştirilir:

```
χ̈ + [ m_eff² − (3/2) Ḣ − (9/4) H² ] χ = 0
Ω²(t) = m_eff²(t) − (3/2) Ḣ(t) − (9/4) H²(t)
```

Sembolik çıktı (`O44_A_DAMPING.json → symbolic_damping_removal.omega2`):

```
−9·H(t)²/4 + m2(t) − 3·Derivative(H(t), t)/2
```

**İleri yön (ψ → χ):** `forward_identity_holds = True`.
**Geri yön (χ → ψ):** `χ = a^(3/2) ψ` ifadesi `χ̈ + Ω²χ = 0` denkleminde yerine konup `a^(−3/2)` ile
çarpıldığında orijinal denklem geri elde edilir; `reverse_identity_holds = True`. Yani dönüşüm tersinirdir,
bilgi kaybı yoktur.

## 3. Üç terimin işaretleri — ayrı ayrı

| Terim | İşaret | Neden |
|---|---|---|
| `m_eff²(Φ)` | `|Φ| < Φ_c` için **negatif**, `|Φ| > Φ_c` için pozitif, `Φ = Φ_c`'de sıfır | `m_ψ²(Φ²/Φ_c² − 1)` |
| `−(9/4) H²` | **her zaman ≤ 0** | `H² ≥ 0`, katsayı sabit; istisnası yok |
| `−(3/2) Ḣ` | **her zaman ≥ 0** | Einstein: `Ḣ = −(ρ+p)/(2M_Pl²) = −(Φ̇²+ψ̇²)/(2M_Pl²) ≤ 0` |

Einstein bağıntısı yerine konduğunda (`omega2_einstein`):

```
Ω² = m_eff² + (3/4)(Φ̇² + ψ̇²)/M_Pl² − (9/4) H²
```

Bu, "sönüm tek işaretli bir düzeltmedir" okumasının **yanlış** olduğunu gösterir: Hubble sürtünmesi frekansa
negatif, Hubble'ın yavaşlaması (`Ḣ < 0`) pozitif katkı verir. İkisi aynı büyüklük mertebesindedir
(`Φ̇²/M_Pl² ~ H²` yavaş yuvarlanmada), bu yüzden `−9H²/4` terimi baskın kalır; ama ilke olarak işaret
belirsizdir ve ayrı ayrı raporlanmalıdır.

## 4. Sönüm tachyonu ne zaman etkisizleştirir?

`Ω² ≥ 0` olması (yani χ'nin üstel büyüyememesi) için gerekli ve yeterli koşul:

```
|m_eff²| ≤ (9/4) H² + (3/2)(−Ḣ) = (9/4) H² + (3/4)(Φ̇² + ψ̇²)/M_Pl²
```

Yavaş yuvarlanma sınırında (`Φ̇²/M² ≪ H²`):

```
|m_eff²| ≲ (9/4) H²   ⟺   m_ψ √(1 − Φ²/Φ_c²) ≲ (3/2) H
```

En elverişli noktada (`Φ = 0`, `|m_eff| = m_ψ`) bu:

```
m_ψ ≲ 1.5 H
```

**Okuma.** Tachyonik kararsızlığın sönüm tarafından nötralize edilmesi için gereken tek koşul, kütlenin
Hubble oranına göre `1.5 H`'den küçük olmasıdır. Bu, kampanya ızgarasında kütle oranına bağlı olarak
gerçekleşir veya gerçekleşmez; O4.4'ün satır tablosunda `Ω²_negatif_kesir` ve `H_ölçek_bozunumu` sütunları
tam bu karşılaştırmayı ölçer.

## 5. Sayısal doğrulama

İki analitik arka planda (PTUM değil, keyfî test arka planları) orijinal denklem ile χ-denklemı ayrı ayrı
entegre edilip `ψ = a^(−3/2) χ` kimliği sınandı:

| Arka plan | `m²` | maks. bağıl fark |
|---|---|---|
| de Sitter (`H = 1`, `a = e^t`) | `−0.49` | `1.45e−12` |
| Madde çağı (`H = 2/(3(1+t))`, `a = (1+t)^(2/3)`) | `−0.49` | `9.95e−12` |

Her iki durumda da fark entegrasyon toleransı mertebesindedir (`DOP853`, `rtol = 1e−12`).

## 6. Varsayımlar ve geçerlilik

| Varsayım | İfade | İhlal edilirse |
|---|---|---|
| Homojen FLRW | `H = H(t)` yalnızca zamana bağlı; uzaysal eğrilik yok | dönüşüm `a(t)` yerine `a(t,x)` gerektirir, kimlik bozulur |
| Kanonik kinetik terim | `½ψ̇²` | kinetik terim yeniden ölçeklenirse sönüm katsayısı `3H` olmaktan çıkar |
| Doğrusal ψ | `λ_ψψ³` düşürüldü | `|ψ| ≳ |ψ_min|` olduğunda `dE/dt` içine `−λ_ψψ³ψ̇` terimi girer (bkz. `ENERJI_EVRIMI_O44.md`) |
| `a > 0` | ölçek faktörü pozitif | — (tanım gereği) |
| Metrik işareti `(+,+,+,+)` | `3Hψ̇` işareti buna bağlı | `(−,+,+,+)` ile sönüm `−3Hψ̇` olur, `Ω²`'nin `H²` katsayısı değişir |

**Karşı örnek / sınır durumu.** `H = 0` sabit ise `Ω² = m_eff²`: dönüşüm totolojik hale gelir, sönüm yoktur.
Saf de Sitter'de (`Ḣ = 0`) `Ω² = m_eff² − (9/4)H²` olur ve `m_ψ < 1.5H` için büyüme tamamen durur — bu,
"de Sitter uzayında tachyonik kütle kararsızlık üretmez" ifadesinin tam kanıtıdır.

## 7. Sonuç

1. `ψ = a^(−3/2) χ` dönüşümü **birebir** ve **tersinirdir** (`MATHEMATICALLY_PROVEN`).
2. Sönümün frekansa katkısı tek işaretli değildir: `−(9/4)H² ≤ 0` ve `−(3/2)Ḣ ≥ 0` (`MATHEMATICALLY_PROVEN`).
3. Tachyonun sönüm tarafından nötralize edilme eşiği `m_ψ ≲ 1.5 H`'dir; bu, satır tablosunda doğrudan ölçülür.
4. Doğrusal teori `|ψ| < √(|m_eff²|/λ_ψ) = |ψ_min|` aralığında geçerlidir; bu sınır aynı zamanda waterfall
   eşiğidir, yani doğrusal analiz waterfall'u **çözemez** (bkz. ana rapor "Matematiksel sınırlar").
