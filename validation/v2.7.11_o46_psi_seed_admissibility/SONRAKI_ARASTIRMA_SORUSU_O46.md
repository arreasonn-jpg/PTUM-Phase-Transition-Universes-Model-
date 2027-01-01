# O4.6 — Sonraki Araştırma Sorusu

S1'in önkoşulu karşılanmadığı için (`NOT_ADMISSIBLE_IN_CURRENT_MODEL`) sonraki araştırma önceliği,
S1'in **önünü açan** sorudur. Bu soru S1'in yerine geçmez.

> ## `Q46-PSI-SEED-DERIVATION`
>
> PTUM'un kanonik eyleminden ve fiziksel olarak gerekçelendirilmiş bir başlangıç durumundan, psi alanı için sıfır olmayan bir kuantum varyansı veya klasik etkin tohum türetilebilir mi; türetilebiliyorsa bunun klasik homojen geri beslemeye aktarılması hangi kontrollü yaklaşım altında mümkündür?

**S1 ile ilişkisi:** PREREQUISITE (S1'in yerine geçmez, önünü açar)
**Neden şimdi:** S1'in önkoşulu (psi tohumunun kaynağı) karşılanmadığı için S1 doğrudan başlatılamaz. O4.5'in S1 gerekçesi 'mevcut donmuş altyapı' idi; O4.6 bu gerekçenin eksik bacağını gösterir: tohumun kendisi türetilmemiştir.

---

## 1. Gerekli girdiler

| ID | Girdi | Durum | Kaynak |
|---|---|---|---|
| `I1` | Kanonik eylem ve psi denklemi (yazılı) | `PRESENT` | main.tex:355-359, 418-422, 637-640 |
| `I2` | Lineer mod denklemi ve WKB vakum seçimi | `PRESENT` | main.tex:724-760 |
| `I3` | psi vakum durumunun tam tanımı (hangi mod, hangi zaman, hangi sıkıştırılmış durum) | `MISSING_INPUT` | - |
| `I4` | <psi^2> için renormalizasyon şeması ve counterterm'ler | `MISSING_INPUT` | main.tex:5257-5260 (açıkça uygulanmıyor) |
| `I5` | Varyanstan klasik etkin tohuma geçiş haritası (klasikleştirme / ortalama-alan) | `MISSING_INPUT` | - |
| `I6` | Homojen geri tepme teriminin kontrollü yaklaşımı (in-in / stokastik enflasyon / Kadanoff-Baym seçimi) | `MISSING_INPUT` | - |
| `I7` | Gerçekçi arka plan: H(t), Phi(t) ve geçiş süresi (donmuş) | `PRESENT` | O4.4.3 sabitleri (H=1.0510011235636e12, T_c=7.009292710108183e-13) |
| `I8` | m_psi, alpha, E_th, lambda_psi sayısal değerleri ve onların belirsizliği | `PARTIAL` | main.tex:841 (lambda_psi ~ 0.1, psi_0 ~ 1e13 GeV) |
| `I9` | C_f Wilson katsayıları ve renormalize <O_SM> (bias yolu için) | `MISSING_INPUT` | main.tex:1283-1290 (sabitlenmemiş) |
| `I10` | Termal geçmiş / banyo tanımı (termal yol için) | `MISSING_INPUT` | main.tex:1329-1336 |

Özet: **3 PRESENT**, 6 `MISSING_INPUT`
(toplam 10 girdi).

## 2. Gerekli yöntem seçimleri

- hangi kuantum durumunun seçildiği (adiabatik vakum / sıkıştırılmış durum) ve gerekçesi
- renormalizasyon şeması ve subtraction noktası
- klasikleştirme kriteri (örneğin <psi^2>_ren'in homojen alana eşitlenmesi için koşullar)
- yaklaşım kontrolü: kuantum düzeltmenin klasik terimlere oranı ve geçerlilik penceresi

## 3. Yanlışlanabilirlik

- Q46, 'renormalize edilmiş <psi^2> makul bir klasik etkin tohum vermez' sonucuyla yanlışlanabilir.
- Q46, 'kontrollü yaklaşım geçerlilik penceresinin dışında kalıyor' sonucuyla sınırlanabilir.

## 4. Model uzantısı gerektiren ayrı kol

- **`Q46X-MODEL-EXTENSION`** — Kanonik eyleme açık bir Z2-kırıcı lineer kaynak veya stokastik banyo terimi eklenirse psi tohumu nasıl türetilir ve hangi gözlemsel sınırlar bunu dislar?
- Durum: AYRI GELECEK ARASTIRMA KOLU (bu pakette baslatilmaz)
- Neden ayrı: Model uzantısı yeni bir on-kayıt ve yeni doğrulama gerektirir; mevcut kanonik modelin sonucu gibi sunulamaz.

## 5. Sonucu önceden belirlememe garantisi

Mevcut eylemde bulunmayan bir terim eklenerek sonuç önceden belirlenmeyecektir; bu pakette hiçbir yeni terim eklenmemiştir.

Bu pakette:
- hiçbir yeni terim eklenmemiştir,
- hiçbir parametre "makul" diye seçilmemiştir,
- hiçbir ODE/simülasyon çalıştırılmamıştır.

## 6. Bu sorunun S1 ile ilişkisi (özet tablo)

| | S1 | `Q46-PSI-SEED-DERIVATION` |
|---|---|---|
| Tip | matematik + sayısal (mevcut altyapı) | fizik/formalizm |
| Önkoşul | ψ tohumunun kaynağı | kanonik eylemden türetim |
| Durum | `SUSPENDED_PENDING_PREREQUISITE` | yeni öncelik (başlatılmadı) |
| Bu pakette çalışıldı mı? | hayır | hayır |

## 7. Olgunluk göstergesi

Mühendislik/nümerik doğrulama olgunluğu: **%87.0**
(fiziksel girdi tamlığı **%35.0**, 6 `MISSING_INPUT`).
Bu yüzde yalnızca denetim altyapısının tamlığını ölçer; **PTUM teorisinin doğruluğuna veya fiziksel
gerçekliğine dair bir puan değildir.**
