# PTUM Sonraki Aşama Teknik Backlog — `PTUM_NEXT_PHASE_TECHNICAL_BACKLOG_v1.0`

- **Görev:** Faz0I kapsamında, sonraki ana aşamaya (**PTUM NUMERICAL & TECHNICAL VALIDATION CONSOLIDATION**) devir için teknik envanter. **Bu fazda simülasyon çalıştırılmadı**; yalnız envanter/öncelik/k bağımlılık kaydı tutuldu.
- **Sıra (brief önceliği):** G2/G3 bütünleşik teknik kapanış → G5 yeniden tasarımı + bilimsel kabul kriterleri → G6/G8 relic zinciri → G7 quantum attractor → G9 bağımsız istatistiksel doğrulama → G10 clean-room doğrulama.

## 1. Öğe-bazlı backlog

| # | Aşama | İçerik (mevcut kanıt durumuna göre) | Bağımlılıklar | Hazırlık durumu (bu paket) | Not |
|---|---|---|---|---|---|
| B1 | **G2/G3 bütünleşik teknik kapanış** | Eski tarama/consistency sonuçlarının tek teknik kapanışa bağlanması; `ptum_gate5_consistency_audit.py` + testi + `ptum_gate5_consistency_audit.json` kanıt olarak arşivde (PRESERVED) | Kapsam: hangi G2/G3 çıktılarının kapanışa girdiğinin kullanıcı tanımı; NPZ üretici-sürümü (U1) kapanışa engel değil ama raporlanmalı | **Backlog hazır** — kanıt dosyaları + hash'ler arşivde; test altyapısı worktree'de (`tests/`) | Bilimsel hüküm bu pakette YOK |
| B2 | **G5 yeniden tasarımı + kabul kriterleri** | Gate5 NOT MET (107 satır); Stage-5 CLOSED; mevcut ACCEPTANCE/CB/plan kanonik uçları arşivde; erratum `0.9779` korunuyor | Yeni tasarım brief'i; kapıyı MET yapacak kanıt zinciri (bu paket bilinçli olarak MET yapmaz) | **Çerçeve hazır** — mevcut kabul kriteri metinleri (diff21/11) + sınır kayıtları | PR #36 OPEN korunur |
| B3 | **G6/G8 relic zinciri** | Erratum kayıtları + `0.9779`↔`g*=10.75` yasağı + Gate6/8 NOT MET durumları kalıcı | Relic zinciri için yeni hesaplama brief'i (gelecek faz) | **Sınır-kayıtları hazır** (önceki raporlar arşivde) | satır3617'ye dokunulmaz |
| B4 | **G7 quantum attractor** | Bu oturumda kanıt yok; kapsam dışı | Ayrı bilimsel brief + kaynak kanıt | **Backlog boş-hazır** (kanıt eklenmedi) | uydurma yok |
| B5 | **G9 bağımsız istatistiksel doğrulama** | Mevcut tohum/PC100/neg0 kayıtları (plan diff içinde, sınıflandırılmış) arşivde; bağımsız doğrulama çalıştırılmadı | Bağımsız istatistik planı + hesaplama kaynağı (bu fazda YOK) | **Girdi-kayıtları hazır** (45/45,0/6 neg0 vb. Stage-3 metinleri korunur) | Stage-2/3 kapsam-aşan hüküm yasak |
| B6 | **G10 clean-room doğrulama** | Temiz-oda için gereken tüm girdi dosyaları arşivde (23+8+manifestler) + kanonik ref `13eb089` | Temiz-oda ortamı + doğrulama brief'i | **Girdi-paketi hazır** — arşiv tek kanonik kaynak | yeniden-üretim JSON'lar köken-etiketli |

## 2. Ortak bağımlılıklar ve test altyapısı

- **Test altyapısı (worktree):** `tests/test_ptum_gate5_kz_stage1.py` (`5883cb65…`), `tests/test_ptum_gate5_consistency_audit.py` (`349f3504…`); CI iş akışları G-fazı bilim koşuları (adları arşivde `metadata/RECOVERY_SEARCH_LOG.md`). Çalıştırma bu fazda YOK (binding).
- **Kanonik referans:** `13eb089f2946a9405150947c343149a053447550` — tüm sayısal fazlar bu ref'ten başlamalı.
- **Kanıt erişimi:** tek kanonik arşiv `evidence/ptum_evidence_archive/` (SHA256SUMS ile).
- **Açık kanıt boşlukları (önce kapatılmalı veya raporlanmalı):** U1 NPZ producer, M1 özgün JSON, M2 ALL17, U3 plan/kz WT halkası, U4 #2/#4/#13.
- **Binding'ler değişmez:** PR #36 asla merge edilmez; Gate6/8/5 NOT MET; Stage-5 CLOSED; erratum; manifest koşulu; Faz0A koruma; test raporlaması `0 failed` +3 skip ayrı.

## 3. Önerilen çalışma sırası (devir)

1. B1 → B2 (kapanış olmadan G5 yeniden tasarımı zayıflar).
2. B3 paralel (kayıt-temelli, hesaplama gerektirmez).
3. B4/B5/B6: yalnız yeni bilimsel brief + kaynak geldiğinde.
4. Her aşamada ilk iş: arşiv SHA256SUMS yeniden-doğrulaması + PR/Gate/Stage durum kontrolü.

*— Backlog v1.0 sonu —*
