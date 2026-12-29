# O4.5 — Araştırma Önceliği Kararı

**Paket:** `validation/v2.7.10_o45_scientific_closure` · **Seçilen: S1**

---

## 1. Üç aday

| Aday | Soru | Tip | Yeni teori | Yanlışlanabilir | Maliyet | Bağımlılık |
|---|---|---|---|---|---|---|
| **S1** | psi_min sonrasi kuvartik doyumun ve iki-alan (A dali) geri tepmesinin hesaplanmasi: dogrusal genlik buyumesi fiziksel olarak neye donusuyor? | matematik + sayisal (mevcut donmus altyapi) | HAYIR | EVET | dusuk-orta (tek modul, tek temsilci geometri, ODE seviyesi) | — |
| **S2** | Kuantum tohumlamanin klasik analize dahil edilmesi: psi = 0 birincil kolunda psi uretimi mumkun mu? | fizik/teori (stokastik enflasyon veya kuantum durum kurulumu) | EVET | EVET | yuksek (yeni formalizm, yeni on-kayit) | S1 |
| **S3** | Enerji aktarim oraninin fiziksel taniminin yeniden kurulmasi (R_Q'nun pencere ve lineer tani bagimliligindan kurtarilmasi) | metodoloji | HAYIR | HAYIR | orta | S1 |

## 2. Adayların gerekçeleri

### S1

O4 zincirinin butun fiziksel icerigi bu soruya baglidir: O4.4.3 pencerenin %96.8'inde dogrusal rejimin gecersiz oldugunu gosterdi, yani mevcut 8 VALID satirin 'buyume' ifadesi dogrusal bir ifadedir. Doyum hesabi bu ifadeyi fiziksel bir sonuca cevirir veya curutur.

### S2

Birincil kolun tek fiziksel sorunudur; ancak mevcut klasik zincirin disinda yeni bir formalizm gerektirir ve S1'in sonucu olmadan yorumlanamaz.

### S3

R_Q'nun yakinsamadigi ve lineer tani oldugu gosterildi; yeni bir tanim ancak dogrusal olmayan evrim bilindikten sonra anlamli olur, yoksa tanim keyfi kalir.

## 3. Seçim: **S1**

> **psi_min sonrasi kuvartik doyumun ve iki-alan (A dali) geri tepmesinin hesaplanmasi: dogrusal genlik buyumesi fiziksel olarak neye donusuyor?**

### 3.1 Gerekçe

1. S1, mevcut 8 VALID satirin fiziksel statüsünü belirleyen tek sorudur; O4.4.3 pencerenin %96.8'inde dogrusal rejimin gecersiz oldugunu gosterdi.
2. S1 mevcut donmus altyapiyla (Phi arka plani + psi ODE'si) yapilabilir; yeni formalizm, yeni on-kayit veya gate degisikligi gerektirmez.
3. S1 yanlislanabilir: doyum genligi psi_min mertebesinde kaliyorsa O4'un fiziksel yorumu zayiflar; buyuk olcude asiyorsa geri tepme zorunlu hale gelir.
4. S2 yeni teori (kuantum/stokastik formalizm) ve yeni on-kayit ister; S3 ise S1'in sonucunu girdi olarak kullanir. Ikisi de S1'e baglidir.
5. S1'in kapsami dardir: tek temsilci geometri (V0=1e63, m_psi=1e13, lambda=0.01) ve tek pencere; genis tarama YAPILMAZ.

### 3.2 Neden S2 değil?

S2 (kuantum tohumlama) birincil kolun **tek** fiziksel sorusudur ve uzun vadede en temel sorudur.
Ancak: (i) yeni bir formalizm (stokastik enflasyon veya kuantum durum kurulumu) gerektirir,
(ii) yeni bir ön-kayıt gerektirir, (iii) **S1'in sonucu olmadan yorumlanamaz** — kuantum tohumunun
klasik evrimde neye dönüştüğü bilinmeden tohumlama tartışması spekülatif kalır.

### 3.3 Neden S3 değil?

S3 (aktarım tanımının yeniden kurulması) metodolojiktir ve yanlışlanabilir bir fiziksel öngörü
üretmez. Ayrıca O4.4.3, `R_Q`'nun lineer tanı olduğunu gösterdi; yeni bir tanım ancak **doğrusal
olmayan evrim bilindikten sonra** anlamlı olur — yoksa tanım keyfi bir seçim olur.

## 4. Seçilen sorunun kapsamı ve sınırları

| Öğe | Karar |
|---|---|
| Kapsam | ψ_min sonrası kuvartik doyum + iki-alan (A dalı) geri tepme |
| Geometri | **tek** temsilci satır (V₀ = 1e63, m_ψ = 1e13, λ = 0.01) |
| Geniş tarama | **YOK** |
| Yeni ön-kayıt | gerekmez |
| Kapı durumu | **değişmez** |
| P01 | **başlatılmaz** |
| Yanlışlama ölçütü | doyum genliği ψ_min mertebesinde mi, yoksa kat kat üstünde mi? |

S1 onerilen bir sonraki adimdir; bu pakette CALISTIRILMAMISTIR. Gate durumlari degismez, P01 baslatilmaz.

## 5. Ne beklentisi var, ne beklentisi yok

| Beklenen | Beklenmeyen |
|---|---|
| Doğrusal genlik büyümesinin doyuma uğrayıp uğramadığının ölçülmesi | Fiziksel "gözlem" veya doğrulama iddiası |
| Geri tepmenin (ψ → H) ne zaman önemli hale geldiğinin belirlenmesi | Gate statüsü değişimi |
| `R_Q`'nun doğrusal olmayan karşılığının tanımlanabilirliği | P01'in başlatılması |
| A dalı varsayımının geçerlilik aralığı | Yeni bir evrensel aktarım katsayısı |

## 6. Karar

> Seçilen araştırma sorusu **S1**'dir: *psi_min sonrasi kuvartik doyumun ve iki-alan (A dali) geri tepmesinin hesaplanmasi: dogrusal genlik buyumesi fiziksel olarak neye donusuyor?*

Bu, O4 zincirinin ürettiği kanıtı **fiziksel olarak anlamlı hale getirebilecek** en küçük,
yanlışlanabilir ve mevcut altyapıyla yapılabilir adımdır.
