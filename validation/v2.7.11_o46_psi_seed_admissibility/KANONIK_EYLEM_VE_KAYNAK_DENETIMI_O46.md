# O4.6 — Kanonik Eylem ve ψ Kaynak Denetimi

**Bu belge yalnızca `main.tex` içindeki yazılı denklemleri ve kapsam beyanlarını denetler.**
Hiçbir yeni denklem türetilmemiş, hiçbir ODE çözülmemiştir.

Kaynak dosya: `main.tex` · sha256 `0d326d5ed388a3bd…` · 6319 satır.
Bütün satır numaraları **çalışma anında** doğrulanır: her çapa `main.tex` içinde tek kez bulunmalı ve
zorunlu tokenlar iddia edilen aralıkta geçmelidir.

---

## 1. Beş ayrı kategori (karıştırılmaması gereken ayrım)

### 1.0 Kanonik eylem ve sektör ayrışımı

`S = ∫ d⁴x √(−g) · L_PTUM^(0)` — main.tex:445–446

Sektör ayrışımı: `L_PTUM^(0) = L_fuel + L_activation + L_DM + L_DE` —
main.tex:439–443

Genel Euler–Lagrange denklemi (eylemden türetim):
`(1/√(−g)) ∂_μ(√(−g) g^{μν} ∂_ν φ) − ∂V/∂φ = 0` —
main.tex:453–454

Aktivasyon sektörü: `L_activation = −½(∂ψ)² − (m_ψ²/2)(αΦ²/E_th² − 1)ψ² − (λ_ψ/4)ψ⁴` —
main.tex:355–359

Etkin kütle karesi: `m_eff²(Φ) = m_ψ²(αΦ²/E_th² − 1)` —
main.tex:363–364


### 1.1 Homojen klasik ψ denklemi

`ψ̈ + 3Hψ̇ + m_ψ²(αΦ²/E_th² − 1)ψ + λ_ψ ψ³ = 0` — main.tex:418–422

μ cinsinden eşdeğer biçim: `ψ̈ + 3Hψ̇ − μ²ψ + λ_ψ ψ³ = 0` — main.tex:638–640

Potansiyel: `V_act(ψ) = ½ m_eff² ψ² + ¼ λ_ψ ψ⁴` — main.tex:615–619

**Terim yapısı:** ψ̈, 3Hψ̇, m_eff²ψ, λ_ψψ³ — dördü de ψ'de **tek** kuvvet. ψ = 0 konulduğunda her
terim sıfırdır; ψ-bağımsız bir toplama terimi yoktur.

### 1.2 Uzaysal gradyanları içeren tam klasik alan denklemi

`ψ̈ + 3Hψ̇ − ∇²ψ/a² + m_eff²(Φ)ψ + λ_ψψ³ = 0` — main.tex:5175–5178

Eşlik eden Φ denklemi: `Φ̈ + 3HΦ̇ + V_eff,Φ + ½ ∂_Φ m_eff²(Φ) ⟨ψ²⟩_V = 0` —
main.tex:5179–5182

Lineer mod denklemi (pertürbasyon düzeyi):
`δψ̈_k + 3H δψ̇_k + (k²/a² + m_eff²(Φ(t))) δψ_k = 0` — main.tex:724–731

Kanonik değişken: `X_k = a^{3/2} δψ_k`, `Ω_k² = k²/a² + m_eff² − (3/2)Ḣ − (9/4)H²` —
main.tex:734–738

**Terim yapısı:** gradyan terimi `−∇²ψ/a²` ψ'de **lineerdir**; ψ ≡ 0 için sıfırdır. Hiçbir uzaysal
türev ψ-bağımsız bir kaynak üretmez.

### 1.3 Φ ve ψ arasındaki çapraz etkileşimler

| Etkileşim | Denklem | ψ'de kuvvet |
|---|---|---|
| `−(α m_ψ²/E_th²) Φ²ψ²` (potansiyel) | main.tex:355–359 | 2 (çift) |
| `+(α m_ψ²/E_th²) Φψ²` (Φ denklemi) | main.tex:412–416 | 2 (çift) |
| `½ ∂_Φ m_eff² ⟨ψ²⟩_V` (lattice Φ) | main.tex:5179–5182 | 2 (çift) |

**Sonuç:** bütün çapraz terimler ψ² ile çifttir. Φ'nin serbest evrimi (Φ geçişi, eşik altına iniş)
ψ denkleminde yalnızca `m_eff²(Φ(t))` **katsayısını** değiştirir; ψ'de tek kuvvetli bir terim
üretmez. Bu nedenle Φ dinamiği tek başına ψ = 0 çözümünü terk ettiremez.

### 1.4 ψ → −ψ simetrisi

Skaler kesimde Z₂ simetrisi **tamdır** — main.tex:1085–1087.

Tam EFT'de Z₂, boyut-5 fermiyon–Higgs operatörü ile **açıkça kırılır** (C_f ≠ 0) —
main.tex:1085–1091.

Açık bias parametrelendirmesi `V_bias = −ε_bias ψ` ve `|ε_bias| < ε_crit` —
main.tex:1188–1197.

**Ama:** kaynak metin renormalize vakum bias'ının **belirlenmediğini** açıkça söyler
(main.tex:1147-1153, 1283-1290). Yani Z₂-kırıcı bir terim *yazılabilir*, ama büyüklüğü ve işareti
verilmediğinden bir kaynak gücü **hesaplanamaz**.

### 1.5 ψ = 0'da sıfır olmayan kaynak terimi

**YOK.** Denetimin sonucu:

| Denklem | ψ-bağımsız terim (kaynak) | Sonuç |
|---|---|---|
| Homojen ψ (S07) | 0 | kaynak yok |
| μ cinsinden ψ (S09) | 0 | kaynak yok |
| Lattice ψ (S23) | 0 | kaynak yok |
| Homojen Φ (S06) | 3 (Φ̈, 3HΦ̇, ∂V/∂Φ) | ψ-bağımlı terim çift → ψ = 0'da sıfır |
| Lattice Φ (S24) | 3 (Φ̈, 3HΦ̇, V_eff,Φ) | ψ-bağımlı terim çift → ψ = 0'da sıfır |

Φ denklemlerindeki ψ-bağımsız terimler **Φ'nin kendi dinamiğidir**; ψ için kaynak değildir.

---

## 2. Kaynak haritası (28 çapa)

| ID | İçerik | Satır aralığı | Çapa satırı | Token |
|---|---|---|---|---|
| `O46-S01` | kanonik eylemin tanımı | 445–446 | 446 | OK |
| `O46-S02` | L_PTUM^(0) sektör ayrışımı | 439–443 | 441 | OK |
| `O46-S03` | genel Euler-Lagrange denklemi | 453–454 | 454 | OK |
| `O46-S04` | aktivasyon sektörü Lagranjiyeni | 355–359 | 359 | OK |
| `O46-S05` | Phi-bağımlı etkin kütle karesi | 363–364 | 364 | OK |
| `O46-S06` | homojen Phi denklemi (çapraz terim dahil) | 412–416 | 416 | OK |
| `O46-S07` | homojen psi denklemi | 418–422 | 422 | OK |
| `O46-S08` | aktivasyon potansiyeli (çift kuyu) | 615–619 | 619 | OK |
| `O46-S09` | homojen psi denklemi (mu cinsinden) | 638–640 | 640 | OK |
| `O46-S10` | tachyonic bant ve büyüme oranı | 644–647 | 645 | OK |
| `O46-S11` | psi=0'in tam klasik çözüm olduğu beyanı | 718–722 | 720 | OK |
| `O46-S12` | lineer pertürbasyon modu denklemi (gradyan dahil) | 724–731 | 731 | OK |
| `O46-S13` | kanonik değişken ve frekans | 734–738 | 738 | OK |
| `O46-S14` | birinci mertebe WKB vakum başlangıç koşulu | 745–755 | 755 | OK |
| `O46-S15` | kanonik Wronskian | 759–760 | 760 | OK |
| `O46-S16` | psi -> -psi simetrisi | 1085–1087 | 1087 | OK |
| `O46-S17` | Z2'yi açıkça kıran boyut-5 operator | 1085–1091 | 1087 | OK |
| `O46-S18` | açık lineer bias parametrelendirmesi | 1188–1197 | 1197 | OK |
| `O46-S19` | termal fermiyon kondensatı (koşullu) | 1294–1304 | 1304 | OK |
| `O46-S20` | termal lineer psi terimi (koşullu) | 1315–1321 | 1318 | OK |
| `O46-S21` | termal bias'in tahmin olmadığı beyanı | 1333–1335 | 1335 | OK |
| `O46-S22` | kuantum dalgalanma kapsam dışı beyanı | 1520–1522 | 1522 | OK |
| `O46-S23` | uzaysal (lattice) psi denklemi | 5175–5178 | 5178 | OK |
| `O46-S24` | lattice Phi denklemi (psi^2 geri tepmesi) | 5179–5182 | 5182 | OK |
| `O46-S25` | lattice başlatıcısının kapsam beyanı | 5251–5260 | 5260 | OK |
| `O46-S26` | artifact bayrağı: vakum tohumlaması yok | 877–882 | 880 | OK |
| `O46-S27` | kuantum mod geri tepmesi kapsam dışı | 954–956 | 956 | OK |
| `O46-S28` | elle tohumlanmış kontrol satırları | 897–902 | 899 | OK |

`all_tokens_ok = True` · eksik token sayısı: 0.

---

## 3. Terim-parite denetimi (ODE çözümü DEĞİL, cebirsel/tekstüel denetim)

Yöntem: denklem metni üst düzeydeki `+`/`−` işaretlerinden bölünür; her terimde **ψ alanının**
kuvvetleri sayılır (`m_ψ`, `λ_ψ`, `ψ₀` gibi katsayı sembolleri ayıklanır). Beklenti:
ψ denklemlerinde *her* terim ψ içermeli ve tek kuvvet olmalı; Φ denklemlerinde ψ-bağımlı terimler
çift olmalı.

| ID | Denklem | Terim sayısı | Beklenen | Sonuç |
|---|---|---|---|---|
| `O46-S06` | eom_Phi_homogeneous | 4 | phi_even_in_psi | GEÇTİ |
| `O46-S07` | eom_psi_homogeneous | 4 | psi_odd | GEÇTİ |
| `O46-S09` | eom_psi_double_well | 4 | psi_odd | GEÇTİ |
| `O46-S23` | lattice_psi_eom | 5 | psi_odd | GEÇTİ |
| `O46-S24` | lattice_Phi_eom | 4 | phi_even_in_psi | GEÇTİ |

### Terim dökümü

**`O46-S06` — homojen Phi denklemi (çapraz terim dahil) (main.tex:412–416)**

Terimler: `\ddot\Phi`; `3H\dot\Phi`; `\frac{\partial V_{\rm eff}}{\partial\Phi}`; `\frac{\alpha m_\psi^2}{E_{\rm th}^2}\Phi\psi^2`

Kuvvetler: [ψ yok], [ψ yok], [ψ yok], [2]

Beklenen: `phi_even_in_psi` → **GEÇTİ**

**`O46-S07` — homojen psi denklemi (main.tex:418–422)**

Terimler: `\ddot\psi`; `3H\dot\psi`; `m_\psi^2\!\left(\frac{\alpha\Phi^2}{E_{\rm th}^2}-1\right)\psi`; `\lambda_\psi\psi^3`

Kuvvetler: [1], [1], [1], [3]

Beklenen: `psi_odd` → **GEÇTİ**

**`O46-S09` — homojen psi denklemi (mu cinsinden) (main.tex:638–640)**

Terimler: `\ddot\psi`; `3H\dot\psi`; `-\mu^2\psi`; `\lambda_\psi\psi^3`

Kuvvetler: [1], [1], [1], [3]

Beklenen: `psi_odd` → **GEÇTİ**

**`O46-S23` — uzaysal (lattice) psi denklemi (main.tex:5175–5178)**

Terimler: `\ddot\psi`; `3H\dot\psi`; `-\frac{\nabla^2\psi}{a^2}`; `m_{\rm eff}^2(\Phi)\psi`; `\lambda_\psi\psi^3`

Kuvvetler: [1], [1], [1], [1], [3]

Beklenen: `psi_odd` → **GEÇTİ**

**`O46-S24` — lattice Phi denklemi (psi^2 geri tepmesi) (main.tex:5179–5182)**

Terimler: `\ddot\Phi`; `3H\dot\Phi`; `V_{{\rm eff},\Phi}`; `\frac12\partial_\Phi m_{\rm eff}^2(\Phi) \langle\psi^2\rangle_V.`

Kuvvetler: [ψ yok], [ψ yok], [ψ yok], [2]

Beklenen: `phi_even_in_psi` → **GEÇTİ**


### Cebirsel parite sondası (ψ değerleri üzerinde, dinamik yok)

| Büyüklük | Değer |
|---|---|
| `ψ̈` kaynağı: `f(ψ) = m_eff²ψ + λ_ψψ³` | f(−ψ) + f(ψ) maksimum kalıntı = **0.0** |
| f(0) | **0.0** |
| gradyan terimi `−k²ψ/a²` at ψ = 0 | **0.0** |
| Φ geri tepme kaynağı `½∂_Φm_eff² ψ²` at ψ = 0 | **0.0** |
| Φ çapraz terim `(αm_ψ²/E_th²)Φψ²` at ψ = 0 | **0.0** |
| Tüm sıfır kalıntıları tam sıfır mı? | **True** |

---

## 4. Ana soruya yanıt

> **Kanonik eylem ve mevcut başlangıç koşulları altında ψ = 0, yalnızca homojen bir özel çözüm
> müdür, yoksa tam klasik alan dinamiğinde de kaynak bulunmadığı için değişmez bir altuzay mıdır?**
>
> **Değişmez bir altuzaydır.** Gerekçe zinciri:
>
> 1. Homojen denklemde bütün terimler ψ-tek → f(−ψ) = −f(ψ) (maksimum kalıntı 0.0).
> 2. ψ = ψ̇ = 0 → ψ̈ = 0; tümevarımla bütün üst türevler sıfır.
> 3. Katsayılar (`m_eff²(Φ(t))`, H(t)) sonlu ve Lipschitz olduğundan Picard–Lindelöf tekliği
>    ψ(t) ≡ 0 verir.
> 4. Uzaysal denklemde `−∇²(0) = 0` ve Φ kaynağı `⟨ψ²⟩_V = 0` → sonuç uzaysal dinamiğe taşınır.
> 5. Φ denklemindeki bütün ψ-bağımlı terimler çift (ψ²) → ψ ≡ 0'da geri tepme kaynağı sıfır.
>
> Bu, "ψ üretilemez" biçiminde bir **fiziksel olanaksızlık iddiası değildir**: yalnızca *yazılı
> klasik eylem ve onun başlangıç koşulları* için geçerlidir. Kuantum düzeyi, renormalizasyon ve
> klasikleştirme bu denetimin kapsamı dışındadır (bkz. `KUANTUM_VAKUM_VE_KLASIK_TOHUM_AYRIMI_O46.md`).

## 5. Sınırlamalar

- Denetim **metin ve cebir** düzeyindedir; hiçbir sayısal evrim yapılmamıştır.
- Yalnızca yazılı klasik kesim (truncation) denetlenmiştir; EFT üstü dolaylı etkiler kapsam dışıdır.
- `m_eff²` ve H'nin sonlu/Lipschitz olması varsayılmıştır (FRW'de H(t) sonludur).
- Z₂-kırıcı operatörün **varlığı** kaydedilmiştir; **büyüklüğü** belirtilmemiştir ve bu belge onu
  bir kaynak olarak kullanmaz.
