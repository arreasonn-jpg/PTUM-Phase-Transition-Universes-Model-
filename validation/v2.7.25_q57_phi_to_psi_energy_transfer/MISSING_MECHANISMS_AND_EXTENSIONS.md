# Eksik Mekanizmalar ve Model Uzantıları (Q57)

## A. Kanonik modelde olmayan ve mevcut denklemlerden türetilemeyen mekanizmalar

| ID | mekanizma | neden türetilemez | katsayı atandı mı | Gate etkisi |
|---|---|---|---|---|
| A1 | türev bağlaşması / kinetik karışım (`G^{μν}∂_μΦ∂_νψ`, `ξΦ(∂ψ)²`) | kanonik lagrangian yalnızca `U_Φψ ~ Φ²ψ²` içerir; tek türevli çapraz terim yok | **HAYIR** | NONE |
| A2 | trilinear bozunma kanalı (`σΦψ²`, `σΦψ`) | `ψ → -ψ` simetrisini bozar; kanonik lagrangian simetriktir | **HAYIR** | NONE |
| A3 | eğri uzay bağlaşması (`ξ_φφ²R`, `ξ_H H†HR`) | main.tex:2205-2213 bu terimleri **açıkça dışarıda bırakır** (minimal bağlama) | **HAYIR** | NONE |

## B. Model uzantısı olarak eklenebilecek, ancak kanonik PTUM'a ait olmayan yapılar

| ID | uzantı | metindeki durumu | ne gerekir | katsayı | Gate etkisi |
|---|---|---|---|---|---|
| B1 | etkin sönümün değiştirilmesi (`3H/(2μ) < 1`) | main.tex:946-951, "çözüm senaryosu (a)", **VARSAYIM** | yeni dissipatif sektör veya `ξR`; yeni arka plan integrasyonu | **YOK** | NONE |
| B2 | rescattering ile ψ'yi besleme | main.tex:953-960, "çözüm senaryosu (b)", **VARSAYIM** | kuantum mod geri tepkimesi / nonlineer rescattering; mevcut kodda **yok** | **YOK** | NONE |
| B3 | büyük klasik seed (`≳200ψ_0`) | Q57'de **hesaplandı**: kuartik salınım verir | seed'in fiziksel kaynağı gösterilmeli | **YOK** | NONE |

Bu üç uzantı **hiçbir yerde kanonik sonuç olarak sunulmadı**; hiçbirine sayısal katsayı
atanmadı; hiçbiri Gate durumlarını değiştirmez.

## C. Kanonik olan ama bu kesitte hesaplanamayan mekanizmalar

| ID | mekanizma | kaynak | neden hesaplanamadı | durum |
|---|---|---|---|---|
| C1 | kuantum mod üretimi `δψ_k` (doğrusal waterfall) | main.tex:723-742 | homojen kod mod dinamiğini evrimiyor | `INSUFFICIENT_CANONICAL_INPUTS` |
| C2 | `ψ → SM` perturbatif bozunma `Γ_ψ` | main.tex:2454-2462, 2702 | `Λ`, `g_ψH`, `C_f` sayısal değerleri yok | `INSUFFICIENT_CANONICAL_INPUTS` |
| C3 | SM alanlarının arka plan dinamiği | main.tex:2095-2105 | homojen kod SM alanlarını evrimiyor | `OUT_OF_SCOPE` (Stage-5/3B gerektirir, **başlatılmadı**) |

## D. Q57'nin QFA'ya göre keskinleştirdiği nokta

QFA: "enerji aktarım kanalı modellenmedi". Q57: **kanal kanonik olarak vardır** (`U_Φψ`), fakat

* dissipatif **değildir** (toplam akım sıfır),
* kanonik yokuşta işareti **ψ'den Φ'ye**'dir,
* ψ=0'da **tam etkisizdir**,
* kuartik etkinleşme için gereken uyarmanın yalnızca `~1e-3`'ünü sağlayabilir.

## E. Dürüstlük notu

Yukarıdaki A/B listeleri **öneri** niteliğindedir. Hiçbiri PTUM'un mevcut kanonik iddiası değildir;
"kanonik kaynakta bulunmayan katsayı uydurma" yasağı gereği hiçbirine değer atanmamıştır.
