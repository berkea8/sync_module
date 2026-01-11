# Drone Video Analiz ve Nesne Takip Pipeline

Bu proje, DJI drone videoları ve SRT altyazı dosyalarını kullanarak nesne tespiti, GPS eşleştirmesi, nesne takibi ve bulut yükleme işlemlerini otomatikleştirir. YOLO tabanlı nesne tespiti, SORT algoritması ile nesne takibi ve Cloudinary entegrasyonu içerir.

## Klasör/Dosya Yapısı

```
├── clouduniary_update.py      # Frame görsellerini Cloudinary'ye yükler
├── parse_dji_srt.py           # DJI SRT dosyasından GPS ve zaman verisi çeker
├── sort.py                    # Basit nesne takip (tracking) algoritması (SORT)
├── sync_module.py             # Ana pipeline: video işleme, tespit, takip, çıktı ve upload
├── output_sparse/             # Çıktı klasörü (frame'ler, csv, geojson vs. burada oluşur)
├── templates/
│   └── index.html             # (Varsa) Web arayüzü için şablon dosyası
```

## Dosya Açıklamaları

- **clouduniary_update.py**  
  Tespit edilen ve kaydedilen frame görsellerini Cloudinary bulut servisine yükler. Yükleme sırasında görsellere GPS bilgisi ekler ve işlemin durumunu ekrana yazar.

- **parse_dji_srt.py**  
  DJI drone'larının oluşturduğu SRT altyazı dosyasını okur. Her frame için GPS (enlem, boylam, irtifa) ve zaman aralığı bilgilerini çıkarır. Ayrıca frame numarasını zamana çeviren yardımcı fonksiyon içerir.

- **sort.py**  
  Videodaki nesnelerin tespitler arası eşleşmesini ve takibini yapan basit bir SORT (Simple Online and Realtime Tracking) algoritması içerir. Her nesneye bir takip (track) kimliği atar.

- **sync_module.py**  
  Projenin ana dosyasıdır. Video ve SRT dosyasını okur, YOLO ile nesne tespiti yapar, nesne takibi uygular, tespitleri ve frame'leri kaydeder, GPS ile eşleştirir, çıktıları dosyalara yazar ve Cloudinary'ye yükler.

- **output_sparse/**  
  Tespit edilen nesnelerin görselleri, CSV ve GeoJSON çıktıları gibi tüm sonuç dosyalarının kaydedildiği klasördür.

## Genel Akış
1. **Video ve SRT dosyası okunur.**
2. **YOLO ile nesne tespiti yapılır.**
3. **SORT ile nesne takibi uygulanır.**
4. **Her tespit, GPS ile eşleştirilir ve kaydedilir.**
5. **Frame görselleri ve tespitler çıktı klasörüne yazılır.**
6. **Çıktı görselleri Cloudinary'ye yüklenir.**

## Gereksinimler
- Python 3.10
- ultralytics (YOLO)
- opencv-python
- pandas
- scikit-learn
- cloudinary
- pysrt

Kurulum için:
```bash
pip install -r requirements.txt
```

## Kullanım
1. Video, SRT ve model dosyalarını ana dizine yerleştirin.
2. `sync_module.py` dosyasını çalıştırarak pipeline'ı başlatın.
3. Sonuçlar `output_sparse/` klasöründe oluşacaktır.
4. Cloudinary'ye yükleme için `clouduniary_update.py` dosyasını çalıştırın.

---

Her dosya ve fonksiyon hakkında detaylı açıklamalar kod içinde yorum satırlarında bulunabilir. Sorularınız için kodun ilgili bölümüne bakabilirsiniz.
