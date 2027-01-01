# Sayısal Doğrulama (Q57)

## 1. Sistem

Boyutsuz değişkenler `φ = Φ/M_Pl`, `s = ψ/ψ_0`, `τ = μt` (μ, QFA ile aynı: `Φ = 0.99Φ_c` probe'u).
İkinci mertebeden bağlı sistem (numpy/scipy gerekmez; motor ASCII ve tek dosya):

```
φ'' + 3hφ' + A f'(φ) + C φ s² = 0
s'' + 3h s'  + E(κφ² - 1) s + s³ = 0
h²  = (1/3)[φ'²/2 + A f(φ) + ε_ψ(½s'² + ½g s² + ¼s⁴)]
A = 847.518, C = 1.734e-10, E = 50.25, κ = 1.027570, ε_ψ = 3.356e-12
```

Eşik-eşleşmeli IC: `φ = Φ_c`, `u₀ = -4.0407` (`K_end/V_0 = 0.00963246`, main.tex:1491).
Bu IC'den `h(0) = 2.857217` elde edilir → `3H_c/(2μ) = 4.285825`, QFA kaydıyla **birebir**.

## 2. Koşular (21)

| grup | sayı | amaç |
|---|---|---|
| referans (`s₀=1`) | 1 | tam teşhis seti |
| seed taraması `s₀ ∈ {0, 1e-3, 0.1, 1, 2, 5, 20, 100, 200, 1000}` | 10 | genlik/kuartik eşiği |
| yakıt IC taraması (`φ₀ ∈ {0.95,1,1.05}Φ_c`, `u₀ ∈ {0,∓2,-8}`) | 7 | IC duyarlılığı |
| çözücü (DOP853/RK45/Radau) | 3 | yöntem bağımsızlığı |
| tolerans (`1e-8, 1e-10, 1e-12`) | 3 | tolerans duyarlılığı |
| çıktı ızgarası (4001/16001/64001) | 3 + 3 | ızgara duyarlılığı |
| geri tepkime kapalı | 1 | Φ etkisi |
| Minkowski kontrolü (`H=0`) | 4 | varsayımsal kontrol |

Her koşunun çözücü ayarları (`method`, `rtol`, `atol`, `n_out`, `nfev`) JSON'da kayıtlıdır;
**başarısız çözüm yoktur**.

## 3. Korunum ve kimlik kontrolleri

| kontrol | sonuç |
|---|---|
| zincir kuralı artığı (EOM ile, tüm koşular) | `≤ 2.74e-16` |
| toplam enerji korunumu (sonlu fark, etkin bölge) | `9.86e-2` (referans), `7.09e-2` (en kötü, 64001 nokta) |
| FD artığının ızgara yakınsaması (en kötü koşu) | `6.79e-1 → 1.78e-1 → 7.09e-2`, gözlenen mertebe `p ≈ 0.97` |
| ψ süreklilik denklemi (S3, rastgele durumlar) | `4.2e-16` |
| Φ süreklilik denklemi | `9.7e-16` |
| toplam korunum (S3, FD) | `2.6e-8` |
| Φ geri tepkimesi (`|Δφ|/φ_c`) | `1.29e-10` |

**Yorum:** zincir kuralı artığı makine duyarlığındadır; yani çözülen ODE ile enerji kimliği
**aynı denklemdir**. Sonlu fark artığı ise çıktı ızgarasının fonksiyonudur, ızgara inceldikçe
birinci mertebede küçülür. Kanonik metin de aynı ayrımı yapar (makalede zincir kuralı artığı
`1.20e-10`, FD artığı `3.72e-2` ve "output-grid-sensitive"): iki teşhis **birbirinin yerine
geçmez**.

## 4. Çözücü / tolerans / ızgara bağımsızlığı

| çalışma | `ψ_max` yayılımı (göreli) |
|---|---|
| 3 integratör (DOP853/RK45/Radau) | `1.6e-14` (sınıflandırma **aynı**) |
| 3 tolerans (1e-8/1e-10/1e-12) | `0.0` |
| 3 ızgara (4001/16001/64001) | `1.3e-6` |

## 5. Temel sayısal bulgular

| `s₀/ψ_0` | sınıf | `R₄` (kuyruk) | `w` (kuyruk) | `ψ_max/ψ_0` | `∫Q dt` [GeV⁴] |
|---|---|---|---|---|---|
| 0 | `TRIVIAL_ZERO_SEED_INVARIANT` | 0.000 | -1.000 | 0.0 | `0` |
| 1e-3 | `ADIABATIC_TRACKING_OF_MINIMUM` | 0.328 | +0.045 | 9.5 | `-1.17e51` |
| 0.1 | aynı | 0.332 | -0.042 | 9.2 | `-1.22e51` |
| 1 | aynı | 0.333 | +0.015 | 8.6 | `-7.16e51` |
| 2 | aynı | 0.334 | +0.002 | 8.5 | `-8.54e51` |
| 5 | aynı | 0.333 | -0.021 | 8.0 | `-2.36e52` |
| 20 | aynı | 0.326 | +0.034 | 20.0 | `-1.49e53` |
| 100 | aynı | 0.407 | +0.411 | 100.0 | `-3.12e54` |
| **200** | **`QUARTIC_CANDIDATE`** | **0.623** | **+0.375** | 200.0 | `-1.24e55` |
| **1000** | **`QUARTIC_CANDIDATE`** | **0.912** | **+0.332** | 1000.0 | `-3.07e56` |

**Kritik seed:** `R₄` 0.5'i `s₀ ∈ (100, 200) ψ_0` aralığında geçer; üst uçta gereken uyarma
enerjisi `1.58e58 GeV⁴`, o koşudaki toplam enerji alışverişi `1.24e55 GeV⁴` → oran `8.8e-4`.

**Kanonik ölçekli seedlerde (≤ 5ψ_0) kuartik aday yoktur**; alan anlık minimumu izler
(`ψ/ψ_0,loc → 1.00`) ve küçük kuadratik salınımlar yapar (`w ≈ 0`, madde benzeri) — bu, kanonik
metnin "minimum civarındaki salınımlar kuadratiktir, w ≈ 0" ifadesiyle uyumludur (main.tex:640-667).

## 6. Yakıt IC duyarlılığı

`φ₀ ∈ {0.95, 1.00, 1.05}Φ_c` ve `u₀ ∈ {0, -2, -4.0407, -8, +2}` için **hepsi**
`ADIABATIC_TRACKING_OF_MINIMUM` (`R₄ = 0.333 ± 0.002`). Yani sonuç yakıt IC'lerine duyarsızdır.

## 7. Uyarılar (sınırlamalar)

1. **Geç zaman patolojisi:** fuel enerjisi tükendikçe `ρ_ψ` (Hilbert) negatif kalır ve toplam
   `ρ` negatife geçebilir → `H² ≤ 0`. Bu, iki-alan kesitinin SM/reheating olmadan geç zamanlarda
   geçersiz olduğunu gösterir. Bu nedenle `H/ω < 1` geç kuyrukta etkinleşme kanıtı sayılmadı.
2. **Kuantum mod yok:** tüm seed'ler klasik ve **kanonik olmayan** elle konmuş değerlerdir.
3. **SM/Higgs/fermiyon dinamiği yok.** Yeni 3B veya Stage-5 kampanyası **başlatılmadı**.
4. Sınıflandırıcı Q57'ye özgü bir `PROPOSED_DIAGNOSTIC`'tir; QFA'nın sınıflandırıcısının yerine
   geçmez.
