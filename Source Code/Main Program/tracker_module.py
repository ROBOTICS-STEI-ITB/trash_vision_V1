# tracker_module.py  — versi HSV Histogram ReID (v13)
# Skenario: drone berjalan lurus, tidak kembali ke titik awal.
# ReID HANYA untuk objek yang hilang sementara di area yang SAMA
# (bounding box hilang-muncul kembali karena oklusi/noise deteksi).
# ReID TIDAK untuk objek yang sudah keluar frame dan muncul kembali
# dari sisi lain — itu dianggap objek baru.

import cv2
import numpy as np
from collections import defaultdict


# ══════════════════════════════════════════════════════════════════════════════
#  FUNGSI EKSTRAKSI DESCRIPTOR VISUAL (HSV Histogram)
# ══════════════════════════════════════════════════════════════════════════════

def _extract_visual(frame, x1, y1, x2, y2):
    """
    Ekstrak descriptor visual dari crop bbox menggunakan histogram HSV.

    Pipeline:
        crop bbox → konversi BGR ke HSV → bagi 4 zona →
        hitung histogram per zona + global → normalisasi →
        gabungkan dengan bobot → 1 vektor descriptor

    Mengapa HSV bukan BGR/RGB:
        Kita hanya pakai channel H (Hue) dan S (Saturation), bukan V (Value).
        Hue = jenis warna (merah, hijau, biru, dst)
        Saturation = kepekatan warna
        Value = kecerahan — TIDAK dipakai agar tidak terpengaruh
        perubahan pencahayaan saat drone bergerak.

    Mengapa 4 zona + global:
        Global histogram: tahu "warna apa yang ada di objek ini"
        Zona histogram  : tahu "warna apa ada di bagian mana"
        Kombinasi keduanya lebih diskriminatif dari global saja.

    Returns:
        np.ndarray float32 (vektor descriptor), atau None jika crop invalid.
    """
    fh, fw = frame.shape[:2]

    x1c, y1c = max(0, x1), max(0, y1)
    x2c, y2c = min(fw, x2), min(fh, y2)
    bw, bh   = x2c - x1c, y2c - y1c

    if bw < 20 or bh < 20:
        return None

    crop = frame[y1c:y2c, x1c:x2c]
    hsv  = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)

    H_BINS, S_BINS = 32, 32
    H_RANGE        = [0, 180]
    S_RANGE        = [0, 256]

    def compute_hist(zone_hsv):
        if zone_hsv.size == 0:
            return np.zeros(H_BINS * S_BINS, dtype=np.float32)
        h = cv2.calcHist(
            [zone_hsv], [0, 1], None,
            [H_BINS, S_BINS], H_RANGE + S_RANGE
        )
        cv2.normalize(h, h, 0, 1, cv2.NORM_MINMAX)
        return h.flatten().astype(np.float32)

    global_hist = compute_hist(hsv)
    mh, mw  = bh // 2, bw // 2
    tl_hist = compute_hist(hsv[:mh, :mw])
    tr_hist = compute_hist(hsv[:mh, mw:])
    bl_hist = compute_hist(hsv[mh:, :mw])
    br_hist = compute_hist(hsv[mh:, mw:])

    descriptor = np.concatenate([
        global_hist * 0.40,
        tl_hist     * 0.15,
        tr_hist     * 0.15,
        bl_hist     * 0.15,
        br_hist     * 0.15,
    ])
    return descriptor.astype(np.float32)


def _visual_distance(d1, d2):
    """Cosine distance antara dua descriptor (0=identik, 1=berbeda total)."""
    n1 = np.linalg.norm(d1)
    n2 = np.linalg.norm(d2)
    if n1 < 1e-6 or n2 < 1e-6:
        return 1.0
    return float(1.0 - np.clip(np.dot(d1, d2) / (n1 * n2), 0, 1))


# ══════════════════════════════════════════════════════════════════════════════
#  DRONE TRACKER
# ══════════════════════════════════════════════════════════════════════════════

class DroneTracker:
    """
    Tracker objek sampah untuk skenario drone berjalan lurus.

    Desain ReID:
      ReID HANYA berlaku untuk objek yang hilang sementara di area yang SAMA
      — misalnya bounding box hilang 1-2 frame karena oklusi atau noise
      deteksi, lalu muncul kembali di posisi yang masih dekat.

      ReID TIDAK berlaku untuk objek yang sudah benar-benar keluar frame
      dan muncul kembali dari sisi lain. Untuk skenario drone lurus,
      itu pasti objek fisik yang berbeda.

      Penjaga utama ReID:
        1. MAX_REID_DIST  : jarak posisi center (ternormalisasi 0-1) antara
                            posisi terakhir objek lama dan posisi objek baru
                            harus < MAX_REID_DIST. Kalau terlalu jauh → tolak.
        2. visual_thresh  : cosine distance histogram HSV harus < threshold.
        3. combined_thresh: skor gabungan (visual + posisi) harus < threshold.

    Parameter
    ---------
    visual_thresh   Batas max visual distance. Default 0.55.
    combined_thresh Batas skor gabungan. Default 0.35.
    visual_alpha    Bobot visual dalam combined score. Default 0.3.
    max_reid_dist   Jarak posisi max (0-1) untuk ReID. Default 0.2.
                    Objek yang muncul lebih jauh dari ini dianggap objek baru.
                    0.2 ≈ 20% dari lebar/tinggi frame — cukup untuk menampung
                    pergeseran kecil akibat oklusi/noise, tapi cukup ketat
                    untuk menolak objek yang sudah benar-benar berpindah area.
    lost_timeout    Frame sebelum lost pool kedaluarsa. Default 60.
                    Sengaja pendek (vs 300 sebelumnya) karena untuk drone lurus
                    objek yang sudah lama hilang hampir pasti bukan objek yang
                    sama — bukan alasan untuk di-ReID lagi.
    grace_frames    Frame toleransi sebelum masuk lost pool. Default 4.
    min_desc_frames Frame minimum sebelum descriptor dianggap stabil.
    edge_margin     Margin tepi frame (px). Default 10.
    """

    def __init__(self,
                 target_classes,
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
                 min_desc_frames   = 4):

        self.CLASSES        = set(target_classes)
        self.CONF           = conf_thresh
        self.MIN_AREA       = min_area
        self.MIN_STABLE     = min_stable_frames
        self.MARGIN         = edge_margin
        self.V_THRESH       = visual_thresh
        self.C_THRESH       = combined_thresh
        self.V_ALPHA        = visual_alpha
        self.MAX_REID_DIST  = max_reid_dist   # ← KUNCI: batas jarak ReID
        self.TIMEOUT        = lost_timeout
        self.GRACE          = grace_frames
        self.MIN_DESC       = min_desc_frames
        self.DESC_LEN       = 8
        self.frame_num      = 0

        self.counted_ids  = set()
        self.class_counts = defaultdict(int)

        # active[eff_id] = {cls, seen, last, descs, last_cx, last_cy}
        self.active = {}

        # lost[eff_id]  = {cls, seen, desc, last_cx, last_cy, entered}
        # Catatan: exit_side DIHAPUS — tidak relevan lagi untuk skenario
        # drone lurus karena ReID sekarang murni berbasis jarak posisi,
        # bukan konsistensi sisi masuk/keluar.
        self.lost = {}

        self._seen_ever   = set()
        self._yolo_to_eff = {}

    # ── Private helpers ───────────────────────────────────────────────────────

    def _on_edge(self, x1, y1, x2, y2, fw, fh):
        m = self.MARGIN
        return x1 <= m or y1 <= m or x2 >= fw - m or y2 >= fh - m

    def _stable_desc(self, descs):
        if not descs:
            return None
        return np.mean(np.stack(descs), axis=0).astype(np.float32)

    def _best_match(self, query_desc, cls, new_cx, new_cy, fw, fh, claimed):
        """
        Cari entry lost pool yang paling cocok dengan objek baru.

        Tiga lapis filter (harus lolos ketiganya):

          1. JARAK POSISI < MAX_REID_DIST  ← filter paling pertama dan paling ketat
             Objek baru harus muncul di dekat posisi terakhir objek lama.
             Ini memastikan ReID hanya untuk objek yang hilang sementara,
             bukan untuk objek baru yang kebetulan mirip tampilannya.

          2. VISUAL DISTANCE < visual_thresh
             Histogram HSV harus cukup mirip.

          3. COMBINED SCORE < combined_thresh
             Skor gabungan (visual + posisi) harus di bawah threshold.
        """
        best_id    = None
        best_score = self.C_THRESH
        best_info  = None

        for lid, info in self.lost.items():
            if lid in claimed or info["cls"] != cls:
                continue

            # ── Guard: jangan ReID ke ID yang masih aktif di frame ini ─────
            # Kalau eff_id target masih ada di self.active, berarti objek itu
            # masih terlihat di frame — tidak mungkin dua objek berbeda punya
            # ID yang sama secara bersamaan.
            if lid in self.active:
                continue

            # ── Filter 1: jarak posisi ─────────────────────────────────────
            # Normalisasi ke 0-1 terhadap ukuran frame
            pos_dist = (
                ((new_cx - info["last_cx"]) / fw) ** 2 +
                ((new_cy - info["last_cy"]) / fh) ** 2
            ) ** 0.5

            # Tolak langsung jika terlalu jauh — ini yang mencegah ReID
            # antara objek lama yang sudah lewat dengan objek baru yang
            # muncul di area berbeda meski tampilannya mirip.
            if pos_dist >= self.MAX_REID_DIST:
                continue

            # ── Filter 2: visual distance ──────────────────────────────────
            vd = _visual_distance(query_desc, info["desc"])
            if vd > self.V_THRESH:
                continue

            # ── Filter 3: combined score ───────────────────────────────────
            # Skor gabungan: bobot visual + bobot posisi
            # pos_dist sudah dinormalisasi 0-1, bisa langsung dipakai
            score = self.V_ALPHA * vd + (1 - self.V_ALPHA) * pos_dist

            if score < best_score:
                best_score = score
                best_id    = lid
                best_info  = (vd, pos_dist)

        return best_id, best_score, best_info

    def _move_to_lost(self, eff_id, fw, fh):
        if eff_id not in self.active or eff_id in self.lost:
            return
        info = self.active.pop(eff_id)

        if info["seen"] < self.MIN_DESC:
            return

        desc = self._stable_desc(info["descs"])
        if desc is None:
            return

        self.lost[eff_id] = {
            "cls"     : info["cls"],
            "seen"    : info["seen"],
            "desc"    : desc,
            "last_cx" : info.get("last_cx", fw // 2),
            "last_cy" : info.get("last_cy", fh // 2),
            "entered" : self.frame_num,
        }

    def _expire_lost(self):
        dead = [k for k, v in self.lost.items()
                if self.frame_num - v["entered"] > self.TIMEOUT]
        for k in dead:
            self.lost.pop(k)
            self._seen_ever.discard(k)
            stale = [y for y, e in self._yolo_to_eff.items() if e == k]
            for y in stale:
                self._yolo_to_eff.pop(y, None)
                self._seen_ever.discard(y)

    # ── Main method ───────────────────────────────────────────────────────────

    def process_tracks(self, botsort_dets, frame):
        """
        Proses satu frame dari Raspi 5 + AI Kit HAT (BotSORT manual).

        Args:
            botsort_dets : list[dict] dari botsort_to_tracker_input()
            frame        : frame BGR asli untuk ekstraksi histogram

        Returns:
            objects     : list[dict] siap digambar
            class_counts: dict {class_name: count}
        """
        self.frame_num += 1
        self._expire_lost()

        fh, fw  = frame.shape[:2]
        objects = []

        if not botsort_dets:
            for eid in list(self.active):
                if self.frame_num - self.active[eid]["last"] > self.GRACE:
                    self._move_to_lost(eid, fw, fh)
            return [], self.class_counts

        # Kumpulkan deteksi yang lolos filter
        detections = []
        for det in botsort_dets:
            x1, y1, x2, y2 = det["box"]
            cls_name        = det["cls_name"]
            track_id        = det["track_id"]
            score           = det["score"]

            if cls_name not in self.CLASSES:
                continue
            if (x2 - x1) * (y2 - y1) < self.MIN_AREA:
                continue
            if self._on_edge(x1, y1, x2, y2, fw, fh):
                continue

            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            detections.append({
                "yolo_id": track_id,
                "cls"    : cls_name,
                "score"  : score,
                "box"    : (x1, y1, x2, y2),
                "cx"     : cx,
                "cy"     : cy,
            })

        # ══════════════════════════════════════════════════════════════════════
        #  PASS 1 — Resolusi ID
        # ══════════════════════════════════════════════════════════════════════
        id_map        = {}
        claimed       = set()   # lost_id yang sudah diklaim frame ini
        assigned_effs = set()   # eff_id yang sudah di-assign frame ini
                                # Guard: mencegah dua deteksi berbeda mendapat
                                # eff_id yang sama dalam 1 frame — bisa terjadi
                                # kalau BotSORT mendaur ulang ID dan deduplikasi
                                # di botsort_to_tracker_input() tidak menangkap
                                # semua kasus edge.

        for det in detections:
            yid      = det["yolo_id"]
            cls_name = det["cls"]
            x1, y1, x2, y2 = det["box"]
            cx, cy   = det["cx"], det["cy"]

            if yid in self.active:
                eff = yid
            elif yid in self._yolo_to_eff:
                eff = self._yolo_to_eff[yid]
            elif yid not in self._seen_ever:
                query      = _extract_visual(frame, x1, y1, x2, y2)
                matched_id = None

                if query is not None and self.lost:
                    matched_id, sc, dinfo = self._best_match(
                        query, cls_name, cx, cy, fw, fh, claimed
                    )

                if matched_id is not None:
                    eff = matched_id
                    claimed.add(matched_id)
                    self._yolo_to_eff[yid] = matched_id
                    vd, pd = dinfo
                    print("[ReID] botsort:{}->ID:{} ({}) "
                          "score={:.3f} vis={:.3f} pos_dist={:.3f}".format(
                        yid, matched_id, cls_name, sc, vd, pd))
                else:
                    eff = yid
            else:
                eff = yid

            # Guard: kalau eff_id ini sudah dipakai deteksi lain di frame ini,
            # perlakukan sebagai objek baru dengan ID aslinya sendiri.
            if eff in assigned_effs and eff != yid:
                print("[WARN] eff_id {} sudah dipakai di frame ini, "
                      "botsort_id {} diperlakukan sebagai objek baru.".format(
                    eff, yid))
                eff = yid

            id_map[yid] = eff
            assigned_effs.add(eff)

        # ══════════════════════════════════════════════════════════════════════
        #  PASS 2 — Update state dan counting
        # ══════════════════════════════════════════════════════════════════════
        active_eff_ids = set()

        for det in detections:
            yid      = det["yolo_id"]
            cls_name = det["cls"]
            score    = det["score"]
            x1, y1, x2, y2 = det["box"]
            cx, cy   = det["cx"], det["cy"]

            eff_id = id_map[yid]
            self._seen_ever.add(yid)

            if eff_id != yid and eff_id in self.lost:
                lost_entry = self.lost.pop(eff_id)
                self.active[eff_id] = {
                    "cls"    : cls_name,
                    "seen"   : lost_entry["seen"],
                    "last"   : self.frame_num,
                    "descs"  : [],
                    "last_cx": cx,
                    "last_cy": cy,
                }
                self._seen_ever.add(eff_id)

            if eff_id not in self.active:
                self.active[eff_id] = {
                    "cls"    : cls_name,
                    "seen"   : 0,
                    "last"   : self.frame_num,
                    "descs"  : [],
                    "last_cx": cx,
                    "last_cy": cy,
                }

            desc = _extract_visual(frame, x1, y1, x2, y2)
            if desc is not None:
                buf = self.active[eff_id]["descs"]
                buf.append(desc)
                if len(buf) > self.DESC_LEN:
                    buf.pop(0)

            self.active[eff_id]["last"]    = self.frame_num
            self.active[eff_id]["cls"]     = cls_name
            self.active[eff_id]["seen"]   += 1
            self.active[eff_id]["last_cx"] = cx
            self.active[eff_id]["last_cy"] = cy
            active_eff_ids.add(eff_id)

            if (eff_id not in self.counted_ids
                    and self.active[eff_id]["seen"] >= self.MIN_STABLE):
                self.counted_ids.add(eff_id)
                self.class_counts[cls_name] += 1
                print("[SAH] {} ID:{} -> total: {}".format(
                    cls_name, eff_id, self.class_counts[cls_name]))

            objects.append({
                "track_id"    : eff_id,
                "yolo_id"     : yid,
                "class_name"  : cls_name,
                "score"       : score,
                "bbox"        : (x1, y1, x2, y2),
                "reidentified": eff_id != yid,
            })

        for eid in list(self.active):
            if (eid not in active_eff_ids
                    and self.frame_num - self.active[eid]["last"] > self.GRACE):
                self._move_to_lost(eid, fw, fh)

        return objects, self.class_counts

    # ── Alias untuk kompatibilitas dengan kode laptop ─────────────────────────
    def process_yolo_tracks(self, results, class_names, frame):
        """Wrapper agar kode laptop yang masih pakai process_yolo_tracks() tetap jalan."""
        raise NotImplementedError(
            "Gunakan process_tracks() untuk Raspi 5. "
            "process_yolo_tracks() hanya untuk referensi laptop."
        )
