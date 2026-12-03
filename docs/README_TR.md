<div align="center">
  <img src="../assets/banner.png" alt="GroundEar Banner" width="100%" />
  <br/><br/>
  <p><strong>"Yerin kulağı var. Artık ekranınızın da var."</strong></p>
  <p><em>Sesli oyunlar, medya, çevrimiçi toplantılar ve dersler için yerel, gerçek zamanlı masaüstü ses altyazısı ve konuşma çevirmeni.</em></p>

  <p>
    <a href="https://github.com/TunahanBasri/GroundEar/releases"><img src="https://img.shields.io/badge/Sürüm-v1.4.0-brightgreen.svg" alt="Son Sürüm v1.4.0" /></a>
    <a href="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml"><img src="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml/badge.svg" alt="CI Testleri" /></a>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
    <a href="../LICENSE"><img src="https://img.shields.io/badge/Lisans-PolyForm--Gayriticari--1.0.0-orange.svg" alt="Lisans: PolyForm Gayriticari 1.0.0" /></a>
    <a href="https://github.com/sponsors/TunahanBasri"><img src="https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa.svg?logo=githubsponsors&logoColor=white" alt="GitHub'da Sponsor Ol" /></a>
  </p>

  <p>
    <a href="../README.md">🇬🇧 English</a> ·
    <a href="README_TR.md">🇹🇷 Türkçe</a> ·
    <a href="USER_GUIDE_TR.md">📖 Kullanım Kılavuzu</a> ·
    <a href="benchmarks/benchmark_report.md">📊 Benchmarklar</a>
  </p>
</div>

---

## ⚡ Bulut Aboneliği ve Ağır Donanım Gerektirmeyen Yerel Yapay Zeka

Gerçek zamanlı konuşma çevirisi genellikle ya **ücretli bulut API'lerine** (2–5 saniye ağ gecikmesi ve sesin dış sunuculara gitmesi) ya da standart laptoplarda ekran kartı belleğini tüketen ağır modellere dayanır. Ekran okuma (OCR) araçları ise yalnızca ekranda hazır metin varken çalışır.

**GroundEar**, **sesli oyun diyalogları, ara sahneler, anime/donghua, görsel romanlar, çevrimiçi toplantılar, dersler ve canlı yayınlar** için geliştirilmiş düşük VRAM odaklı yerel bir masaüstü alternatifidir *(ekran OCR tarayıcısı değil, akustik konuşma çevirmenidir)*. Modüler 3 klasörlü yapısı (`models/stt/`, `models/mt/`, `models/vad/`) ile iş yükünü CPU ve GPU arasında paylaştırır:

1. **🔒 Kurulum Sonrası %100 Çevrimdışı Çıkarım:** Çalışma ortamı ve seçilen model ağırlıkları ilk kurulumda bir kez indirilir; sonrasında canlı ses yakalama, konuşma tanıma ve çeviri **%100 yerel ve çevrimdışı** çalışır (sıfır bulut çağrısı, sıfır telemetri).
2. **🛡️ Oyun Sürecine Müdahalesiz Ses Yakalama:** Oyun belleğini okumaz ve DLL enjeksiyonu yapmaz; sistem sesini standart işletim sistemi mikser arayüzlerinden (**Windows WASAPI Loopback** ve **Linux PipeWire**) dinler.
3. **⚡ CPU + INT8 GPU İş Yükü Ayrımı (Düşük VRAM Optimizasyonu):** Konuşma tanıma (`sherpa-onnx` INT8) tamamen CPU çekirdeklerinde **0 MB GPU VRAM** kullanımıyla çalışır; ekran kartı belleği oyunlara ve `CTranslate2` INT8 çeviri motoruna ayrılır (**Hızlı Mod:** NLLB-200 1.3B, ~1.5 GB VRAM | **Edebi Mod:** MADLAD-400 3B, ~3.2 GB VRAM).
4. **👁️ Tıklama Geçirgen Şeffaf HUD:** Çerçevesiz PySide6 altyazı katmanı (60 FPS'te test edilmiştir) ve erişilebilirlik desteği (WCAG 2.2) ile fare tıklamaları arkadaki pencereye geçer.
5. **🎙️ Botsuz Canlı Toplantı & Ders Dökümü:** Çevrimiçi toplantıları, seminerleri ve dersleri görüşmeye dış kayıt botu sokmadan doğrudan kulaklık çıkışından yazıya döker ve çevirir; isteğe bağlı `.txt` / `.srt` kaydı sunar.

<div align="center">
  <br/>
  <a href="../assets/demo.mp4"><img src="../assets/demo.gif" alt="GroundEar Canlı Ses Çeviri Testi" width="100%" /></a>
  <p><em>⚡ <strong>Canlı Ses Çeviri Benchmarkı:</strong> Soldaki videonun gömülü referans altyazısı ile sağdaki GroundEar'ın anlık WASAPI Loopback ses yakalama, Smart Roll ve ~60ms NLLB-200 1.3B çevirisini karşılaştırın.</em></p>
  <p>🔊 <a href="../assets/demo.mp4"><strong>Sesli 55 Saniyelik Tam HD Demo Videosunu İzlemek İçin Tıklayın (MP4, 4.5 MB)</strong></a></p>
</div>

---

## 🚀 Hızlı Başlangıç

### Yöntem 1: Taşınabilir Hazır Paket (Kurulumsuz)
1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından en son `GroundEar-v1.4.0-Windows.zip` paketini indirin.
2. Arşivi istediğiniz bir klasöre çıkartın.
3. Başlatıcınızı seçin:
   - **`GroundEar.exe`**: Standart grafiksel başlatıcı (konsol penceresi olmadan temiz masaüstü deneyimi).
   - **`GroundEar.bat`**: Konsollu hata ayıklama başlatıcısı (sorun giderme için terminal günlüklerini ekranda gösterir).
4. Uygulamayı başlatın! Kendi izole çalışma ortamında otomatik olarak açılacaktır.

> 📦 **Hafif Paket Boyutu ve Çevrimdışı Çalışma Notu:**  
> 12.1 MB boyutundaki taşınabilir dağıtım paketi; tüm motoru, PySide6 arayüzünü ve sürücüleri içerir, GB'larca ağırlıktaki modelleri içinde barındırmaz. Modeller yalnızca ilk kurulumda yerleşik **Model Hub** üzerinden (veya manuel olarak `models/` klasörüne bırakılarak) indirilir. Canlı çalışma sırasında GroundEar **%100 çevrimdışı ve sıfır ağ trafiğiyle** çalışır.

> 🛡️ **Windows SmartScreen Uyarısı Hakkında:**  
> GroundEar kaynağı görüntülenebilir (source-available), bağımsız bir topluluk projesidir. Yıllık ücretli kurumsal Microsoft EV sertifikası bulunmadığından Windows ilk açılışta *"Bilinmeyen Yayıncı"* uyarısı verebilir. Güvenle çalıştırmak için **"Ek bilgi" → "Yine de çalıştır"** seçeneğine tıklamanız yeterlidir. GroundEar %100 çevrimdışıdır, hiçbir sunucuya bağlanmaz.

> 🖥️ **Oyunlar İçin Ekran Modu Şartı:**  
> Şeffaf altyazı katmanının (HUD) 3D oyunların üzerinde sorunsuz görünebilmesi için oyununuzun **Exclusive Fullscreen (Özel Tam Ekran)** yerine **Borderless Windowed (Çerçevesiz Pencereli)** veya **Windowed** modda çalışması gerekir.

### Yöntem 2: Kaynak Koddan Çalıştırma

```bash
# Depoyu klonlayın
git clone https://github.com/TunahanBasri/GroundEar.git
cd GroundEar

# Sanal ortamı oluşturun ve etkinleştirin
python -m venv .venv
.venv\Scripts\activate   # Linux: source .venv/bin/activate

# Bağımlılıkları kurun ve başlatın
pip install -r requirements.txt
python src/main.py
```

> 🐧 **Linux Kullanıcıları:** PipeWire, ALSA ve Wayland ayarları için özel [docs/LINUX_TR.md](LINUX_TR.md) rehberimizi inceleyin.

---

## 🎮 Masaüstü Çeviri Yaklaşımlarının Karşılaştırması

| Özellik / Fark | <img src="../assets/logo.png" width="16" height="16" /> **GroundEar** | 📸 Ekran OCR Araçları | 💉 DLL / Bellek Kancalama Araçları | ☁️ Bulut Tabanlı Araçlar |
| :--- | :---: | :---: | :---: | :---: |
| **Ses Yakalama Yöntemi** | **İS Ses Loopback (WASAPI / PipeWire)** | Yok (Görüntü tarar) | Oyun belleğine sızar | Mikrofon / Sanal Kablo |
| **Oyun Süreciyle Etkileşim** | **Süreç Enjeksiyonu / Bellek Okuma Yok** | Harici ama yüksek GPU yükü | ❌ Oyun sürecini değiştirir | Harici |
| **GPU / Bellek Yükü** | **CPU STT (0 MB VRAM) + INT8 CUDA MT** | %15–30 GPU yükü (OCR) | Düşük | Sıfır |
| **Hedef İçerik & Medya** | **Sesli Oyunlar, Canlı Medya, Toplantılar ve Dersler** | Sadece ekranda yazı varsa | Sadece desteklenen oyunlar | Sadece konuşma |
| **Oyun İçi Kontrol** | **Click-Through HUD (Borderless Windowed)** | Fare pencereye takılabilir | Kancaya göre değişir | Web arayüzü |
| **Maliyet & Gizlilik** | **Ücretsiz Topluluk Sürümü · Yerel Çevrimdışı** | Sınırlı / API Ücreti | Ücretsiz | Aylık $15 – $50 |

> 💡 **Oyun ve Anti-Cheat Uyumluluk Notu:**  
> GroundEar oyunlara DLL enjekte etmez, oyun belleğini okumaz veya oyun süreçlerini değiştirmez; sistem sesini standart işletim sistemi ses arayüzleri (`WASAPI Loopback` ve `PipeWire`) üzerinden yakalar. Bununla birlikte, tekil oyunlar ve üçüncü taraf anti-cheat sistemleriyle uyumluluk **resmi olarak doğrulanmamıştır ve garanti edilmez**.

---

## ⌨️ Global Kısayol Tuşları (Win32 & Linux)

Oyun pencereliyken veya çerçevesiz pencereliyken masaüstüne dönmeden altyazıyı klavyenizden anında yönetin:

| Kısayol | Eylem | Açıklama |
| :--- | :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>H</kbd> | **Hayalet Modu (Ghost)** | Altyazı HUD penceresini anında gizle veya göster |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>P</kbd> | **Duraklat / Sürdür** | Dinleme ve çeviri akışını dondur veya devam ettir |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>L</kbd> | **Tıklama Kilidi (Click-Through)** | Fare tıklamalarının doğrudan arkadaki oyuna geçmesini sağla |

---

## 🏗️ Sistem Mimarisi

GroundEar; ses yakalama, ses tanıma ve çeviri işlemlerini asimetrik ve donanım izolasyonlu bir boru hattına böler:

<details>
<summary><b>🔍 Tam Sistem Mimarisi Diyagramını Genişletmek İçin Tıklayın</b></summary>

```mermaid
flowchart TD
    subgraph AudioCapture ["🔊 Doğrudan Donanım Loopback (Kancasız)"]
        A1["Oyun / Video Ses Çıkışı"] -->|"Windows WASAPI Loopback"| B["Dijital Halka Tampon (RingBuffer)"]
        A2["Oyun / Video Ses Çıkışı"] -->|"Linux PipeWire / PulseAudio"| B["Dijital Halka Tampon (RingBuffer)"]
    end

    subgraph VADLayer ["⚡ Hibrit RMS & Silero Nöral VAD"]
        B -->|"16kHz Yeniden Örneklenmiş Akış"| C{"RMS Ön Filtre & Silero VAD"}
        C -->|"Eşik Altı / Arka Plan Müziği"| D["BGM, OST ve Ses Efektleri Süzülür"]
        C -->|"Eşik Üstü / İnsan Sesi"| E["Konuşma Kesiti Ayrıştırılır"]
    end

    subgraph STTLayer ["🎙️ Ses Tanıma (CPU İzole - 0 MB VRAM)"]
        E --> F["Alibaba Paraformer-Large / SenseVoice-Small"]
        F -->|"Saf Çıkarım: ~35-115ms"| G["Ham Kaynak Altyazı Metni"]
    end

    subgraph MTLayer ["🧠 Nöral Makine Çevirisi (CUDA GPU)"]
        G --> H{"Çeviri Motoru Seçimi"}
        H -->|"Hızlı Mod (3D Oyunlar)"| I["Meta NLLB-200 1.3B INT8<br/>~1.5 GB VRAM / ~60ms"]
        H -->|"Edebi Mod (2D / VN / Dizi)"| J["Google MADLAD-400 3B INT8<br/>~3.2 GB VRAM / ~200ms"]
        I --> K["Akıcı Çevrilmiş Altyazı"]
        J --> K["Akıcı Çevrilmiş Altyazı"]
    end

    subgraph PresentationLayer ["🖥️ 60 FPS Şeffaf Kompozitör"]
        K --> L["PySide6 Tıklama Geçirgen HUD Katmanı"]
        K --> M["Yüksek Hızlı Telemetri Terminali (CLI)"]
    end
```
</details>

---

## 📊 Gecikme Şeffaflığı & Dinamik VAD Profilleri

Teknik şeffaflık adına GroundEar'da gecikme iki ayrı aşamada ele alınır:

1. **⚡ Post-VAD Saf Çıkarım Gecikmesi (Pure Inference Latency):**
   - **Hızlı Profil (SenseVoice CPU + NLLB 1.3B CUDA):** **~95 ms** (~35 ms STT + ~60 ms MT + ~4 ms DSP/UI).
   - **Hassas Profil (Paraformer CPU + NLLB 1.3B CUDA):** **~175 ms** (~115 ms STT + ~60 ms MT).
   - **Edebi Profil (Paraformer CPU + MADLAD 3B CUDA):** **~315 ms** (~115 ms STT + ~200 ms MT).

2. **⏱️ VAD Cümle Sonu Bekleme Penceresi (Endpointing / Silence Threshold):**
   Konuşmacının cümlesini bitirdiğini anlamak için gereken sessizlik bekleme süresidir. Kontrol Masasındaki açılır menüden veya `config.yaml` üzerinden iki hazır profil anlık değiştirilebilir:
   - **⚡ Hızlı Diyalog ve Oyun (`gaming`):** 0.40s sessizlik eşiği — rekabetçi oyun içi diyaloglar ve hızlı ara sahneler için anında tepki.
   - **🎵 Müzik, Anime ve Dizi (`music_anime`):** 0.75s sessizlik eşiği — şarkılardaki ve diyaloglardaki nefes payını koruyarak cümlenin erken bölünmesini önler (Varsayılan).

---

## 📊 Donanım Bütçesi & Performans Matrisi

<details>
<summary><b>📊 Detaylı 4GB Donanım Bütçesi ve Gecikme Dağılımını Görüntülemek İçin Tıklayın</b></summary>
<br/>

Test Ortamı: **Intel Core i7-12700H (14 Çekirdek) + NVIDIA RTX 3050 Ti Laptop (4GB VRAM Sınırı)**

| Bileşen | Motor / Model | Çalıştığı Donanım | VRAM Kullanımı | Saf Çıkarım Gecikmesi (Post-VAD) | Başarı / Kalite |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Ses Yakalama** | WASAPI / PipeWire | İS Ses Sürücüsü | **0 MB** | < 4 ms | 48kHz ➔ 16kHz Loopback |
| **VAD (Ses Filtresi)**| Hibrit RMS + Silero VAD v5 (ONNX) | CPU Native | **0 MB** | ~0.2 ms | Nöral Ses / BGM Ayrıştırma |
| **STT (Ses Tanıma)** | Alibaba Paraformer / SenseVoice (INT8) | CPU (4 P-Cores) | **0 MB** | ~35–115 ms | CJK diyalog testinde %3.75–%6.78 CER |
| **MT (Hızlı Çeviri)** | Meta NLLB-200 1.3B INT8 (`CTranslate2`) | NVIDIA CUDA | **~1.5 GB** | **~60 ms** | Düşük gecikmeli diyalog çevirisi |
| **MT (Edebi Çeviri)**| Google MADLAD-400 3B INT8 (`CTranslate2`) | NVIDIA CUDA | **~3.2 GB** | **~200 ms** | Akıcı bağlamsal Türkçe |
| **UI HUD Arayüzü** | PySide6 Frameless Overlay | Masaüstü Kompozitörü | **~45 MB** | 60 FPS'te test edildi | Tıklama geçirgen şeffaf HUD |
| **TOPLAM (Hızlı)** | **SenseVoice + NLLB 1.3B** | **CPU + GPU Hibrit** | **~1.5 GB** | **~95 ms** | **Düşük VRAM Profili (4GB GPU'da Test Edildi)** |
| **TOPLAM (Edebi)** | **Paraformer + MADLAD 3B** | **CPU + GPU Hibrit** | **~3.2 GB** | **~315 ms** | **Edebi Profil (2D / VN / Medya)** |

> ⚠️ **4 GB VRAM Pratik Notu:** 4 GB VRAM kartlarda masaüstü kompozitörü tipik olarak ~400–600 MB VRAM kullanır. **Hızlı Mod (~1.5 GB VRAM)**, daha hafif 3D yapımlar, bağımsız/eski oyunlar ve masaüstü medya için ~1.8–2.0 GB civarı bellek bırakır; yüksek doku belleği isteyen modern AAA oyunlarda doku ayarlarını düşürmek veya CPU çevirisi kullanmak gerekebilir. **Edebi Mod (~3.2 GB VRAM)** 4 GB havuzunun büyük kısmını kullanır; 2D oyunlar, görsel romanlar, videolar ve toplantılar için uygundur.

</details>

---

## 🎛️ Donanım Ölçeklenmesi (Test Edilen Referans & Tahmini Seviyeler)

Doğrudan **Intel Core i7-12700H + RTX 3050 Ti Laptop (4 GB VRAM)** üzerinde ölçülmüştür; diğer kademeler model kuantizasyon boyutlarına dayalı mimari referans tahminleridir:

| Donanım Seviyesi | Durum / Örnek Donanım | Önerilen STT | Önerilen MT (Çeviri) | Tipik Post-VAD Çıkarım | Notlar |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Giriş / 4GB VRAM** | **✅ Test Edildi: RTX 3050 Ti (4GB)** *(GTX 1650, RTX 2060)* | SenseVoice / Paraformer (0 MB VRAM) | NLLB 1.3B INT8 (Hızlı) / MADLAD 3B INT8 (2D & Medya) | **~95–175 ms** | i7-12700H + 4GB Laptop GPU ölçümü |
| **Orta Segment** | *Tahmini:* RTX 3060 / 4060 (6–8GB) | SenseVoice (CPU) / Whisper Turbo | NLLB 3.3B INT8, MADLAD 3B INT8 | *Tahm. ~120–160 ms* | Ağır 3D oyunlar için ek VRAM payı |
| **İş İstasyonu** | *Tahmini:* RTX 4080 / 4090 (16–24GB) | Whisper Large-v3, Paraformer | Yerel Ollama LLM (`qwen2.5`), MADLAD 3B | *Tahm. < 100 ms* | Kayar pencereli yerel LLM bağlamı |
| **Sadece CPU Laptop** | *Tahmini:* Modern x86-64 (AVX2) | SenseVoice ONNX (CPU INT8) | NLLB 600M / 1.3B (CPU INT8) | *Tahm. ~240–400 ms* | Harici GPU olmadan sistem RAM'inde çalışır |

---

## 📁 Tak-Çalıştır Model Mimarisi (3 Ayrı Klasör)

Model eklemek veya değiştirmek için klasörleri ilgili konuma sürükleyip bırakmanız yeterlidir:

<details>
<summary><b>📂 Varsayılan Model Klasör Hiyerarşisini Görüntülemek İçin Tıklayın (models/stt, models/mt, models/vad)</b></summary>
<br/>

```text
GroundEar/
└── models/
    ├── stt/                          # 🎙️ Sesi Yazıya Dökenler (Speech-to-Text)
    │   ├── paraformer/               # Alibaba Paraformer-Large (Yüksek Doğruluk - 0 MB VRAM)
    │   ├── sensevoice/               # Alibaba SenseVoice-Small (Ultra Hızlı - 35ms)
    │   └── whisper-large-v3-turbo/   # OpenAI Whisper Large-v3-Turbo
    │
    ├── mt/                           # 🧠 Nöral Çeviri Modelleri (Machine Translation)
    │   ├── nllb_ct2_1.3b/            # Meta NLLB-200 1.3B (Hızlı Çeviri)
    │   ├── madlad400_3b_ct2/         # Google MADLAD-400 3B (Edebi Kalite - ~3.2 GB)
    │   ├── nllb_ct2_3.3b/            # Meta NLLB-200 3.3B (Geniş Kelime Dağarcığı)
    │   └── qwen25_ct2_1.5b/          # Qwen 2.5 1.5B INT8
    │
    └── vad/                          # ⚡ Ses Aktivite Filtresi
        └── silero_vad.onnx
```

</details>

- **Sıfır Kodla Model Değişimi:** İndirdiğiniz CTranslate2 veya ONNX modelini `models/mt/` veya `models/stt/` altına atın; arayüz otomatik olarak algılar ve listeler.
- **Ollama Entegrasyonu:** Sisteminizde Ollama çalışıyorsa yerel modeller (`qwen2.5`, `llama3.2` vb.) Kontrol Masasında otomatik listelenir ve diyalog akışını kaybetmemek için kayan bağlam penceresini (sliding context) kullanır.

---

## 💾 Canlı Toplantı Dökümü, Ders Notu & Altyazı Geçmişi (RAM-Only SRT / TXT Export)

GroundEar masaüstü hoparlör çıkışını doğrudan donanım düzeyinde dinlediği için; çevrimiçi toplantılarınızda, video konferanslarda, yabancı dildeki seminer ve derslerde **%100 çevrimdışı canlı konuşma dökümü (speech-to-text) ve anlık çeviri asistanı** olarak da kullanılabilir. Görüşmeye üçüncü taraf kayıt botları girmez ve ses verisi dış sunuculara aktarılmaz:

- **Gizlilik İlkesi:** Canlı çeviriler ve konuşma dökümleri diske otomatik günlük olarak yazılmaz; yalnızca geçici RAM belleğinde tutulur. Program kapandığında bellek tamamen sıfırlanır.
- **İsteğe Bağlı Dışa Aktarma:** Altyazı çubuğundaki `💾 Kaydet` butonu ile zaman damgalı `.srt` altyazı dosyası veya toplantı/ders notu olarak temiz `.txt` konuşma dökümü üretebilirsiniz.

---

## 🤝 Topluluk Çağrısı & Model Ekosistemi

GroundEar her dil ailesine ölçeklenecek şekilde tasarlanmıştır. Diliniz için hızlı çalışan kuantize bir model (CTranslate2, ONNX, GGUF) test ettiyseniz **[Topluluk Modelleri Başlığı #1](https://github.com/TunahanBasri/GroundEar/issues/1)** üzerinden önerilerinizi paylaşın.

---

## 🔒 Gizlilik Garantisi

- **Sıfır Ağ Trafiği:** Canlı çalışma sırasında hiçbir internet bağlantısı gerektirmez.
- **Sıfır Ses Kaydı:** Yakalanan ses tamponları yalnızca uçucu RAM belleğinde geçici olarak tutulur.
- **Denetlenebilir Kaynağı Görüntülenebilir (Source-Available) Mimari:** Tamamen şeffaf, incelenebilir ve çoğaltılabilir kod tabanı.

---

## 📄 Lisans & Ticari Başvurular

GroundEar, **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/)** ile korunmaktadır — **Kaynağı Görüntülenebilir (Source-Available) Topluluk Sürümü**.

- **Kişisel ve Gayriticari Kullanım:** Kişisel oyun oynama, anime/film/dizi izleme, eğitim, inceleme ve gayriticari araştırma için tamamen ücretsizdir.
- **Ticari Kullanım:** Ticari bir fayda sağlama, kurumsal dağıtım, kapalı paketleme veya ticari servislere entegrasyon geliştiricinin ayrı bir ticari lisansına tabidir.
- **Ticari Lisanslama İletişimi:** Geliştiriciyle doğrudan **[GitHub Sponsors / Profil](https://github.com/TunahanBasri)** üzerinden iletişime geçebilirsiniz. Ayrıntılı yasal şartlar için [`LICENSE`](../LICENSE) belgesini inceleyin.
