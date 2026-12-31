# Q60 - Kuantum Başlangıç Durumu, Yeniden Normalleştirilmiş Stres-Enerji ve Geri Tepme Kapanışı

Paket: `validation/v2.7.29_q60_quantum_state_stress_energy_closure`
Şema: `ptum.q60/v1.0` · Motor: `code/ptum_q60_quantum_stress_energy.py` (bağımsız, ASCII)
Kanonik kaynak: `main.tex` (sha256 `0d326d5e...b887daa`, **değiştirilmedi**)

## Ne soruluyor

Kan torik geçişin (Q59) öncesinde ψ alanının kuantum durumu, bu durumun
stres-enerjisi ve o stres-enerjinin arka planı geri tepmesi kanonik kaynakta
**tanımlı mı**, tanımlıysa **hesaplanabilir mi**, ve hesap **kapanıyor mu**?

Q60 yeni bir fizik mekanizması önermez. Üç şeyi yapar:

1. Kanonik metnin kuantum başlangıç durumu için ne söylediğini (ve ne
   söylemediğini) 12 girdi üzerinden envanterler (§S1).
2. Stres-enerjinin UV yapısını ve durum/şema bağımlılığını **bağımsız sayısal
   olarak** ölçer (§S6, §S7).
3. Geri tepme kapanışını 9 adımlı bir matrise bağlar (§S9) ve enerji korunum
   özdeşliğini sayısal olarak doğrular (§S8).

## Başlık sonuçlar (kanıt dosyalarıyla)

| Ölçüm | Değer | Kanıt |
|---|---|---|
| Arka plan yeniden üretimi (Q59'a karşı) | `h_i` rel 1.9e-4, `N_c` rel 5.5e-3, `m_eff²/μ²` rel 1.6e-7 | `Q60_BACKGROUND.json` |
| Mod denklemi iki yol (ψ vs `X=a^{3/2}ψ`) | rel 4.0e-8 | `Q60_MODE_EQUATION.json` |
| Wronskian `W_X=i` sapması | 8.1e-11 | `Q60_MODE_EQUATION.json` |
| Ani frekans (quench) testi `|β|²` | analitik 0.225, sayısal rel 4.8e-15 | `Q60_QUENCH_TEST.json` |
| Çıplak `ρ` UV yapısı `c₄Λ⁴+c₂Λ²+c_ln lnΛ+c₀` | `c₄=6.396e-3` (analitik `1/16π²=6.333e-3`, %1.0), `c₂=32.6`, `c_ln=-8.29e3` | `Q60_STRESS_ENERGY.json` |
| 2. mertebe çıkarma sonrası bastırma | `1e-6 … 1.7e-4` (Λ≤64) | `Q60_STRESS_ENERGY.json` |
| Durum farkı üsleri (B1,B2,B3,B4) | 3.08, -(yakınsak), 3.08, 3.51 | `Q60_STATE_AND_CUTOFF.json` |
| `Λ⁴` katsayısının durum oranı (B1,B2,B3,B4) | -0.4%, 5e-5, -0.4%, **%90** | `Q60_STATE_AND_CUTOFF.json` |
| Enerji korunum özdeşliği (1/6 konvansiyonu) | rel 1.8e-4 (1/2 konvansiyonu: 0.115) | `Q60_ENERGY_EXCHANGE.json` |
| Enerji aktarımı işareti | `FIELD_TO_BACKGROUND`, `dU/dτ=-1.95e4 μ⁵` | `Q60_ENERGY_EXCHANGE.json` |
| `|ρ_ren|/ρ_bg` (Λ=256μ, şemaya bağlı) | 2.0e-16 | `Q60_CLOSURE_MATRIX.json` |
| Kapanış matrisi | 1 MET, 2 PARTIAL, 3 NOT_MET, 2 NOT_STARTED, 1 NOT_CLOSED | `Q60_CLOSURE_MATRIX.json` |

## Durumlar

Birincil: **`QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED`**

İkincil:
`STRESS_ENERGY_RENORMALIZATION_NOT_CLOSED`, `BACKREACTION_CLOSURE_NOT_ESTABLISHED`,
`LATE_TIME_MATCHING_NOT_SPECIFIED`, `ENERGY_TRANSFER_SIGN_COMPUTABLE_BUT_STATE_DEPENDENT`,
`LEADING_DIVERGENCE_COEFFICIENT_MEASURED`

Önceki hükümlerle tutarlılık: v2.5 `RENORMALIZED_STRESS_ENERGY_AUDIT` =
`DEFINED_NOT_CERTIFIED`, v2.6 `SCHEME_DEPENDENCE_TABLE` = `DEFINED_NOT_CERTIFIED`
(11 ölçütten 5'i), v2.4 `INITIAL_STATE_HADAMARD_CLASSIFICATION` = `HOLD`.
Q60 bu hükümleri **değiştirmez**; bağımsız sayısal tanı ekler ve aynı yönde sonuç verir.

## Dosyalar

```
code/ptum_q60_quantum_stress_energy.py   bagimsiz motor (S0-S11, C1-C14 + N1-N20)
evidence/*.json                          16 kanit dosyasi (her sayida metadata)
README.md                                bu dosya
TR-1_YONETICI_OZET.md                    yonetici ozeti
TR-2_KUANTUM_BASLANGIC_DURUMU.md         kuantum baslangic durumu denetimi
TR-3_STRES_ENERJI_RENORMALIZASYONU.md    stres-enerji ve renormalizasyon
TR-4_GERI_TEPME_KAPANISI.md              geri tepme kapanisi + korunum ozdesligi
TR-5_BAGIMLILIK_VE_KABUL_MATRISI.md      bagimlilik / kabul matrisi
TR-6_SINIRLAR_VE_SONRAKI_ARASTIRMA.md    sinirlar ve sonraki arastirma
SHA256SUMS                               manifest (kendisi ve Q60_MANIFEST.json HARIC)
Q60_MANIFEST.json                        manifest ozeti
```

## Çalıştırma

```bash
python validation/v2.7.29_q60_quantum_state_stress_energy_closure/code/ptum_q60_quantum_stress_energy.py
# Q60: 31/31 checks passed, ~27 s (numpy + scipy)
```

Testler (numpy/scipy gerektirmez, yalnızca stdlib):

```bash
pytest tests/test_ptum_q60_quantum_state_stress_energy.py -q
```

## İddia edilmeyenler

- ψ vakumunun tam ve sonlu `<T_μν>`'sinin hesaplandığı,
- geri tepmenin kapatıldığı,
- gözlenebilir bir imza öngörüldüğü,
- Hadamard koşulunun kanonik kaynakta sağlandığı,
- Q59 sayılarının bağımsız olarak yeniden üretildiği (yalnızca karşılaştırma yapıldı).
