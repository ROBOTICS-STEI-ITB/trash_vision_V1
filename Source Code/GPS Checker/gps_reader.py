"""
gps_reader.py
=============
Membaca data GPS dari Flight Controller Pixhawk 6C via MAVLink.

Koneksi fisik:
  Pixhawk Telem2 (UART) → Modul FTDI → USB Raspi 5

Cara kerja:
  - Berjalan di thread terpisah secara terus-menerus di background
  - Membaca pesan MAVLink GLOBAL_POSITION_INT dari Pixhawk
  - Menyimpan koordinat terbaru ke variabel global yang bisa diakses
    oleh detect2_botsort_video.py kapan saja

Cara pakai di detect2_botsort_video.py:
  from gps_reader import get_gps_koordinat, start_gps_reader

  start_gps_reader()          # panggil sekali di awal program
  lat, lng = get_gps_koordinat()  # panggil kapan saja untuk dapat koordinat

Install dependency:
  pip install pymavlink

Cara cek port USB FTDI di Raspi:
  ls /dev/ttyUSB*
  Biasanya: /dev/ttyUSB0
"""

import threading
import time

try:
    from pymavlink import mavutil
    MAVLINK_AVAILABLE = True
except ImportError:
    MAVLINK_AVAILABLE = False
    print("[GPS] WARNING: pymavlink tidak terinstall.")
    print("[GPS] Jalankan: pip install pymavlink")


# ══════════════════════════════════════════════════════════════════════════════
#  KONFIGURASI
# ══════════════════════════════════════════════════════════════════════════════

# Port USB tempat modul FTDI terhubung ke Raspi
# Cek dengan perintah: ls /dev/ttyUSB*
GPS_PORT     = "/dev/ttyUSB0"

# Baud rate Telem2 Pixhawk — default 57600
# Cek di QGroundControl: Parameters → MAV_0_BAUD atau SER_TEL2_BAUD
GPS_BAUDRATE = 57600

# Interval baca GPS (detik) — 0.2 = 5 kali per detik
GPS_READ_INTERVAL = 0.2

# Koordinat default jika GPS belum dapat sinyal atau belum terhubung
DEFAULT_LAT = 0.0
DEFAULT_LNG = 0.0

# Minimum jumlah satelit agar koordinat dianggap valid
MIN_SATELLITES = 4


# ══════════════════════════════════════════════════════════════════════════════
#  STATE GPS (shared variable antar thread)
# ══════════════════════════════════════════════════════════════════════════════

_gps_lock = threading.Lock()

_gps_state = {
    "lat"        : DEFAULT_LAT,
    "lng"        : DEFAULT_LNG,
    "alt"        : 0.0,          # altitude meter
    "satellites" : 0,            # jumlah satelit
    "fix_type"   : 0,            # 0=no fix, 2=2D, 3=3D
    "valid"      : False,        # True jika GPS sudah dapat fix yang baik
    "last_update": None,         # timestamp terakhir update
}

_gps_thread  = None
_gps_running = False


# ══════════════════════════════════════════════════════════════════════════════
#  FUNGSI BACA GPS (berjalan di thread terpisah)
# ══════════════════════════════════════════════════════════════════════════════

def _gps_reader_thread():
    """
    Thread utama yang membaca data GPS dari Pixhawk via MAVLink.
    Berjalan terus di background sampai program selesai.
    """
    global _gps_running

    if not MAVLINK_AVAILABLE:
        print("[GPS] pymavlink tidak tersedia, GPS reader tidak bisa berjalan.")
        _gps_running = False
        return

    print("[GPS] Menghubungkan ke Pixhawk di {} @ {} baud...".format(
        GPS_PORT, GPS_BAUDRATE))

    # Coba koneksi ke Pixhawk, retry jika gagal
    connection = None
    while _gps_running:
        try:
            connection = mavutil.mavlink_connection(
                GPS_PORT,
                baud=GPS_BAUDRATE,
                source_system=255,
            )
            # Tunggu heartbeat dari Pixhawk
            print("[GPS] Menunggu heartbeat dari Pixhawk...")
            connection.wait_heartbeat(timeout=10)
            print("[GPS] Heartbeat diterima! Pixhawk terhubung.")
            break

        except Exception as e:
            print("[GPS] Gagal terhubung: {}".format(e))
            print("[GPS] Coba lagi dalam 5 detik...")
            time.sleep(5)

    if connection is None:
        print("[GPS] Tidak bisa terhubung ke Pixhawk. GPS reader berhenti.")
        _gps_running = False
        return

    # Loop baca pesan MAVLink
    print("[GPS] Mulai membaca data GPS...")
    while _gps_running:
        try:
            # Baca pesan GPS posisi global
            # GLOBAL_POSITION_INT: lat, lon, alt, dll
            msg = connection.recv_match(
                type=["GLOBAL_POSITION_INT", "GPS_RAW_INT"],
                blocking=True,
                timeout=2.0,
            )

            if msg is None:
                continue

            if msg.get_type() == "GLOBAL_POSITION_INT":
                # Koordinat dalam format 1e7 (perlu dibagi 1e7)
                lat = msg.lat / 1e7
                lng = msg.lon / 1e7
                alt = msg.alt / 1000.0  # milimeter ke meter

                # Update state GPS
                with _gps_lock:
                    _gps_state["lat"]         = lat
                    _gps_state["lng"]         = lng
                    _gps_state["alt"]         = alt
                    _gps_state["last_update"] = time.time()

                    # Dianggap valid jika koordinat bukan 0,0
                    _gps_state["valid"] = (
                        abs(lat) > 0.001 and abs(lng) > 0.001
                    )

            elif msg.get_type() == "GPS_RAW_INT":
                # Informasi tambahan: jumlah satelit dan fix type
                with _gps_lock:
                    _gps_state["satellites"] = msg.satellites_visible
                    _gps_state["fix_type"]   = msg.fix_type
                    # fix_type: 0=no fix, 1=no fix, 2=2D fix, 3=3D fix
                    # Anggap valid jika fix_type >= 3 dan satelit >= MIN_SATELLITES
                    if (_gps_state["fix_type"] >= 3 and
                            _gps_state["satellites"] >= MIN_SATELLITES):
                        _gps_state["valid"] = True

        except Exception as e:
            print("[GPS] Error membaca MAVLink: {}".format(e))
            time.sleep(1)

    # Tutup koneksi saat selesai
    if connection:
        connection.close()
    print("[GPS] GPS reader berhenti.")


# ══════════════════════════════════════════════════════════════════════════════
#  FUNGSI PUBLIK — dipanggil dari detect2_botsort_video.py
# ══════════════════════════════════════════════════════════════════════════════

def start_gps_reader():
    """
    Mulai GPS reader di thread terpisah.
    Panggil SEKALI di awal program sebelum loop deteksi dimulai.

    Contoh:
        from gps_reader import start_gps_reader, get_gps_koordinat
        start_gps_reader()
        time.sleep(3)  # beri waktu untuk dapat sinyal
    """
    global _gps_thread, _gps_running

    if _gps_thread is not None and _gps_thread.is_alive():
        print("[GPS] GPS reader sudah berjalan.")
        return

    _gps_running = True
    _gps_thread  = threading.Thread(
        target=_gps_reader_thread,
        daemon=True,
        name="GPSReader",
    )
    _gps_thread.start()
    print("[GPS] GPS reader thread dimulai.")


def stop_gps_reader():
    """
    Hentikan GPS reader.
    Biasanya tidak perlu dipanggil manual karena thread bersifat daemon
    (otomatis berhenti saat program utama selesai).
    """
    global _gps_running
    _gps_running = False
    print("[GPS] GPS reader dihentikan.")


def get_gps_koordinat():
    """
    Ambil koordinat GPS terkini.

    Returns:
        tuple (lat, lng):
          - lat : float, latitude
          - lng : float, longitude
          - Mengembalikan (0.0, 0.0) jika belum ada fix GPS

    Contoh penggunaan:
        lat, lng = get_gps_koordinat()
        print("Posisi drone: {}, {}".format(lat, lng))
    """
    with _gps_lock:
        return _gps_state["lat"], _gps_state["lng"]


def get_gps_status():
    """
    Ambil status GPS lengkap untuk keperluan debugging.

    Returns:
        dict berisi lat, lng, alt, satellites, fix_type, valid, last_update
    """
    with _gps_lock:
        return dict(_gps_state)


def is_gps_valid():
    """
    Cek apakah GPS sudah mendapat fix yang valid.

    Returns:
        bool: True jika GPS valid (ada sinyal dan koordinat bukan 0,0)
    """
    with _gps_lock:
        return _gps_state["valid"]


# ══════════════════════════════════════════════════════════════════════════════
#  TEST STANDALONE
#  Jalankan langsung untuk test koneksi GPS:
#    python3 gps_reader.py
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=== Test GPS Reader ===")
    print("Port    :", GPS_PORT)
    print("Baudrate:", GPS_BAUDRATE)
    print("Tekan Ctrl+C untuk berhenti.\n")

    start_gps_reader()

    try:
        while True:
            status = get_gps_status()
            print("\r[GPS] lat={:.7f} lng={:.7f} alt={:.1f}m "
                  "sat={} fix={} valid={}".format(
                status["lat"], status["lng"], status["alt"],
                status["satellites"], status["fix_type"],
                status["valid"]), end="", flush=True)
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\nTest selesai.")
        stop_gps_reader()
