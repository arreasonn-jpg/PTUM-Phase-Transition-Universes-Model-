# Eksik Girdiler (16 Kanonik Kalem)

**Durum:** `SPECIFIED` = **1**, `PARTIALLY_SPECIFIED` = **3**, `NOT_SPECIFIED` = **12**.
Hiçbir değer **uydurulmadı**; her kalem "atanmış değer: yok" olarak kayıtlıdır.

## 1. Girdi matrisi

| Kimlik | Girdi | Durum | Kaynak | Not |
|---|---|---|---|---|
| KI01 | `F_d` operatör tanımı | **SPECIFIED** | `main.tex:2149-2155` | `−(ψ/Λ)Q̄_L C_d H d_R + h.c.` |
| KI02 | `C_d` matris boyutu (3×3?) | `NOT_SPECIFIED` | `main.tex:2157` | 3×3 ifadesi yalnızca `Y_f` için (2260) |
| KI03 | `C_d` flavour texture ve değerleri | `NOT_SPECIFIED` | `main.tex:2184-2186` | "unspecified" |
| KI04 | `Y_d` değerleri | `PARTIALLY_SPECIFIED` | `main.tex:2255-2260` | 3×3 karmaşık, değer yok |
| KI05 | `Λ` / Wilson normalizasyonu | `NOT_SPECIFIED` | `main.tex:2362` | "free parameters" |
| KI06 | MS̄ operator renormalizasyon reçetesi | `NOT_SPECIFIED` | `main.tex:5543` | yalnızca skaler CW bağlamı |
| KI07 | `d = 4 − 2ε` (dim-5 sektör) | `NOT_SPECIFIED` | `main.tex:5532` | yalnızca skaler ısı çekirdeği |
| KI08 | `γ₅` / evanescent reçetesi | `NOT_SPECIFIED` | — | bu genlikte gerekmez, genel baz için gerekir |
| KI09 | alan `Z`'leri (`Z_ψ, Z_H, Z_f`) | `NOT_SPECIFIED` | — | hiçbiri tanımlı değil |
| KI10 | `CP(ψ)` | `NOT_SPECIFIED` | — | A1'in CP'si buna bağlı |
| KI11 | ψ-paritesi: tam mı kırık mı | `PARTIALLY_SPECIFIED` | `main.tex:2176-2186` | tek/çift ifadesi var, kırılma dalı ayrı |
| KI12 | EOM/IBP redundant tabanı | `NOT_SPECIFIED` | `main.tex:2096-2102` | taban seçilmemiş |
| KI13 | gauge fixing / bağımsızlık | `NOT_SPECIFIED` | — | bu genlikte gauge vertex'i yok |
| KI14 | matching / eşik koşulları | `NOT_SPECIFIED` | — | seçilmemiş |
| KI15 | farklı-bacak karışımı ADM konvansiyonu | `NOT_SPECIFIED` | — | "operator mixing" metinde hiç yok |
| KI16 | kuark kütleleri (IR regülatör) | `PARTIALLY_SPECIFIED` | `main.tex:2255-2260` | kütle Yukawa×vev; sayı yok |

## 2. Her eksik neyi engelliyor

| Eksik | Engellediği adım |
|---|---|
| KI02/KI03 | kutup katsayısının `tr[...]` yapısının sayıya çevrilmesi |
| KI04 | flavour izinin değeri |
| KI05 | `1/Λ` ölçeği, Wilson normalizasyonu |
| KI06/KI07 | kutup **çıkarımı** (neyin `1/ε` sayıldığı) |
| KI08 | diğer (dual/CP-tek) operatörlerin hesabı |
| KI09 | tam `Z` matrisi ve `γ` |
| KI10 | A1 karşıteriminin CP statüsü |
| KI11 | ψ-tabanlı simetri yasaklarının kesinleşmesi |
| KI12 | hangi operatörlerin bağımsız sayıldığı |
| KI13 | gauge bağımsızlığı kontrolü (bu genlikte gerekmez) |
| KI14 | düşük enerji eşleştirmesi |
| KI15 | "karışım" tanımının kanonik olması |
| KI16 | ölçeksizlikten kaçınma (IR regülatör) |

## 3. Bu eksiklerle ne YAPILDI (dürüst bilanço)

| Yapıldı | Yapılmadı |
|---|---|
| Operatör tanımları ve boyut/gauge/Lorentz/kiralite doğrulaması | Kanonik `Z`, `γ`, `β` |
| Topoloji sayımı (tek 1-ilmek çözüm) | İki-ilmek ve üzeri |
| 16 düzenin iz hesabı (kesirli aritmetik) | Alan renormalizasyonu katkıları |
| Integral kutup yapısı + UV/IR ayrımı | Eşik eşleşmesi |
| Koşullu `Z_{A1,F_d}`, `γ^{(0)}` ifadeleri | Sayısal PTUM katsayıları |
| Pozitif kontrol (boyut-3 kanal) | Diğer 26 çift |

## 4. Eksikleri kapatmanın sırası (öneri)

1. `C_f` için 3×3 şema ve texture tanımı (KI02, KI03).
2. `Λ` ve `μ` (KI05) + MS̄ operator reçetesi (KI06).
3. `Z_ψ`, `Z_H` (KI09).
4. `CP(ψ)` ve ψ-paritesi dalı (KI10, KI11).
5. ADM konvansiyonu (KI15) — "karışım" etiketinin kanonikleşmesi için.

Bu beş adım tamamlanmadan kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır.

## 5. Kapsam notu

Bu eksikler nedeniyle kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`'tir. Benchmark hatti
(`CANONICAL_VS_BENCHMARK.md`) bu eksikleri **kapatmaz** ve burada hesaplanan katsayi bir PTUM
katsayisi degildir.
