# Değişiklik günlüğü

Biçim [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) esaslı;
sürümler [Anlamsal Sürümleme](https://semver.org/lang/tr/)'ye uyar.

## [Yayınlanmadı]

### Eklendi

- `get_daily_spend` bugünün (UTC) kredi harcamasını ve sunucunun günlük
  tavanını gösterir. Eğitim teklifi oluşturmak gerekmez.

## [0.2.2] — 23.12.2026

### Değişti

- `get_credits` satırlarında `ilgili_id` var: eğitim satırlarında iş kimliği. Bir işin
  kesintisi ve iadesi bununla eşleştirilir (yalnız son 50 hareket içinde).
- Başarısız eğitimin açıklaması artık iadenin hemen geleceği izlenimini vermiyor;
  iadenin günler sürebileceğini ve defterde nasıl bulunacağını söylüyor.
- Eğitim isteğinden `gpu_count` çıkarıldı: platform alanı zaten yok sayıyordu,
  eğitim yine 1 GPU ile koşar.

## [0.2.1] — 23.10.2026

### Düzeltildi

- `estimate_training` yeniden çalışıyor (eğitim de onun teklifiyle başlar): platform artık
  `recipe` alanını reddediyor, gövdeden çıkarıldı.
- Platformun doğrulama hatalarında asıl gerekçe (`details`) artık hata
  mesajında görünüyor.

## [0.2.0] — 19.10.2026

### Eklendi

- `check_dataset_zip`: zip'i platforma bir şey göndermeden yerelde kontrol eder.
- MIT lisansı, Türkçe README (varsayılan) ve İngilizcesi (`README.en.md`), katkı rehberi, güvenlik politikası.
- CI: Linux, Windows ve macOS'ta Python 3.11–3.14 testleri; ruff ve mypy.

### Değişti

- `upload_dataset` artık yalnız gerçek yüklemeyi yapar (`dry_run` kalktı);
  kuru kontrol ayrı araçta. Kuru kontrole verilen kalıcı izin gerçek yüklemeyi
  kapsamaz.
- `stop_training` istemciye geri alınamaz işlem olarak bildirilir.
- Günlük tavan mesajı, bekleyen tekliflerin neden sayıldığını açıklar.

### Düzeltildi

- `nan` ya da `inf` verilen tavan bütün kontrolleri sessizce kapatıyordu;
  artık reddediliyor.
- `http://` taban adresine ya da aynı alan adındaki `http://` bağlantıya
  anahtar gönderilebiliyordu; anahtar artık yalnız HTTPS ile gider.
- Eğitim başladıktan sonra yerel günlük yazılamazsa iş kimliği kayboluyordu;
  artık iş kimliği uyarıyla döner.
- Aynı modeli eşzamanlı indiren iki çağrı birbirinin dosyasının üstüne
  yazabiliyordu.
- Kredi defterinde ya da iş listesinde bozuk tarih anlaşılmaz bir hataya yol
  açıyordu; defterde güvenli Türkçe hataya döner, iş listesinde atlanır.

## [0.1.0] — 06.10.2026

İlk sürüm. Claude Code'dan EVREN platformunda:

- Okuma: veri setleri ve sürümler, herkese açık arama, kredi, puan ve ilk 10
  farkı, eğitim listesi ve durumu (Türkçe hata açıklamalı).
- Eğitim: bedava maliyet tahmini teklif üretir; eğitim yalnız teklifle,
  tek iş ve günlük tavan içinde başlar. Belirsiz platform yanıtında istek
  tekrar gönderilmez, iş listesinden doğrulanır. Durdurma.
- Ölçüm, model ağırlığı indirme, zip ön kontrolü ve gizli sete yükleme.
- Hazır akışlar (`egit`, `durum`), kaynaklar (kazanç kuralları, yerel günlük).
- Platform okuma isteklerinde 500'e karşı yeniden deneme; anahtar yalnız API
  alan adına gider.

[Yayınlanmadı]: https://github.com/emuzinun/evren-mcp/compare/v0.2.2...HEAD
[0.2.2]: https://github.com/emuzinun/evren-mcp/releases/tag/v0.2.2
[0.2.1]: https://github.com/emuzinun/evren-mcp/releases/tag/v0.2.1
[0.2.0]: https://github.com/emuzinun/evren-mcp/releases/tag/v0.2.0
[0.1.0]: https://github.com/emuzinun/evren-mcp/commits/main
