<div align="center">

  <img src="assets/HeaderRepo.svg" alt="Trash Vision Banner" width="100%"/>

  <p>
    <a href="https://github.com/ROBOTICS-STEI-ITB/Trash_Vision_V1/stargazers"><img src="https://img.shields.io/github/stars/ROBOTICS-STEI-ITB/Trash_Vision_V1?style=flat-square&color=yellow" alt="Stars"/></a>
    <a href="https://github.com/ROBOTICS-STEI-ITB/Trash_Vision_V1/network/members"><img src="https://img.shields.io/github/forks/ROBOTICS-STEI-ITB/Trash_Vision_V1?style=flat-square&color=blue" alt="Forks"/></a>
    <a href="https://github.com/ROBOTICS-STEI-ITB/Trash_Vision_V1/commits/main"><img src="https://img.shields.io/github/last-commit/ROBOTICS-STEI-ITB/Trash_Vision_V1/main?style=flat-square" alt="Last Commit"/></a>
    <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="License"/>
    <img src="https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python&logoColor=white" alt="Python"/>
    <img src="https://img.shields.io/badge/YOLO-Object%20Detection-red?style=flat-square" alt="YOLO"/>
    <img src="https://img.shields.io/badge/Raspberry%20Pi%205-Onboard%20AI-c51a4a?style=flat-square&logo=raspberrypi&logoColor=white" alt="Raspberry Pi"/>
    <img src="https://img.shields.io/badge/Pixhawk%206X-Flight%20Controller-orange?style=flat-square" alt="Pixhawk"/>
  </p>

</div>

---

> **Trash Vision** adalah sistem pendeteksi sampah berbasis drone yang dirancang untuk mendeteksi sampah secara otomatis dan real-time. Sistem ini menggunakan model computer vision YOLOv8 yang berjalan di atas Raspberry Pi 5 dengan akselerator AI on-board, sistem ini mampu mengirimkan hasil deteksi berupa lokasi (Nama beserta koordinat GPS), timestamp, gambar teranotasi, serta hasil deteksi dan klasifikasi ke situs pengguna.

---

## 📋 Quick Navigation

| Bagian | Deskripsi |
|---|---|
| [🌍 Tentang Proyek](#-tentang-proyek) | Latar belakang, motivasi, dan tujuan sistem |
| [📢 Informasi Terbaru](#-informasi-terbaru) | Informasi terbaru mengenai proyek |
| [🏗️ Arsitektur Sistem](#️-arsitektur-sistem) | Komponen hardware dan alur kerja keseluruhan |
| [🛠️ Kebutuhan Sistem](#️-kebutuhan-sistem) | Komponen hardware dan software yang dibutuhkan |
| [🎮 Cara Penggunaan](#-cara-penggunaan) | Panduan operasional sistem |
| [🤝 Kontributor](#-kontributor) | Daftar kontributor |


---

## 🌍 Tentang Proyek

Berdasarkan data Direktorat Jenderal Pengendalian Pencemaran dan Kerusakan Lingkungan (Ditjen PPKL) dan KLHK, **59% sungai di Indonesia tercemar berat** oleh berbagai jenis sampah seperti botol plastik dan kaleng. Mengetahui hal tersebut, tim peneliti dari Institut Teknologi Bandung (ITB) melakukan sampling sampah menggunakan drone UAV bukan hanya di sungai melainkan di area-area terdampak lainnya.

Namun dalam praktiknya, drone yang ada di lab saat ini hanya berfungsi sebagai alat **perekam video mentah**. Seluruh analisis mulai dari pemindahan data, menonton video, hingga klasifikasi sampah masih dilakukan secara manual. Sebagai contoh, untuk video berdurasi **15 detik** saja, waktu analisis manual bisa mencapai **200 detik**. Alur kerja ini dinilai lambat dan tidak efisien.

**Trash Vision** hadir sebagai solusi dengan mengimplementasikan **edge device** yang melakukan komputasi computer vision secara **on-board** langsung di atas drone UAV, sehingga sistem mampu:

- 🔍 **Mendeteksi & mengklasifikasikan sampah** (botol plastik, kaleng, tumpukan daun) secara otomatis
- ⚡ **Melakukan inferensi on-board** menggunakan Raspberry Pi 5 + AI HAT 26 TOPS (14.8ms)
- 📷 **Melakukan anotasi gambar hasil deteksi** dengan bounding box beserta jenis sampahnya
- 🔋 **Memiliki power supply independen** terpisah dari baterai drone agar tidak membebani durasi terbang
- 📡 **Diakses melalui SSH** over Tailscale untuk kontrol sistem secara wireless
- 📊 **Membuat log data otomatis** berisi jenis & jumlah sampah, koordinat GPS, timestamp, nama lokasi, dan gambar teranotasi yang dikirim ke website pengguna

> 💡 Proyek ini dikembangkan sebagai **Tugas Akhir** di Sekolah Teknik Elektro dan Informatika, **Institut Teknologi Bandung (ITB)**, dengan fokus implementasi sistem pendeteksi sampah pada edge device yang terpasang pada drone UAV.

---

## 📢 Informasi Terbaru

- **2026-07-02**: **Repository sistem pendeteksi sampah V1** — pembuatan repository `Trash-Vision-V1` sebagai dokumentasi dari hasil tugas akhir kelompok TA25260127 beserta panduan setup dan juga instalasi sistem.

---

## 🏗️ Arsitektur Sistem

<div align="center">
  <img src="assets/ArsitekturLv1.png" alt="System Architecture" width="100%"/>
</div>

### Alur Kerja Sistem

1. Drone dan modul edge device dinyalakan  
2. Drone terbang ke area pemantauan
3. Pengguna mengakses modul perangkat edge secara wireless
4. Pengguna menjalankan program deteksi sampah
5. Kamera menangkap video dari area pengamatan
6. Unit pemrosesan melakukan deteksi (inferensi) menggunakan model AI
7. Sistem membuat data log berdasarkan hasil pemrosesan
8. Data log dikirim ke situs pengguna 
---

## 🛠️ Kebutuhan Sistem

### Perangkat Keras

| Komponen | Spesifikasi |
|---|---|
| **Drone** | Set Drone Holybro X500 V2 |
| **Single Board Computer** | Raspberry Pi 5 16 GB |
| **Cooler** | Raspberry Pi Active Cooler |
| **AI Accelerator** | Raspberry Pi AI HAT+ 26 TOPS |
| **Casing** | 52Pi Raspberry Pi 5 Metal Case |
| **Kamera** | Raspberry Pi Camera Module 3 |
| **Kabel Kamera** | FPC 22-Way to 15-Way for Camera - 50cm |
| **Kabel FPC AI HAT** | Kabel FPC 16 pin |
| **GPIO Stacking Header** | GPIO stacking header |
| **Spacer** | 4 buah spacer |
| **Sekrup** | 8 buah sekrup M2.5 (20mm) |
| **Power Supply** | UNEED Mini Powerbank 10.000mAh 22.5W – CompactBox N10 UPB247 |
| **Modem** | Modem USB 4G LTE + Kartu SIM aktif |
| **Serial Converter** | FT232 FTDI USB to TTL |
| **Kabel Serial Converter** | Kabel USB Type A to Type Mini-B |
| **Kabel GPS** | Kabel 5 Pin JST-XH Female to Jumper Female |
| **Flight Controller** | Pixhawk 6X |

### Perangkat Lunak

| Kategori | Teknologi |
|---|---|
| **Bahasa Pemrograman** | Python 3 |
| **Model Deteksi** | YOLOv8 |
| **Computer Vision** | OpenCV |
| **AI Runtime** | Hailo (hailo-all, hailortcli) |
| **Dataset Management** | Roboflow |
| **Pelatihan Model** | Google Colab (GPU T4) |
| **Konversi Model (PyTorch → ONNX)** | PyTorch 2.1.2, ONNX 1.14.1, onnxslim, onnxruntime, onnxsim |
| **Konversi Model (ONNX → HEF)** | Hailo AI Software Suite (Docker) |
| **GPS / MAVLink** | pymavlink, pyserial |
| **Object Tracking** | lap |
| **Remote Access** | Tailscale (SSH) |
| **Database** | Turso |
| **Deployment** | Railway App |
| **Version Control** | GitHub |

---

## 🎮 Cara Penggunaan

> [!IMPORTANT]
> Bagian ini hanya dapat dilakukan jika seluruh perangkat sudah pernah di-setup sebelumnya. Jika belum, silahkan lihat [`Tutorial_Setup_Full.md`](Tutorial_Setup_Full.md).

> [!NOTE]
> Pastikan edge device sudah menyala dan memiliki akses internet dengan indikator modem yang aktif sebelum menjalankan perintah berikut.

> [!NOTE]
> Berikut cara mengetahui [`<raspberry pi username>`](Tutorial_Setup_Full.md#cek-username) dan [`<raspberry pi tailscale-ip>`](Tutorial_Setup_Full.md#cek-ip-tailscale).

1. Buka terminal PC
    ```bash
    ssh <raspberry pi username>@<raspberry pi tailscale-ip>
    #contoh
    ssh ta252627@100.11X.XXX.XX
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    Linux ta252627 6.18.34+rpt-rpi-2712 #1 SMP PREEMPT Debian 1:6.18.34-1+rpt1 (2026-06-09) aarch64

    The programs included with the Debian GNU/Linux system are free software;
    the exact distribution terms for each program are described in the
    individual files in /usr/share/doc/*/copyright.

    Debian GNU/Linux comes with ABSOLUTELY NO WARRANTY, to the extent
    permitted by applicable law.
    Last login: xxxx
    ta252627@ta252627:~ $
    ```
    </details>

2. Mencoba akses folder di Raspberry Pi melalui SSH
    ```bash
    cd Documents/"Sistem Deteksi"
    source SD_venv/bin/activate
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (SD_venv) ta252627@ta252627:~/Documents/Sistem Deteksi $
    ```
    </details>

3. Jalankan program utama.
    > [!NOTE]
    >Pastikan `-p no` agar progam tidak error karena diakses dari SSH.
    ```bash
    python Detection_Program_V9.py -m "Model AI/TA-V5.hef" -l "Model AI/TA-V5.txt" -r fullhd -p no -a continuous -b Tes1234
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>
    
    Program dapat dihentikan dengan menekan `Ctrl + C` pada terminal.
    
    ```bash
    ========== HASIL AKHIR ==========
      Botol               : 4
      TOTAL SAMPAH        : 4
    =================================
    [UPDATE] Counting final berhasil: botol:4 kaleng:0 total:4
    [SIMPAN] Data final berhasil disimpan ke hasil_akhir.json
    [BACKUP] hasil_akhir.json disimpan di: Backup/Tes1234/hasil_akhir.json
    [BACKUP] Semua data tersimpan di folder: Backup/Tes1234
    ```
    </details>

## 🤝 Kontributor

**Kelompok** : TA25260127
**Anggota** :
1. Naufal Afiq Muzaffar (13222025)  
2. Olivia Alexandra Silalahi (13222082)
   
**Pembimbing** :
1. Anggera Bayuwindra, S.T., M.T., Ph.D. 
2. Nana Sutisna, S.T., M.T., Ph.D.
3. Ishak Hilton Pujantoro Tnunay, Ph.D. 

---