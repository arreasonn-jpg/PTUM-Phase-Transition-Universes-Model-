# PTUM Faz 0G — Classification Changelog **v1.0.2 → v1.0.3**

- **Tarih:** 2026-12-23 (UTC), Faz 0G.3.
- **Önceki changelog:** `PTUM_FAZ0G_CLASSIFICATION_CHANGELOG_v1.0.2.md` **korunmuştur**; bu dosya onu ezmek için değil, **yalnız bu fazın değişikliğini** kaydetmek için yazılır.
- **Genel beyan:** Bu changelog'taki **hiçbir satır yeni bilimsel kanıt eklemek için değildir**. Tüm değişiklikler mevcut kanıtın **yorum/sınıflandırma kalitesine** yöneliktir. Yeni bilimsel kanıt: **EKLENMEDİ**.
- **Ortam notu:** Önceki rapor dosyaları (~10:51 ortam yeniden-provizyonu) ile silinmiş; önceki sürümler oturum içeriğinden birebir yeniden oluşturulup koruma altına alınmıştır (kanıt-idariası taşımazlar).

---

## Değişen bölümler (her satır: bölüm → eski → yeni → gerekçe → yeni kanıt?)

| # | Değişen bölüm (dosya) | Eski ifade/sınıflandırma | Yeni ifade/sınıflandırma | Gerekçe (düzeltme) | Yeni kanıt eklendi mi? |
|---|---|---|---|---|---|
| 1 | v1.0.2 sınıflandırma, K3 tablosu — **plan lineage** | **VERIFIED (uçlar-pinlenmiş)** | **PARTIAL** — git-içerik zinciri uçları pinli; WT-içerik (`d22e82f7`) hiçbir git-ağaçında olmadığı için WT→git halkası UNRESOLVED | **Düzeltme A:** tam-VERIFIED için zincirin bütün halkaları kanıtlanmalı; çözülmemiş WT halkası varken etiket düşürüldü. Kanıt yoksa etiket yükseltilmez | Hayır — mevcut Faz0H.1 ölçümü yeniden yorumlandı |
| 2 | v1.0.2 sınıflandırma, K3 tablosu — **test_kz lineage** | **PARTIAL (geçişler-pinlenmiş)** | **VERIFIED — yalnızca doğrudan commit bağlantısı kapsamı** (`6ef96322…9723bb9f` = WT içerik, `a14464e4`/`9ada298d` geçişleri, `13eb089` kuyruk) | **Düzeltme A:** doğrudan commit-içeriği bağlantıları ölçüldü → bu kapsam içinde VERIFIED; **kapsam dışı (NPZ producer) ima edilmez** | Hayır — mevcut ölçüm |
| 3 | v1.0.2, K3 tablosu — **yeni ayrım satırları** | Tek "lineage" başlığı altında karışık | **Ayrı satırlar:** `test/source lineage` (VERIFIED) · `plan lineage` (PARTIAL) · `KZ script içerik-lineage` (PARTIAL) · `KZ script producer lineage` (PARTIAL, yalnız dolaylı kanıt) · `NPZ producer lineage` (UNRESOLVED) | **Düzeltme A:** test/source lineage, NPZ producer lineage yerine kullanılamaz; KZ script producer'ı ayrı sınıflandırılır | Hayır |
| 4 | v1.0.2, K3 + §4-C — **f8/f32 ifadesi** | "kanonik sürüm bu dosyaları **üretemezdi** → kanonik-sürüm-üretici **hariç tutuldu** (negatif kanıt)" | **"NPZ dosyalarının mevcut dtype değerleri, kanonik KZ scriptinin doğrudan ve dönüşümsüz çıktı üreticisi olduğu iddiasıyla uyumsuzdur. Arada bir dtype dönüşümü bulunmadığı ayrıca doğrulanmadıkça üretici sürüm kesin olarak dışlanmış sayılmaz."** + NPZ producer = **UNRESOLVED** | **Düzeltme B:** ara dtype-dönüşümü/serileştirme adımı yokluğu doğrulanmadı; kesin dışlama iddiası kanıtı aşıyordu | Hayır |
| 5 | Faz0H.1 §3.3/§3.6 — **settled etki kapsamı** | "mevcut kanıt-gövdesinde sayısal değişiklik **YOK — kanıtlandı**" (geniş) | Yalnız **karşılaştırılan `late_vev_sq` değeri ve ilgili Stage-1 grid'i** için indeks64–80 eşitliğiyle etkisizlik; **diğer kod farklarının veya tüm simülasyon sonuçlarının etkisizliğini KANITLAMAZ** | **Düzeltme B:** kapsam-ütesi genelleme yasak; karşılaştırılmayan büyüklüklere hükm yayılmaz | Hayır |
| 6 | v1.0.2, §2-C + Faz0H.1 §4.2/§6.2 — **8 özgün JSON kayıp ifadesi** | "gerçek **kalıcı kayıp**" / "içerikleri **hiçbir kaynakta yok**" (mutlak) | **"Sekiz özgün pre-loss JSON içeriği, denetlenen mevcut kaynaklarda yeniden elde edilemedi. Hash kayıtları korunmuştur. Kanonik JSON'lar `9ada298d` sürümünde NPZ verilerinden yeniden oluşturulmuştur. Bu dosyalar özgün JSON'ların byte-eşdeğeri olarak kabul edilemez."** +4 ayrı nokta (bulunamama / hash-korunumu / yeniden-oluşturma / byte-eşdeğerlik-kanıtsız) | **Düzeltme C:** yalnız denetlenen kaynaklar hakkında hüküm; tüm tarihsel depolar için mutlak "yok" iddiası kaldırıldı | Hayır |
| 7 | v1.0.2, K1/K4 + §3 — **ayrım notları** | Ayrım kuralları §1'de vardı; kullanım-uyarısı yoktu | §1'e **üç açıklayıcı madde** eklendi: RESOLVED(K1) ≠ RESOLVED(K2); byte-equal(K4) ≠ aynı üretim-geçmişi; kanonik-commit-bulunuşu ≠ aynı üretici-sürüm; ayrıca hash-korunumu ≠ içerik-korunumu | **Çapraz-rapor tutarlılığı (§7):** etiketlerin bağlam dışı okunmasını önlemek | Hayır |
| 8 | v1.0.2, K4 + manifest bölümleri — **kapsam ayrımı** | Manifest29-satır karşılaştırması ile23-dosyalık kanıt-envanteri aynı bölümde anılıyordu | **İki ayrı denetim** olarak etiketlendi: (D1) **Manifest karşılaştırması:**29 = **13 byte-equal +10 içerik-farklı +6 kanonik-karşılığı-yok**; (D2) **Yedek envanteri:** Faz0E'de korunan **23 kanıt dosyası,23/23 kaynak-hedef hash eşleşmesi** (Faz0H.1 batch-1 ile yeniden teyitli). Tablolarda başlıklar ayrıldı | **Düzeltme D:** iki kapsamın karıştırılması13/10/6 toplamını23 ile karıştırma riski taşıyordu | Hayır — her ikisi de mevcut ölçüm/kayıt |
| 9 | (yeni kayıt) Ortam olayı | — | Önceki rapor dosyaları ~10:51 provizyonunda silindi; sürümler oturum içeriğinden yeniden oluşturuldu; yeni dosyalar v1.0.3/v1.0.1 olarak yazıldı | Koruma + şeffaflık (§8: "önceki sürümler korunmalı" yerine getirildi) | Hayır — kanıt değil, süreç kaydı |

## Değişmeyenler (beyan)

- Content object identification: **23/23 RESOLVED** — değişmedi.
- Canonical identity: **17/23 MATCH** — değişmedi.
- #2/#4/#13: **PARTIALLY_UNKNOWN / LINEAGE_UNRESOLVED** — değişmedi.
- Diff sayıları (plan141, kz15, test92, ACCEPTANCE21, CB11), hash listeleri, `29=13+10+6`, PRE_LOSS `8c4c6266…` — değişmedi.
- **Yeni bilimsel kanıt/sonuç/hesaplama: YOK.** Binding'ler (erratum, manifest koşulu, Faz0A koruma, PR #36 merge-yasağı, Gate/Stage durumları): dokunulmadı.

*— Changelog v1.0.3 sonu —*
