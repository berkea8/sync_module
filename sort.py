# SORT algoritması (Simple Online and Realtime Tracking) için temel bir Python modülü
# Kaynak: https://github.com/abewley/sort
# Not: Gerçek projede tam lisanslı ve optimize edilmiş bir kütüphane kullanılmalı

import numpy as np

class KalmanBoxTracker:
    count = 0
    def __init__(self, bbox):
        self.id = KalmanBoxTracker.count
        KalmanBoxTracker.count += 1
        self.bbox = bbox
        self.hits = 1
        self.no_losses = 0

    def update(self, bbox):
        self.bbox = bbox
        self.hits += 1
        self.no_losses = 0

    def predict(self):
        self.no_losses += 1
        return self.bbox

class Sort:
    def __init__(self):
        self.trackers = []

    def update(self, dets):
        updated_tracks = []
        for det in dets:
            matched = False
            for tracker in self.trackers:
                # Basit IoU ile eşleşme
                if self.iou(det, tracker.bbox) > 0.3:
                    tracker.update(det)
                    updated_tracks.append(tracker)
                    matched = True
                    break
            if not matched:
                self.trackers.append(KalmanBoxTracker(det))
        return [(t.id, t.bbox) for t in self.trackers]

    @staticmethod
    def iou(bb1, bb2):
        x1 = max(bb1[0], bb2[0])
        y1 = max(bb1[1], bb2[1])
        x2 = min(bb1[2], bb2[2])
        y2 = min(bb1[3], bb2[3])
        inter_area = max(0, x2 - x1) * max(0, y2 - y1)
        bb1_area = (bb1[2] - bb1[0]) * (bb1[3] - bb1[1])
        bb2_area = (bb2[2] - bb2[0]) * (bb2[3] - bb2[1])
        iou = inter_area / float(bb1_area + bb2_area - inter_area)
        return iou
