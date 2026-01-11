import cv2
import os
import pandas as pd
from ultralytics import YOLO
from parse_dji_srt import parse_dji_srt, frame_to_time
from sort import Sort
from sklearn.cluster import DBSCAN
import numpy as np
import json
import cloudinary
import cloudinary.uploader

VIDEO_PATH = "DJI_0215.MP4"
SRT_PATH   = "DJI_0215.SRT"
MODEL_PATH = "best.pt"

OUTPUT_DIR = "output_sparse"
FRAME_DIR  = os.path.join(OUTPUT_DIR, "frames_sparse")
os.makedirs(FRAME_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("🚀 Pipeline başlatılıyor...")
print(f"📹 Video: {VIDEO_PATH}")
print(f"🧠 Model: {MODEL_PATH}")
print(f"🗺️  SRT: {SRT_PATH}")

print("⏳ YOLO modeli yükleniyor...")
model = YOLO(MODEL_PATH)
print("✅ Model yüklendi.")

cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    raise RuntimeError("❌ Video açılamadı!")

tracker = Sort()
track_history = {}
inactive_tracks = {}
track_exit_threshold = 10

fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print(f"🎞️ FPS: {fps}")
print(f"🎬 Toplam frame: {total_frames}")

print("📡 SRT parse ediliyor...")
gps_records = parse_dji_srt(SRT_PATH)
print(f"✅ {len(gps_records)} adet GPS kaydı yüklendi.")

results_log = []
all_gps_points = []
saved_frames = 0
frame_idx = 0

print("🔍 Detection başlıyor... (2 saniyede 1 frame)")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Sadece 2 saniyede 1 frame işlenecek
    if frame_idx % int(fps * 2) != 0:
        frame_idx += 1
        continue

    timestamp = frame_to_time(frame_idx, fps)
    gps = next((r for r in gps_records if r["start_time"] <= timestamp <= r["end_time"]), None)
    if gps is None:
        frame_idx += 1
        continue

    results = model(frame, conf=0.4, iou=0.5, verbose=False)
    dets = []
    frame_has_detection = False
    for r in results:
        for box in r.boxes:
            frame_has_detection = True
            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            conf = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            dets.append([x1, y1, x2, y2, conf])
            results_log.append({
                "frame": frame_idx,
                "time_sec": round(timestamp, 2),
                "object": label,
                "confidence": round(conf, 3),
                "bbox_x1": x1,
                "bbox_y1": y1,
                "bbox_x2": x2,
                "bbox_y2": y2,
                "latitude": gps["latitude"],
                "longitude": gps["longitude"],
                "altitude": gps["altitude"]
            })

    tracks = tracker.update(dets)
    current_track_ids = set()
    for track_id, bbox in tracks:
        current_track_ids.add(track_id)
        if track_id not in track_history:
            frame_path = os.path.join(FRAME_DIR, f"track_{track_id}_first_frame_{frame_idx}.jpg")
            cv2.imwrite(frame_path, frame)
            saved_frames += 1
            track_history[track_id] = {"first": frame_idx, "last": frame_idx, "last_seen": frame_idx, "active": True}
            if gps:
                all_gps_points.append([gps["latitude"], gps["longitude"]])
        else:
            track_history[track_id]["last"] = frame_idx
            track_history[track_id]["last_seen"] = frame_idx
            track_history[track_id]["active"] = True

    for tid in list(track_history.keys()):
        if tid not in current_track_ids and track_history[tid]["active"]:
            if frame_idx - track_history[tid]["last_seen"] > track_exit_threshold:
                frame_path = os.path.join(FRAME_DIR, f"track_{tid}_last_frame_{track_history[tid]['last']}.jpg")
                cap_last = cv2.VideoCapture(VIDEO_PATH)
                cap_last.set(cv2.CAP_PROP_POS_FRAMES, track_history[tid]['last'])
                ret_last, frame_last = cap_last.read()
                if ret_last:
                    cv2.imwrite(frame_path, frame_last)
                    saved_frames += 1
                cap_last.release()
                track_history[tid]["active"] = False
                inactive_tracks[tid] = track_history[tid]

    if frame_idx % int(fps * 10) == 0:
        print(f"🟡 Frame {frame_idx}/{total_frames} | Saved frames: {saved_frames} | Detections: {len(results_log)}")

    frame_idx += 1

cap.release()

def export_geojson(detections, out_path):
    features = []
    for det in detections:
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [det["longitude"], det["latitude"]]
            },
            "properties": {
                "object": det["object"],
                "confidence": det["confidence"],
                "frame": det["frame"],
                "altitude": det.get("altitude", None)
            }
        })
    geojson = {
        "type": "FeatureCollection",
        "features": features
    }
    with open(out_path, "w") as f:
        json.dump(geojson, f, indent=2)

geojson_path = os.path.join(OUTPUT_DIR, "detections_sparse.geojson")
export_geojson(results_log, geojson_path)
print(f"🌍 GeoJSON çıktı: {geojson_path}")

if len(all_gps_points) > 0:
    X = np.array(all_gps_points)
    db = DBSCAN(eps=0.0005, min_samples=3).fit(X)
    labels = db.labels_
    cluster_counts = {}
    for label in labels:
        if label == -1:
            continue
        label_int = int(label)
        cluster_counts[label_int] = cluster_counts.get(label_int, 0) + 1
    # Sonuçları dosyaya kaydet
    heatmap_path = os.path.join(OUTPUT_DIR, "heatmap_clusters.json")
    with open(heatmap_path, "w") as f:
        json.dump(cluster_counts, f, indent=2)
    print(f"\n🔥 Yoğunluk haritası cluster sonuçları kaydedildi: {heatmap_path}")

pd.DataFrame(results_log).to_csv(os.path.join(OUTPUT_DIR, "detection_sparse_with_gps.csv"), index=False)

print("\n🎉 İşlem tamamlandı!")
print(f"🖼️  Kaydedilen frame sayısı: {saved_frames}")
print(f"📄 Toplam detection: {len(results_log)}")
print("📁 outputs/ klasörünü kontrol et.")


## Cloudinary upload bölümü kaldırıldı. Artık sadece klasöre kaydediliyor.

