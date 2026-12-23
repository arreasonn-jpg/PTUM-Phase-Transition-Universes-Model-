# ALL17 Manifest Durumu (Faz 0I)

- **Bilinen kayıt:** kısmi hash öneki `1f9c4364…` (Faz0A koruma kaydı; tam64-hane değer bu oturumda mevcut değildir).
- **Dosya adı:** bilinmiyor; hiçbir dal geçmişinde `ALL17` adlı dosya commit edilmemiş (`git log --all --diff-filter=A` taraması).
- **İçerik taraması:** tüm Git DB blob'ları (2261) sha256 ile `1f9c4364` öneği için tarandı → **EŞLEŞME YOK**.
- **Diğer kaynaklar:** worktree, `/home/user/PTUM_AUDIT_OUTPUT/`, silinen Faz0A yedeği (batch-1 kayıtları), LOCAL/PRE_LOSS/kanonik manifestler → **içerik YOK**.

## Hüküm

- **NOT_FOUND_IN_SEARCHED_SOURCES** + **HASH_ONLY** (kısmi `1f9c4364…`).
- Özgün kapsamı ve kaynakları doğrulanmadan **yeniden oluşturulmuş gibi gösterilmez** (binding, görev sınırı9).
- Tam hash veya dosya bir gün bulunursa: bu kaydın yerine özgün dosya + kaynak konum ile güncellenir; mevcut kayıt silinmez.
