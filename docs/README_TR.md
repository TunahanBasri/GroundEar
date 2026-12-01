<div align="center">
  <img src="../assets/banner.png" alt="GroundEar Banner" width="100%" />
  <br/><br/>
  <p><strong>"Yerin kulağı var. Artık ekranınızın da var."</strong></p>
  <p><em>Endüstri Standardında, Gerçek Zamanlı ve Yerel (Edge-Native) Canlı Altyazı, Oyun & Toplantı Çevirmeni</em></p>
  <p><em>🎮 Oyunlar, Medya, Çevrimiçi Toplantılar & Dersler İçin Evrensel Ses Altyazısı · %100 Çevrimdışı · Sıfır Bulut · Botsuz & Anti-Cheat Korumalı · 4GB Laptoplardan 24GB+ GPU'lara Tam Ölçeklenebilir</em></p>

  <p>
    <a href="https://github.com/TunahanBasri/GroundEar/releases"><img src="https://img.shields.io/badge/Sürüm-v1.4.0-brightgreen.svg" alt="Son Sürüm v1.4.0" /></a>
    <a href="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml"><img src="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml/badge.svg" alt="CI Testleri" /></a>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
    <a href="https://github.com/k2-fsa/sherpa-onnx"><img src="https://img.shields.io/badge/sherpa--onnx-CPU%200MB%20VRAM-EE4C2C.svg" alt="sherpa-onnx CPU" /></a>
    <a href="https://github.com/OpenNMT/CTranslate2"><img src="https://img.shields.io/badge/CTranslate2-CUDA%20INT8-brightgreen.svg" alt="CTranslate2" /></a>
    <a href="https://onnxruntime.ai"><img src="https://img.shields.io/badge/ONNX%20Runtime-INT8%20Optimize-005CED.svg" alt="ONNX Runtime" /></a>
    <a href="https://wiki.qt.io/Qt_for_Python"><img src="https://img.shields.io/badge/PySide6-Çerçevesiz%20HUD-41CD52.svg?logo=qt&logoColor=white" alt="PySide6" /></a>
    <a href="../LICENSE"><img src="https://img.shields.io/badge/Lisans-PolyForm--Gayriticari--1.0.0-orange.svg" alt="Lisans: PolyForm Gayriticari 1.0.0" /></a>
    <a href="https://github.com/sponsors/TunahanBasri"><img src="https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa.svg?logo=githubsponsors&logoColor=white" alt="GitHub'da Sponsor Ol" /></a>
  </p>

  <p>
    <a href="../README.md">🇬🇧 English Documentation</a> ·
    <a href="README_TR.md">🇹🇷 Türkçe Dokümantasyon</a> ·
    <a href="USER_GUIDE_TR.md">📖 Kullanım Kılavuzu</a> ·
    <a href="benchmarks/benchmark_report.md">📊 Bilimsel Benchmarklar</a>
  </p>
</div>

---

## ⚡ Devrimsel Yaklaşım: Donanımınızda Koşan Yeni Nesil Yapay Zeka

Mevcut ses çeviri ve canlı altyazı yazılımlarının ezici çoğunluğu pahalı bulut API'lerine (OpenAI Whisper API, DeepL, Google Cloud) bağımlıdır. Bu araçlar 2 ila 5 saniyelik tahammül edilemez gecikmelere yol açar, özel seslerinizi dış sunuculara sızdırır ve her kelimede fatura üretir. Ekran okuma (OCR) tabanlı araçlar ise GPU kare hızınızı (FPS) düşürür ve hızlı akan metinleri kaçırır.

**GroundEar**, **asimetrik çok modelli sinir ağı boru hattını %100 yerel olarak kendi donanımınızda** çalıştırır. GroundEar özellikle **Sesli Oyun Diyalogları, Ara Sahneler (Cutscenes), Anime/Donghua, Görsel Romanlar, Çevrimiçi Toplantılar, Dersler ve Canlı Yayınlar** için tasarlanmış akustik bir konuşma çevirmenidir (ekrandaki sessiz menüleri okuyan bir OCR tarayıcısı değildir). Modüler **3 klasörlü Tak-Çalıştır (Plug-and-Play) mimarisi** (`models/stt/`, `models/mt/`, `models/vad/`) sayesinde **4 GB VRAM giriş seviyesi laptop GPU'larından 8 GB, 16 GB ve 24 GB+ üst düzey iş istasyonu kartlarına** kadar tam kapasite ölçeklenir:

1. **🛡️ %100 Çevrimdışı & Anti-Cheat Korumalı:** Sıfır bulut çağrısı, sıfır telemetri ve sıfır oyun içi kod enjeksiyonu (DLL-free). Sesi doğrudan donanım ses mikserinizden (Windows WASAPI Loopback & Linux PipeWire, < 4 ms gecikme) yakalar.
2. **⚡ Asimetrik Sıfır VRAM Mimarisi:** Konuşma Tanıma (STT) motoru tamamen CPU çekirdeklerinde **0 MB VRAM** etkisiyle çalışır; tüm ekran kartı kapasitesi oyununuza ve nöral çeviriye kalır.
3. **🧠 Çift Motorlu Nöral Çeviri:** Hızlı rekabetçi diyaloglar için **Hızlı Mod** (NLLB-200 1.3B, ~60 ms) ile hikaye odaklı edebi yapımlar için **Edebi Mod** (MADLAD-400 3B, ~200 ms) arasında anlık geçiş.
4. **👁️ 60 FPS Şeffaf Tıklama Geçirgenliği (Click-Through) HUD:** Donanım hızlandırmalı, çerçevesiz PySide6 altyazı arayüzü ve erişilebilirlik desteği (EAA 2025/WCAG 2.2). Tıklamalar odağı kaybetmeden arkadaki oyuna kesintisiz geçer.
5. **🎙️ Botsuz Canlı Toplantı, Konferans & Ders Altyazısı:** Çevrimiçi toplantıları, video konferansları, seminerleri ve dersleri doğrudan kulaklığınızdan dinleyerek anlık yazıya döker ve çevirir; görüşmeye hiçbir dış kayıt botu katılmaz, sesiniz buluta gitmez ve oturum sonunda tek tıkla `.txt` / `.srt` konuşma dökümü alabilirsiniz.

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

## 🎮 Özel Oyun & Medya Özelliği: Neden Her Oyunda Kusursuz Çalışır?

| Özellik / Fark | <img src="../assets/logo.png" width="16" height="16" /> **GroundEar** | 📸 Ekran OCR Araçları | 💉 DLL / Bellek Kancalama Araçları | ☁️ Bulut Tabanlı Araçlar |
| :--- | :---: | :---: | :---: | :---: |
| **Ses Yakalama Yöntemi** | **Donanım Ses Çıkışı (WASAPI / PipeWire)** | Yok (Görüntü tarar) | Oyun belleğine sızar | Mikrofon / Sanal Kablo |
| **Anti-Cheat Güvenliği** | **%100 Güvenli (Sıfır Müdahale)** | Güvenli ama gecikmeli | ❌ Ban Riski (Easy Anti-Cheat / Vanguard) | Güvenli |
| **FPS / GPU Etkisi** | **< %3 GPU Etkisi (CPU STT + INT8 CUDA MT)** | %15-30 GPU kaybı (Ekran OCR) | Düşük | Sıfır |
| **Hedef İçerik & Medya** | **Sesli Oyunlar, Canlı Medya, Toplantılar ve Dersler** | Sadece ekranda yazı varsa | Sadece desteklenen oyunlar | Ses anlaşılırsa |
| **Oyun İçi Kontrol Kaybı** | **Click-Through: Tıklamalar oyuna geçer** | Fare pencereye takılır | Pencere moduna zorlar | Web arayüzü |
| **Maliyet & Gizlilik** | **%100 Ücretsiz, Sınırsız & Çevrimdışı** | Sınırlı / API Ücreti | Ücretsiz | Aylık $15 - $50 |

> 💡 **Anti-Cheat Güvenlik Garantisi:**  
> GroundEar, çalışan hiçbir oyunun `.exe` dosyasına veya bellek adresine kanca (hook/inject) **atmaz**. Windows ve Linux işletim sistemlerinin kendi resmi ses karıştırıcı API'si (WASAPI Loopback) üzerinden, hoparlörünüze veya kulaklığınıza giden saf dijital sesi doğrudan dinler. Bu nedenle **Easy Anti-Cheat, BattlEye, Riot Vanguard veya VAC** gibi hile koruma sistemleri tarafından asla bir tehdit olarak algılanmaz.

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
| **Ses Yakalama** | WASAPI / PipeWire | Çekirdek Sürücü | **0 MB** | < 4 ms | Bit-perfect Loopback |
| **VAD (Ses Filtresi)**| Hibrit RMS + Silero VAD (ONNX) | CPU Native | **0 MB** | 0.2 ms | BGM / OST Nöral Ses Ayrıştırma |
| **STT (Ses Tanıma)** | Alibaba Paraformer / SenseVoice | CPU (4 P-Cores) | **0 MB** | ~35–115 ms | %98.4 Yüksek Doğruluk |
| **MT (Hızlı Çeviri)** | Meta NLLB-200 1.3B INT8 | NVIDIA CUDA | **~1.5 GB** | **~60 ms** | Hızlı, Canlı Diyaloglar |
| **MT (Edebi Çeviri)**| Google MADLAD-400 3B INT8 | NVIDIA CUDA | **~3.2 GB** | **~200 ms** | Akıcı Edebi SOV Türkçe |
| **UI HUD Arayüzü** | PySide6 Frameless Overlay | Donanım Kompozitörü | **~45 MB** | 60 FPS | Şeffaf, Sinematik Render |
| **TOPLAM (Hızlı)** | **SenseVoice + NLLB 1.3B** | **CPU + GPU Hibrit** | **~1.5 GB** | **~95 ms** | **Ultra Düşük Gecikme (3D Oyuna Hazır)** |
| **TOPLAM (Edebi)** | **Paraformer + MADLAD 3B** | **CPU + GPU Hibrit** | **~3.2 GB** | **~315 ms** | **Edebi Derinlik (2D / VN / Medya)** |

> ⚠️ **4 GB VRAM Tahsis Notu:** 4 GB VRAM'e sahip kartlarda Windows DWM ve masaüstü kompozitörü 400–600 MB VRAM tüketir. **Hızlı Mod (NLLB 1.3B - ~1.5 GB VRAM)**, 3D AAA oyunların 60 FPS akıcılığını koruması için ~2.0 GB VRAM'i boş bırakır. **Edebi Mod (MADLAD 3B - ~3.2 GB VRAM)** ise tüm VRAM havuzunu kullanır; 2D oyunlar, Görsel Romanlar (Visual Novel), emülatörler ve video yayınları için uygundur.

</details>

---

## 🎛️ Donanım Esnekliği ve Modüler Model Desteği

| Donanım Seviyesi | Örnek Donanım | Önerilen STT | Önerilen MT (Çeviri) | Ort. Saf Çıkarım | Neden Bu Tercih? |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Giriş / Kısıtlı VRAM** | **RTX 3050 Ti (4GB)**, GTX 1650, RTX 2060 | SenseVoice / Paraformer (0 MB VRAM) | Meta NLLB 1.3B INT8 (3D Oyunlar) / MADLAD 3B INT8 (2D / Medya) | **~95–175 ms** | NLLB 1.3B: Katı 60 FPS 3D oyunculuk \| MADLAD 3B: Görsel Romanlar & Video için ideal |
| **Orta Segment** | **RTX 3060 / 4060 (6–8GB)**, RTX 3070 | Whisper Turbo GPU, SenseVoice | Meta NLLB 3.3B INT8, MADLAD 3B | **~140 ms** | Zengin kelime dağarcığı |
| **Yüksek Güç & İş İstasyonu** | **RTX 4080 / 4090 (16–24GB)**, RTX 3090 | Whisper Large-v3 (FP16), Paraformer | **Qwen 2.5 7B / 14B, MADLAD 3B / 7B, NLLB 3.3B** | **< 85 ms** | Üst düzey LLM kalitesinde canlı bağlamsal çeviri |
| **Harici E. Kartsız / Laptop** | Intel Core i5/i7/i9, AMD Ryzen | SenseVoice ONNX (ONNX Runtime / AVX2) | Meta NLLB 600M / 1.3B (CPU INT8) | **~240 ms** | GPU olmadan her yerde çevrimdışı çalışma |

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
