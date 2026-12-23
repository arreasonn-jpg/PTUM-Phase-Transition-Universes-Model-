# Özgün (Pre-loss) Summary JSON Durum Defteri

- **Kayıt:** Faz 0I, 2026-12-23.
- **Kural (binding):** Eksik özgün JSON içerikleri sentetik olarak yeniden oluşturulmaz; yeniden üretilen dosyalar özgün adla sessizce konmaz — `regenerated` ayrımıyla saklanır.

## Durum tablosu (8/8)

| Dosya | Özgün SHA256 (hash kaydı korunur) | Özgün içerik | Mevcut kanonik dosya | Etiketler |
|---|---|---|---|---|
| quench_start_1p10.summary.json | `ebb47610aa2191d25d16d57ecfbeb256193b290b8cf1ef33fb3021018bd2bbd9` | **bulunamadı** | `json/canonical_regenerated_9ada298d/` altında (`db7a57c1…`) | NOT_FOUND_IN_SEARCHED_SOURCES · HASH_ONLY · REGENERATED_CANONICAL · LINEAGE_UNRESOLVED |
| quench_velocity_-0p1.summary.json | `1a969bf2c32cb7b0c359376a6d5e695f3e896451e42bb110f4cbdee738dc562e` | bulunamadı | (`e86074f0…`) | aynı |
| resolution_N12.summary.json | `9b79480947e7f762dd8163ae9bea426ea534a69b3f6093709da7cfa73fbfe8ef` | bulunamadı | (`f6b8d099…`) | aynı |
| resolution_N16.summary.json | `d2ba0d8b67580f76490dc2cbf65c05a6a09855480ec7ad6f6a6f218d046b524c` | bulunamadı | (`040463d1…`) | aynı |
| resolution_N8.summary.json | `c2fa25a0c019563659a59da0991ba55e8bae79c8f7e17b3d5d39fe7171a774fa` | bulunamadı | (`96a16d2b…`) | aynı |
| seed_12.summary.json | `0e2999a0f9bb4e5bf837fca1ccfc8ed1111024ce32c74f66253ab3f876584fdd` | bulunamadı | (`4c421b5e…`) | aynı |
| seed_13.summary.json | `4b967a4cfaca5f4d42ae268b06c38a9dd6d00deeaa415797b220652021d48951` | bulunamadı | (`9477f190…`) | aynı |
| stage1_pilot_summary.json | `56e41b616d121514e65d1b61139efae741f6601094cab22b866f5dd90ca524e2` | bulunamadı | (`59666657…`) | aynı |

## Dört ayrı nokta (kesin ifade — korunur)

> **Sekiz özgün pre-loss JSON içeriği, denetlenen mevcut kaynaklarda yeniden elde edilemedi. Hash kayıtları korunmuştur. Kanonik JSON'lar `9ada298d` sürümünde NPZ verilerinden yeniden oluşturulmuştur. Bu dosyalar özgün JSON'ların byte-eşdeğeri olarak kabul edilemez.**

1. **İçerik bulunamaması** — yalnız denetlenen kaynaklar için (tam liste: `metadata/RECOVERY_SEARCH_LOG.md`); tarihsel depolar için mutlak hüküm yok.
2. **Hash'lerin korunması** —8 tam sha256 yukarıda ve LOCAL manifestte.
3. **Kanonikların yeniden oluşturulmuş olması** — `9ada298d` (commit mesajı: "recover the8 lost Stage-1 summary JSONs from NPZ (no rerun)"); o commit'te hash'ler = kanonik; `c52c686d`'e dosya yok.
4. **Byte-eşdeğerliğin kanıtlanmamışlığı** — özgün içerik bilinmediği için eşitlik test edilemez.

## Arşiv yerleşimi

- Özgün içerik: **BU DİZİNDE YOKTUR** (bilinçli) — yalnız bu defter.
- Yeniden-üretilmiş kanonik dosyalar: `../canonical_regenerated_9ada298d/` — dosya adları özgün adlardır ama dizin adı `canonical_regenerated_9ada298d` kökeni işaretler; özgün-üretim gibi sunulmaz.
