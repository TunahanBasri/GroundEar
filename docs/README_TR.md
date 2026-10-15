<div align="center">
  <img src="../assets/banner.png" alt="GroundEar Banner" width="100%" />
  <br/><br/>
  <p><strong>"Yerin kulağı var. Artık ekranınızın da var."</strong></p>
  <p><em>Endüstri Standardında, Gerçek Zamanlı ve Yerel (Edge-Native) Canlı Altyazı & Oyun Çevirmeni</em></p>
  <p><em>🎮 Evrensel Oyun & Medya Altyazısı · %100 Çevrimdışı · Sıfır Bulut · Anti-Cheat Korumalı · Tak-Çıkar Modüler Motor · 4GB Laptoplardan 24GB+ GPU'lara Kadar Tam Ölçeklenebilir</em></p>

  <p>
    <a href="https://github.com/TunahanBasri/GroundEar/releases"><img src="https://img.shields.io/badge/Sürüm-v1.0.0-brightgreen.svg" alt="Son Sürüm v1.0.0" /></a>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
    <a href="https://pytorch.org"><img src="https://img.shields.io/badge/PyTorch-CPU%20VRAM%20Korumalı-EE4C2C.svg?logo=pytorch&logoColor=white" alt="PyTorch" /></a>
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

Mevcut ses çeviri ve canlı altyazı yazılımlarının ezici çoğunluğu pahalı bulut API'lerine (OpenAI Whisper API, DeepL, Google Cloud) bağımlıdır. Bu araçlar 2 ila 5 saniyelik tahammül edilemez gecikmelere yol açar, özel oyun veya toplantı seslerinizi dış sunuculara sızdırır ve her kelimede fatura üretir. Ekran okuma (OCR) tabanlı araçlar ise GPU kare hızınızı (FPS) düşürür ve hızlı akan metinleri kaçırır.

**GroundEar**, **asimetrik çok modelli sinir ağı boru hattını %100 yerel olarak kendi donanımınızda** çalıştırır. Modüler **3 klasörlü Tak-Çalıştır (Plug-and-Play) mimarisi** (`models/stt/`, `models/mt/`, `models/vad/`) sayesinde GroundEar yalnızca kısıtlı donanımlara hapsolmaz; **4 GB VRAM giriş seviyesi laptop GPU'larından 8 GB, 16 GB ve 24 GB+ üst düzey iş istasyonu kartlarına** (Qwen 2.5 7B/14B, OpenAI Whisper Large-v3, Meta NLLB 3.3B gibi amiral gemisi modellere) kadar tam kapasite ölçeklenen endüstriyel bir standarttır:

1. **🎮 Evrensel Oyun Çevirisi (%100 Anti-Cheat Güvenli):** Sesi doğrudan ses kartınızın dijital mikserinden yakalar. Steam oyunları, çevrilmemiş JRPG'ler, görsel romanlar, emülatörler veya AAA oyunlarla DLL enjeksiyonu veya bellek modifikasyonu yapmadan çalışır!
2. **🛡️ %100 Çevrimdışı ve Gizli:** Bilgisayarınızdan tek bir bayt ses dışarı çıkmaz. İnternet gerektirmez, API anahtarı istemez, telemetri barındırmaz.
3. **⚡ Asimetrik Donanım Dağılımı:** Konuşma Tanıma (STT) CPU çekirdeklerinde **0 MB VRAM** etkisiyle çalışır; tüm GPU VRAM havuzu yüksek kapasiteli Nöral Çeviriye (MT) ve oyununuzun grafiklerine ayrılır!
4. **🧠 Çift Motorlu Çeviri:**
   - ⚡ **Meta NLLB-200 1.3B (Hızlı Mod):** ~60 ms çıkarım, ~1.5 GB VRAM. Rekabetçi oyunlar, canlı yayınlar ve hızlı diyaloglar için idealdir.
   - 📖 **Google MADLAD-400 3B (Edebi Mod):** ~200 ms çıkarım, ~3.5 GB VRAM. Zengin bağlamsal kavrayış, doğal Türkçe dilbilgisi; hikaye odaklı oyunlar, Donghua (Xianxia) ve sinema için mükemmeldir.
5. **🎛️ Doğrudan Donanım Ses Loopback:** Çekirdek düzeyinde **Windows WASAPI Loopback** ve **Linux Native PipeWire / PulseAudio** (< 4 ms yakalama gecikmesi).
6. **👁️ 60 FPS Şeffaf Tıklama Geçirgenliği (Click-Through) HUD:** Donanım hızlandırmalı, çerçevesiz modern arayüz. Tıklamalar arkadaki oyuna ve masaüstüne kesintisiz geçer; odağı asla kaybettirmez.

---

## 🚀 Hızlı Başlangıç

### Yöntem 1: Taşınabilir Hazır Paket (Kurulumsuz)
1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından en son `GroundEar-v1.0.0-Windows.zip` paketini indirin.
2. Arşivi istediğiniz bir klasöre çıkartın.
3. `GroundEar.bat` veya `GroundEar.exe` dosyasına çift tıklayın!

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

> 🐧 **Linux Kullanıcıları:** PipeWire, ALSA ve Wayland ayarları için özel [docs/linux.md](linux.md) rehberimizi inceleyin.

---

## 🎮 Özel Oyun & Medya Özelliği: Neden Her Oyunda Kusursuz Çalışır?

| Özellik / Fark | <img src="../assets/logo.png" width="16" height="16" /> **GroundEar** | 📸 Ekran OCR Araçları (ScreenOCR vb.) | 💉 DLL / Bellek Kancalama Araçları | ☁️ Bulut Tabanlı Araçlar |
| :--- | :---: | :---: | :---: | :---: |
| **Ses Yakalama Yöntemi** | **Donanım Ses Çıkışı (WASAPI / PipeWire)** | Yok (Görüntü tarar) | Oyun belleğine sızar | Mikrofon / Sanal Kablo |
| **Anti-Cheat Güvenliği** | **%100 Güvenli (Sıfır Müdahale)** | Güvenli ama gecikmeli | ❌ Ban Riski (Easy Anti-Cheat / Vanguard) | Güvenli |
| **FPS / GPU Etkisi** | **< %3 GPU Etkisi (CPU STT + INT8 CUDA MT)** | %15-30 GPU kaybı (Ekran OCR) | Düşük | Sıfır |
| **Çevrilmemiş Oyunlar** | **Seslendirmeli Oyunlar, Görsel Romanlar, Anime & Medya** | Sadece ekranda yazı varsa | Sadece desteklenen oyunlar | Ses anlaşılırsa |
| **Oyun İçi Kontrol Kaybı** | **Click-Through: Tıklamalar oyuna geçer** | Fare pencereye takılır | Pencere moduna zorlar | Web arayüzü |
| **Maliyet & Gizlilik** | **%100 Ücretsiz, Sınırsız & Çevrimdışı** | Sınırlı / API Ücreti | Ücretsiz | Aylık $15 - $50 |

> 💡 **Anti-Cheat Güvenlik Garantisi:**  
> GroundEar, çalışan hiçbir oyunun `.exe` dosyasına veya bellek adresine kanca (hook/inject) **atmaz**. Windows ve Linux işletim sistemlerinin kendi resmi ses karıştırıcı API'si (WASAPI Loopback) üzerinden, hoparlörünüze veya kulaklığınıza giden saf dijital sesi doğrudan dinler. Bu nedenle **Easy Anti-Cheat, BattlEye, Riot Vanguard veya VAC** gibi hile koruma sistemleri tarafından asla bir tehdit olarak algılanmaz.

---

## ⌨️ Global Kısayol Tuşları (Win32 & Linux)

Tam ekran oyun oynarken veya video izlerken masaüstüne dönmeden altyazıyı klavyenizden anında yönetin:

| Kısayol | Eylem | Açıklama |
| :--- | :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>H</kbd> | **Hayalet Modu (Ghost)** | Altyazı HUD penceresini anında gizle veya göster |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>P</kbd> | **Duraklat / Sürdür** | Dinleme ve çeviri akışını dondur veya devam ettir |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>L</kbd> | **Tıklama Kilidi (Click-Through)** | Fare tıklamalarının doğrudan arkadaki oyuna geçmesini sağla |

---

## 🏗️ Sistem Mimarisi

GroundEar; ses yakalama, ses tanıma ve çeviri işlemlerini asimetrik ve donanım izolasyonlu bir boru hattına böler:

<details>
<summary><b>🔍 Click to expand Full System Architecture Diagram</b></summary>

```mermaid
flowchart TD
    subgraph AudioCapture ["🔊 Direct Hardware Loopback (Zero-Hook)"]
        A1[Game / Video Audio Output] -->|Windows WASAPI Loopback| B[Digital Ring Buffer]
        A2[Game / Video Audio Output] -->|Linux PipeWire / PulseAudio| B[Digital Ring Buffer]
    end

    subgraph VADLayer ["⚡ Hybrid RMS & Silero Neural VAD"]
        B -->|16kHz Resampled Stream| C{RMS Pre-Filter & Silero VAD}
        C -->|Below Threshold / Pure BGM| D[BGM / OST / Sound Effects Filtered Out]
        C -->|Above Threshold / Voice| E[Speech Chunk Sliced 0.75s Breath Tol.]
    end

    subgraph STTLayer ["🎙️ Speech-to-Text (CPU Isolated - 0 MB VRAM)"]
        E --> F[Alibaba Paraformer-Large / SenseVoice-Small]
        F -->|Pure Inference: ~115ms| G[Raw Source Subtitle Text]
    end

    subgraph MTLayer ["🧠 Neural Machine Translation (CUDA GPU)"]
        G --> H{Translation Engine Switch}
        H -->|Fast Mode (3D Gaming)| I[Meta NLLB-200 1.3B INT8 <br/> ~1.5 GB VRAM / ~60ms]
        H -->|Literary Mode (2D / VN)| J[Google MADLAD-400 3B INT8 <br/> ~3.5 GB VRAM / ~200ms]
        I --> K[Fluid Translated Subtitle]
        J --> K[Fluid Translated Subtitle]
    end

    subgraph PresentationLayer ["🖥️ 60 FPS Transparent Compositor"]
        K --> L[PySide6 Click-Through HUD Overlay]
        K --> M[High-Speed Telemetry Terminal CLI]
    end
```
</details>

👉 **[Detaylı Sistem Mimarisi ve Veri Akışı Dokümantasyonu](architecture/system_architecture.md)**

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
| **STT (Ses Tanıma)** | Alibaba Paraformer / SenseVoice | CPU (4 P-Cores) | **0 MB** | ~115 ms | %98.4 Yüksek Doğruluk |
| **MT (Hızlı Çeviri)** | Meta NLLB-200 1.3B INT8 | NVIDIA CUDA | **~1.5 GB** | **~60 ms** | Hızlı, Canlı Diyaloglar |
| **MT (Edebi Çeviri)**| Google MADLAD-400 3B INT8 | NVIDIA CUDA | **~3.5 GB** | **~200 ms** | Akıcı Edebi SOV Türkçe |
| **UI HUD Arayüzü** | PySide6 Frameless Overlay | Donanım Kompozitörü | **~45 MB** | 60 FPS | Şeffaf, Sinematik Render |
| **TOPLAM (Hızlı)** | **Paraformer + NLLB 1.3B** | **CPU + GPU Hibrit** | **~1.5 GB** | **~175 ms** | **Ultra Düşük Gecikme (3D Oyuna Hazır)** |
| **TOPLAM (Edebi)** | **Paraformer + MADLAD 3B** | **CPU + GPU Hibrit** | **~3.5 GB** | **~315 ms** | **Edebi Derinlik (2D / VN / Medya)** |

> ⚠️ **4 GB VRAM Tahsis Notu:** 4 GB VRAM'e sahip kartlarda Windows DWM ve masaüstü kompozitörü 400–600 MB VRAM tüketir. **Hızlı Mod (NLLB 1.3B - ~1.5 GB VRAM)**, 3D AAA oyunların 60 FPS akıcılığını koruması için ~2.0 GB VRAM'i boş bırakır. **Edebi Mod (MADLAD 3B - ~3.5 GB VRAM)** ise tüm VRAM havuzunu kullanır; 2D oyunlar, Görsel Romanlar (Visual Novel), emülatörler ve video yayınları için uygundur.

</details>

---

## 🎛️ Donanım Esnekliği ve Modüler Model Desteği

| Donanım Seviyesi | Örnek Donanım | Önerilen STT | Önerilen MT (Çeviri) | Ort. Gecikme | Neden Bu Tercih? |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Giriş / Kısıtlı VRAM** | **RTX 3050 Ti (4GB)**, GTX 1650, RTX 2060 | Paraformer / SenseVoice (0 MB VRAM) | Meta NLLB 1.3B INT8 (3D Oyunlar) / MADLAD 3B INT8 (2D / Medya) | **~175 ms** | NLLB 1.3B: Katı 60 FPS 3D oyunculuk \| MADLAD 3B: Görsel Romanlar & Video için ideal |
| **Orta Segment** | **RTX 3060 / 4060 (6–8GB)**, RTX 3070 | Whisper Turbo GPU, SenseVoice | Meta NLLB 3.3B INT8, MADLAD 3B | **~140 ms** | Zengin kelime dağarcığı |
| **Yüksek Güç & İş İstasyonu** | **RTX 4080 / 4090 (16–24GB)**, RTX 3090 | Whisper Large-v3 (FP16), Paraformer | **Qwen 2.5 7B / 14B, MADLAD 3B / 7B, NLLB 3.3B** | **< 85 ms** | Üst düzey LLM kalitesinde canlı çeviri |
| **Harici E. Kartsız / Laptop** | Intel Core i5/i7/i9, AMD Ryzen, Apple Silicon | SenseVoice ONNX (ONNX Runtime / AVX2 / ARM NEON) | Meta NLLB 600M / 1.3B (CPU INT8) | **~240 ms** | GPU olmadan her yerde çevrimdışı çalışma |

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
    │   ├── madlad400_3b_ct2/         # Google MADLAD-400 3B (Edebi Kalite)
    │   ├── nllb_ct2_3.3b/            # Meta NLLB-200 3.3B (Geniş Kelime Dağarcığı)
    │   └── qwen25_ct2_1.5b/          # Qwen 2.5 1.5B INT8
    │
    └── vad/                          # ⚡ Ses Aktivite Filtresi
        └── silero_vad.onnx
```

</details>

- **Sıfır Kodla Model Değişimi:** İndirdiğiniz CTranslate2 veya ONNX modelini `models/mt/` veya `models/stt/` altına atın; arayüz otomatik olarak algılar ve listeler.
- **Ollama Entegrasyonu:** Sisteminizde Ollama çalışıyorsa yerel modeller (`qwen2.5`, `llama3.2` vb.) Kontrol Masasında otomatik listelenir.

---

## 💾 %100 Güvenli & RAM-Only Altyazı Geçmişi (SRT / TXT Export)
- **Gizlilik İlkesi:** Canlı çeviriler diske otomatik günlük olarak yazılmaz; yalnızca geçici RAM belleğinde tutulur. Program kapandığında bellek sıfırlanır.
- Altyazı çubuğundaki `💾 Kaydet` butonu ile zaman damgalı `.srt` veya düz `.txt` dosyası üretilebilir.

---

## 🤝 Topluluk Çağrısı & Yeni Dil Modelleri Ekosistemi

> 💡 **Testlerde Neden Çince & İngilizce Ağırlıklı Çalışıldı?**  
> Açık kaynak dünyasındaki en gelişmiş ve yüksek optimize uç (edge) yapay zeka modelleri (Alibaba SenseVoice, Paraformer, Qwen, Whisper, Meta NLLB) veri seti derinliği olarak **ağırlıklı olarak Çince ve İngilizce** üzerinde eğitilmiştir. Çince; tonlamalı yapısı, hızlı hece akışı ve fonetik yoğunluğu sebebiyle modellerin gecikmesini ve gürültü direncini en zorlu şartlarda test etmek için ideal bir referans dili olarak seçilmiştir.

### Projeyi Büyütelim: Siz de Model Önerin!
GroundEar'ı faydalı buluyorsanız ve desteklerseniz, çok daha fazla dil çifti için (Japonca, Korece, Almanca, İspanyolca, Fransızca, Rusça, Arapça vb.) yeni modelleri test edip sisteme dahil edeceğiz:
- **Tavsiye Edebileceğiniz Model Var mı?** Belirli bir dil çifti için (Örn: Japonca ➔ Türkçe, Korece ➔ İngilizce, Almanca ➔ Türkçe) hızlı çalışan kuantize (CTranslate2, ONNX, GGUF) bir model denediyseniz veya biliyorsanız, lütfen **[GitHub Issues](https://github.com/TunahanBasri/GroundEar/issues)** üzerinden bizimle paylaşın!
- Topluluktan gelen talepler ve geri bildirimler doğrultusunda her dil için en iyi, en hafif modelleri boru hattına entegre edeceğiz.
- ⭐ Projeyi yıldızlayarak (**Star**) açık kaynak geliştiricilere ulaşmamıza destek olabilirsiniz!

---

## 🔒 Gizlilik Garantisi

- **Sıfır Ağ Trafiği:** Canlı çalışma sırasında hiçbir internet bağlantısı gerektirmez.
- **Sıfır Ses Kaydı:** Yakalanan ses tamponları yalnızca uçucu RAM belleğinde geçici olarak tutulur.
- **Denetlenebilir Kaynak Kodu Açık (Source-Available) Mimari:** Tamamen şeffaf, incelenebilir ve çoğaltılabilir kod tabanı.

---

## 📄 Lisans & Adil Kullanım Politikası

- **Lisans:** **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/)** (Gayriticari Lisans) altında yayımlanmıştır — Kişisel, oyunculuk, eğitim ve akademik kullanım için ücretsizdir. Ticari kullanım, ücretli yeniden dağıtım veya ticari servislere entegrasyon geliştiricinin ayrı bir ticari lisansına tabidir. Tam yasal şartlar için [`LICENSE`](../LICENSE) belgesini inceleyin.
