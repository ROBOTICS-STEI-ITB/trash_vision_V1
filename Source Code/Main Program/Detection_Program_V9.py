#!/usr/bin/env python3
"""
detect2_botsort_cam.py
======================== VERSI 4 (ULTIMATE) ================
Fitur:
  - Autofocus Camera Module 3
  - Async writer thread & ThreadPoolExecutor capture
  - Invert warna khusus untuk model Hailo
  - Graceful exit via Ctrl+C
  - Smart GPS Fallback (Mencoba Pixhawk -> Gagal -> Hardcode)
  - NON-BLOCKING API Requests (Sesi awal & Frame dikirim via Background Thread)
  - [BARU] Backup lokal otomatis ke folder Backup/<nama_sesi>/
"""

import time
import argparse
import json
import os
import threading
import queue
import glob
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from types import SimpleNamespace

import cv2
import numpy as np
import requests
from libcamera import controls

from picamera2 import Picamera2
from picamera2.devices import Hailo
from ultralytics.trackers.bot_sort import BOTSORT
from tracker_module import DroneTracker


# ══════════════════════════════════════════════════════════════════════════════
#  KONFIGURASI UMUM
# ══════════════════════════════════════════════════════════════════════════════

BACKEND_URL   = "https://trash-vision-website-production.up.railway.app/api"
SAVE_PATH     = "hasil_akhir.json"

NAMA_KELAS_BOTOL  = "Botol"
NAMA_KELAS_KALENG = "Kaleng"

RESOLUTION_PRESETS = {
    "fullhd": (1920, 1080),
    "hd"    : (1280,  720),
}

# ══════════════════════════════════════════════════════════════════════════════
#  KONFIGURASI BACKUP LOKAL
# ══════════════════════════════════════════════════════════════════════════════

BACKUP_ROOT = "Backup"   # Folder induk tempat semua hasil backup disimpan

def init_backup_folder(nama_sesi: str) -> str:
    """
    Membuat folder Backup/<nama_sesi>/ jika belum ada.
    Mengembalikan path lengkap folder backup yang siap dipakai.
    Jika nama_sesi kosong, otomatis pakai timestamp.
    """
    if not nama_sesi:
        nama_sesi = datetime.now().strftime("Sesi_%Y%m%d_%H%M%S")
    folder = os.path.join(BACKUP_ROOT, nama_sesi)
    os.makedirs(folder, exist_ok=True)
    print("[BACKUP] Folder backup siap: {}".format(folder))
    return folder

def _tulis_json_aman(path: str, data: dict):
    """Menulis/menimpa satu file JSON secara aman (atomic via tmp file)."""
    tmp_path = path + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)   # atomic pada POSIX
    except Exception as e:
        print("[BACKUP] Gagal menulis {}: {}".format(path, e))

def _append_json_list(path: str, entry: dict):
    """
    Menambahkan satu entry ke file JSON yang berisi list.
    Jika file belum ada, buat baru dengan list kosong.
    """
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = []
        data.append(entry)
        _tulis_json_aman(path, data)
    except Exception as e:
        print("[BACKUP] Gagal append {}: {}".format(path, e))

# ── Fungsi backup non-blocking (dipanggil dari background thread) ─────────────

def backup_sesi(backup_folder: str, session_id, class_counts: dict,
                counted_ids: set, lat, lng, gps_str: str, loc_name: str,
                timestamp: str):
    """Simpan data sesi awal ke sesi.json (non-blocking, panggil via thread)."""
    def _task():
        path = os.path.join(backup_folder, "sesi.json")
        data = {
            "timestamp"           : timestamp,
            "session_id"          : session_id,
            "lokasi"              : loc_name,
            "gps"                 : gps_str,
            "latitude"            : lat,
            "longitude"           : lng,
            "plastic_bottle_count": int(class_counts.get(NAMA_KELAS_BOTOL,  0)),
            "can_count"           : int(class_counts.get(NAMA_KELAS_KALENG, 0)),
            "jumlah_objek"        : len(counted_ids),
        }
        _tulis_json_aman(path, data)
        print("[BACKUP] sesi.json disimpan")
    threading.Thread(target=_task, daemon=True).start()

def backup_frame(backup_folder: str, session_id, frame_index: int,
                 new_ids: set, class_counts: dict, counted_ids: set,
                 frame_rgb: np.ndarray):
    """
    Simpan satu event frame ke frames.json (non-blocking).
    Juga menyimpan thumbnail JPEG frame di subfolder 'frames/'.
    """
    def _task():
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # -- Simpan thumbnail frame ----------------------------------------
        frames_dir  = os.path.join(backup_folder, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        img_filename = "frame_{:05d}.jpg".format(frame_index)
        img_path     = os.path.join(frames_dir, img_filename)
        cv2.imwrite(img_path, frame_rgb, [cv2.IMWRITE_JPEG_QUALITY, 80])

        # -- Append ke frames.json -----------------------------------------
        json_path = os.path.join(backup_folder, "frames.json")
        entry = {
            "frame_index"         : frame_index,
            "timestamp"           : ts,
            "session_id"          : session_id,
            "new_track_ids"       : sorted(new_ids),
            "plastic_bottle_count": int(class_counts.get(NAMA_KELAS_BOTOL,  0)),
            "can_count"           : int(class_counts.get(NAMA_KELAS_KALENG, 0)),
            "jumlah_objek"        : len(counted_ids),
            "thumbnail"           : img_path,
        }
        _append_json_list(json_path, entry)
        print("[BACKUP] frames.json diperbarui (frame #{}, ids:{})".format(
            frame_index, sorted(new_ids)))
    threading.Thread(target=_task, daemon=True).start()

def backup_hasil_akhir(backup_folder: str, class_counts: dict,
                       counted_ids: set, session_id,
                       lat, lng, gps_str: str, loc_name: str):
    """Simpan rekap final ke hasil_akhir.json di dalam folder backup (blocking — dipanggil saat cleanup)."""
    path = os.path.join(backup_folder, "hasil_akhir.json")
    data = {
        "selesai_pada": datetime.now().isoformat(),
        "session_id"  : session_id,
        "lokasi"      : loc_name,
        "gps"         : gps_str,
        "latitude"    : lat,
        "longitude"   : lng,
        "counts"      : dict(class_counts),
        "total"       : len(counted_ids),
    }
    _tulis_json_aman(path, data)
    print("[BACKUP] hasil_akhir.json disimpan di: {}".format(path))

# ══════════════════════════════════════════════════════════════════════════════
#  KONFIGURASI GPS (SMART FALLBACK)
# ══════════════════════════════════════════════════════════════════════════════

GPS_MODE         = "pixhawk"  # Secara default akan mencoba pixhawk dulu
GPS_WAIT_SECONDS = 15         # Waktu tunggu sinyal GPS sebelum menyerah
GPS_LAT_DEFAULT  = -6.8942    # Koordinat hardcode jika GPS gagal
GPS_LNG_DEFAULT  = 107.6096
LOCATION_DEFAULT = "Saraga ITB"

def cek_kabel_usb():
    """Mengecek apakah ada perangkat USB Serial yang dicolok ke Raspberry Pi."""
    ports = glob.glob('/dev/ttyUSB*') + glob.glob('/dev/ttyACM*')
    return len(ports) > 0

def init_gps():
    """Mencoba inisiasi GPS Pixhawk, otomatis fallback ke Hardcode jika tidak dicolok."""
    global GPS_MODE
    if GPS_MODE == "pixhawk":
        
        # 1. Cek ketersediaan port secara fisik
        if not cek_kabel_usb():
            print("[GPS] Kabel USB Pixhawk TIDAK TERDETEKSI!")
            print("[GPS] Membatalkan koneksi Pixhawk agar tidak spamming error.")
            print("[GPS] Sistem otomatis dialihkan ke Mode Hardcode.")
            GPS_MODE = "hardcode"
            return
            
        # 2. Jika dicolok, baru import dan jalankan reader di background
        try:
            from gps_reader import start_gps_reader, is_gps_valid, get_gps_status
        except ImportError:
            print("[GPS] Module gps_reader.py tidak ditemukan. Fallback ke Hardcode.")
            GPS_MODE = "hardcode"
            return

        print("[GPS] Memulai Pixhawk GPS reader...")
        start_gps_reader()
        print(f"[GPS] Menunggu sinyal GPS... (Maks {GPS_WAIT_SECONDS} detik)")

        for i in range(GPS_WAIT_SECONDS):
            if is_gps_valid():
                status = get_gps_status()
                print("[GPS] Sinyal OK! lat={:.7f} lng={:.7f} sat={} fix={}".format(
                    status["lat"], status["lng"],
                    status["satellites"], status["fix_type"]))
                return
            time.sleep(1)
            remaining = GPS_WAIT_SECONDS - i - 1
            if remaining % 5 == 0 and remaining > 0:
                print(f"[GPS] Masih mencari sinyal... ({remaining} dtk lagi)")

        # Jika sudah dicolok tapi tidak dapat sinyal (misal di dalam ruangan)
        print(f"[GPS] WARNING: Timeout setelah {GPS_WAIT_SECONDS} detik tanpa sinyal (Mungkin di dalam ruangan).")
        print("[GPS] Mengubah sistem ke Mode Hardcode (Default).")
        GPS_MODE = "hardcode"

def ambil_koordinat_sesi():
    """Mengambil koordinat saat ini berdasarkan mode yang aktif."""
    if GPS_MODE == "hardcode":
        gps_str = "{}, {}".format(GPS_LAT_DEFAULT, GPS_LNG_DEFAULT)
        return GPS_LAT_DEFAULT, GPS_LNG_DEFAULT, gps_str, LOCATION_DEFAULT

    if GPS_MODE == "pixhawk":
        from gps_reader import get_gps_koordinat, is_gps_valid
        lat, lng = get_gps_koordinat()
        if is_gps_valid():
            gps_str  = "{}, {}".format(lat, lng)
            loc_name = "Memuat lokasi..."
            print("[GPS] Koordinat sesi: lat={:.7f} lng={:.7f}".format(lat, lng))
        else:
            lat, lng = GPS_LAT_DEFAULT, GPS_LNG_DEFAULT
            gps_str  = "{}, {}".format(lat, lng)
            loc_name = LOCATION_DEFAULT
            print("[GPS] WARNING: GPS tidak valid saat ambil koordinat, pakai default.")
        return lat, lng, gps_str, loc_name


# ══════════════════════════════════════════════════════════════════════════════
#  AUTOFOCUS & TRACKER ADAPTERS
# ══════════════════════════════════════════════════════════════════════════════

def setup_autofocus(picam2, af_mode):
    af_map = {
        "continuous": controls.AfModeEnum.Continuous,
        "auto"      : controls.AfModeEnum.Auto,
        "manual"    : controls.AfModeEnum.Manual,
    }
    picam2.set_controls({"AfMode": af_map.get(af_mode, controls.AfModeEnum.Continuous)})

    if af_mode == "continuous":
        picam2.set_controls({
            "AfSpeed": controls.AfSpeedEnum.Fast,
            "AfRange": controls.AfRangeEnum.Normal,
        })
        print("[AF] Mode: Continuous (real-time tracking)")
    elif af_mode == "auto":
        picam2.set_controls({"AfTrigger": controls.AfTriggerEnum.Start})
        print("[AF] Mode: Auto (trigger sekali)")
    else:
        print("[AF] Mode: Manual (nonaktif)")

def letterbox_image(img, new_shape=(640, 640), color=(114, 114, 114)):
    """
    Melakukan resize dengan mempertahankan aspect ratio, lalu memberikan padding
    agar gambar menjadi persegi sempurna (misal: 640x640).
    """
    shape = img.shape[:2]  # [height, width]
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]
    
    dw /= 2  # Padding kiri-kanan (dibagi rata)
    dh /= 2  # Padding atas-bawah (dibagi rata)
    
    if shape[::-1] != new_unpad:  # Resize frame jika diperlukan
        img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_LINEAR)
    
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    
    img = cv2.copyMakeBorder(img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
    return img, r, dw, dh

class NumpyDetections:
    def __init__(self, xyxy, conf, cls):
        xyxy = np.asarray(xyxy, dtype=np.float32)
        conf = np.asarray(conf, dtype=np.float32)
        cls  = np.asarray(cls,  dtype=np.float32)
        if xyxy.size == 0:
            self.xyxy = np.empty((0, 4), dtype=np.float32)
            self.conf = np.empty((0,),   dtype=np.float32)
            self.cls  = np.empty((0,),   dtype=np.float32)
        else:
            self.xyxy = xyxy.reshape(-1, 4)
            self.conf = conf.reshape(-1)
            self.cls  = cls.reshape(-1)

    @property
    def xywh(self):
        if len(self.xyxy) == 0:
            return np.empty((0, 4), dtype=np.float32)
        xywh       = self.xyxy.copy()
        xywh[:, 2] = self.xyxy[:, 2] - self.xyxy[:, 0]
        xywh[:, 3] = self.xyxy[:, 3] - self.xyxy[:, 1]
        xywh[:, 0] = self.xyxy[:, 0] + xywh[:, 2] / 2
        xywh[:, 1] = self.xyxy[:, 1] + xywh[:, 3] / 2
        return xywh

    def __len__(self):
        return len(self.conf)

    def __getitem__(self, idx):
        return NumpyDetections(self.xyxy[idx], self.conf[idx], self.cls[idx])

def extract_detections_lores(hailo_output, model_w, model_h, class_names, 
    scale_r, pad_w, pad_h, frame_w, frame_h, threshold=0.3):
    results = []
    for class_id, detections_for_class in enumerate(hailo_output):
        for detection in detections_for_class:
            score = float(detection[4])
            if score >= threshold:
                y0, x0, y1, x1 = detection[:4]

                # koordinat pada frame letterbox
                x0 = x0 * model_w
                x1 = x1 * model_w
                y0 = y0 * model_h
                y1 = y1 * model_h

                # hapus padding
                x0 -= pad_w
                x1 -= pad_w
                y0 -= pad_h
                y1 -= pad_h

                # kembalikan ke ukuran frame asli
                x0 /= scale_r
                x1 /= scale_r
                y0 /= scale_r
                y1 /= scale_r

                # clip
                x0 = max(0, min(int(x0), frame_w - 1))
                y0 = max(0, min(int(y0), frame_h - 1))
                x1 = max(0, min(int(x1), frame_w - 1))
                y1 = max(0, min(int(y1), frame_h - 1))

                results.append({
                    "class_id": int(class_id),
                    "class_name": class_names[class_id],
                    "bbox": (x0, y0, x1, y1),
                    "score": score,
                })

    return results

def detections_to_tracker_input(detections):
    if not detections:
        return NumpyDetections([], [], [])
    return NumpyDetections(
        [d["bbox"]     for d in detections],
        [d["score"]    for d in detections],
        [d["class_id"] for d in detections],
    )

def botsort_to_tracker_input(tracks_np, class_names, frame_w, frame_h):
    best = {}
    if tracks_np is None or len(tracks_np) == 0:
        return []

    for tr in tracks_np:
        x1, y1, x2, y2, track_id, score, cls_id, _ = tr.tolist()
        track_id = int(track_id)
        cls_id = int(cls_id)
        score = float(score)

        if cls_id < 0 or cls_id >= len(class_names):
            continue

        if track_id not in best or score > best[track_id]["score"]:
            x1s = max(0, min(int(x1), frame_w - 1))
            y1s = max(0, min(int(y1), frame_h - 1))
            x2s = max(0, min(int(x2), frame_w - 1))
            y2s = max(0, min(int(y2), frame_h - 1))
            best[track_id] = {
                "track_id": track_id,
                "cls_name": class_names[cls_id],
                "cls_id": cls_id,
                "score": score,
                "box": (x1s, y1s, x2s, y2s),
            }

    return list(best.values())


# ══════════════════════════════════════════════════════════════════════════════
#  PENGIRIMAN DATA ASYNCHRONOUS (NON-BLOCKING)
# ══════════════════════════════════════════════════════════════════════════════

def encode_frame(frame, quality=80):
    success, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not success:
        return None
    return buffer.tobytes()

def ada_objek_baru(counted_ids_frame, sent_eff_ids):
    """True jika ada MINIMAL 1 objek baru yang belum pernah dikirim."""
    if not counted_ids_frame:
        return False
    return bool(counted_ids_frame - sent_eff_ids)

def async_buat_sesi(frame_copy, class_counts_copy, counted_ids_copy,
                    lat, lng, gps_str, loc_name, app_state, backup_folder):
    """
    Membuat sesi baru di background thread agar tidak membuat kamera lag/freeze.
    Sekaligus menyimpan backup lokal sesi.json secara bersamaan.
    """
    app_state["session_pending"] = True

    def _task():
        try:
            jpg = encode_frame(frame_copy, quality=85)
            if jpg is None:
                return

            botol  = int(class_counts_copy.get(NAMA_KELAS_BOTOL,  0))
            kaleng = int(class_counts_copy.get(NAMA_KELAS_KALENG, 0))
            total  = len(counted_ids_copy)
            ts     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            files = {"gambar": ("sesi_awal.jpg", jpg, "image/jpeg")}
            data  = {
                "gps"                 : gps_str,
                "latitude"            : str(lat),
                "longitude"           : str(lng),
                "location_name"       : loc_name,
                "plastic_bottle_count": str(botol),
                "can_count"           : str(kaleng),
                "leaf_pile_area_m2"   : "0",
                "mixed_waste_area_m2" : "0",
                "jumlah_objek"        : str(total),
                "timestamp"           : ts,
            }

            resp = requests.post(BACKEND_URL + "/kirim-data", files=files, data=data, timeout=15)

            session_id = None
            if resp.status_code == 200:
                session_id = resp.json().get("session_id")
                app_state["session_id"] = session_id
                print("[SESI] Sesi berhasil dibuat! ID={} | Lokasi: {} ({})".format(
                    session_id, loc_name, gps_str))
            else:
                print("[SESI] Gagal buat sesi, status:{}".format(resp.status_code))

            # ── Backup lokal sesi (tetap simpan meski API gagal) ──────────────
            backup_sesi(
                backup_folder, session_id,
                class_counts_copy, counted_ids_copy,
                lat, lng, gps_str, loc_name, ts,
            )

        except Exception as e:
            print("[SESI] Error Request Sesi: {}".format(e))
            # Tetap backup meski internet mati
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            backup_sesi(
                backup_folder, None,
                class_counts_copy, counted_ids_copy,
                lat, lng, gps_str, loc_name, ts,
            )
        finally:
            app_state["session_pending"] = False

    threading.Thread(target=_task, daemon=True).start()

def kirim_frame(frame, session_id, backup_folder, frame_index,
                new_ids, class_counts, counted_ids):
    """
    Mengirim frame ke API dan sekaligus menyimpan backup lokal.
    Keduanya berjalan di background thread yang sama agar efisien.
    """
    # Snapshot data agar tidak berubah di tengah jalan
    counts_snap     = dict(class_counts)
    counted_snap    = set(counted_ids)
    new_ids_snap    = set(new_ids)
    frame_snap      = frame.copy()

    def _send():
        try:
            jpg = encode_frame(frame_snap, quality=80)
            if jpg is None:
                return
            files = {"gambar": ("frame.jpg", jpg, "image/jpeg")}
            data  = {"session_id": str(session_id)}
            resp  = requests.post(BACKEND_URL + "/kirim-frame", files=files, data=data, timeout=10)
            print("[FRAME] Terkirim (sesi {}) status:{}".format(session_id, resp.status_code))
        except Exception as e:
            print("[FRAME] Error kirim ke API: {}".format(e))

        # ── Backup lokal frame (tetap simpan meski API gagal) ─────────────────
        backup_frame(
            backup_folder, session_id, frame_index,
            new_ids_snap, counts_snap, counted_snap, frame_snap,
        )

    threading.Thread(target=_send, daemon=True).start()

def update_counting_final(session_id, class_counts, counted_ids):
    try:
        botol  = int(class_counts.get(NAMA_KELAS_BOTOL,  0))
        kaleng = int(class_counts.get(NAMA_KELAS_KALENG, 0))
        total  = len(counted_ids)

        resp = requests.put(
            "{}/update-counting/{}".format(BACKEND_URL, session_id),
            json={
                "plastic_bottle_count": botol,
                "can_count"           : kaleng,
                "jumlah_objek"        : total,
            },
            timeout=10,
        )

        if resp.status_code == 200:
            print("[UPDATE] Counting final berhasil: botol:{} kaleng:{} total:{}".format(botol, kaleng, total))
        else:
            print("[UPDATE] Gagal, status:{}".format(resp.status_code))
    except Exception as e:
        print("[UPDATE] Error: {}".format(e))

def save_final_result(class_counts, counted_ids, session_id, lat, lng, gps_str, loc_name):
    """Simpan hasil akhir ke file lokal root (existing behaviour, tetap dipertahankan)."""
    data = {
        "selesai_pada": datetime.now().isoformat(),
        "session_id"  : session_id,
        "lokasi"      : loc_name,
        "gps"         : gps_str,
        "latitude"    : lat,
        "longitude"   : lng,
        "counts"      : dict(class_counts),
        "total"       : len(counted_ids),
    }
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print("[SIMPAN] Data final berhasil disimpan ke {}".format(SAVE_PATH))
    except Exception as e:
        print("[SIMPAN] Gagal: {}".format(e))


# ══════════════════════════════════════════════════════════════════════════════
#  ASYNC WRITER THREAD & DRAWING OVERLAY
# ══════════════════════════════════════════════════════════════════════════════

def writer_thread_fn(write_queue, writer, timing_list):
    """Thread terpisah untuk simpan video agar tidak membebani inferensi."""
    while True:
        item = write_queue.get()
        if item is None:
            write_queue.task_done()
            break
        t0 = time.perf_counter()
        writer.write(item)
        timing_list.append(time.perf_counter() - t0)
        write_queue.task_done()

def draw_overlay(frame, objects, class_counts, counted_ids):
    BBOX_COLOR      = (139, 0, 0)
    BBOX_REID_COLOR = (0, 140, 255)
    BBOX_THICK      = 3
    TEXT_COLOR      = (255, 255, 255)
    TEXT_THICK      = 2
    TEXT_SCALE      = 0.6
    HUD_COLOR       = (255, 255, 255)
    HUD_THICK       = 2
    HUD_SCALE       = 0.85

    for obj in objects:
        x1, y1, x2, y2 = obj["bbox"]
        is_reid    = obj.get("reidentified", False)
        bbox_color = BBOX_REID_COLOR if is_reid else BBOX_COLOR
        label      = "ID:{} {} {:.0f}%".format(
            obj["track_id"], obj["class_name"], obj["score"] * 100)
        if is_reid:
            label += " [R]"
        cv2.rectangle(frame, (x1, y1), (x2, y2), bbox_color, BBOX_THICK)
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, TEXT_SCALE, TEXT_THICK)
        label_y = max(y1 - 8, th + 6)
        cv2.rectangle(frame, (x1, label_y - th - 6), (x1 + tw + 6, label_y + 2), bbox_color, -1)
        cv2.putText(frame, label, (x1 + 3, label_y - 3),
                    cv2.FONT_HERSHEY_SIMPLEX, TEXT_SCALE, TEXT_COLOR, TEXT_THICK, cv2.LINE_AA)

    hud_h   = (len(class_counts) + 1) * 36 + 16
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (260, 10 + hud_h), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

    y_offset = 40
    for cls_name, count in class_counts.items():
        cv2.putText(frame, "{}: {}".format(cls_name, count), (20, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, HUD_SCALE, HUD_COLOR, HUD_THICK, cv2.LINE_AA)
        y_offset += 36

    cv2.line(frame, (20, y_offset - 8), (250, y_offset - 8), (180, 180, 180), 1)
    cv2.putText(frame, "TOTAL: {}".format(len(counted_ids)), (20, y_offset + 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.95, (0, 230, 255), 3, cv2.LINE_AA)
    return frame

# ══════════════════════════════════════════════════════════════════════════════
#  PROFILING SUMMARY
# ══════════════════════════════════════════════════════════════════════════════

def print_profiling(prof, write_times, total_frames):
    fc         = prof["frames"] or 1
    total_wall = prof["wall"]

    rows = [
        ("1. capture main & lores",       "cap_main"),
        ("2. cvtColor RGB→BGR",           "cvt"),
        ("3. hailo.run (inferensi)",      "hailo"),
        ("4. extract_detections",         "extract"),
        ("5. botsort.update",             "botsort"),
        ("6. botsort_to_tracker_input",   "btt"),
        ("7. drone_tracker.process",      "drone"),
        ("8. draw_overlay",               "draw"),
        ("9. imshow/waitKey (preview)",   "preview"),
        ("10. queue.put (async write)",   "qput"),
        ("11. backend logic check",       "backend"),
    ]

    print("\n" + "="*66)
    print("  PROFILING BOTTLENECK ({} frame)".format(fc))
    print("="*66)
    print("  {:<32} {:>8}  {:>8}  {:>6}".format("Tahap", "Total(s)", "Avg(ms)", "%"))
    print("  " + "-"*60)

    for label, key in rows:
        t   = prof.get(key, 0.0)
        pct = t / total_wall * 100 if total_wall else 0
        print("  {:<32} {:>8.3f}s {:>8.2f}ms {:>5.1f}%".format(label, t, t / fc * 1000, pct))

    tw   = sum(write_times)
    awms = tw / len(write_times) * 1000 if write_times else 0
    pctw = tw / total_wall * 100 if total_wall else 0
    print("  --- background (paralel, tidak blocking) ---")
    print("  {:<32} {:>8.3f}s {:>8.2f}ms ({:.1f}% wall)".format("writer.write (thread)", tw, awms, pctw))

    unaccounted = total_wall - sum(prof.get(k, 0.0) for _, k in rows)
    print("  {:<32} {:>8.3f}s {:>8.2f}ms {:>5.1f}%".format(
        "[overhead lain-lain]", unaccounted, unaccounted / fc * 1000, unaccounted / total_wall * 100 if total_wall else 0))

    print("  " + "-"*60)
    print("  {:<32} {:>8.3f}s".format("TOTAL WALL TIME", total_wall))
    print("="*66)
    print("  Throughput nyata          : {:.1f} fps".format(fc / total_wall))
    print("  Throughput inferensi saja : {:.1f} fps".format(fc / prof["hailo"] if prof.get("hailo") else 0))
    print("="*66 + "\n")


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-m", "--model",        default="TA-V4.1.hef")
    parser.add_argument("-l", "--labels",       default="TA-V4.txt")
    parser.add_argument("-o", "--output",       default="")
    parser.add_argument("-s", "--score_thresh", type=float, default=0.5)
    parser.add_argument("-r", "--resolution",
                    choices=["fullhd", "hd"], default="fullhd",
                    help="Resolusi kamera: fullhd=1920x1080, hd=1280x720")
    parser.add_argument("-p", "--preview",
                        choices=["yes", "no"], default="no",
                        help="Tampilkan preview (yes/no)")
    parser.add_argument("-a", "--autofocus",
                        choices=["continuous", "auto", "manual"],
                        default="manual",
                        help="Mode autofocus Camera Module 3")
    parser.add_argument("-q", "--queue_size",   type=int, default=32,
                        help="Buffer queue async writer (default: 32)")
    # ── [BARU] Argumen nama folder backup ─────────────────────────────────────
    parser.add_argument("-b", "--backup_name",  default="",
                        help="Nama subfolder backup di dalam Backup/ "
                             "(contoh: Hasil1). Kosong = otomatis pakai timestamp.")
    args = parser.parse_args()

    show_preview     = args.preview == "yes"
    frame_w, frame_h = RESOLUTION_PRESETS[args.resolution]

    # Inisialisasi GPS
    init_gps()

    # ── [BARU] Inisialisasi folder backup ─────────────────────────────────────
    backup_folder = init_backup_folder(args.backup_name)

    tracker_args = SimpleNamespace(
        tracker_type      = "botsort",
        track_high_thresh = 0.45,
        track_low_thresh  = 0.15,
        new_track_thresh  = 0.45,
        track_buffer      = 120,
        match_thresh      = 0.85,
        fuse_score        = True,
        gmc_method        = "sparseOptFlow",
        proximity_thresh  = 0.6,
        appearance_thresh = 0.85,
        with_reid         = False,
        model             = "auto",
    )

    with open(args.labels, "r", encoding="utf-8") as f:
        class_names = f.read().splitlines()
    print("Kelas:", class_names)

    with Hailo(args.model) as hailo:
        model_h, model_w, _ = hailo.get_input_shape()
        print("Model input size: {}x{}".format(model_w, model_h))

        # ── Inisialisasi PiCamera2 ────────────────────────────────────────────
        picam2 = Picamera2()
        picam2.configure(picam2.create_video_configuration(
            main    = {"size": (frame_w, frame_h), "format": "RGB888"},
            controls= {"FrameRate": 30, "AeEnable": True, "AwbEnable": True},
            display = "main" if show_preview else None,
        ))
        picam2.start()

        time.sleep(0.5)
        setup_autofocus(picam2, args.autofocus)
        if args.autofocus in ("continuous", "auto"):
            print("[AF] Menunggu autofocus settle (2 detik)...")
            time.sleep(2)

        fps     = 30.0
        scale_x = frame_w / model_w
        scale_y = frame_h / model_h

        botsort = BOTSORT(tracker_args)
        drone_tracker = DroneTracker(
            target_classes    = class_names,
            conf_thresh       = 0.45,
            min_area          = 20 * 20,
            min_stable_frames = 4,
            edge_margin       = 10,
            visual_thresh     = 0.55,
            combined_thresh   = 0.35,
            visual_alpha      = 0.3,
            max_reid_dist     = 0.2,
            lost_timeout      = 60,
            grace_frames      = 4,
            min_desc_frames   = 4,
        )

        # ── Async writer ──────────────────────────────────────────────────────
        writer      = None
        write_queue = None
        w_thread    = None
        write_times = []

        if args.output:
            fourcc      = cv2.VideoWriter_fourcc(*"mp4v")
            writer      = cv2.VideoWriter(args.output, fourcc, fps, (frame_w, frame_h))
            write_queue = queue.Queue(maxsize=args.queue_size)
            w_thread    = threading.Thread(
                target=writer_thread_fn, args=(write_queue, writer, write_times), daemon=True)
            w_thread.start()
            print("[WRITER] Async writer thread dimulai (queue={})".format(args.queue_size))

        cap_executor = ThreadPoolExecutor(max_workers=2)
        print("\nMulai processing. Tekan Q atau Ctrl+C untuk keluar.\n")

        # State pengiriman backend terpusat
        app_state = {
            "session_id"      : None,
            "session_pending" : False,
            "sent_eff_ids"    : set()
        }

        output_frame  = None
        sesi_lat      = 0.0
        sesi_lng      = 0.0
        sesi_gps_str  = "0, 0"
        sesi_loc_name = "Tidak diketahui"

        # Counter untuk memberi nomor urut pada setiap backup frame
        frame_event_index = 0

        # Profiling variables
        prof = {
            "frames" : 0, "wall": 0.0,
            "cap_main": 0.0, "cap_lores": 0.0, "cvt": 0.0,
            "hailo"  : 0.0,  "extract": 0.0, "botsort": 0.0,
            "btt"    : 0.0,  "drone": 0.0, "draw": 0.0,
            "preview": 0.0,  "qput": 0.0, "backend": 0.0,
        }

        wall_start = time.perf_counter()

        try:
            while True:
                # ── 1+2. Capture main & resize lores  ────────────────────────────
                t0          = time.perf_counter()
                fut_main    = cap_executor.submit(picam2.capture_array, "main")
                raw_main    = fut_main.result()
                frame_rgb = raw_main
                t_main_done = time.perf_counter()
                raw_lores, scale_r, pad_w, pad_h = letterbox_image(raw_main, new_shape=(model_w, model_h))
                t_lores_done= time.perf_counter()

                prof["cap_main"]  += t_main_done  - t0
                prof["cap_lores"] += t_lores_done - t_main_done

                # ── 3. cvtColor ──────────────────────────────────────────────────
                t0 = time.perf_counter()
                hailo_input   = cv2.cvtColor(raw_lores, cv2.COLOR_RGB2BGR)
                prof["cvt"] += time.perf_counter() - t0

                # ── 4. Hailo inference (DENGAN INVERT WARNA) ─────────────────────
                t0            = time.perf_counter()
                hailo_results = hailo.run(hailo_input)
                inference_ms  = (time.perf_counter() - t0) * 1000
                prof["hailo"] += inference_ms / 1000

                # ── 5. Extract detections ─────────────────────────────────────────
                t0 = time.perf_counter()
                raw_dets = extract_detections_lores(
                    hailo_results, model_w, model_h, class_names, scale_r, pad_w, pad_h, frame_w, frame_h,args.score_thresh)
                tracker_input = detections_to_tracker_input(raw_dets)
                prof["extract"] += time.perf_counter() - t0

                # ── 6. BotSORT update ─────────────────────────────────────────────
                t0 = time.perf_counter()
                online_tracks = botsort.update(tracker_input, img=raw_lores)
                prof["botsort"] += time.perf_counter() - t0

                # ── 7. BotSORT → tracker input ────────────────────────────────────
                t0 = time.perf_counter()
                botsort_dets = botsort_to_tracker_input(
                    online_tracks, class_names, frame_w, frame_h)
                prof["btt"] += time.perf_counter() - t0

                # ── 8. DroneTracker ───────────────────────────────────────────────
                t0 = time.perf_counter()
                objects, counts = drone_tracker.process_tracks(botsort_dets, frame_rgb)
                prof["drone"] += time.perf_counter() - t0

                # ── 9. Draw overlay ───────────────────────────────────────────────
                t0 = time.perf_counter()
                output_frame = draw_overlay(frame_rgb.copy(), objects, counts, drone_tracker.counted_ids)
                
                cv2.putText(output_frame,
                            "Inf:{:.1f}ms | {}x{} | AF:{}".format(
                                inference_ms, frame_w, frame_h, args.autofocus),
                            (20, frame_h - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2, cv2.LINE_AA)
                
                cv2.putText(output_frame,
                            "GPS: {}".format(sesi_gps_str if app_state["session_id"] else "Menunggu objek..."),
                            (20, frame_h - 48),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 0), 1, cv2.LINE_AA)
                prof["draw"] += time.perf_counter() - t0

                # ── 10. Preview ───────────────────────────────────────────────────
                t0 = time.perf_counter()
                if show_preview:
                    cv2.imshow("Hailo + BotSORT + DroneTracker", output_frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                prof["preview"] += time.perf_counter() - t0

                # ── 11. Async write ───────────────────────────────────────────────
                if write_queue is not None:
                    t0 = time.perf_counter()
                    write_queue.put(output_frame.copy())
                    prof["qput"] += time.perf_counter() - t0

                # ── 12. Logika backend (NON-BLOCKING) ─────────────────────────────
                t0 = time.perf_counter()
                counted_ids_frame = {
                    obj["track_id"] for obj in objects
                    if obj["track_id"] in drone_tracker.counted_ids
                }

                if app_state["session_id"] is None:
                    # Jika ada objek pertama terhitung dan sesi tidak sedang diproses
                    if len(drone_tracker.counted_ids) > 0 and not app_state["session_pending"]:
                        print("\n[SESI] Objek pertama terhitung, membuat sesi di background...")
                        sesi_lat, sesi_lng, sesi_gps_str, sesi_loc_name = ambil_koordinat_sesi()
                        
                        # Kirim perintah buat sesi ke background thread
                        # [DIUBAH] tambah parameter backup_folder
                        async_buat_sesi(
                            output_frame.copy(),
                            drone_tracker.class_counts.copy(),
                            drone_tracker.counted_ids.copy(),
                            sesi_lat, sesi_lng, sesi_gps_str, sesi_loc_name,
                            app_state,
                            backup_folder,                  # <── BARU
                        )
                        # Tandai frame ID ini agar tidak dikirim ganda nantinya
                        app_state["sent_eff_ids"].update(counted_ids_frame)

                elif app_state["session_id"] is not None:
                    # Jika sesi sudah ada dan ditemukan objek baru yang belum pernah dikirim
                    if ada_objek_baru(counted_ids_frame, app_state["sent_eff_ids"]):
                        new_ids = counted_ids_frame - app_state["sent_eff_ids"]
                        print("[FRAME] Objek baru: {} | mengirim ke background...".format(sorted(new_ids)))
                        frame_event_index += 1
                        # [DIUBAH] tambah parameter backup
                        kirim_frame(
                            output_frame,
                            app_state["session_id"],
                            backup_folder,                  # <── BARU
                            frame_event_index,              # <── BARU
                            new_ids,                        # <── BARU
                            drone_tracker.class_counts,     # <── BARU
                            drone_tracker.counted_ids,      # <── BARU
                        )
                        app_state["sent_eff_ids"].update(counted_ids_frame)

                prof["backend"] += time.perf_counter() - t0
                prof["frames"] += 1

                if prof["frames"] % 60 == 0:
                    qsize = write_queue.qsize() if write_queue else 0
                    print("[FRAME {:>5}] inf:{:.1f}ms | det:{} | total:{} | queue:{}/{}".format(
                              prof["frames"], inference_ms, len(raw_dets),
                              len(drone_tracker.counted_ids), qsize, args.queue_size))

                prof["wall"] = time.perf_counter() - wall_start

        except KeyboardInterrupt:
            print("\n[INFO] Dihentikan secara manual (Ctrl+C). Memulai proses aman...")

        finally:
            # ── Cleanup ───────────────────────────────────────────────────────────
            print("\n[CLEANUP] Membersihkan resource...")
            cap_executor.shutdown(wait=False)
            picam2.stop()

            if write_queue is not None:
                print("\n[WRITER] Menunggu flush sisa frame...")
                write_queue.put(None)
                write_queue.join()
                w_thread.join()
                print("[WRITER] Semua frame tersimpan ke: {}".format(args.output))

            if writer is not None:
                writer.release()
            if show_preview:
                cv2.destroyAllWindows()

            print("\n========== HASIL AKHIR ==========")
            total = 0
            for cls_name, cnt in drone_tracker.class_counts.items():
                print("  {:<20}: {}".format(cls_name, cnt))
                total += cnt
            print("  {:<20}: {}".format("TOTAL SAMPAH", total))
            print("=================================")

            if app_state["session_id"] is not None:
                update_counting_final(
                    app_state["session_id"],
                    drone_tracker.class_counts,
                    drone_tracker.counted_ids,
                )
            else:
                print("[UPDATE] Tidak ada sesi aktif, skip update counting")

            save_final_result(
                drone_tracker.class_counts,
                drone_tracker.counted_ids,
                app_state["session_id"],
                sesi_lat, sesi_lng, sesi_gps_str, sesi_loc_name,
            )

            # ── [BARU] Backup final ke folder backup ──────────────────────────
            backup_hasil_akhir(
                backup_folder,
                drone_tracker.class_counts,
                drone_tracker.counted_ids,
                app_state["session_id"],
                sesi_lat, sesi_lng, sesi_gps_str, sesi_loc_name,
            )
            print("[BACKUP] Semua data tersimpan di folder: {}".format(backup_folder))

            print_profiling(prof, write_times, prof["frames"])
