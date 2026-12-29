# O4.6 — Kuantum Vakum ile Klasik Homojen Tohum Ayrımı

**Bu belge yeni bir kuantum hesaplama yapmaz.** Yalnızca iki niceliğin neden özdeş olmadığını,
hangisinin modelde tanımlı olduğunu ve hangi ek formalizmin eksik olduğunu kaydeder.

---

## 1. Matematiksel ayrım: ⟨ψ⟩ = 0 ile ⟨ψ²⟩ = 0 aynı şey değildir

Bir skaler alanın mod açılımı
`ψ(x) = ∫ d³k/(2π)³ [ a_k u_k(t) e^{ik·x} + a_k† u_k*(t) e^{−ik·x} ]`
ve vakum durumu `a_k|0⟩ = 0` için:

| Nicelik | Tanım | Vakumda değer |
|---|---|---|
| `⟨ψ⟩` | `⟨0|ψ(x)|0⟩` | **0** (mod fonksiyonlarının toplamı sıfır) |
| `⟨ψ²⟩` | `∫ d³k/(2π)³ · 2·abs(u_k)²` (simetrik) | genel olarak **≠ 0** |
| `⟨ψ̇²⟩` | aynı yapı, `u̇_k` ile | genel olarak **≠ 0** |

`⟨ψ⟩` bir **bir-nokta fonksiyonudur** (alan beklentisi), `⟨ψ²⟩` bir **iki-nokta fonksiyonudur**
(varyans). ψ → −ψ simetrisi altında birincisi işaret değiştirir, ikincisi değiştirmez — bu nedenle
Z₂-simetrik bir vakumda `⟨ψ⟩ = 0` **zorunludur**, `⟨ψ²⟩ ≠ 0` ise **tamamen tutarlıdır**.

**Sonuç 1:** `⟨ψ⟩ = 0` sonucu `ψ = 0` ile özdeşleştirilemez. Birinci ifade bir *beklenti değeri*,
ikincisi bir *alan değeri*dir.

**Sonuç 2:** `⟨ψ²⟩ ≠ 0` sonucu "klasik homojen tohum var" demek değildir. Varyans bir dağılım
genişliğidir; homojen bir klasik alan değeri değildir.

## 2. Vakum varyansı neden kendiliğinden klasik tohum olmaz

| Adım | Gerekli içerik | Modelde durum |
|---|---|---|
| 1 | Kuantum durumu seçimi (hangi mod kümesi, hangi an, sıkıştırılmış mı) | **kısmen var**: birinci mertebe WKB, Wronskian = i (main.tex:745–760) |
| 2 | Vakum çıkarması / counterterm'ler | **yok** — main.tex:5257-5260: "No vacuum subtraction, counterterms, or continuum renormalization are applied" |
| 3 | `⟨ψ²⟩_ren` için sonlu, şemaya bağlı tanım | **yok** |
| 4 | Varyanstan klasik etkin tohuma geçiş (klasikleştirme / ortalama-alan) | **yok** |
| 5 | Etkin tohumun homojen geri tepmeye aktarılması | **yok** |
| 6 | Yaklaşım kontrolü (kuantum düzeltmenin klasik terimlere oranı) | **yok** |

Modelin kendi beyanı 2–6 arasındaki boşluğu doğrular:
> "These are bare first-order adiabatic-WKB Gaussian samples, not a renormalized quantum-seeded
> waterfall… they do not implement quantum commutators, entanglement, or nonlinear quantum
> evolution… is not a physical quantum prediction." — main.tex:5252-5260

ve
> "The single-field inflation module still omits ψ and does not calculate the growth of its quantum
> fluctuations or their backreaction through the crossing." — main.tex:1520-1522

## 3. Doğrusal mod düzeyinde tanımlı olan (ve olmayan)

**Tanımlı:** mod denklemi (main.tex:724–731),
kanonik frekans, birinci mertebe WKB başlangıç koşulu, kanonik Wronskian.

**Tanımlı değil:** bu modların bir *klasik alan beklentisine* dönüşmesi. Mod genliği büyüse bile
homojen beklenti `⟨ψ⟩` Z₂-simetrisi nedeniyle sıfır kalır; kırılma ancak bir kaynak (bias) veya
klasikleştirme varsayımıyla gelir.

## 4. Açıkça yasaklanan çıkarımlar (bu pakette yapılmadı)

| Yasak çıkarım | Neden yasak |
|---|---|
| "Vakum dalgalanmaları ψ üretir" | Mod büyümesi `⟨ψ⟩ = 0`'ı değiştirmez; kaynak yok |
| "⟨ψ²⟩ ≠ 0 ⇒ klasik tohum var" | Varyans ≠ alan değeri; geçiş haritası tanımsız |
| "Lattice başlatıcısı kuantum tohumu üretir" | Kaynak metin bunu açıkça reddeder (bare WKB) |
| "Kuantum geri tepme hesaba katıldı" | main.tex:956: hiçbir kuantum mod geri tepmesi yok |
| "Kontrol kolu (g = 1) bunu gösterir" | Kontrol kolu elle verilmiş bir başlangıç koşuludur |

## 5. Ne gerekiyor (eksik formalizm)

1. `⟨ψ²⟩` için **açık** renormalizasyon şeması ve subtraction noktası.
2. Vakum durumunun **tam** tanımı (hangi mod kümesi, hangi zaman, sıkıştırılmış durum dahil mi).
3. Klasikleştirme/ortalama-alan haritası: `⟨ψ²⟩_ren → ψ_eff(t)` hangi koşulda ve hangi hata
   mertebesinde geçerlidir.
4. Homojen geri tepmenin kontrollü yaklaşımı (in-in, stokastik enflasyon veya Kadanoff–Baym
   arasından **bir** seçim ve gerekçesi).
5. Yaklaşım geçerlilik penceresi: kuantum düzeltmenin `m_eff²ψ + λ_ψψ³` terimlerine oranı.

Bu beş madde **bu pakette kurulmamıştır**; `SONRAKI_ARASTIRMA_SORUSU_O46.md` içinde girdi listesi
olarak `MISSING_INPUT` etiketiyle kayıtlıdır.
