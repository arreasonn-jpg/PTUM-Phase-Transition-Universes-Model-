# Q58 — Geri Tepme (Backreaction) Durumu

**Kanıt:** `evidence/Q58_BACKREACTION.json`
**Karar:** `BACKREACTION_NOT_COMPUTABLE` — **5 koşulun 0'ı sağlanıyor**

> İlke: Geri tepme ancak **beş koşul birlikte** sağlandığında "hesaplandı" sayılır. Koşullardan biri
> bile eksikse sonuç "hesaplanamaz"dır; "ihmal edilebilir" yazılamaz.

---

## 1. Beş koşulun tek tek sınanması

| # | Koşul | Sağlandı mı? | Neden |
|---|---|---|---|
| 1 | Renormalize enerji yoğunluğu tanımlı | **HAYIR** | Hiçbir çıkarma/şema uygulanmadı; Q48–Q55'te operatör renormalizasyonu **tamamlanmadı** (Q55: `RENORMALIZATION_CLOSURE_INCOMPLETE`) |
| 2 | Kullanılan şema açık | **HAYIR** | Kanonik kaynakta ψ sektörü için şema/ölçek belirtilmemiş (`NOT_SPECIFIED_IN_CANONICAL_SOURCE`) |
| 3 | Mod integralinin UV davranışı kontrol edilmiş | **HAYIR** | UV ıraksama `~Λ^{4.00}` olarak **ölçüldü**, ama **çıkarılmadı** |
| 4 | Geri besleme arka plan denklemlerine tutarlı eklenmiş | **HAYIR** | Tüm Q58 koşulları ψ'nin **test alanı** kabulüne dayanır; `ρ_ψ` arka plana eklenmedi |
| 5 | Enerji–momentum korunumu sayısal doğrulanmış | **HAYIR** | Renormalize `T^{μν}` tanımlanmadan korunum testi kurulamaz |

```
n_met = 0 ,  n_required = 5  →  BACKREACTION_NOT_COMPUTABLE
```

## 2. Neden bu pakette geri tepme kurulamaz

- ψ, kanonik kaynakta **küçük bir test alanı** olarak ele alınır; `ρ_ψ` Friedmann denklemine
  eklenmemiştir. Test-alanı kabulü, tanım gereği geri tepmeyi **dışlar** — bu bir yaklaşımdır,
  geri tepmenin hesaplanması değildir.
- Geri tepme için `⟨T^{μν}_ψ⟩`'nin **renormalize** edilmesi gerekir. ψ sektörü için çıkarma şeması
  kanonik kaynakta **yoktur**; Q48–Q55 çalışmaları da bu kapanışı **tamamlamamıştır**.
- Renormalize edilmemiş `~Λ⁴` enerji yoğunluğu, fiziksel geri tepme olarak **sunulamaz**.

## 3. Yapılanlar ve yapılmayanlar

**Yapılan (ve yeterli olmayan):**

- `ρ_ψ`'nin büyüklük mertebesinin **kestirimi** (lineer mod genliği `H/2π`'den `ψ_0`'a ulaşma
  süresi `dN ≈ 1.94 e-kat`);
- lineer rejimin **ne zaman bittiğinin** belirlenmesi (`S7` tablosundaki
  `dN_to_reach_psi0_from_H_over_2pi`);
- UV davranışının ölçülmesi (`Λ^{4.00}`).

**Yapılmayan (bilinçli olarak):**

- `ρ_ψ`'yi arka plana geri besleyen ortak çözüm (**yeni kampanya gerekir**, `new_3d_campaign_started = false`);
- nonlineer / 3B evrim;
- renormalize `⟨T^{μν}_ψ⟩` inşası;
- herhangi bir "geri tepme yüzdesi" veya "ihmal edilebilirlik" iddiası.

## 4. Lineer rejimin kırılma noktası

| Nicelik | Değer | Anlamı |
|---|---|---|
| mod genliğinin `ψ_0`'a ulaşması | `dN ≈ 1.94` e-kat | lineer analiz bu andan sonra **geçersiz** |
| hızlı büyüme sonrası lineer pencere | `≈0.10` e-kat | Floquet bantları ayrıştırılamaz |
| büyüme durdurma eşiği (kodda) | `e^{40}` | sayısal güvenlik sınırı, fiziksel eşik değil |

Bu andan sonrası **lineer analizle hesaplanamaz**; 3B/nonlineer evolüsyon gerekir. Bu paket böyle bir
kampanyayı **başlatmamıştır** ve başlatmayacaktır (kapsam dışı).

## 5. Q48–Q55 ile ilişki

Bu paket, Q48–Q55'te tamamlanmayan renormalizasyon girdilerini **"tamamlanmış" gibi sunmaz**.
Aksine, geri tepmenin hesaplanamamasının **birincil nedeni** olarak kaydeder:

```
Q55 kararı: RENORMALIZATION_CLOSURE_INCOMPLETE
→ Q58: geri tepme için gerekli 1., 2., 3. ve 5. koşullar bu nedenle sağlanamaz.
```

## 6. Doğru ifade biçimleri

| Yanlış ifade | Neden yanlış | Doğru ifade |
|---|---|---|
| "Geri tepme ihmal edilebilir" | Hesaplanmadı; ihmal edilebilirlik bir hesap sonucudur | "Geri tepme **hesaplanamaz** (0/5 koşul)" |
| "Geri tepme `O(ρ_ψ/ρ_Φ)` kadardır" | Oranın kendisi renormalize değil | "Mertebe kestirimi yapıldı, geri tepme hesaplanmadı" |
| "Test alanı yaklaşımı geçerlidir" | Geçerliliği kanıtlanmadı | "Test alanı **kabulü** kullanıldı; geçerlilik aralığı kanıtlanmadı" |
| "Q48–Q55 renormalizasyonu tamamdır" | Q55 kararı bunun tersini söyler | "Renormalizasyon kapanışı **tamamlanmadı**" |

## 7. Karar

```
BACKREACTION_NOT_COMPUTABLE
```

Geri tepmeyi hesaplamak için gereken minimum ek girdiler: (i) ψ sektörü renormalizasyon şeması ve
ölçeği, (ii) çıkarma prosedürünün açık tanımı, (iii) `ρ_ψ`'nin arka plana tutarlı eklenmesi,
(iv) renormalize `T^{μν}` üzerinden korunum testi. Bunlar `Q58_INPUT_INVENTORY` içinde
`NOT_SPECIFIED` / `NOT_COMPUTABLE` olarak listelenmiştir.
