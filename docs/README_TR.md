<div align="center">
  <img src="../assets/banner.png" alt="GroundEar Banner" width="100%" />
  <br/><br/>
  <p><strong>"Yerin kulağı var. Artık ekranınızın da var."</strong></p>
  <p><em>Sesli oyunlar, medya, çevrimiçi toplantılar ve dersler için yerel, gerçek zamanlı masaüstü ses altyazısı ve konuşma çevirmeni.</em></p>

  <p>
    <a href="https://github.com/TunahanBasri/GroundEar/releases"><img src="https://img.shields.io/badge/Sürüm-v1.4.0-brightgreen.svg" alt="Son Sürüm v1.4.0" /></a>
    <a href="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-Başarılı-brightgreen.svg" alt="CI Testleri" /></a>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
    <a href="../LICENSE"><img src="https://img.shields.io/badge/Lisans-PolyForm--Gayriticari--1.0.0-orange.svg" alt="Lisans: PolyForm Gayriticari 1.0.0" /></a>
    <a href="https://github.com/sponsors/TunahanBasri"><img src="https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa.svg?logo=githubsponsors&logoColor=white" alt="GitHub'da Sponsor Ol" /></a>
  </p>

  <p>
    <strong>Dokümantasyon:</strong>
    <a href="../README.md">English</a> ·
    <a href="README_TR.md">Türkçe</a> ·
    <a href="USER_GUIDE_TR.md">Kullanım Kılavuzu</a> ·
    <a href="benchmarks/benchmark_report.md">Benchmarklar</a>
  </p>
</div>

---

## Genel Bakış

Gerçek zamanlı konuşma çevirisi genellikle ya **ücretli bulut API'lerine** (2–5 saniye ağ gecikmesi ve sesin dış sunuculara gitmesi) ya da standart dizüstü bilgisayarlarda ekran kartı belleğini tüketen ağır modellere dayanır. Ekran okuma (OCR) araçları ise yalnızca ekranda hazır metin varken çalışır.

**GroundEar**, **sesli oyun diyalogları, ara sahneler, anime/donghua, görsel romanlar, çevrimiçi toplantılar, dersler ve canlı yayınlar** için geliştirilmiş düşük VRAM odaklı yerel bir masaüstü alternatifidir *(ekran OCR tarayıcısı değil, akustik konuşma çevirmenidir)*. Modüler 3 klasörlü yapısı (`models/stt/`, `models/mt/`, `models/vad/`) ile iş yükünü CPU ve GPU arasında paylaştırır:

1. **Kurulum Sonrası %100 Çevrimdışı Çıkarım:** Çalışma ortamı ve seçilen model ağırlıkları ilk kurulumda bir kez indirilir; sonrasında canlı ses yakalama, konuşma tanıma ve çeviri **%100 yerel ve çevrimdışı** çalışır (sıfır bulut çağrısı, sıfır telemetri).
2. **Oyun Sürecine Müdahalesiz Ses Yakalama:** Oyun belleğini okumaz ve DLL enjeksiyonu yapmaz; sistem sesini standart işletim sistemi mikser arayüzlerinden (**Windows WASAPI Loopback** ve **Linux PipeWire**) dinler.
3. **CPU + INT8 GPU İş Yükü Ayrımı (Düşük VRAM Optimizasyonu):** Konuşma tanıma (`sherpa-onnx` INT8) tamamen CPU çekirdeklerinde **0 MB GPU VRAM** kullanımıyla çalışır; ekran kartı belleği oyunlara ve `CTranslate2` INT8 çeviri motoruna ayrılır (**Hızlı Mod:** NLLB-200 1.3B, ~1.5 GB VRAM | **Edebi Mod:** MADLAD-400 3B, ~3.2 GB VRAM).
4. **Tıklama Geçirgen Şeffaf HUD:** Çerçevesiz PySide6 altyazı katmanı (60 FPS'te test edilmiştir) ve erişilebilirlik desteği (WCAG 2.2) ile fare tıklamaları arkadaki pencereye geçer.
5. **Botsuz Canlı Toplantı & Ders Dökümü:** Çevrimiçi toplantıları, seminerleri ve dersleri görüşmeye dış kayıt botu sokmadan doğrudan kulaklık çıkışından yazıya döker ve çevirir; isteğe bağlı `.txt` / `.srt` kaydı sunar.

<div align="center">
  <br/>
  <a href="../assets/demo.mp4"><img src="../assets/demo.gif" alt="GroundEar Canlı Ses Çeviri Testi" width="100%" /></a>
  <p><em><strong>Canlı Ses Çeviri Örneği:</strong> Soldaki videonun gömülü referans altyazısı ile sağdaki GroundEar'ın anlık WASAPI Loopback yakalama, Smart Roll ve ~60 ms NLLB-200 1.3B çevirisi.</em></p>
  <p><a href="../assets/demo.mp4"><strong>Sesli 55 Saniyelik HD Tanıtım Videosunu İzle / İndir (MP4, 4.5 MB)</strong></a></p>
</div>

---

## Hızlı Başlangıç

### Yöntem 1: Taşınabilir Paket (Windows İçin Önerilen)
1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından `GroundEar-v1.4.0-Windows.zip` paketini indirin.
2. Arşivi dilediğiniz klasöre çıkartın.
3. Başlatıcıyı seçin:
   - **`GroundEar.exe`**: Standart grafiksel başlatıcı (sistem Python kurulumunuza dokunmadan ilk açılışta izole `_runtime/` ortamını hazırlar).
   - **`GroundEar.bat`**: Konsollu tanılama başlatıcısı (terminal günlüklerini gösterir).
4. **Modeller** sekmesinden istediğiniz ses tanıma ve çeviri modellerini bir kez indirin, ardından **Canlı Çeviriyi Başlat** düğmesine basın.

> [!NOTE]
> **Paket Boyutu, SmartScreen ve Görüntü Modu**
> - **İsteğe Bağlı Modeller:** 12.1 MB'lık dağıtım paketi ağır model dosyalarını içermez. Modeller ilk kurulumda yerleşik **Model Hub** üzerinden bir kez indirilir (veya `models/` altına bırakılır); sonrasında uygulama tamamen çevrimdışı çalışır.
> - **Windows SmartScreen:** Ticari EV kod imzalama sertifikası bulunmadığından Windows ilk çalıştırmada *"Bilinmeyen Yayıncı"* uyarısı gösterebilir (*Ek bilgi* -> *Yine de çalıştır*).
> - **Çerçevesiz Pencereli Mod:** Şeffaf altyazı katmanının 3D oyunların üzerinde görünebilmesi için oyunun görüntü ayarını *Exclusive Fullscreen* yerine **Borderless Windowed (Çerçevesiz Pencereli)** veya **Windowed** yapın.

### Yöntem 2: Kaynak Koddan Çalıştırma

```bash
git clone https://github.com/TunahanBasri/GroundEar.git
cd GroundEar

python -m venv .venv
.venv\Scripts\activate   # Linux: source .venv/bin/activate

pip install -r requirements.txt
python src/main.py
```

Linux **PipeWire, ALSA, X11 ve Wayland** yapılandırması için [docs/LINUX_TR.md](LINUX_TR.md) belgesini inceleyin.

---

## Masaüstü Çeviri Yaklaşımlarının Karşılaştırması

| Özellik / Ölçüt | **GroundEar** | Ekran OCR Araçları | DLL / Bellek Enjektörleri | Bulut Çeviri API'leri |
| :--- | :---: | :---: | :---: | :---: |
| **Ses Yakalama Yöntemi** | **İS Ses Loopback (WASAPI / PipeWire)** | Yok (Ekran pikseli tarar) | Bellek kancalama / DLL | Mikrofon / Sanal Kablo |
| **Oyun Süreciyle Etkileşim** | **Süreç Enjeksiyonu / Bellek Okuma Yok** | Harici, yüksek GPU yükü | Oyun sürecini değiştirir | Harici |
| **GPU Yükü** | **CPU STT (0 MB VRAM) + INT8 CUDA MT** | %15–30 GPU yükü (OCR) | Düşük | %0 |
| **Hedef İçerik & Medya** | **Sesli Oyunlar, Canlı Medya, Toplantılar ve Dersler** | Ekranda yazı gerektirir | Oyun modlaması gerektirir | Yalnızca konuşma |
| **Oyun İçi Kontrol** | **Click-Through HUD (Borderless Windowed)** | Fare pencereye takılabilir | Kancaya göre değişir | Tarayıcı / Arayüz |
| **Maliyet & Gizlilik** | **Ücretsiz Topluluk Sürümü · Yerel Çevrimdışı** | Sınırlı / API Ücreti | Ücretsiz | Aylık $15 – $50 |

> [!IMPORTANT]
> **Oyun ve Anti-Cheat Uyumluluğu:** GroundEar oyunlara DLL enjekte etmez, oyun belleğini okumaz veya oyun süreçlerini değiştirmez; sistem sesini standart işletim sistemi ses arayüzleri (`WASAPI Loopback` ve `PipeWire`) üzerinden yakalar. Bununla birlikte, tekil oyunlar ve üçüncü taraf anti-cheat sistemleriyle uyumluluk **resmi olarak doğrulanmamıştır ve garanti edilmez**.

---

## Global Kısayol Tuşları

Aktif pencereden çıkmadan altyazıyı klavyeden yönetin (oyunlarda Borderless Windowed modu gerektirir):

| Kısayol | İşlev | Açıklama |
| :--- | :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>H</kbd> | **Hayalet Modu** | Altyazı penceresini göster veya gizle |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>P</kbd> | **Duraklat / Sürdür** | Dinleme ve çeviri akışını duraklat veya devam ettir |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>L</kbd> | **Tıklama Kilidi** | Fare tıklamalarının arkadaki pencereye geçmesini aç/kapat |

---

## Sistem Mimarisi

GroundEar; ses yakalama, konuşma tanıma ve çeviri aşamalarını donanım izolasyonlu bir boru hattına ayırır:

<details>
<summary><b>Sistem Mimarisi Diyagramını Genişlet</b></summary>

```mermaid
flowchart TD
    subgraph AudioCapture ["İS Donanım Loopback (Kancasız)"]
        A1["Oyun / Medya / Görüşme Sesi"] -->|"Windows WASAPI Loopback"| B["Dijital Halka Tampon (RingBuffer)"]
        A2["Oyun / Medya / Görüşme Sesi"] -->|"Linux PipeWire / PulseAudio"| B["Dijital Halka Tampon (RingBuffer)"]
    end

    subgraph VADLayer ["Hibrit RMS ve Silero Nöral VAD"]
        B -->|"48kHz -> 16kHz Polyphase Resampler"| C{"RMS Ön Filtre ve Silero VAD v5"}
        C -->|"Eşik Altı / BGM"| D["Fon Müziği ve Efektler Süzülür"]
        C -->|"Eşik Üstü / İnsan Sesi"| E["Konuşma Kesiti Ayrıştırılır"]
    end

    subgraph STTLayer ["Konuşma Tanıma (CPU İzole - 0 MB VRAM)"]
        E --> F["Alibaba Paraformer-Large / SenseVoice-Small"]
        F -->|"Saf Çıkarım: ~35-115ms"| G["Kaynak Altyazı Metni"]
    end

    subgraph MTLayer ["Nöral Makine Çevirisi (CUDA GPU)"]
        G --> H{"Çeviri Motoru"}
        H -->|"Hızlı Mod"| I["Meta NLLB-200 1.3B INT8<br/>~1.5 GB VRAM / ~60ms"]
        H -->|"Edebi Mod"| J["Google MADLAD-400 3B INT8<br/>~3.2 GB VRAM / ~200ms"]
        I --> K["Çevrilmiş Altyazı"]
        J --> K["Çevrilmiş Altyazı"]
    end

    subgraph PresentationLayer ["Şeffaf Masaüstü Kompozitörü"]
        K --> L["PySide6 Tıklama Geçirgen HUD"]
        K --> M["Komut Satırı Çıktısı (CLI)"]
    end
```
</details>

---

## Gecikme Şeffaflığı ve VAD Profilleri

GroundEar'da gecikme iki ayrı aşamada raporlanır:

1. **Post-VAD Saf Çıkarım Gecikmesi:**
   - **Hızlı Profil (SenseVoice CPU + NLLB 1.3B CUDA):** **~95 ms** (~35 ms STT + ~60 ms MT + ~4 ms DSP/UI).
   - **Hassas Profil (Paraformer CPU + NLLB 1.3B CUDA):** **~175 ms** (~115 ms STT + ~60 ms MT).
   - **Edebi Profil (Paraformer CPU + MADLAD 3B CUDA):** **~315 ms** (~115 ms STT + ~200 ms MT).

2. **VAD Cümle Sonu Bekleme Penceresi:**
   Konuşmacının cümlesini tamamladığını doğrulamak için beklenen sessizlik eşiğidir (Kontrol Masasından veya `config.yaml` içinden canlı değiştirilebilir):
   - **Hızlı Diyalog ve Oyun (`gaming`):** `0.40s` sessizlik eşiği.
   - **Müzik, Anime ve Dizi (`music_anime`):** `0.75s` sessizlik eşiği (varsayılan, nefes aralarında cümle bölünmesini önler).

---

## Donanım Bütçesi ve Performans Matrisi

<details>
<summary><b>4 GB VRAM Donanım Bütçesi ve Gecikme Dağılımını Genişlet</b></summary>
<br/>

Doğrulanmış Test Ortamı: **Intel Core i7-12700H (14 Çekirdek) + NVIDIA RTX 3050 Ti Laptop (4 GB VRAM) + 16 GB DDR4-3200 MHz RAM**

| Bileşen | Motor / Model | Çalıştığı Donanım | VRAM Kullanımı | Saf Çıkarım Gecikmesi (Post-VAD) | Notlar |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Ses Yakalama** | WASAPI / PipeWire | İS Ses Sürücüsü | **0 MB** | < 4 ms | 48kHz -> 16kHz loopback |
| **VAD Filtresi** | Hibrit RMS + Silero VAD v5 (ONNX) | CPU Native | **0 MB** | ~0.2 ms | Nöral ses / BGM ayrıştırma |
| **STT (Ses Tanıma)** | Alibaba Paraformer / SenseVoice (INT8) | CPU (4 P-Cores) | **0 MB** | ~35–115 ms | CJK diyalog testinde %3.75–%6.78 CER |
| **MT (Hızlı Çeviri)** | Meta NLLB-200 1.3B INT8 (`CTranslate2`) | NVIDIA CUDA | **~1.5 GB** | **~60 ms** | Düşük gecikmeli diyalog çevirisi |
| **MT (Edebi Çeviri)** | Google MADLAD-400 3B INT8 (`CTranslate2`) | NVIDIA CUDA | **~3.2 GB** | **~200 ms** | Bağlamsal çeviri |
| **UI HUD Katmanı** | PySide6 Frameless Overlay | Masaüstü Kompozitörü | **~45 MB** | 60 FPS'te test edildi | Tıklama geçirgen şeffaf HUD |
| **TOPLAM (Hızlı)** | **SenseVoice + NLLB 1.3B** | **CPU + GPU Hibrit** | **~1.5 GB** | **~95 ms** | **Düşük VRAM Profili (4GB GPU'da Test Edildi)** |
| **TOPLAM (Edebi)** | **Paraformer + MADLAD 3B** | **CPU + GPU Hibrit** | **~3.2 GB** | **~315 ms** | **Edebi Profil (2D / VN / Medya)** |

> [!NOTE]
> **4 GB VRAM Pratik Notu:** 4 GB VRAM kartlarda masaüstü kompozitörü tipik olarak ~400–600 MB VRAM ayırır. **Hızlı Mod (~1.5 GB VRAM)**, daha hafif 3D yapımlar, bağımsız/eski oyunlar ve masaüstü medya için ~1.8–2.0 GB civarı bellek bırakır; yüksek doku belleği isteyen modern AAA oyunlarda oyun içi doku ayarlarını düşürmek veya CPU çevirisi kullanmak gerekebilir. **Edebi Mod (~3.2 GB VRAM)** 4 GB havuzunun büyük kısmını kullanır; 2D oyunlar, görsel romanlar, videolar ve toplantılar için uygundur.

</details>

---

## Donanım Ölçeklenmesi (Test Edilen Referans ve Tahmini Seviyeler)

Doğrudan **Intel Core i7-12700H + RTX 3050 Ti Laptop (4 GB VRAM)** üzerinde ölçülmüştür; diğer kademeler kuantize model boyutlarına dayalı mimari referans tahminleridir:

| Donanım Seviyesi | Durum / Örnek Donanım | Önerilen STT | Önerilen MT (Çeviri) | Tipik Post-VAD Çıkarım | Notlar |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Giriş / 4GB VRAM** | **Test Edildi: RTX 3050 Ti (4GB)** *(GTX 1650, RTX 2060)* | SenseVoice / Paraformer (0 MB VRAM) | NLLB 1.3B INT8 (Hızlı) / MADLAD 3B INT8 (2D & Medya) | **~95–175 ms** | i7-12700H + 4GB Laptop GPU ölçümü |
| **Orta Segment** | *Tahmini:* RTX 3060 / 4060 (6–8GB) | SenseVoice (CPU) / Whisper Turbo | NLLB 3.3B INT8, MADLAD 3B INT8 | *Tahm. ~120–160 ms* | 3D oyunlar için ek VRAM payı |
| **İş İstasyonu** | *Tahmini:* RTX 4080 / 4090 (16–24GB) | Whisper Large-v3, Paraformer | Yerel Ollama Modelleri (`qwen2.5`), MADLAD 3B | *Tahm. < 100 ms* | Kayar pencereli yerel model bağlamı |
| **Sadece CPU Laptop** | *Tahmini:* Modern x86-64 (AVX2) | SenseVoice ONNX (CPU INT8) | NLLB 600M / 1.3B (CPU INT8) | *Tahm. ~240–400 ms* | Harici GPU olmadan sistem RAM'inde çalışır |

---

## Tak-Çalıştır Model Klasör Yapısı

Modeller `models/` altında üç bağımsız klasörde tutulur:

<details>
<summary><b>Varsayılan Model Klasör Hiyerarşisini Genişlet (models/stt, models/mt, models/vad)</b></summary>
<br/>

```text
GroundEar/
└── models/
    ├── stt/                          # Konuşma Tanıma Modelleri (Speech-to-Text)
    │   ├── paraformer/               # Alibaba Paraformer-Large (0 MB VRAM)
    │   ├── sensevoice/               # Alibaba SenseVoice-Small (~35ms)
    │   └── whisper-large-v3-turbo/   # OpenAI Whisper Large-v3-Turbo
    │
    ├── mt/                           # Nöral Çeviri Modelleri (Machine Translation)
    │   ├── nllb_ct2_1.3b/            # Meta NLLB-200 1.3B (Hızlı Çeviri)
    │   ├── madlad400_3b_ct2/         # Google MADLAD-400 3B (Edebi Mod - ~3.2 GB)
    │   ├── nllb_ct2_3.3b/            # Meta NLLB-200 3.3B
    │   └── qwen25_ct2_1.5b/          # Qwen 2.5 1.5B INT8
    │
    └── vad/                          # Ses Aktivite Filtresi
        └── silero_vad.onnx
```

</details>

- **Sıfır Kodla Model Değişimi:** Uyumlu CTranslate2 veya ONNX model klasörünü `models/mt/` veya `models/stt/` altına bıraktığınızda Kontrol Masası otomatik algılar.
- **Yerel Ollama Entegrasyonu:** Ollama çalışıyorsa yüklü yerel modeller (`qwen2.5`, `llama3.2` vb.) Kontrol Masasında listelenir ve kayan bağlam penceresi kullanır.

---

## Canlı Toplantı Dökümü, Ders Notu ve Altyazı Kaydı (RAM-Only Export)

GroundEar masaüstü hoparlör çıkışını işletim sistemi mikseri düzeyinde dinlediği için; çevrimiçi toplantılarda, video konferanslarda, seminer ve derslerde **çevrimdışı canlı konuşma dökümü ve anlık çeviri aracı** olarak da kullanılabilir. Görüşmeye üçüncü taraf kayıt botları katılmaz ve ses verisi dış sunuculara gönderilmez:

- **Otomatik Disk Kaydı Yoktur:** Canlı çeviriler yalnızca geçici RAM belleğinde tutulur ve uygulama kapandığında silinir.
- **İsteğe Bağlı Dışa Aktarma (`Altyazıları Kaydet`):** Zaman damgalı `.srt` altyazı dosyası veya düz `.txt` konuşma dökümü olarak kaydedilebilir.

---

## Topluluk ve Benchmark Raporları

- **Stres Testleri:** CJK diyalog testleri, fon müziği ayrıştırma ve 4 GB VRAM ölçümleri için [Benchmark Raporu](benchmarks/benchmark_report.md) belgesini inceleyin.
- **Model Önerileri:** Farklı dil çiftleri için test ettiğiniz hızlı `CTranslate2` veya `ONNX` modellerini [Issue #1](https://github.com/TunahanBasri/GroundEar/issues/1) başlığında paylaşabilirsiniz.

---

## Gizlilik Mimarisi

- **Sıfır Çalışma Zamanı Ağ Trafiği:** Kurulum ve model indirmesi tamamlandıktan sonra internet bağlantısı gerektirmez.
- **Geçici Ses Tamponları:** Yakalanan ses kesitleri yalnızca çıkarım süresince RAM üzerindeki halka tamponda tutulur.
- **Denetlenebilir Kaynak Kodu:** Tüm kaynak kod şeffaf ve incelenebilir yapıdadır.

---

## Lisans ve Ticari Kullanım

GroundEar, **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/)** ile lisanslanmıştır — **Kaynağı Görüntülenebilir (Source-Available) Topluluk Sürümü**.

- **Kişisel ve Gayriticari Kullanım:** Kişisel oyun oynama, medya izleme, eğitim, inceleme ve gayriticari araştırma için ücretsizdir.
- **Ticari Kullanım:** Ticari dağıtım, kapalı paketleme veya kurumsal entegrasyon için [GitHub Profili / Sponsors](https://github.com/TunahanBasri) üzerinden geliştiriciyle iletişime geçilmelidir. Tam metin için [`LICENSE`](../LICENSE) dosyasına bakın.
