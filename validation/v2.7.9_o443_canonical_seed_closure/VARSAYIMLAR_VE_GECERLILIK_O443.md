# O4.4.3 — Varsayımlar, Geçerlilik ve Sınırlar

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure`

---

## 1. Bu paketin YAPMADIĞI şeyler

| Yapılmadı | Neden |
|---|---|
| Yeni fizik | kapsam: yalnızca mevcut kanıtın kanonik tohum açısından kapanışı |
| Fiziksel doğrulama | P01 **BAŞLAMADI**; Aşama-5 **KAPALI** |
| Kuvartik (doğrusal olmayan) evrim | `UNRESOLVED` olarak kayıtlı |
| A dalının iki-alan entegrasyonu | `UNRESOLVED` olarak kayıtlı |
| Kuantum tohumlama | birincil kolda `ψ ≡ 0`; kuantum tohumlama klasik analizin dışında |
| Önceki paketlerin değiştirilmesi | hepsi salt-okunur; 12 JSON kopyası `raw/readonly_input/` altında |
| P01 v1.0 metninin değiştirilmesi | donmuş; SHA256 ile denetlenir |

## 2. Donmuş girdiler (SHA256 kapısı)

| Dosya | SHA256 | Durum |
|---|---|---|
| `ptum_task1_simulation.py` | `c957bbe5aa51eb380247a960e57f3588…` | değişmedi (True) |
| `P01_PREREGISTRATION_v1.0.json` | `e384e6f1a3ab015db298aff2267b68a6…` | değişmedi (True) |

Salt-okunur girdi kopyaları: **12** dosya; manifestle birebir eşleşme:
**True**.

## 3. Ana varsayımlar

| # | Varsayım | Nerede kullanıldı | İhlal edilirse |
|---|---|---|---|
| V1 | Φ arka planı tek-alan, FRW, `V_eff` kod konvansiyonu | §2, §4, §5, §6 | tohum ve `G_nl` değişir |
| V2 | ψ sektörü test alanı; `H`'a geri tepme yok (dal A) | §3 B ekseni, §4 | `UNRESOLVED` (O44-L35) |
| V3 | kuvartik terim doğrusal analizde ihmal | §3 B ekseni, §4 R_Q | §6: pencerenin %96–97'sinde ihlal |
| V4 | `T_c = 6/γ_ref`, `H` Φ_c potansiyelinden | §4, §5 | pencere %3,6 kayar, `R_Q` 5,7 kat değişir |
| V5 | `ρ_norm = 0,99`, `φ_offset = 0,01` | §2, §6 | `G_nl` ve tohum konumu değişir |
| V6 | `m_eff²(Φ) = m_ψ²(Φ²/Φ_c² − 1)` | her yerde | işaret yapısı değişir |

## 4. Geçerlilik alanları

| Sonuç | Geçerli olduğu alan | Dışında |
|---|---|---|
| `Ω²_A`, `Ω²_B`, enerji özdeşliği | her `H(t)`, `m²(t)` (tam) | — |
| Grönwall sınırları | her `H, m²` (keskin değil) | — |
| inf mu_W (W>0, Set B) = alpha(A) | **sabit** katsayılar | değişken katsayıda yalnızca alt sınır |
| `G_nl = −½ln(1−ρ²)` | tam (cebirsel) | — |
| Virial `R_Q = ṁ²/(6Hω²)` | `ω² ≫ H²`, ≥ 10 periyot | PTUM penceresi: **tanımsız** |
| `R_Q` sayısal değeri | lineer tanı, `g > 0` | `g = 0`: 0/0 |
| 21 satırın sınıflandırması | `T_c`/`T_full` pencereleri, verilen IC'ler | başka IC: sınıf değişebilir |

## 5. Dürüstlük kuralları

1. **Etiket taşınmaz.** `MATHEMATICALLY_PROVEN` bir satır, komşu satırın fiziksel geçerliliğini
   kanıtlamaz. A = INVALID olan 7 satır B ekseninde GROWTH'tur; bu matematiktir, fizik değildir.
2. **Geçersiz rejimde sayısal uyum zorlanmadı.** Virial için karşılaştırma PTUM penceresinde
   hiç yapılmadı (`forced_agreement_warning`).
3. **Yakınsamayan sayı tek sayı olarak sunulmaz.** `R_Q` pencere duyarlılığı tablo hâlinde
   verildi; tek bir "net aktarım" değeri iddia edilmedi.
4. **Geri çekmeler korunur.** `O44-6`, `O441-14`, `O442-16` ve `O43-*` geri çekmeleri
   yeniden etkinleştirilmedi.
5. **Bağımsızlık derecesi açıkça yazılır.** `IND-3` (aynı formülün tekrar kodlanması) bağımsız
   doğrulama sayılmaz.

## 6. Kapı durumu

| Kapı | Durum |
|---|---|
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Gate 9 | **NOT MET** |

Aşama-5 **KAPALI** · P01 **BAŞLAMADI** · P01 v1.0 **korundu** · P01 v1.1 **açılmadı**

## 7. Yazılım

| Bileşen | Sürüm |
|---|---|
| Python | 3.11.2 |
| NumPy | 2.4.6 |
| SciPy | 1.17.1 |
| SymPy | 1.14.0 |

Önceki paketlerin modülleri **import edilmedi** (`no_import_of_previous_modules = True`);
tüm girdiler salt-okunur JSON kopyalarından okunur.
