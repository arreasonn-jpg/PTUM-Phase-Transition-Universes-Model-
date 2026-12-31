# TR-6 - Sınırlar ve Sonraki Araştırma

## 1. Bu paketin sınırları (açıkça)

1. **Sonlu `<T_μν>` yok.** Ölçülen şey UV yapısı, durum bağımlılığı ve
   bastırma oranıdır. Hiçbir sayı "yeniden normalleştirilmiş vakum enerjisi"
   olarak ilan edilmez.
2. **4. mertebe adiyabatik girdiler yok.** Kanonik metin 2./4. mertebe vakumu
   ve `R²` karşı terim katsayılarını vermiyor (S1: `NOT_SPECIFIED`).
   4. mertebe çıkarma bu pakette **yapılmadı**; bu yüzden "kesme
   bağımsızlığı" testi ancak *bastırma oranı* düzeyinde anlamlı.
3. **Sonlu fark sınırı.** `Ẇ₂` için 5-nokta Richardson kullanıldı; adım
   çalışması %2.5 yayılım veriyor. `Λ ≥ 128μ` satırları **yorumlanmaz**.
4. **Arka plan yeniden üretimi birebir değil.** `τ_c` Q59'dan %0.4,
   `N_c` %0.55 farklı (farklı başlangıç hızı konvansiyonu). Q60 hiçbir yerde
   Q59 sayılarını "bağımsız doğrulandı" diye sunmaz.
5. **Test alanı varsayımı.** ψ, Φ arka planına geri tepmez; bu varsayım
   v2.5'te "bu pencerede birkaç %" olarak sınırlanmış, burada **genişletilmedi**.
6. **Bant (tachyonic) rejiminde adiyabatiklik yok.** S10 ölçümü bunu
   nicelleştirir; bu rejimde hiçbir adiyabatik çıkarma iddiası yapılmadı.
7. **Kesme = fiziksel kesme varsayımı.** `Λ`, `p = k/a` üzerinden fiziksel
   momentum kesmesidir; komütatif kesme kullanılsaydı `ρ` bir `a⁻⁴` çarpanı
   kazanırdı (bu, S6'daki `c₄` değerinin `1/16π²` ile uyuşmasıyla doğrulanan
   seçimdir).

## 2. Kapanış için eksik olan asgari liste

| Eksik | Neden gerekli | Nerede aranmalı |
|---|---|---|
| 4. mertebe adiyabatik durum | sonlu `⟨T_μν⟩` için | kanonik metin (yok) / yeni türetme |
| 4. mertebe çıkarma + `R²`, `R_{μν}R^{μν}` katsayıları | `lnΛ` terimini soğurmak için | v2.6 `DERIVED` seviyesinde |
| Hadamard sertifikası | durumun sınıfı | v2.3/v2.4 (`HOLD`) |
| Reheating modeli + eşleşme kuralı | geç dönem | kanonik metin (yok) |
| Geri tepme denklemi (`H` üzerinde) | kapanış adım 6 | kanonik metin (yok) |
| Gözlenebilir eşleme | fiziksel iddia | Q61+ |

## 3. Sonraki araştırma için somut adımlar (öneri, taahhüt değil)

- **Q61a:** 4. mertebe adiyabatik açılımın (`W₄`) analitik türetimi ve
  `ρ^(4)`, `p^(4)` çıkarması; aynı motorla `Λ` bağımsızlığının **gösterilmesi**.
  Q60'ın altyapısı buna hazır: `freq_series` `Ω²`'nin ilk iki türevini analitik
  veriyor; üçüncü türev için `h''''` gerekir (zincir kuralı kapalı ama uzun).
- **Q61b:** Hadamard sertifikasının Q60 dal setine uygulanması: B2 ve B3 için
  `|β_k|²` üslerinin analitik öngörüyle (`p^{-4}`, `p^{-6}`) karşılaştırılması.
- **Q61c:** Geri tepme denkleminin (`3H²M_Pl² = ρ_Φ + ρ_ψ`) test-alanı
  sınırında çözülmesi ve `|ρ_ψ|/ρ_bg` oranının **şemadan bağımsız** bir üst
  sınırla verilip verilemeyeceğinin araştırılması.
- **Q61d:** `τ_c` çevresinde bant rejiminde çıkarmanın tanımlı olup olmadığı:
  Q59 `κ_crit = 298.926` bandı ile Q60 kesme analizi arasında köprü.

## 4. Bu paketin **yapmadığı** şeyler (tekrar)

- `⟨T_μν⟩`'yi sonlu ilan etmek,
- geri tepmeyi kapatmak,
- "vakum enerjisi şu kadardır" demek,
- Q59/Q58 sayılarını bağımsız doğrulamak,
- önceki paketlerin hükümlerini yükseltmek veya düşürmek,
- `main.tex`'i değiştirmek.

## 5. Yeniden üretilebilirlik

```
python validation/v2.7.29_q60_quantum_state_stress_energy_closure/code/ptum_q60_quantum_stress_energy.py
# Q60: 31/31 checks passed (~27 s, numpy+scipy)
pytest tests/test_ptum_q60_quantum_state_stress_energy.py -q
```

Tüm sayılar `evidence/*.json` içinde, her biri tanım/birim/denklem/kaynak/
başlangıç koşulu/çözücü/tolerans/kalıntı/durum alanlarıyla birlikte kayıtlıdır
(`num()` kayıtları). Manifest: `SHA256SUMS` (25 satır: kod + 7 doküman + 15 kanıt json + test + test yerleşim notu).
