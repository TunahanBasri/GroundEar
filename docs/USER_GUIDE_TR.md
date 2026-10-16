# 📖 GroundEar: Detaylı Kullanıcı ve Başlangıç Kılavuzu

**GroundEar**, bilgisayarınızdan çıkan ses dalgalarını sıfır gecikmeye yakın hızda yakalayarak gerçek zamanlı altyazı ve çeviriye dönüştüren, %100 yerel (edge-native) ve tamamen çevrimdışı çalışan yeni nesil bir yapay zeka aracıdır.

---

## 🌟 Öne Çıkan Özellikler

- **🔒 %100 Çevrimdışı ve Sıfır Telemetri:** Hiçbir ses veya metin verisi internete ya da bulut sunucularına iletilmez. Tüm modeller doğrudan kendi bilgisayarınızda koşar.
- **🛡️ Anti-Cheat Korumalı Donanım Ses Yakalama:** Oyun dosyalarına veya belleğe kanca (hook/inject) atmaz; Windows WASAPI Loopback ve Linux PipeWire üzerinden saf donanım sesini dinler. Easy Anti-Cheat, BattlEye, Riot Vanguard veya VAC korumalı oyunlarda %100 güvenlidir.
- **⚡ Asimetrik Donanım Dağılımı (4GB VRAM Dostu):** Konuşma tanıma (STT) CPU üzerinde **0 MB VRAM** ile çalışırken, Nöral Çeviri (MT) GPU üzerinde çalışır. RTX 3050 Ti gibi giriş seviyesi GPU'larda oyun oynarken 60 FPS kaybı yaşatmaz.
- **👁️ Tıklama Geçirgenliği (Click-Through) HUD:** Şeffaf altyazı penceresi oyununuzun üzerine biner; fare tıklamaları pencereye takılmadan arkadaki oyuna veya videoya geçer.
- **♿ WCAG 2.2 / EAA 2025 Erişilebilirlik:** Ekran okuyucu uyumluluğu, yüksek kontrastlı klavye gezintisi ve sesli durum bildirimleri içerir.

---

## 🚀 Hızlı Başlangıç ve Kurulum

### Yöntem 1: Kurulumsuz Taşınabilir Paket (Tavsiye Edilen)
1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından en son `GroundEar-v1.0.0-Windows.zip` paketini indirin.
2. Arşivi istediğiniz bir klasöre çıkartın.
3. Klasör içindeki **`GroundEar.bat`** veya **`GroundEar.exe`** dosyasına çift tıklayın!
4. Sistem kendi izole çalışma ortamını otomatik olarak hazırlayacak ve Kontrol Masasını açacaktır.

> 🛡️ **Windows SmartScreen Uyarısı Hakkında:**  
> GroundEar, açık kaynaklı ve bağımsız bir topluluk projesidir. Yıllık yüksek ücretli kurumsal Microsoft EV sertifikası bulunmadığından, Windows ilk çalıştırmada *"Kişisel bilgisayarınızı korudu / Bilinmeyen Yayıncı"* uyarısı gösterebilir. Uygulamayı başlatmak için **"Ek bilgi" → "Yine de çalıştır"** seçeneğine tıklamanız yeterlidir. GroundEar %100 çevrimdışı çalışır, kaynak kodları tamamen açıktır ve hiçbir harici sunucuya veri göndermez.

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

---

## ⌨️ Global Kısayol Tuşları

Oyun içindeyken masaüstüne dönmeden altyazıyı klavyeden yönetin:

| Kısayol | İşlev | Açıklama |
| :--- | :--- | :--- |
| **`Ctrl + Alt + H`** | **Altyazı HUD Göster/Gizle** | Altyazı penceresini anında görünmez yapar veya geri getirir. |
| **`Ctrl + Alt + P`** | **Akışı Duraklat / Devam Et** | Dinleme ve çeviri boru hattını anlık dondurur. |
| **`Ctrl + Alt + L`** | **Tıklama Geçirgenlik Kilidi** | Farenin altyazıyı görmezden gelip arkadaki oyuna tıklamasını sağlar. |

---

## 🧠 Modeller ve Donanım Uyumluluğu

Kontrol Masasındaki **Modeller** sekmesinden sisteminize en uygun kombinasyonu seçebilirsiniz:

- **STT (Ses Tanıma):**
  - `SenseVoice-Small`: Ultra hızlı (~35ms), müzikli arka planları süzer, CPU üzerinde 0 MB VRAM tüketir.
  - `Alibaba Paraformer`: Çok yüksek doğruluk, karmaşık telaffuzlar için idealdir.
  - `Whisper Large-v3 Turbo`: Geniş kelime haznesi, sessiz ortamlar için uygundur.
- **MT (Nöral Çeviri):**
  - `Meta NLLB-200 1.3B INT8`: Ultra düşük gecikmeli (~60ms) oyun ve canlı diyalog modu.
  - `Google MADLAD-400 3B INT8`: Edebi, akıcı Türkçe dilbilgisi (JRPG, anime, Donghua ve sinema için).
  - `Qwen 2.5 / Ollama Entegrasyonu`: Bilgisayarınızda Ollama kuruluysa istediğiniz yerel LLM'i tek tıkla çevirmen yapabilirsiniz.

---

## 💾 Altyazı Geçmişi ve Kayıt (SRT / TXT)

Canlı çeviriler gizlilik gereği diske kaydedilmez; yalnızca geçici RAM belleğinde tutulur. Çeviriyi kaydetmek isterseniz:
- Altyazı çubuğundaki **`💾 Kaydet`** butonuna tıklayın.
- **`🎬 SRT Olarak Kaydet`**: Video oynatıcıların (VLC, MPC) tanıdığı zaman damgalı standart `.srt` altyazı dosyası üretir.
- **`📄 TXT Olarak Kaydet`**: Konuşma dökümünü temiz metin belgesi olarak dışa aktarır.

---

## 💬 Destek ve İletişim

Karşılaştığınız sorunlar, model önerileri veya hata bildirimleri için:
- GitHub Issues: [GroundEar Issues](https://github.com/TunahanBasri/GroundEar/issues)
- Projeye katkıda bulunmak için Pull Request göndermekten çekinmeyin! ⭐
