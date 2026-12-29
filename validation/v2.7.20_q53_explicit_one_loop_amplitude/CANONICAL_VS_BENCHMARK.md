# Kanonik PTUM ile Koşullu Benchmark Ayrımı

## 1. İki hat — kesin ayrım

| | **A. Kanonik PTUM** | **B. Koşullu benchmark** |
|---|---|---|
| Girdiler | Yalnızca `main.tex` + doğrulanmış paketler | Kanonik girdiler + **10 açık varsayım** |
| Sonuç | **`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`** | **`CONDITIONAL_BENCHMARK_COMPUTED_NONZERO`** |
| Dosya | `Q53_CANONICAL_DECISION.json` | `Q53_BENCHMARK_DECISION.json` |
| PTUM katsayısı | **yok** | **yok** |
| `Z`, `γ` | **hesaplanamaz** | sembolik ifade |
| PTUM kararı yerine kullanılabilir mi? | — | **HAYIR** |

## 2. Kanonik kararın gerekçesi

16 kanonik girdi tarandı: **1 tam** (KI01: `F_d` tanımı), **3 kısmen** (KI04, KI11, KI16),
**12 hiç belirtilmemiş**.

Belirleyici eksikler:

| Kimlik | Eksik | Neden hesabı engelliyor |
|---|---|---|
| KI02 | `C_d` matris boyutu | kutup katsayısının yapısı belirsiz |
| KI03 | `C_d` texture ve değerleri | `tr[...]` sayıya çevrilemez |
| KI04 | `Y_d` değerleri | aynı |
| KI05 | `Λ` | ölçek ve normalizasyon belirsiz |
| KI06 | MS̄ operator reçetesi | kutup çıkarımı tanımsız |
| KI07 | `d = 4 − 2ε` (dim-5 sektör) | yalnızca skaler çekirdek için var |
| KI09 | `Z_ψ, Z_H, Z_f` | tam `γ` tamamlanamaz |
| KI10 | `CP(ψ)` | A1'in CP statüsü belirsiz |
| KI15 | ADM konvansiyonu | "karışım" tanımı kanonik değil |

## 3. Yapısal (kanonik) gözlemler — sayı gerektirmez

| Kimlik | İfade | Kanıt |
|---|---|---|
| CS1 | `F_d` ve `A1`'in dış alan yapıları farklıdır (2 vs 0 fermiyon) | main.tex:2149-2155; Q50.1 |
| CS2 | `P_R k̸ P_R = 0` ⟹ halka genliği kiralite düzenine göre log-diverjan ya da UV sonlu olur | Dirac cebiri |
| CS3 | A1 dış yapısına 1 ilmekte yalnızca 3-Yukawa halkası ulaşır | bacak/döngü sayımı |
| CS4 | `N_c = 3`, `ε_{αβ}ε^{αβ} = 2` | main.tex:2193 |
| CS5 | Kutup kütleden bağımsızdır | integral özdeşliği |

> **Sınır:** `C_d ≠ 0`, `Y_d ≠ 0` varsayımıyla bu düzenlerde kutbun **var olduğu** kanonik olarak
> söylenebilir; ama bu bir **katsayı** değildir ve kanonik kararı **değiştirmez**.

## 4. On varsayım (benchmark)

| Kimlik | Varsayım | Kaynakta? | Sonuca etkisi |
|---|---|---|---|
| AS1 | `d = 4 − 2ε` + MS̄ benzeri kutup çıkarımı | **hayır** | kutbun varlığı değişmez, sonlu kısım değişir |
| AS2 | `C_d` 3×3 karmaşık, en az bir girişi ≠ 0 | **hayır** | `C_d = 0` ise kutup sıfır |
| AS3 | `Y_d` 3×3 karmaşık, ≠ 0 | kısmen | `Y_d = 0` ise diyagram yok |
| AS4 | Operator normalizasyonu `main.tex:2154-2155` ile aynı | **evet** | ölçekleme |
| AS5 | `m_Q, m_d ≠ 0` (IR regülatör) | kısmen | `m → 0` ile UV ve IR kutupları birlikte kaybolur |
| AS6 | karışım ≡ `ψH⁴` Green fonksiyonundaki kutbun A1 karşıterimiyle soğurulması | **hayır** | başka tanımda giriş tanımsız olur |
| AS7 | `ψ + 4H` yapısındaki tek dim-5 operatör A1'dir | kısmen | başka operatör varsa kutup paylaşılır |
| AS8 | `γ₅` şeması gerekmez | **evet** | sonuç şemadan bağımsız |
| AS9 | alan `Z`'leri katılmaz | **hayır** | tam `γ` eksik kalır |
| AS10 | `CP(ψ)` kutbun büyüklüğü için gerekmez | **hayır** | yalnızca CP yorumu değişir |

Dağılım: **2 kaynakta var** (AS4, AS8), **3 kısmen** (AS3, AS5, AS7), **5 kaynakta yok** (AS1, AS2, AS6, AS9, AS10).

## 5. Yanlış kullanım kalıpları (açıkça yasak)

| Kalıp | Neden yasak |
|---|---|
| "PTUM'da `γ_{A1,F_d} = −24/(16π²)·Re tr[...]` hesaplandı" | Bu **benchmark** ifadesidir; `C_d`, `Y_d` yok. |
| "Kanıtlanmış karışım" | Kanonik reçete yok; yalnızca koşullu hesap var. |
| "`Z` matrisi tamamlandı" | Diyagonal girdiler ve alan `Z`'leri yok. |
| "β fonksiyonu türetildi" | Türetilmedi (bkz. `COUNTERTERM_AND_ANOMALOUS_DIMENSION.md` §4). |
| "Benchmark kanonik eksikleri kapattı" | Kapatmaz; ayrı hattır ve ayrı dosyada durur. |

## 6. Benchmark'ın bilimsel değeri

Benchmark, **nitel** bir soruyu kesin yanıtlar: *böyle bir geçiş topolojik olarak mümkün mü ve
kutup sıfırdan farklı olabilir mi?* Yanıt **evet**'tir ve bu, Q51'in "9/9 yasak" iddiasının
**kanıksız** olduğunu (Q52'nin `NOT_ESTABLISHED` kararını) destekler. Ancak **nicel** bir PTUM
sonucu üretmez.
