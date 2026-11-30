# 📖 GroundEar: Detaylı Kullanıcı ve Başlangıç Kılavuzu

**GroundEar**, bilgisayarınızdan çıkan ses dalgalarını sıfır gecikmeye yakın hızda yakalayarak gerçek zamanlı altyazı ve çeviriye dönüştüren, %100 yerel (edge-native) ve tamamen çevrimdışı çalışan yeni nesil bir yapay zeka aracıdır.

---

## 🌟 Öne Çıkan Özellikler

- **🔒 %100 Çevrimdışı ve Sıfır Telemetri:** Hiçbir ses veya metin verisi internete ya da bulut sunucularına iletilmez. Tüm modeller doğrudan kendi bilgisayarınızda koşar.
- **🛡️ Anti-Cheat Korumalı Donanım Ses Yakalama:** Oyun dosyalarına veya belleğe kanca (hook/inject) atmaz; Windows WASAPI Loopback ve Linux PipeWire üzerinden saf donanım sesini dinler. Easy Anti-Cheat, BattlEye, Riot Vanguard veya VAC korumalı oyunlarda %100 güvenlidir.
- **⚡ Asimetrik Donanım Dağılımı (4GB VRAM Dostu):** Konuşma tanıma (STT) CPU üzerinde **0 MB VRAM** ile çalışırken, Nöral Çeviri (MT) GPU üzerinde çalışır. RTX 3050 Ti gibi giriş seviyesi GPU'larda oyun oynarken 60 FPS kaybı yaşatmaz.
- **👁️ Tıklama Geçirgenliği (Click-Through) HUD:** Şeffaf altyazı penceresi oyununuzun üzerine biner; fare tıklamaları pencereye takılmadan arkadaki oyuna veya videoya geçer.
- **♿ WCAG 2.2 / EAA 2025 Erişilebilirlik:** Ekran okuyucu uyumluluğu, yüksek kontrastlı klavye gezintisi ve sesli durum bildirimleri içerir.
- **🎙️ Botsuz Canlı Toplantı ve Ders Dökümü:** Oyun ve videoların yanı sıra çevrimiçi toplantılarınızda, video konferanslarda ve derslerde yabancı dildeki konuşmaları görüşmeye herhangi bir kayıt botu sokmadan %100 çevrimdışı olarak altyazıya ve çeviriye dönüştürür; oturum sonunda `.txt` / `.srt` olarak dışa aktarma imkanı sunar.

---

## 🚀 Hızlı Başlangıç ve Kurulum

### Yöntem 1: Kurulumsuz Taşınabilir Paket (Tavsiye Edilen)
1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından en son `GroundEar-v1.4.0-Windows.zip` paketini indirin (~12.1 MB).
2. Arşivi istediğiniz bir klasöre çıkartın.
3. Başlatıcıyı seçin:
   - **`GroundEar.exe`**: Standart son kullanıcı başlatıcısıdır (temiz ve modern arayüz, arka plan konsol penceresini gizler).
   - **`GroundEar.bat`**: Geliştiriciler ve hata ayıklama (debug) çıktılarını anlık izlemek isteyenler için konsol pencereli başlatıcıdır.
4. Sistem kendi izole çalışma ortamını otomatik olarak hazırlayacak ve Kontrol Masasını açacaktır.

> 📦 **Paket Boyutu ve %100 Çevrimdışı Çalışma Mimarisi:**  
> Dağıtım paketi (~12.1 MB), gigabaytlarca yer kaplayan ağır yapay zeka modellerini içermez. İhtiyacınız olan modelleri ilk açılışta yerleşik **Model Hub** üzerinden tek tıkla indirebilir (veya harici modelleri `models/` klasörüne bırakabilirsiniz). Modeller cihazınıza bir kez indikten sonra, çalışma anında (live execution) sistem **%100 çevrimdışı ve sıfır ağ trafiğiyle** kendi donanımınızda koşar.

> 🛡️ **Windows SmartScreen Uyarısı Hakkında:**  
> GroundEar, kaynağı görüntülenebilir (source-available) ve bağımsız bir topluluk projesidir. Yıllık yüksek ücretli kurumsal Microsoft EV sertifikası bulunmadığından, Windows ilk çalıştırmada *"Kişisel bilgisayarınızı korudu / Bilinmeyen Yayıncı"* uyarısı gösterebilir. Uygulamayı başlatmak için **"Ek bilgi" → "Yine de çalıştır"** seçeneğine tıklamanız yeterlidir. GroundEar %100 çevrimdışı çalışır, kaynak kodları şeffaftır ve hiçbir harici sunucuya veri göndermez.

### Yöntem 2: Kaynak Koddan Geliştirici Kurulumu
```bash
git clone https://github.com/TunahanBasri/GroundEar.git
cd GroundEar

# Sanal ortam oluşturup aktifleştirin
python -m venv .venv
.venv\Scripts\activate   # Linux için: source .venv/bin/activate

# Bağımlılıkları yükleyin ve başlatın
pip install -r requirements.txt
python src/main.py
```

---

## 🎮 Adım Adım Kullanım

1. **Ses Kaynağını Belirleyin:**
   - Kontrol Masasında **Temel** sekmesinde varsayılan olarak `Sistem Loopback (Hoparlör)` seçilidir. Oyununuzun veya videonuzun sesini doğrudan yakalar.
   - İsterseniz mikrofonunuzu da seçebilirsiniz.
2. **Dilleri Ayarlayın:**
   - **Kaynak Dil:** Dinlenecek sesin dili (Örn: Çince, Japonca, İngilizce veya Otomatik Algılama).
   - **Hedef Dil:** Çevrilmesini istediğiniz dil (Örn: Türkçe, İngilizce).
3. **Canlı Çeviriyi Başlatın:**
   - **`▶ Canlı Çeviriyi Başlat`** butonuna basın. Seçilen yapay zeka modelleri belleğe alınır ve ekranınızda şeffaf altyazı penceresi beliri verir.
4. **Altyazı Penceresini Konumlandırın:**
   - Altyazı penceresini farenizle ekranın istediğiniz yerine taşıyabilir, sağ alt köşesinden boyutlandırabilirsiniz.
   - Tıklama kilidini (`Ctrl + Alt + L`) açtığınızda altyazı fareyi hiç engellemez.

> 🖥️ **Önemli: Oyun Görüntü Modu (Borderless Windowed Zorunluluğu):**  
> PySide6 tabanlı şeffaf altyazı katmanının (overlay) oyunların üzerinde kesintisiz görüntülenebilmesi için, oyun ayarlarından görüntü modunun **Exclusive Fullscreen (Özel Tam Ekran)** yerine **Borderless Windowed (Çerçevesiz Pencereli)** veya **Windowed** olarak ayarlanması gerekmektedir. Özel tam ekran modu grafik kartını kilitlediği için harici pencerelerin çizilmesini engeller.

---

## ⌨️ Global Kısayol Tuşları

Oyun içindeyken masaüstüne dönmeden altyazıyı klavyeden yönetin (Oyununuz Borderless Windowed modunda olmalıdır):

| Kısayol | İşlev | Açıklama |
| :--- | :--- | :--- |
| **`Ctrl + Alt + H`** | **Altyazı HUD Göster/Gizle** | Altyazı penceresini anında görünmez yapar veya geri getirir. |
| **`Ctrl + Alt + P`** | **Akışı Duraklat / Devam Et** | Dinleme ve çeviri boru hattını anlık dondurur. |
| **`Ctrl + Alt + L`** | **Tıklama Geçirgenlik Kilidi** | Farenin altyazıyı görmezden gelip arkadaki oyuna tıklamasını sağlar. |

---

## ⏱️ VAD Gecikme Şeffaflığı ve Dinamik VAD Profilleri

GroundEar, gecikme ölçümlerinde kullanıcıyı yanıltmaz. Altyazının ekrana düşme süresi iki ayrı bileşenden oluşur:
1. **Post-VAD Saf Çıkarım Gecikmesi (Pure Inference Latency):** Ses parçası VAD tarafından kesildikten sonra geçen süre: SenseVoice (~35 ms) + NLLB (~60 ms) = **~95 ms** (Paraformer ile ~175 ms).
2. **VAD Cümle Sonu Bekleme Penceresi (Endpointing / Silence Threshold):** Konuşmacının cümlesini bitirdiğinden emin olmak için dinlenen sessizlik aralığı.

Kontrol Masasındaki **Ayarlar &rarr; Ses Kartı** açılır menüsünden veya `config.yaml` dosyasından iki optimize profil arasında canlı olarak geçiş yapabilirsiniz:
- **🎵 Müzik, Anime ve Dizi (Doğal Akış) (`music_anime`):** 0.75s sessizlik eşiği — Yüksek BGM, dizi ve şarkılarda nefes payı koruması sağlayarak cümlenin ortadan bölünmesini engeller (Varsayılan).
- **⚡ Hızlı Diyalog ve Oyun (Düşük Gecikme) (`gaming`):** 0.40s sessizlik eşiği — Aksiyon ve rekabetçi oyunlarda hızlı diyalog akışı için anlık tepki.

---

## 🧠 Modeller ve Donanım Uyumluluğu

Kontrol Masasındaki **Modeller** sekmesinden sisteminize en uygun kombinasyonu seçebilirsiniz:

- **STT (Ses Tanıma):**
  - `SenseVoice-Small`: Ultra hızlı (~35ms), müzikli arka planları süzer, CPU üzerinde **0 MB VRAM** tüketir.
  - `Alibaba Paraformer`: Çok yüksek doğruluk, karmaşık telaffuzlar ve tonlamalar için idealdir (~115ms, CPU üzerinde 0 MB VRAM).
  - `Whisper Large-v3 Turbo`: Geniş kelime haznesi, sessiz ortamlar için uygundur (~180ms, ~1.6 GB VRAM).
- **MT (Nöral Çeviri):**
  - `Meta NLLB-200 1.3B INT8`: Ultra düşük gecikmeli (~60ms) rekabetçi oyun ve canlı diyalog modu (~1.5 GB VRAM).
  - `Google MADLAD-400 3B INT8`: Edebi, akıcı Türkçe dilbilgisi (JRPG, anime, Donghua ve sinema için) (~200ms, **~3.2 GB VRAM**).
  - `Qwen 2.5 / Ollama Entegrasyonu`: Bilgisayarınızda Ollama kuruluysa yerel LLM modellerini çevirmen yapabilirsiniz. Seq2Seq modeller cümle bazlı çalışırken, LLM modu önceki 2-3 cümleyi hafızada tutan **kayar bağlam penceresi (sliding context window)** ile zamir ve akış uyumu sağlar.

---

## 💾 Altyazı Geçmişi ve Kayıt (SRT / TXT)

Canlı çeviriler gizlilik gereği diske kaydedilmez; yalnızca geçici RAM belleğinde tutulur. Çeviriyi kaydetmek isterseniz:
- Altyazı çubuğundaki **`💾 Kaydet`** butonuna tıklayın.
- **`🎬 SRT Olarak Kaydet`**: Video oynatıcıların (VLC, MPC) tanıdığı zaman damgalı standart `.srt` altyazı dosyası üretir.
- **`📄 TXT Olarak Kaydet`**: Konuşma dökümünü temiz metin belgesi olarak dışa aktarır.

---

## 📜 Lisans ve Yasal Uyarı

GroundEar, **PolyForm Noncommercial License 1.0.0** ile korunmaktadır — **Kaynağı Görüntülenebilir (Source-Available) Topluluk Sürümü**. Kişisel, eğitim ve gayriticari amaçlarla serbestçe kullanılabilir. Ticari kullanım ve kurumsal lisanslama talepleri için [`LICENSE`](../LICENSE) belgesini inceleyin.

---

## 💬 Destek ve İletişim

Karşılaştığınız sorunlar, model önerileri veya hata bildirimleri için:
- GitHub Issues: [GroundEar Issues](https://github.com/TunahanBasri/GroundEar/issues)
- Projeye katkıda bulunmak için Pull Request göndermekten çekinmeyin! ⭐
