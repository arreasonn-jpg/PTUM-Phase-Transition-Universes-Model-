# Q76 — Sınırlamalar

Bu dosya **Q76'nın neyi kanıtlamadığını** listeler. Bir kampanyanın sınırlarını
yazmak, sonuçlarını yazmak kadar zorunludur.

## 1. Fiziksel sınırlar (modelin kendisinden)

| # | sınırlama |
|---|---|
| L1 | **FRC-1 çıpasızdır.** `δm_ψ²`'nin sonlu kısmı serbesttir. Q76 hiçbir sayısal değer seçmedi; `c_ψ < 1` yalnızca öz-tutarlılık sınırıdır, ölçülmüş değer değildir. |
| L2 | **6 bağımsız sonlu parça** vardır (genel metrik) ve **hiçbiri** fiziksel olarak sabitlenmemiştir. Homojen arka planda bu sayı 3'tür. |
| L3 | **`⟨ψ²⟩_ren` ve `⟨T_μν⟩_ren` HESAPLANAMAZ.** Bu bir hesaplama eksiği değil, yapısal bir eksikliktir. |
| L4 | Seviye-2 geri tepkime yoktur; seviye-3 (öz-tutarlı semiklasik arka plan) yoktur ve olamaz. |
| L5 | **Başlangıç durumu bir seçimdir.** Bunch-Davies derin ufuk içinde adyabatik (parçacıksız) durumdur; başka bir durum da meşrudur ve sonuç onunla değişir (`evidence/Q76_C4_STATE_DEPENDENCE.json`). |
| L6 | `P(k) ≤ 0` bölgesinde **adyabatik çıkarım tanımsızdır**; orada hiçbir çıkarma iddiası yapılmadı. Taşyonik bant tam da şelalenin yaşadığı yerdir. |
| L7 | Seviye-1 tanılar (`64.84`, `8.04`) **kesmeye bağımlıdır** ve çıplak niceliklerdir. Divergence ölçerler, fiziksel etkiyi değil. |
| L8 | Kuantum düzeltmeli hiçbir kozmolojik gözlenebilir mevcut değildir. |
| L9 | Hiçbir gözlemsel veri karşılaştırması yapılmadı (kullanılan tek veri-girdisi ağaç seviyesi `A_s` normalizasyonu ve EFT norm sınırıdır). |

## 2. Yöntemsel sınırlar

| # | sınırlama |
|---|---|
| M1 | **Klasik arka plan** doğrulandı; kuantum düzeltmeli arka plan doğrulanamadı (L3). |
| M2 | Nümerik yakınsama **arka plan ve mod ODE'leri** için gösterildi; `⟨ψ²⟩`'nin UV kuyruğu için gösterilemez (bu fiziksel bir ıraksamadır). |
| M3 | Parametre taraması 8 eksende yapıldı (N_end hedefi, `x_0`, `m_ψ`, `λ_ψ`, `x_c`, ODE toleransı, k örnekleme yoğunluğu, çalışma noktası), fakat **sistematik bir Monte Carlo değildir**. |
| M4 | `Q76_C2_CONVERGENCE.json`'daki yakınsama çalışması 4 momentum çözünürlüğü ve 4 kesme kullanır; daha ince ızgaralar (n > 121) denenmedi (hesaplama maliyeti). |
| M5 | Statü dili iki farklı sözlük içerir: Workstream A–F için `VERIFIED / VALIDATED / …`, ve el yazması mutabakatı için Q75'in altı-değerli sözlüğü. İkisi karıştırılmadı. |
| M6 | Q76, Q67–Q75 raporlarının **sayısal iddialarını** yeniden kanıtlamadı; yalnızca çekirdek 14 iddiayı bağımsız olarak sınadı. |

## 3. Provenance sınırları

| # | sınırlama |
|---|---|
| P1 | Q73 ve Q74'ün `.json` kanıt dosyaları anlık görüntü kırpılmasıyla kayboldu. `.gitignore` satır 40 `*.json` olduğu için izlenmiyorlardı. |
| P2 | Q73 manifesti 31 dosya beyan eder; 16'sı diskte yok. Q74 manifesti 27 beyan eder; 15'i yok. **Hiçbiri üzerine yazılmadı.** |
| P3 | Yeniden inşa edilen kayıtlar `reconstructed=true` taşır ve **asla orijinal olarak sunulmaz**. |
| P4 | Q74'ün `T0e` kontrolü artık bilinçli olarak `false`'tur; `31/31` iddiası bu onarımdan sonra tutamaz. Bu bilimsel bir başarısızlık değildir. |
| P5 | Q76 kendi kanıtını üretir ve `Q71..Q75` paketlerine **hiç yazmaz**; `Q76` kanıtı kaybolursa yalnızca `Q76` iddiaları etkilenir. |
| P6 | İki ayrışık el yazması soyu vardır; hiçbiri kanonik ilan edilmedi. |

## 4. Neyi Q76 **kanıtladı** (kapsamı doğru okumak için)

* klasik arka plan ve alan denklemləri tutarlı (bağımsız iki formülasyon);
* `ε_H = 3X²`, `ψ = χ/a`, `dψ/dN = (u′−u)/a` — sembolik olarak tam;
* UV asimptotu `k_c²m_ψ²/(4π²a⁵)`;
* süreklilik denklemi (koşan kütleli);
* `sign(Q_Φ) = sign(ΦΦ̇)`;
* Q74'ün iki tanısı bağımsız olarak yeniden üretildi.

## 5. Neyi Q76 **kanıtlamadı**

* herhangi bir renormalize niceliğin değerini;
* herhangi bir kuantum düzeltmeli fiziksel öngörüyü;
* FRC-1 için bir çıpa;
* seviye-2 veya seviye-3 geri tepkimeyi;
* el yazmasının hangi soyunun kanonik olduğunu;
* herhangi bir gözlemsel uyumu.
