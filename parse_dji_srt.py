# parse_dji_srt.py
import pysrt
import re

def parse_dji_srt(srt_path):
    subs = pysrt.open(srt_path)
    records = []

    for sub in subs:
        text = sub.text.replace('\n', ' ')

        lat = re.search(r'latitude[:=]\s*([0-9\.\-]+)', text)
        lon = re.search(r'longitude[:=]\s*([0-9\.\-]+)', text)
        alt = re.search(r'altitude[:=]\s*([0-9\.\-]+)', text)

        records.append({
            "start_time": sub.start.ordinal / 1000.0,
            "end_time": sub.end.ordinal / 1000.0,
            "latitude": float(lat.group(1)) if lat else None,
            "longitude": float(lon.group(1)) if lon else None,
            "altitude": float(alt.group(1)) if alt else None
        })

    return records

def frame_to_time(frame_idx, fps):
    return frame_idx / fps
