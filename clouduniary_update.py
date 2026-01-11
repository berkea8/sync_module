OUTPUT_DIR = "output_sparse"
import os
import pandas as pd
import cloudinary
import cloudinary.uploader

print("☁️ Cloudinary upload başlıyor...")
# Cloudinary bilgilerini environment variable'dan çek
cloudinary.config(
    cloud_name=os.environ.get('CLOUDINARY_CLOUD_NAME'),
    api_key=os.environ.get('CLOUDINARY_API_KEY'),
    api_secret=os.environ.get('CLOUDINARY_API_SECRET')
)

df = pd.read_csv(os.path.join(OUTPUT_DIR, "detection_sparse_with_gps.csv"))
frame_dir = os.path.join(OUTPUT_DIR, "frames_sparse")
uploaded_frames = set()
import glob
for idx, row in df.iterrows():
    frame_id = int(row['frame'])
    # *_first_frame_{frame_id}.jpg dosyalarını bul
    pattern = os.path.join(frame_dir, f"*_first_frame_{frame_id}.jpg")
    matches = glob.glob(pattern)
    if matches:
        img_path = matches[0]
        if img_path not in uploaded_frames:
            context = f"latitude={row['latitude']}|longitude={row['longitude']}"
            try:
                response = cloudinary.uploader.upload(
                    img_path,
                    folder="rubbish",
                    context=context
                )
                print(f"{os.path.basename(img_path)} yüklendi: {response['secure_url']}")
                uploaded_frames.add(img_path)
            except Exception as e:
                print(f"{os.path.basename(img_path)} yüklenemedi: {e}")
    # Aynı frame birden fazla satırda olabilir, tekrar yükleme!
print(f"☁️ Cloudinary upload tamamlandı. Toplam yüklenen frame: {len(uploaded_frames)}")

# TEST: Frame klasöründeki dosyaları ve upload için aranan dosya yollarını yazdır
print("\nFrame klasöründeki dosyalar:")
print(os.listdir(frame_dir))

print("\nUpload için aranan dosya yolları (ilk 10 satır):")
for idx, row in df.iterrows():
    frame_candidates = [
        f"track_{row['track']}_first_frame_{int(row['frame'])}.jpg" if 'track' in row and not pd.isna(row['track']) else None,
        f"track_{row['track']}_last_frame_{int(row['frame'])}.jpg" if 'track' in row and not pd.isna(row['track']) else None,
        f"{int(row['frame'])}.jpg"
    ]
    for fname in frame_candidates:
        if fname:
            print(fname, "->", os.path.exists(os.path.join(frame_dir, fname)))
    if idx == 9:
        break
print("\n--- TEST SONU ---\n")
