# O4 — Varsayımlar ve İhmal Edilen Terimler

Her varsayım için: **nerede kullanıldı**, **hangi sonucu taşıyor**, **bozulursa ne olur**, **hangi ölçekte
bozulur**. Hiçbir varsayım "küçük" diye yazılmadı; hepsi sayıyla sınırlandı.

---

## §1 Kodun kendi ilan ettiği yaklaşımlar

| # | Varsayım | Kaynak | Neyi taşıyor | Bozulma koşulu |
|---|---|---|---|---|
| A1 | **Homojen kesiklik**: `k`-modu yok, gradyan yok, duvar yok | `ptum_task1_simulation` docstring; `InflationInitialConditions.psi_k` alanı tanımlı ama tarama kullanmıyor | S6'nın "rezonans yok" sonucu **homojen mod için**; inhomojen rezonans bu kodda **tanımsız** | herhangi bir uzaysal pertürbasyon; P04 |
| A2 | **Klasik**: kuantum kaynak terimi yok | `ptum_task1_scan` metadata: `quantum_vacuum_seeded: False` | S1 (teorem), S3 (taban karşılaştırması bir **tahmin**) | her zaman — bu bir eksiklik değil, **tanım alanı** sınırı |
| A3 | **Geri tepme yok**: ψ'nin Φ üzerindeki etkisi yalnızca `ρ_ψ` üzerinden | `background_equations` | S8'in enerji tavanı | `|V_min| ≳ ρ_Φ`, yani ızgaranın 14 noktası (S8) |
| A4 | **Sıfır tohum → sıfır çözüm** | (D4) | P01'in birincil kolu | **hiçbir koşulda bozulmaz** (özdeşlik) |

## §2 O4'ün eklediği varsayımlar

| # | Varsayım | Nerede | Taşıdığı sonuç | Sayısal bozulma sınırı |
|---|---|---|---|---|
| B1 | `Φ` salınımı harmonik: `Φ ≈ A_Φ sin m_Φt` | (D13)–(D14) | S6 (`a<0`) | `V_eff` harmonik değil; ama `ω_ψ²` `Φ²`'ye **tam kuadratik** bağlı olduğu için katsayının `cos 2m_Φt` formu harmonik olmayan `Φ`'de de **korunur** (genlikler değişir) |
| B2 | Genlik enerji korunumundan: `½m_Φ²A_Φ² = V_eff(Φ_c)` | (D15) | `ρ_A = 0.9952` | Hubble sönümü enerjiyi azaltır ⇒ gerçek `ρ_A` **daha küçük** ⇒ `a` **daha negatif** ⇒ sonuç **güçlenir** |
| B3 | `m_eff²` sabit varsayımı (D6) | S2, S3 | büyütme üssü | katsayı `Φ(t)` ile değişir; (D7) bunu **eşitsizlikle** kapatır |
| B4 | Virial bağıntısı `⟨ψ̇²⟩ = ⟨ψ∂V/∂ψ⟩` | (D10)–(D12) | S4 (kriter çöküşü) | `|d ln m_eff²/dt| ≪ ω`; yayımlanmış `w` sapması **%2** |
| B5 | de Sitter tabanı `ψ_floor = H/2π` | S3, `O4_PUMP_BOUND_GRID.json` | "klasik kesiklik geçerli mi" sınıflandırması | `O(1)`; **tahmin** olarak etiketlendi |
| B6 | Adyabatik değişmez `J = E/ω` | (D18)–(D19) | S7 (`Q−1 ∝ ψ_min^{−3}`) | `A ≲ ψ_min`; yayımlanmış pozitif satırlar (`A ≈ 5ψ_min`) **dışında** |
| B7 | `ψ_basin` olarak `ψ₀ = μ/√λ_ψ` (yani `Φ = 0.99Φ_c`'deki kuyu) | S3, C1 | tohum/kuyu oranları | başlangıç kaydırma `φ_offset` ile değişir; iki değer için ayrı ayrı verildi |

## §3 İhmal edilen terimler (kodda **yok**, O4'te **yok**)

1. **Kuantum vakum kaynağı** (`δψ` modlarının sıfır-nokta katkısı) — A2.
2. **`k`-modları ve gradyan enerjisi** — A1.
3. **Termal bath / termalizasyon** — modelde tanımlı değil.
4. **Döngü düzeltmeleri, `λ_ψ` ve `m_ψ`'nin koşması** — ağaç seviyesi.
5. **Eğrilik kuplajı** (`ξRΦ²`, `ξRψ²`) — minimal kabul edildi.
6. **`R²Φ²ψ²` tipi yüksek boyutlu operatörler** — yok.
7. **`χ` karanlık madde, `Φ_res`, Standart Model radyasyonu, fermiyonlar** — kodun docstring'i açıkça
   dışlıyor; `rho_other` parametresi var ama taramada **0**.
8. **Vektör/tensör pertürbasyonlar** — yok.
9. **Duvarlar/defektler** — homojen kodda yok (gate-7 lattice'inde var, ayrı kod).
10. **`Φ`'nin ψ üzerinden geri kazanımı** (perturbatif olmayan) — A3.
11. **Sayısal**: çıktı örneklemesi 4001; integratör DOP853 `rtol=1e-9` — O4 **hiç integrasyon yapmadı**
    (sentetik kontrol hariç, o da model dışı).

## §4 Hangi sonuç hangi varsayıma **ne kadar** bağlı

| Sonuç | Kritik varsayım | Duyarlılık |
|---|---|---|
| S1 sıfır-tohum | yalnızca (D3b)'nin yapısı | **hiç** — varsayım değil, özdeşlik |
| S2 büyütme üssü | (D6) sabit katsayı | Φ(t) değişimi ≤ `λ_max T` sınırıyla kapatıldı |
| S3 marj | B2, B5 | B5 `O(1)` ⇒ marj 39 e-kat olduğu için **duyarsız** |
| S4 kriter çöküşü | B4 (virial) | `w` için %2, `R` için `10⁻⁴` mertebesi |
| S6 `a<0` | B1, B2 | B2 gerçek genliği **küçültür** ⇒ sonuç **güçlenir** |
| S7 ölçekleme | B6 | yalnızca `A ≲ ψ_min` alanında; dışında yalnızca mertebe |
| S8 enerji tavanı | A3 | tavan zaten `|V_min|`'dir; varsayım tavanı **gevşetir**, sıkılaştırmaz |

## §5 Açıkça **yapılmayan** çıkarımlar

- Kuantum-tohumlu bir hacim hakkında hiçbir iddia **yok** (kodun tanım alanı dışında).
- hiçbir gözlemsel nicelik (relic bolluğu, `ΔN_eff`, `w(z)`) hesaplanmadı.
- hiçbir "quartic bölge var/yok" iddiası **yeni bir koşumdan** gelmiyor; yalnızca yayımlanmış satırlar
  yeniden okundu ve analitik kimliklerle karşılaştırıldı.
- "Pompa zayıf" **denmedi**; "pompa ayırt edici değil" dendi. İkisi farklı ifadelerdir: birincisi fiziksel
  bir yargı, ikincisi türetilmiş bir marj.
