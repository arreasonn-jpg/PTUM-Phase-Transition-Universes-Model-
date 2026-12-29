# O4.6 — Kanonik ψ-Tohumu Kabul Edilebilirliği ve Üretim Mekanizması Denetimi · ANA RAPOR

**Paket:** `validation/v2.7.11_o46_psi_seed_admissibility`
**Kapsam:** O4.5'in seçtiği S1 önceliği için gereken fiziksel başlangıç koşulunun PTUM'un kanonik
birincil kolunda üretilebilir olup olmadığının bağımsız denetimi.

**Yeni fizik YOK · Yeni fiziksel doğrulama YOK · ODE çözümü YOK · simülasyon YOK · parametre taraması YOK.**

**Kapılar (değişmedi):** Gate 5 **NOT MET** · Gate 6 **NOT MET** · Gate 8 **PARTIAL** ·
Gate 9 **NOT MET** · Aşama-5 **KAPALI** · P01 **BAŞLAMADI** · PR #36 OPEN · PR #37 DRAFT.

---

## 1. Yönetici özeti

1. **Kanonik ψ denklemi kaynaksızdır.** Homojen denklemde
   `ψ̈ + 3Hψ̇ + m_eff²(Φ)ψ + λ_ψ ψ³ = 0` bütün terimler ψ'nin tek kuvvetidir; ψ = 0'da her terim
   sıfırdır. ψ-bağımsız bir toplama terimi **yoktur** (main.tex:422).
2. **ψ = 0 yalnızca homojen bir özel çözüm değil, tam klasik dinamiğin DEĞİŞMEZ ALTUZAYIDIR.**
   Uzaysal denklemde `-∇²ψ` terimi ψ'de lineerdir ve ψ ≡ 0 için sıfırdır; Φ denklemindeki bütün
   ψ-bağımlı terimler ψ² (çift) olduğundan geri tepme kaynağı da ψ ≡ 0'da sıfırdır
   (main.tex:5178, 5182).
3. **Φ dinamiği tek başına ψ = 0'ı terk ettiremez.** Çapraz etkileşim
   `-(αm_ψ²/E_th²)Φ²ψ²` ve Φ denklemindeki karşılığı ψ² ile çifttir; Φ'nin serbest evrimi yalnızca
   `m_eff²(Φ(t))` katsayısını değiştirir, kaynak üretmez.
4. **Kararsızlık bir kaynak değil, yükselteçtir.** Tachyonic bant (k/a < μ) verili bir
   perturbasyonun genliğini büyütür; sıfır perturbasyonu sıfırdan çıkarmaz. Kaynak metin bunu
   açıkça yazar: "the zero-field solution remains an exact classical solution even after the
   effective mass changes sign" (main.tex:720).
5. **⟨ψ⟩ = 0 ile ⟨ψ²⟩ = 0 aynı ifade değildir.** Vakum durumunda ⟨ψ⟩ = 0 iken ⟨ψ²⟩ genel olarak
   sıfırdan farklıdır; ancak ikincisi bir iki-nokta fonksiyonudur, klasik homojen alan değeri
   değildir. Varyanstan klasik tohuma geçiş haritası modelde **tanımlı değildir**.
6. **Lattice başlatıcısı kendi beyanıyla "bare WKB Gaussian" örnekleri üretir:** "not a renormalized
   quantum-seeded waterfall", "not a physical quantum prediction" (main.tex:5252-5260). Artefakt
   bayrağı da `quantum_vacuum_seeded=false`'tur (main.tex:880).
7. **Z₂ (ψ → −ψ) skaler kesimde tamdır.** Yalnızca boyut-5 fermiyon–Higgs operatörü (C_f ≠ 0) onu
   açıkça kırar; ancak renormalize vakum bias'ı ve işareti **belirtilmemiştir**, dolayısıyla kaynak
   gücü hesaplanamaz (main.tex:1085-1099, 1147-1153, 1188-1197).
8. **Termal lineer terim koşulludur.** `ΔV_T(ψ) ⊃ Σ y^eff Δ_T⟨f̄f⟩ ψ` tek-ilmek ideal-gaz
   tahminidir ve kaynak metin bunun "PTUM bias veya duvar ömrünün tahmini olmadığını" söyler
   (main.tex:1318-1336).
9. **Kanonik eylemde stokastik gürültü, hafıza çekirdeği veya çevresel banyo yoktur**
   (main.tex:353-359, 446).
10. **Sonuç:** kanonik modelde ψ'yi sıfırdan çıkaran **hiçbir kaynak mekanizması yoktur** →
    S1 önkoşulu **`NOT_ADMISSIBLE_IN_CURRENT_MODEL`**.

## 2. Yöntem ve paket yapısı

| Bölüm | İçerik | Çıktı |
|---|---|---|
| §1 | provenance (bilimsel değerlendirmeden AYRI) | `O46_PROVENANCE.json`, `PROVENANCE_DENETIMI_O46.md` |
| §2 | kanonik kaynak haritası (28 çapa) | `O46_SOURCE_EQUATION_MAP.json`, `KANONIK_EYLEM_VE_KAYNAK_DENETIMI_O46.md` |
| §3 | ψ = 0 değişmez altuzayı (cebirsel parite) | `O46_PARITY_PROBE.json` |
| §4 | 13 mekanizma × 5 etiket | `O46_MECHANISMS.json` |
| §5 | birincil/kontrol kol kapsamı | `O46_ARM_SCOPE.json`, `BIRINCIL_KONTROL_KOLU_KAPSAM_MATRISI_O46.md` |
| §6 | S1 önkoşul kararı | `O46_S1_ONKOSUL.json`, `S1_ONKOSUL_KARARI_O46.md` |
| §7 | sonraki araştırma sorusu | `O46_NEXT_QUESTION.json`, `SONRAKI_ARASTIRMA_SORUSU_O46.md` |
| §8 | değişmezler | `O46_INVARIANTS.json` |
| §9 | 25 iddialık O4.6 defteri | `O46_ADMISSIBILITY_LEDGER.json` |
| §10 | olgunluk ölçütü (mühendislik) | `O46_COMPLETION.json` |

Yeniden üretim: `code/ptum_o46_admissibility.py` — **yalnızca standart kütüphane**, ~0.1 s.

**Not:** makine-okunur JSON alanları ASCII-güvenli Türkçe ile tutulur (araç zincirinde karakter
kaybı olmaması için); rapor metinleri Türkçe imlâ ile yazılmıştır.
Bu modül hiçbir ODE çözmez, hiçbir önceki paketin modülünü import etmez; yalnızca `main.tex` ve
salt-okunur JSON'ları okur.

## 3. Kanonik eylemden çıkan tablo (özet)

| Kategori | Kaynak | Sonuç |
|---|---|---|
| Homojen klasik ψ denklemi | main.tex:422 | tüm terimler ψ-tek → ψ = 0 tam çözüm |
| Tam klasik (uzaysal) alan denklemi | main.tex:5178 | `-∇²ψ` ψ'de lineer; ψ ≡ 0 korunur |
| Φ ile çapraz etkileşimler | main.tex:416, 5182 | hepsi ψ² (çift) → ψ = 0'da kaynak sıfır |
| ψ → −ψ simetrisi | main.tex:1087 | skaler kesimde TAM; yalnızca C_f ≠ 0 kırar |
| ψ = 0'da sıfır olmayan kaynak | — | **YOK** |

## 4. Kararsızlık ile üretimin ayrılması

| Soru | Yanıt |
|---|---|
| Tachyonic bant var mı? | Evet, k/a < μ (main.tex:645) |
| Verili perturbasyonu büyütür mü? | Evet — bu bir **yükselteçtir** |
| Sıfır perturbasyonu sıfırdan çıkarır mı? | **Hayır** |
| Aynı başlangıç verisinden ikinci bir çözüm var mı? | **Yok** (teklik; katsayılar sonlu ve Lipschitz) |
| Kararsızlık bir üretim mekanizması mı? | **Değil** |

## 5. Birincil kol / kontrol kolu (kısa)

| | Birincil kanonik kol | Kontrol kolu |
|---|---|---|
| ψ başlangıcı | `ψ = 0`, `ψ̇ = 0` | `ψ₀/ψ_min = 0.141067`, `g = 1` |
| Q, D | 0, 0 | tanımlı |
| R_Q | 0/0 **tanımsız** | +0.006184314893 |
| ψ üretimi | **gösterilmedi** | tohum **elle verilmiş** — üretim kanıtı değil |
| Fiziksel eşdeğerlik | referans | **KANITLANMAMIŞ** |

## 6. Karar

> **S1 önkoşulu: `NOT_ADMISSIBLE_IN_CURRENT_MODEL`**
>
> Kanonik PTUM eyleminde ψ'yi sıfırdan çıkaran bir kaynak yoktur; ψ = 0 tam klasik dinamiğin
> değişmez altuzayıdır. S1 yalnızca ek — ve açıkça belirtilmemiş — bir kuantum/klasikleştirme
> veya açık Z₂-kırıcı kaynak varsayımıyla başlatılabilir. Bu nedenle S1
> **`SUSPENDED_PENDING_PREREQUISITE`** durumundadır ve "mevcut modelin doğrulanmış devamı"
> olarak sunulamaz.

## 7. Sonraki araştırma sorusu

**Q46-PSI-SEED-DERIVATION** — PTUM'un kanonik eyleminden ve fiziksel olarak gerekcelendirilmis bir baslangic durumundan, psi alani icin sifir olmayan bir kuantum varyansi veya klasik etkin tohum turetilabilir mi; turetilebiliyorsa bunun klasik homojen geri beslemeye aktarilmasi hangi kontrollu yaklasim altinda mumkundur?

Bu soru **PREREQUISITE (S1'in yerine gecmez, onunu acar)**; 6 girdi `MISSING_INPUT` olarak işaretlenmiştir
(ayrıntı: `SONRAKI_ARASTIRMA_SORUSU_O46.md`).

## 8. Tamamlanma özeti

### Tamamlananlar
- Kanonik eylem, potansiyel ve hareket denklemlerinin 28 çapalı kaynak haritası
  (her çapa `main.tex` içinde tek kez bulunduğu çalışma anında doğrulanır).
- ψ denklemlerinin terim-parite denetimi: 5/5 denklem geçti; ψ = 0'da kaynak **yok**.
- ψ = 0'ın değişmez altuzay olduğunun cebirsel kanıtı (teklik + parite + gradyan/geri tepme kontrolü).
- 13 üretim mekanizmasının 5 etiketle sınıflandırılması ve `presence` ayrımı.
- Birincil/kontrol kol ayrımının O4.5 değerleriyle salt-okunur doğrulanması (9/9 kontrol geçti).
- 25 iddialık O4.6 defteri (O4.5'in 45 iddiası değiştirilmedi).
- S1 önkoşul kararı ve sonraki araştırma sorusu + `MISSING_INPUT` listesi.
- Provenance: `TAM DOGRULANDI` (9/9 karar kontrolü).

### Kalanlar
- ψ için kuantum vakum durumunun **tam** tanımı (hangi mod, hangi an, hangi sıkıştırılmış durum).
- ⟨ψ²⟩ için renormalizasyon şeması, vakum çıkarması ve counterterm'ler.
- Varyanstan klasik etkin tohuma geçiş haritası (klasikleştirme / ortalama-alan).
- Homojen geri tepmenin kontrollü yaklaşımı (in-in / stokastik enflasyon / Kadanoff–Baym seçimi).
- C_f Wilson katsayıları ve renormalize ⟨O_SM⟩ (bias yolu için).
- Termal geçmiş / banyo tanımı (termal yol için).

### S1 önkoşul kararı
**`NOT_ADMISSIBLE_IN_CURRENT_MODEL`** — kanonik modelde ψ üretim mekanizması yoktur; S1 mevcut kanonik başlangıç
koşullarında gerekçelendirilemez. (Durum: `SUSPENDED_PENDING_PREREQUISITE`.)

### Bir sonraki araştırma sorusu
**Q46-PSI-SEED-DERIVATION** — ψ için sıfır olmayan kuantum varyansı veya klasik etkin tohum türetimi ve bunun
klasik homojen geri beslemeye aktarılması.

### Mühendislik/nümerik doğrulama olgunluğu
**%87.0** — *yalnızca* denetim altyapısının (kaynak çapalama, parite
denetimi, provenance, defter kapsamı) tamlığını ölçer. **PTUM teorisinin doğruluğuna veya fiziksel
gerçekliğine dair bir puan değildir.** Aynı tabloda fiziksel girdi tamlığı **%35.0**
olarak ayrıca raporlanır; bu iki sayı birbirinin yerine okunamaz.

## 9. Dosyalar

| Dosya | İçerik |
|---|---|
| `RAPOR_O46_PSI_SEED_ADMISSIBILITY.md` | bu rapor |
| `KANONIK_EYLEM_VE_KAYNAK_DENETIMI_O46.md` | eylem, denklemler, satır referansları, parite denetimi |
| `KUANTUM_VAKUM_VE_KLASIK_TOHUM_AYRIMI_O46.md` | ⟨ψ⟩ / ⟨ψ²⟩ ayrımı ve gerekli formalizm |
| `BIRINCIL_KONTROL_KOLU_KAPSAM_MATRISI_O46.md` | kol kapsam matrisi |
| `S1_ONKOSUL_KARARI_O46.md` | karar ve kanıt zinciri |
| `SONRAKI_ARASTIRMA_SORUSU_O46.md` | soru, girdiler, `MISSING_INPUT` |
| `PROVENANCE_DENETIMI_O46.md` | depo bütünlüğü (bilimsel sonuçlardan ayrı) |
| `O46_*.json` (12) | makine-okunur çıktılar |
| `O46_SHA256_MANIFEST.txt` | paket manifesti |
| `code/ptum_o46_admissibility.py` | tek modül (yeniden üretim) |

**Bu rapor bir fiziksel doğrulama değildir.** Kapılar, Aşama-5 ve P01 sınırları değişmedi.
