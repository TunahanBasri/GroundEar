# GroundEar: Kullanıcı ve Başlangıç Kılavuzu

**GroundEar**, bilgisayarınızın ses çıkışını işletim sistemi mikseri düzeyinde yakalayarak gerçek zamanlı altyazı ve çeviriye dönüştüren yerel bir masaüstü konuşma çevirmenidir.

---

## Temel Özellikler

- **Kurulum Sonrası %100 Çevrimdışı Çalışma:** İlk kurulum ve model indirmesi tamamlandıktan sonra hiçbir ses veya metin verisi harici sunuculara gönderilmez.
- **Oyun Sürecine Müdahalesiz Ses Yakalama:** Oyun dosyalarına veya belleğe kanca (`hook`/`DLL`) atmaz; Windows WASAPI Loopback ve Linux PipeWire üzerinden sistem ses çıkışını dinler *(tekil oyun ve üçüncü taraf anti-cheat yazılımlarıyla uyumluluk garanti edilmez)*.
- **CPU + INT8 GPU İş Yükü Ayrımı:** Konuşma tanıma (STT) CPU üzerinde **0 MB GPU VRAM** ile çalışırken, nöral çeviri (MT) GPU üzerinde çalışır.
- **Tıklama Geçirgen (Click-Through) HUD:** Şeffaf altyazı penceresi ekran üzerinde dururken fare tıklamaları arkadaki pencereye geçer.
- **WCAG 2.2 / EAA 2025 Erişilebilirlik:** Ekran okuyucu etiketleri, klavye odak göstergeleri ve işitsel durum geri bildirimleri içerir.
- **Botsuz Canlı Toplantı ve Ders Dökümü:** Çevrimiçi toplantılarda, video konferanslarda ve derslerde görüşmeye dış kayıt botu sokmadan yerel altyazı ve `.txt` / `.srt` konuşma dökümü üretir.

---

## Hızlı Başlangıç ve Kurulum

### Yöntem 1: Taşınabilir Paket (Önerilen)
1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından `GroundEar-v1.4.0-Windows.zip` (~12.1 MB) arşivini indirin ve çıkartın.
2. Başlatıcıyı seçin:
   - **`GroundEar.exe`**: Standart grafiksel başlatıcı (konsolsuz masaüstü deneyimi).
   - **`GroundEar.bat`**: Hata ayıklama çıktılarını gösteren konsollu başlatıcı.
3. İlk açılışta izole çalışma ortamı otomatik hazırlanır ve Kontrol Masası açılır.

> [!NOTE]
> **Model İndirme ve Windows SmartScreen**
> - Dağıtım paketi (~12.1 MB) çok gigabaytlık model ağırlıklarını içermez; istediğiniz modelleri ilk açılışta **Model Hub** sekmesinden bir kez indirebilir veya `models/` klasörüne bırakabilirsiniz.
> - Ticari EV kod imzalama sertifikası bulunmadığından Windows ilk çalıştırmada *"Bilinmeyen Yayıncı"* uyarısı gösterebilir (*Ek bilgi* -> *Yine de çalıştır*).

### Yöntem 2: Kaynak Koddan Kurulum
```bash
git clone https://github.com/TunahanBasri/GroundEar.git
cd GroundEar

python -m venv .venv
.venv\Scripts\activate   # Linux: source .venv/bin/activate

pip install -r requirements.txt
python src/main.py
```

---

## Adım Adım Kullanım

1. **Ses Kaynağını Seçin:** Kontrol Masası **Temel** sekmesinde varsayılan sistem hoparlör çıkışı (`Loopback`) seçilidir.
2. **Dil Çiftini Belirleyin:** Dinlenecek kaynak dili ve çevrilecek hedef altyazı dilini seçin.
3. **Canlı Çeviriyi Başlatın:** **Canlı Çeviriyi Başlat** düğmesine basın.
4. **Altyazı Penceresini Konumlandırın:** Pencereyi sürükleyip boyutlandırabilir, `Ctrl + Alt + L` ile tıklama geçirgenliği kilidini açabilirsiniz.

> [!IMPORTANT]
> **Oyun Görüntü Modu:** Şeffaf altyazı katmanının 3D oyunların üzerinde görünebilmesi için oyun görüntü ayarının *Exclusive Fullscreen* yerine **Borderless Windowed (Çerçevesiz Pencereli)** veya **Windowed** olması gerekir.

---

## Global Kısayol Tuşları

| Kısayol | İşlev | Açıklama |
| :--- | :--- | :--- |
| **`Ctrl + Alt + H`** | **HUD Göster / Gizle** | Altyazı penceresini gizler veya geri getirir. |
| **`Ctrl + Alt + P`** | **Duraklat / Devam Et** | Dinleme ve çeviri akışını duraklatır veya sürdürür. |
| **`Ctrl + Alt + L`** | **Tıklama Geçirgenlik Kilidi** | Fare tıklamalarının arkadaki pencereye geçmesini kilitler/açar. |

---

## Gecikme Ölçümü ve VAD Profilleri

1. **Post-VAD Saf Çıkarım Gecikmesi:** Ses kesiti tamamlandıktan sonraki model işleme süresi — SenseVoice (~35 ms) + NLLB 1.3B (~60 ms) = **~95 ms** (Paraformer ile ~175 ms).
2. **VAD Cümle Sonu Bekleme Penceresi:**
   - **Müzik, Anime ve Dizi (`music_anime`):** `0.75s` sessizlik eşiği (varsayılan, nefes aralarında erken bölünmeyi önler).
   - **Hızlı Diyalog ve Oyun (`gaming`):** `0.40s` sessizlik eşiği (hızlı replikler için düşük bekleme).

---

## Modeller

- **STT (Konuşma Tanıma):**
  - `SenseVoice-Small`: Hızlı (~35 ms), arka plan müziğine dayanıklı, CPU'da **0 MB VRAM**.
  - `Alibaba Paraformer`: Yüksek fonetik doğruluk (~115 ms, CPU'da **0 MB VRAM**).
  - `Whisper Large-v3 Turbo`: Geniş çok dilli dağarcık (~180 ms, ~1.6 GB VRAM).
- **MT (Nöral Çeviri):**
  - `Meta NLLB-200 1.3B INT8`: Düşük gecikmeli (~60 ms, ~1.5 GB VRAM) hızlı çeviri modu.
  - `Google MADLAD-400 3B INT8`: Bağlamsal ve edebi çeviri modu (~200 ms, ~3.2 GB VRAM).
  - `Ollama Yerel Modeller`: Yerel Ollama servisi açıksa önceki cümleleri kayan pencerede tutarak bağlamsal çeviri sağlar.

---

## Altyazı Kaydı (SRT / TXT)

Oturum metinleri diske otomatik yazılmaz; kaydetmek istediğinizde **Altyazıları Kaydet** düğmesiyle zaman damgalı `.srt` veya düz `.txt` dökümü alabilirsiniz.

---

## Lisans ve İletişim

GroundEar, **PolyForm Noncommercial License 1.0.0** ile korunmaktadır ([`LICENSE`](../LICENSE)). Hata bildirimleri ve model önerileri için [GitHub Issues](https://github.com/TunahanBasri/GroundEar/issues) sayfasını kullanabilirsiniz.
