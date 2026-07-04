
---

# 🚀 Instalasi & Setup

File ini bertujuan untuk memberikan tutorial secara penuh mulai dari setup awal perangkat edge hingga menjalankan program deteksi sampah. Namun, perlu ditekankan bahwa bagian ini tidak menjelaskan bagaimana layout dan cara pemasangan edge device pada drone. 

## <img src="https://cdn.simpleicons.org/raspberrypi/C51A4A" width="24" height="24" style="vertical-align: middle;"/> Instalasi OS Raspberry Pi


Bagian ini menjelaskan langkah-langkah untuk melakukan instalasi sistem operasi **Raspberry Pi OS (64-bit)** pada kartu MicroSD untuk Raspberry Pi 5 menggunakan **Raspberry Pi Imager**.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5** | Unit komputasi utama |
| **MicroSD Card** | Media penyimpanan utama |
| **Card Reader** | Untuk menghubungkan MicroSD Card ke PC/Laptop. |
| **PC / Laptop** | Komputer untuk mengunduh OS dan melakukan flashing ke MicroSD. |

#### Perangkat Lunak (Software)
| Perangkat Lunak | Fungsi |
| :--- | :--- |
| **Raspberry Pi Imager** | Perangkat lunak untuk menulis OS Raspberry Pi ke MicroSD ([Unduh di sini](https://www.raspberrypi.com/software/)). |


### 2. Proses Flashing OS
1. Pasang MicroSD Card ke PC/Laptop menggunakan Card Reader.
2. Buka aplikasi **Raspberry Pi Imager**.
3. Konfigurasikan pilihan berikut:
   * **Raspberry Pi Device**: Pilih `Raspberry Pi 5`.
   * **Operating System**: Pilih `Raspberry Pi OS (64-bit)` (Debian Bookworm direkomendasikan).
   * **Storage**: Pilih kartu MicroSD yang telah Anda pasang.
4. Klik **Next**.
5. Pada jendela konfirmasi "Use OS customization?", klik **Edit Settings** untuk mempermudah konfigurasi awal:
   * **General**:
     * Centang **Set hostname** dan isi dengan nama unik (misal: `trashvision` atau `raspberrypi`).
     * Centang **Set username and password**, lalu isi username (misal: `pi` atau `trashadmin`) dan password. *Catatan: Catat username dan password ini untuk kebutuhan SSH.*
     * Centang **Configure wireless LAN** dan isi SSID serta password WiFi yang akan digunakan. Ini penting agar Raspberry Pi langsung terhubung ke internet saat dinyalakan.
     * Atur **Wireless LAN country** ke `ID` (Indonesia) atau sesuai lokasi Anda.
     * Atur zona waktu dan layout keyboard.
   * **Services**:
     * Centang **Enable SSH**.
     * Pilih **Use password authentication** untuk mempermudah login pertama kali.
6. Klik **Write** lalu **Erase and Write** pada peringatan penghapusan data SD Card untuk memulai proses flashing.
7. Tunggu hingga proses penulisan dan verifikasi selesai, lalu lepaskan MicroSD Card setelah ada notifikasi aman untuk dicabut.

### 3. Booting Pertama
1. Masukkan MicroSD Card yang telah diflash ke slot di Raspberry Pi 5.
   
   <div align="center">
     <img src="assets/Gambar-1.jpg" width="70%" alt="Pemasangan MicroSD Card" />
   </div>

2. Hubungkan kabel catu daya USB-C ke Raspberry Pi untuk menyalakannya.
3. Tunggu sekitar 1 menit sampai LED indikator pada Raspberry Pi berwarna hijau.
4. Hubungkan Raspberry Pi dengan keyboard dan mouse dan juga ke monitor melalui HDMI sehingga Raspberry Pi dapat beroperasi seperti komputer pada umumnya. 
5. Setelah semuanya selesai maka akan muncul tampilan desktop seperti pada gambar di bawah ini

<div align="center">
  <img src="assets/Gambar-2.png" width="70%" alt="Tampilan Desktop Raspberry Pi 5" />
</div>

## <img src="https://img.icons8.com/ios-filled/50/C51A4A/camera.png" width="24" height="24" style="vertical-align: middle;"/> Instalasi Kamera pada Raspberry Pi


Bagian ini menjelaskan langkah-langkah untuk memasangkan dan menguji coba Raspberry Pi Camera Module 3 pada Raspberry Pi 5.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5** | Unit komputasi utama |
| **Raspberry Pi Camera Module 3** | Kamera |
| **Kabel FPC 22 way to 15 way** | Kabel yang menghubungkan Raspberry Pi Camera Module 3 dengan Raspberry Pi 5 |

### 2. Uji Coba Kamera
1. Hubungkan kamera dengan raspberry pi melalui kabel FPC
<div align="center">
  <img src="assets/Gambar-47.png" width="50%" alt="Hardware Setup" />
</div>

2. Perbarui library kamera dan library sistem lalu restart

    ```bash
    sudo apt install rpicam-apps
    sudo apt update && sudo apt full-upgrade -y
    sudo reboot
    ```
3. Memastikan apakah kamera sudah terdeteksi

    ```bash
    rpicam-hello --list-cameras
    ```
    <details>
    <summary><img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```
    Available cameras
    -----------------
    0 : imx708 [4608x2592 10-bit RGGB] (/base/axi/pcie@1000120000/rp1/i2c@88000/imx708@1a)
        Modes: 'SRGGB10_CSI2P' : 1536x864 [120.13 fps - (768, 432)/3072x1728 crop]
                                2304x1296 [56.03 fps - (0, 0)/4608x2592 crop]
                                4608x2592 [14.35 fps - (0, 0)/4608x2592 crop]
    ```
    </details>

4. Pastikan kamera dapat menangkap video dengan menjalankan selama beberapa detik 
    ```bash
    rpicam-hello -t 10000
    ```
    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Tampilan jendela yang keluar akan seperti pada gambar di bawah ini
    <div align="center">
      <img src="assets/Gambar-3.png" width="70%" alt="Tampilan Window Kamera" />
    </div>

    </details>


## 🧠 Instalasi Akselerator AI pada Raspberry Pi


Bagian ini menjelaskan langkah-langkah untuk memasangkan dan menguji coba Raspberry Pi AI Hat+ 26 TOPS pada Raspberry Pi 5.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5 dengan kamera** | Unit komputasi utama |
| **Raspberry Pi AI Hat+ 26 TOPS** | Modul akselerator AI |
| **Kabel FPC 16 pin** | Kabel yang menghubungkan Raspberry Pi AI HAT+ dengan Raspberry Pi 5 |
| **GPIO stacking header** | Header untuk menghubungkan GPIO dari Raspberry Pi 5 ke Raspberry Pi AI HAT+ |
| **4 buah spacer** | Spacer untuk menopang AI Hat+ agar sejajar dengan Raspberry Pi 5 |
| **8 buah sekrup M2.5 (20mm)** | Sekrup untuk mengencangkan komponen|
| **Raspberry Pi Active Cooler** | Pendingin untuk Raspberry Pi 5 |

### 2. Pemasangan perangkat keras
1. Pasangkan Raspberry Pi Active Cooler pada Raspberry Pi 5

   <div align="center"> 
     <img src="assets/Gambar-4.png" width="70%" alt="Pemasangan Active Cooler" />
   </div>

2. Pasangkan kabel FPC 16 pin pada Raspberry Pi AI HAT+ 26 TOPS dan Raspberry Pi 5

   <div align="center">
     <img src="assets/Gambar-5.png" width="70%" alt="Pemasangan Kabel FPC" />
   </div>


3. Pasangkan Raspberry Pi AI HAT+ 26 TOPS pada Raspberry Pi 5

   <div align="center">
     <img src="assets/Gambar-6.png" width="70%" alt="Pemasangan AI Hat" />
   </div>

### 3. Instalasi library pendukung

1. Perbarui library sistem lalu restart

    ```bash
    sudo apt update
    sudo apt full-upgrade -y
    sudo rpi-eeprom-update -a
    sudo reboot
    ```

2. Instalasi library HAILO dan library pendukung lalu restart

    ```bash
    sudo apt install dkms
    sudo apt install hailo-all
    sudo reboot
    ```
    <details>
    <summary><img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```
    Available cameras
    -----------------
    0 : imx708 [4608x2592 10-bit RGGB] (/base/axi/pcie@1000120000/rp1/i2c@88000/imx708@1a)
        Modes: 'SRGGB10_CSI2P' : 1536x864 [120.13 fps - (768, 432)/3072x1728 crop]
                                2304x1296 [56.03 fps - (0, 0)/4608x2592 crop]
                                4608x2592 [14.35 fps - (0, 0)/4608x2592 crop]
    ```
    </details>

3. Verifikasi untuk mengetahui akselerator telah terpasang.

    ```bash
    hailortcli fw-control identify
    ```
    <details>
    <summary><img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```
    Executing on device: 0001:01:00.0
    Identifying board
    Control Protocol Version: 2
    Firmware Version: 4.23.0 (release,app,extended context switch buffer)
    Logger Version: 0
    Board Name: Hailo-8
    Device Architecture: HAILO8
    ```
    </details>

### 4. Uji Coba Akselerator AI menggunakan model COCO


1. Jalankan perintah berikut di terminal 
    ```bash
    rpicam-hello -t 0 --post-process-file /usr/share/rpi-camera-assets/hailo_yolov8_inference.json
    ```
    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Tampilan jendela yang keluar akan seperti pada gambar di bawah ini. Objek-objek yang teridentifikasi akan dikotakkan dengan label tertentu.
    <div align="center">
      <img src="assets/Gambar-7.png" width="70%" alt="Tampilan Window" />
    </div>

    </details>


## <img src="https://cdn.simpleicons.org/pytorch/EE4C2C" width="24" height="24" style="vertical-align: middle;"/> Setup Custom Model untuk Identifikasi Objek yang Diinginkan


Bagian ini menjelaskan langkah-langkah untuk membuat model custom pada Raspberry Pi 5 mulai dari mempersiapkan dataset hingga menjalankan model yang telah dilatih di raspberry pi.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5 yang telah terpasang kamera dan AI HAT** | Unit komputasi utama |
| **Personal Computer** | Untuk mempersiapkan dataset dan  model |

#### Perangkat Lunak (Software)
| Perangkat Lunak | Fungsi |
| :--- | :--- |
| **Roboflow** | Situs untuk mempersiapkan dataset |
| **Google Colab** | Untuk melatih model |
| **Ubuntu Versi 22.04.3 LTS** | Untuk mengkonversi model dari PyTorch ke Hailo Executable Format |

### 2. Mempersiapkan Dataset di Situs Roboflow
1. Buat akun terlebih dahulu di situs https://roboflow.com/
> [!NOTE]
>Disarankan menggunakan akun kampus agar membuka beberapa fitur ekslusif dan memiliki kuota lebih banyak.

2. Setelah masuk ke dashboard, klik **Settings** -> **Plan & Billing** lalu scroll ke bagian bawah dan tekan **Request Access** untuk menu **Using Roboflow for research or education?**
    <div align="center">
      <img src="assets/Gambar-8.png" width="200%" alt="Tampilan Situs Roboflow" />
    </div>

    <div align="center">
      <img src="assets/Gambar-9.png" width="200%" alt="Tampilan Situs Roboflow" />
    </div>

3. Setelah mendapatkan akses researcher maka akan muncul **Research Plan** pada akun
    <div align="center">
      <img src="assets/Gambar-10.png" width="200%" alt="Tampilan Situs Roboflow" />
    </div>

4. Buat dataset dengan membuat secara manual atau mencari di publik. Pada tutorial ini diberikan contoh menggunakan dataset **Motor dan Mobil** yang ditemukan pada [link ini](https://universe.roboflow.com/ta252627/dataset-tugas-besar-dskc)

5. Klik **Fork Dataset** -> **Versions**, lalu berikan nama versinya.

6. Atur pembagian dataset sesuai kebutuhan
    <div align="center">
      <img src="assets/Gambar-11.png" width="200%" alt="Tampilan Situs Roboflow" />
    </div>

7. Berikan preprocessing **Auto-Orient** dan juga **Resize** 
    <div align="center">
      <img src="assets/Gambar-12.png" width="70%" alt="Tampilan Situs Roboflow" />
    </div>

8. Berikan augmentasi data sesuai kebutuhan
    <div align="center">
      <img src="assets/Gambar-13.png" width="70%" alt="Tampilan Situs Roboflow" />
    </div> 

9. Pilih jumlah gambar sesuai kebutuhan dan klik **Create**

10. Klik **Download Dataset** -> **Select a Format** (pilih sesuai kebutuhan) -> **Download zip to Computer** -> **Continue**. Ini bertujuan untuk menyimpan dataset ke komputer lokal.

11. Klik **Download Dataset** -> **Select a Format** (pilih sesuai kebutuhan) -> **Show Download Code** -> **Continue**. Ini bertujuan untuk mendapatkan potongan kode untuk mendownload dataset pada google colab 
 

12. Salin potongan kode yang diberikan. Ini berisi identitas dataset beserta api key.

    ```bash
    !pip install roboflow

    from roboflow import Roboflow
    rf = Roboflow(api_key="[ENCRYPTION_KEY]")
    project = rf.workspace("[WORKSPACE_NAME]").project("[PROJECT_NAME]")
    version = project.version([VERSION])
    dataset = version.download("[FORMAT]")
    ```

### 3. Melatih Model di Google Colab
1. Unggah file `Training_Code.ipynb` ke [Google Colab](https://colab.research.google.com/)

    ```
    trash-vision/
    ├── Source Code/
    │   └── Training Google Colab/
    │       └── Training_Code.ipynb
    ```
2. Klik **Runtime** -> **Ubah jenis runtime** -> **GPU T4** -> **Simpan** lalu klik **Hubungkan T4**
    <div align="center">
      <img src="assets/Gambar-14.png" width="70%" alt="Tampilan Google Colab" />
    </div>

3. Buka bagian **Setup Training** lalu ganti bagian potongan kode Roboflow sesuai dengan yang telah disalin sebelumnya.

4. Jalankan seluruh sel pada **Setup Training** dan pastikan output dari sel **data.yaml** valid.

    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    Output yang diberikan pada sel data.yaml akan menampilkan informasi mengenai dataset yang  digunakan, seperti kelas, nama dataset, dan lain-lain seperti contoh berikut.
    ```yaml
    names:
    - car
    - motor
    nc: 2
    roboflow:
      license: MIT
      project: dataset-tugas-besar-dskc-4hnqf
      url: https://universe.roboflow.com/naufals-workspace-oc6f7/dataset-tugas-besar-dskc-4hnqf/dataset/1
      version: 1
      workspace: naufals-workspace-oc6f7
    test: ../test/images
    train: ../train/images
    val: ../valid/images
    ```
    </details>

5. Buka bagian **Custom Training** lalu pilih format `model=` yang dipilih dan atur `epochs=` sesuai kebutuhan dan jalankan sel tersebut. 
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    Setelah pelatihan selesai maka dihasilkan
    ```bash
    30 epochs completed in 0.906 hours.
    Optimizer stripped from runs/detect/train/weights/last.pt, 22.5MB
    Optimizer stripped from runs/detect/train/weights/best.pt, 22.5MB

    Validating runs/detect/train/weights/best.pt...
    Ultralytics YOLOv8.2.103 🚀 Python-3.12.13 torch-2.11.0+cu128 CUDA:0 (Tesla T4, 14913MiB)
    Model summary (fused): 168 layers, 11,126,358 parameters, 0 gradients, 28.4 GFLOPs
                    Class     Images  Instances      Box(P          R      mAP50  mAP50-95): 100% 8/8 [00:06<00:00,  1.20it/s]
                      all        243       2654      0.911      0.897      0.942       0.72
                      car        149        777      0.904      0.925       0.96      0.801
                    motor        200       1877      0.917      0.868      0.925      0.639
    Speed: 1.1ms preprocess, 2.8ms inference, 0.0ms loss, 4.7ms postprocess per image
    Results saved to runs/detect/train
    💡 Learn more at https://docs.ultralytics.com/modes/train
    ```
    </details>

6. Buka bagian **Uji coba dengan test set** dan jalankan sel `install numpy`
7. Jalankan **Mulai Ulang Sesi**
    <div align="center">
      <img src="assets/Gambar-18.png" width="200%" alt="Tampilan Situs Google Colab" />
    </div>

8. Jalankan sel berikutnya untuk menguji apakah model yang telah dilatih dapat melakukan prediksi dengan menggunakan gambar yang belum pernah dilihat model sebelumnya.

    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Jika model berhasil memprediksi objek pada gambar, maka dapat dihasilkan gambar-gambar hasil anotasi seperti pada contoh gambar di bawah ini.
    <div align="center">
      <img src="assets/Gambar-15.png" width="70%" alt="Tampilan Window" />
    </div>

    </details>

9. Buka bagian **Save Hasil** dan jalankan sel tersebut untuk menyimpan file zip berisi model yang telah dilatih. Model yang telah dilatih bernama `best.pt` yang berada di direktori berikut.
    ```
    runs/
    └── detect/
        └── train/
            └── weights/
                └── best.pt
    ```

10. Model tersebut belum dapat digunakan pada akselerator AI dan perlu dilakukan konversi format menggunakan perangkat lunak pada Ubuntu. 

### 4. Membuat dataset kalibrasi di Ubuntu
> [!IMPORTANT]
>Pastikan PC sudah terinstall Ubuntu 22.04 LTS karena dibutuhkan python versi 3.10 yang hanya kompatibel dengan perangkat lunak yang akan digunakan.
>Pastikan kapasitas penyimpanan pada Ubuntu minimal 100GB karena dbutuhkan untuk docker yang ukurannya cukup besar.

1. Buat folder untuk menampung seluruh file yang berkaitan dengan operasi HAILO lalu buka terminal pada folder tersebut (misalnya folder `HAILO AI`).
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    ta252627@ta252627:~/Documents/Hailo AI$
    ```
    </details>

2. Cek versi python yang terinstall
    ```bash
    python3 --version
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    Python 3.10.XX
    ```
    </details>

3. Membuat virtual environment khusus untuk library yang diperlukan dalam membuat dataset kalibrasi.
    ```bash
    sudo apt install python3.10-venv
    python3.10 -m venv calib_image_env
    source calib_image_env/bin/activate
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (calib_image_env) ta252627@ta252627:~/Documents/Hailo AI$
    ```
    </details>

4. Memperbarui pip
    ```bash
    pip install --upgrade pip
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    Installing collected packages: pip
      Attempting uninstall: pip
      Found existing installation: pip 22.0.2
      Uninstalling pip-22.0.2:
        Successfully uninstalled pip-22.0.2
    Successfully installed pip-26.1.2

    ```
    </details>

5. Instalasi library yang dibutuhkan
    ```bash
    pip install pillow
    pip install tqdm
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    Successfully installed pillow-12.3.0
    Collecting tqdm
      Using cached tqdm-4.68.3-py3-none-any.whl (78 kB)
    Installing collected packages: tqdm
    Successfully installed tqdm-4.68.3
    ```
    </details>

6. Pindahkan kode `hailo_calibration_data.py` ke dalam folder `HAILO AI` yang berada di direktori berikut.
    ```
    trash-vision/
    ├── Source Code/
    │   └── Kalibrasi Model/
    │       └── hailo_calibration_data.py
    ```

7. Pindahkan dataset yang diunduh dari situs roboflow sebelumnya ke dalam folder `HAILO AI`.

8. Pastikan file-file yang dibutuhkan telah siap
    ```bash
    ls
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (calib_image_env) ta252627@ta252627:~/Documents/Hailo AI$ls
    calib_image_env
    DatasetDSKC
    hailo_calibration_data.py
    ```
    </details>

9. Jalankan program pembuatan dataset kalibrasi
    ```bash

    python3 hailo_calibration_data.py \
    	--data_dir /home/ta252627/Documents/"Hailo AI"/DatasetDSKC \
    	--target_dir /home/ta252627/Documents/"Hailo AI" \
    	--image_size 640 640 \
    	--num_images 1024

    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    Searching for images in /home/ta252627/Documents/Hailo AI/DatasetDSKC...
    Found 3849 images
    Creating calibration data for Hailo export
    1024it [00:03, 286.84it/s]

    ```
    </details>

10. Keluar dari virtual environtment `(calib_image_env)`
    ```bash
    deactivate
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    ta252627@ta252627:~/Documents/Hailo AI$
    ```
    </details>

### 5. Melakukan konversi format model Pytorch ke format ONNX
> [!NOTE]
>Ini dilakukan di folder `HAILO AI` yang sama seperti sebelumnya.

1. Membuat virtual environment khusus untuk library yang diperlukan dalam konversi format model Pytorch ke format ONNX.
    ```bash
    python3.10 -m venv onnx_export_env
    source onnx_export_env/bin/activate
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (onnx_export_env) ta252627@ta252627:~/Documents/Hailo AI$
    ```
    </details>

2. Instalasi library yang dibutuhkan
    ```bash
    pip install torch==2.1.2 torchvision==0.16.2
    pip install ultralytics==8.2.103
    pip install onnx==1.14.1
    pip install onnxslim==0.1.34
    pip install onnxruntime
    pip install onnxsim
    ```

3. Pindahkan model `best.pt` yang berada di folder zip yang telah diunduh dari google colab ke dalam folder `HAILO AI`.

4. Pastikan file-file yang dibutuhkan telah siap
    ```bash
    ls
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (onnx_export_env) ta252627@ta252627:~/Documents/Hailo AI$ls
    best.pt
    calib_image_env
    calib
    DatasetDSKC
    hailo_calibration_data.py
    onnx_export_env
    ```
    </details>

4. Jalankan program konversi model pytorch ke onnx
    ```bash
    python - <<EOF
    from ultralytics import YOLO

    model = YOLO("best.pt")

    model.export(
      format="onnx",
      opset=11,
      dynamic=False,
      simplify=True,
      nms=False,
      imgsz=640
    )
    EOF
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
      PyTorch: starting from 'best.pt' with input shape (1, 3, 640, 640) BCHW and output shape(s) (1, 6, 8400) (21.4 MB)

      ONNX: starting export with onnx 1.14.1 opset 11...
      ONNX: slimming with onnxslim 0.1.34...
      ONNX: export success ✅ 1.1s, saved as 'best.onnx' (42.7 MB)

      Export complete (1.6s)
      Results saved to /home/ta252627/Documents/Hailo AI
      Predict:     	yolo predict task=detect model=best.onnx imgsz=640  
      Validate:    	yolo val task=detect model=best.onnx imgsz=640 data=/content/Dataset-Tugas-Besar-DSKC-1/data.yaml  
      Visualize:   	https://netron.app

    ```
    </details>

5. Keluar dari virtual environtment `(onnx_export_env)`
    ```bash
    deactivate
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    ta252627@ta252627:~/Documents/Hailo AI$
    ```
    </details>

### 5. Mengkonversi Model dari ONNX ke Hailo Executable Format
1. Buat akun pada situs [HAILO AI](https://hailo.ai/developer-zone/request-access/?redirect_to=https%3A%2F%2Fhailo.ai%2F) untuk mendapatkan akses dalam mengunduh perangkat lunak yang dibutuhkan.

2. Masuk ke halaman [Software Downloads](https://hailo.ai/developer-zone/software-downloads/?product=ai_accelerators&device=hailo_8_8lF) lalu pilih sesuai gambar berikut.
    <div align="center">
      <img src="assets/Gambar-16.png" width="200%" alt="Tampilan Situs Hailo AI" />
    </div>

3. Unduh file zip berisi docker dari **Hailo AI Software Suite**
    <div align="center">
      <img src="assets/Gambar-17.png" width="200%" alt="Tampilan Situs Hailo AI" />
    </div>
    
4. Ekstrak file yang telah diunduh berisi docker sebelumnya ke dalam folder `HAILO AI`.

5. Install library docker
    ```bash
    sudo apt update
    sudo apt install docker.io
    sudo systemctl enable docker
    sudo systemctl start docker
    docker --version
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    Docker version 29.1.3, build 29.1.3-0ubuntu3~22.04.2
    ```
    </details>

5. Tambahkan user ke grup docker
    ```bash
    sudo usermod -aG docker ${USER}
    ```

6. Restart Ubuntu 
    ```bash
    sudo reboot
    ```

7. Pastikan file-file yang dibutuhkan telah siap
    ```bash
    ls
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (onnx_export_env) ta252627@ta252627:~/Documents/Hailo AI$ls
    best.onnx
    best.pt
    calib_image_env
    calib
    DatasetDSKC
    hailo_calibration_data.py
    hailo8_ai_sw_suite_2026-07.tar.gz
    hailo_ai_sw_suite_docker_run.sh
    onnx_export_env
    ```
    </details>

8. Jalankan docker
    > [!IMPORTANT]
    >Pastikan Ubuntu memiliki kapasitas penyimpanan minimal 100 GB agar instalasi berjalan lancar

    ```bash
    #Jika   pertama kali install
    ./hailo_ai_sw_suite_docker_run.sh
    
    #Jika sudah pernah install sebelumnya
    ./hailo_ai_sw_suite_docker_run.sh --resume
    ```
    
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    Setelah instalasi berhasil akan muncul folder `shared_with_docker` di folder `HAILO AI`. Pindahkan file `best.onnx` dan folder `calib` ke dalam folder `shared_with_docker`.

    ```bash
    Welcome to Hailo AI Software Suite Container
    To list available commands, please type:

    ----------------------------------------------------------------------

    HailoRT:                            	hailortcli -h
    Dataflow Compiler:                  	hailo -h
    Hailo Model Zoo:                    	hailomz -h
    Run TAPPAS Detection Application:   	tappas/detection/detection.sh

    ----------------------------------------------------------------------


    (hailo_virtualenv) hailo@ta252627:/local/workspace$

    ```
    </details>

10. Konversi model ONNX ke HEF
    ```bash
    hailomz compile --ckpt <yolo.onnx> --calib-path /path/to/calibration/imgs/dir/ --yaml path/to/yolov8s.yaml --classes <number of classes> --hw-arch hailo8
    ```

    ```bash
    #Contoh
    hailomz compile --ckpt /local/workspace/shared_with_docker/best.onnx --calib-path /local/workspace/shared_with_docker/calib --yaml hailo_model_zoo/hailo_model_zoo/cfg/networks/yolov8s.yaml --classes 2 --hw-arch hailo8
    ```

    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Setelah proses konversi selesai maka muncul file `yolov8s.hef`. Pindahkan ke `shared_with_docker`
    dengan perintah berikut.
    ```bash
    cp yolov8s.hef /local/workspace/shared_with_docker/
    ```
    <div align="center">
      <img src="assets/Gambar-19.png" width="70%" alt="Tampilan Window" />
    </div>

    </details>

### 6. Menjalankan Model HEF  di Raspberry Pi
1. Nyalakan Raspberry Pi dan masuk ke folder `Documents`
2. Buat folder untuk menampung seluruh file yang berkaitan dengan sistem deteksi lalu buka terminal pada folder tersebut (misalnya folder `Sistem Deteksi`).
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    ta252627@ta252627:~/Documents/Sistem Deteksi $
    ```
    </details>
3. Pindahkan kode `hailo_test_example.py` ke dalam folder `Sistem Deteksi` yang berada di direktori berikut.
    ```
    trash-vision/
    ├── Source Code/
    │   └── Test Custom Model/
    │       └── hailo_test_example.py

4. Pindahkan model hef `yolov8s.hef` ke dalam folder `Sistem Deteksi/Model AI`.
5. Buat file labels `labels.txt` yang berisi nama kelas sesuai kelas dari model yang digunakan. File label tersebut dipindahkan ke dalam folder `Sistem Deteksi/Model AI`.
    ```bash
    #Contoh
    bus
    car
6. Pastikan file-file yang dibutuhkan telah siap
    ```bash
    ls
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    ta252627@ta252627:~/Documents/Sistem Deteksi$ls
    Model AI
    hailo_test_example.py
    ```
    </details>

7. Jalankan program pendeteksi objek 
    ```bash
    python hailo_test_example.py --model <path to yolo.hef> --labels <path to labels.txt> --input <path to image>
    ```

    ```bash
    #Contoh
    python hailo_test_example.py --model "Model AI/DSKC.hef" --labels "Model AI/DSKC.txt" 
    ```

    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Jika program berhasil dijalankan maka akan muncul jendela window yang menampilkan hasil deteksi objek.
    <div align="center">
      <img src="assets/Gambar-20.png" width="90%" alt="Tampilan Window" />
    </div>

    </details>

## <img src="https://cdn.simpleicons.org/googlemaps/4285F4" width="24" height="24" style="vertical-align: middle;"/> Setup Pembacaan GPS


Bagian ini menjelaskan langkah-langkah untuk membaca data GPS menggunakan modul Serial Converter FT232 FTDI USB to TTL yang dihubungkan ke Raspberry Pi 5 menggunakan kabel USB.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5** | Unit komputasi utama |
| **Serial Converter FT232 FTDI USB to TTL** | Untuk membaca data GPS |
| **Kabel USB Type A to Type Mini-B** | Untuk menghubungkan Serial Converter FT232 FTDI USB to TTL ke Raspberry Pi 5 |
| **Kabel 5 Pin JST-XH Female to Jumper Female** | Untuk menghubungkan Serial Converter FT232 FTDI USB to TTL ke Flight Controller |
| **Flight Controller Pixhawk 6X** | Untuk meneruskan data GPS dari modul GPS pada drone |

### 2. Menghubungkan perangkat keras 
1. Hubungkan Serial Converter dengan Raspberry Pi melalui kabel USB.
    <div align="center">
      <img src="assets/Gambar-21.png" width="70%" alt="Pemasangan Kabel pada SC" />
    </div>
2. Hubungkan pin JST ke port Telem2 pada Flight Controller. 
    <div align="center">
      <img src="assets/Gambar-22.png" width="70%" alt="Pemasangan Kabel pada FC" />
    </div>
3. Hubungkan pin female dari kabel ke pin male pada Serial Converter.
    <div align="center">

    | Nama Pin | Warna Kabel |
    | :---: | :---: |
    | **GND** | Hitam |
    | **CTS** | - |
    | **VCC** | -|
    | **TX** | Biru |
    | **RX** | Kuning |
    | **DTR** | - |

    </div>

4. Pindahkan kode `gps_reader.py` ke dalam folder `Sistem Deteksi` yang berada di direktori berikut.
    ```
    trash-vision/
    ├── Source Code/
    │   └── GPS Checker/
    │       └── gps_reader.py
    ```

5. Memperbarui library sistem
    ```bash
    sudo apt update
    sudo apt install python3-venv python3-pip -y
    ```

6. Membuat virtual environment khusus untuk library yang diperlukan dalam program-program sistem deteksi.
    ```bash
    python3 -m venv SD_venv --system-site-packages
    source SD_venv/bin/activate
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (SD_venv) ta252627@ta252627:~/Documents/Sistem Deteksi $ 
    ```
    </details>

7. Instalasi library yang dibutuhkan
    ```bash
    pip install pymavlink
    pip install pyserial
    ```

8. Pastikan file-file yang dibutuhkan telah siap
    ```bash
    ls
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    (SD_venv) ta252627@ta252627:~/Documents/Sistem Deteksi $ls
    gps_reader.py
    hailo_test_example.py
    Model AI
    SD_venv
    ```
    </details>

9. Jalankan program pembacaan GPS
    ```bash
    python gps_reader.py 
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>
    Program dapat dihentikan dengan menekan `Ctrl+C`.

    ```bash
    === Test GPS Reader ===

    [GPS] Menghubungkan ke Pixhawk di /dev/ttyUSB0 @ 57600 baud...
    [GPS] GPS reader thread dimulai.
    [GPS] lat=0.0000000 lng=0.0000000 alt=0.0m sat=0 fix=0 valid=False[GPS] Menunggu heartbeat dari Pixhawk...
    [GPS] lat=0.0000000 lng=0.0000000 alt=0.0m sat=0 fix=0 valid=False[GPS] Heartbeat diterima! Pixhawk terhubung.
    [GPS] Mulai membaca data GPS...
    [GPS] lat=0.0000000 lng=0.0000000 alt=0.3m sat=0 fix=0 valid=False^C

    Test selesai.
    [GPS] GPS reader dihentikan.

    ```
    </details>

## 🛜 Setup Modem Wifi

Bagian ini menjelaskan langkah-langkah untuk setup modem wifi pada Raspberry Pi. Dengan terhubungnya Raspberry Pi ke modem maka edge device dapat dibawa ke mana-mana tanpa perlu khawatir terputus dengan access point di darat.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5** | Unit komputasi utama |
| **Modem USB Wifi** | Untuk memberikan akses internet melalui USB |
| **Kartu Sim Card yang sudah aktif** | Untuk memberikan akses internet secara seluler |

### 2. Menghubungkan perangkat keras 

1. Masukan Kartu Sim Card yang sudah aktif ke dalam slot sim card pada Modem USB Wifi. 
    <div align="center">
      <img src="assets/Gambar-24.png" width="70%" alt="Pemasangan Kartu Sim Card pada Modem USB Wifi" />
    </div>
2. Hubungkan Modem USB Wifi ke port USB pada Raspberry Pi
    <div align="center">
      <img src="assets/Gambar-25.png" width="70%" alt="Pemasangan Modem USB Wifi pada Raspberry Pi 5" />
    </div>

    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Jika modem berhasil terhubung maka muncul ikon koneksi data pada pojok kanan atas. Selain itu indikator LED pada modem akan berwarna biru 
    <div align="center">
      <img src="assets/Gambar-26.png" width="90%" alt="Tampilan Desktop" />
    </div>
        <div align="center">
      <img src="assets/Gambar-27.png" width="60%" alt="Gambar indikator LED" />
    </div>

    </details>
  
## 🔐Setup SSH Access dengan Tailscale


Bagian ini menjelaskan langkah-langkah untuk setup SSH Access dengan Tailscale pada Raspberry Pi. Dengan SSH access maka pengguna dapat mengakses terminal Raspberry Pi secara wireless dan tanpa perlu terhubung dengan network yang sama. Hal ini dikarenakan Raspberry Pi memiliki IP yang telah diatur oleh Tailscale. IP tersebut akan sama di device mana saja yang terhubung dengan Tailscale.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5 yang telah terhubung ke internet** | Unit komputasi utama |
| **Personal Computer** | Untuk mengakses terminal Raspberry Pi melalui SSH |

#### Perangkat Lunak (Software)
| Perangkat Lunak | Fungsi |
| :--- | :--- |
| **Tailscale** | Untuk mengatur akses SSH pada Raspberry Pi |

### 2. Setup Tailscale di PC 
1. Unduh perangkat lunak Tailscale pada website resmi Tailscale [Tailscale](https://tailscale.com/download)
2. Install Tailscale pada PC 
3. Buka aplikasi Tailscale dan lakukan sign-up menggunakan akun yang diinginkan.
4. Klik connect.
    <div align="center">
      <img src="assets/Gambar-28.png" width="60%" alt="Tampilan Situs Tailscale" />
    </div>
    <div align="center">
      <img src="assets/Gambar-30.png" width="60%" alt="Tampilan Situs Tailscale" />
    </div>

### 3. Setup Tailscale di Raspberry Pi
1. Buka terminal Raspberry Pi
    ```bash
    curl -fsSL https://tailscale.com/install.sh | sh
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    Installation complete! Log in to start using Tailscale by running:
    sudo tailscale up
    ```
    </details>

2. Jalankan Tailscale dan login ke link yang diberikan.
    ```bash
    sudo tailscale up
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    To authenticate, visit:
      https://login.tailscale.com/a/xxxx
    ``` 
    </details>

3. Login ke akun Tailscale yang sama dengan akun yang digunakan di PC dan klik connect.
    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Jika kedua perangkat berhasil login ke akun yang sama maka akan muncul tampilan seperti berikut. 
    <div align="center">
      <img src="assets/Gambar-29.png" width="90%" alt="Tampilan Situs Tailscale" />
    </div>

    </details>

### 4. Uji Coba mengakses Raspberry Pi melalui SSH

1. Buka terminal Raspberry Pi dan cek username dan IP Tailscale
    <a id="cek-username"></a><a id="cek-ip-tailscale"></a>
    ```bash
    whoami
    hostname -I
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    ta252627 
    172.20.10.2 100.11X.XXX.XX fd7a:XXXX:a1XX::7dXX:6c4a 
    ```
    </details>

2. Buka terminal PC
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

3. Mencoba akses folder di Raspberry Pi melalui SSH
    ```bash
    cd Documents/"Sistem Deteksi"
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    ta252627@ta252627:~/Documents/Sistem Deteksi $
    ```
    </details>

## ⚡ Setup Power Suplai Menggunakan Powerbank

Bagian ini menjelaskan langkah-langkah untuk setup power suplai menggunakan powerbank pada Raspberry Pi. Dengan powerbank maka Raspberry Pi dapat beroperasi tanpa terhubung dengan baterai dari drone ataupun jala-jala.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5** | Unit komputasi utama |
| **Power Supply** | UNEED Mini Powerbank 10.000mAh 22.5W – CompactBox N10 UPB247 |

### 2. Setup Power Suplai Menggunakan Powerbank
1. Hubungkan Raspberry Pi dengan Powerbank melalui port  USB Type-C
    <div align="center">
      <img src="assets/Gambar-31.png" width="70%" alt="Dokumentasi Koneksi powerbank pada RPi5" />
    </div>

2. Perhatikan indikator yang muncul pada desktop Raspberry Pi
    <div align="center">
      <img src="assets/Gambar-32.png" width="90%" alt="Tampilan desktop" />
    </div>
3. Buka terminal dan buat file config untuk mengatur maksimal arus.
    ```bash
    sudo -E rpi-eeprom-config --edit
    ```
    ```bash
    BOOT_UART=1
    BOOT_ORDER=0xf461
    PSU_MAX_CURRENT=5000 
    NET_INSTALL_AT_POWER_ON=1
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    rpi-eeprom-ab update /tmp/tmp.joPK8ZRFn1
    Marking next partition as valid
    Force committing update
    Force commit opposite: SUCCESS
    UPDATE SUCCESSFUL
    ```
    </details>

4. Buka **Control Centre** -> **Performace** -> Aktifkan **Disable USB Current Limit** lalu restart Raspberry Pi.
    <div align="center">
      <img src="assets/Gambar-33.png" width="90%" alt="Tampilan desktop" />
    </div>

    ```bash
    reboot
    ```
    Dengan melakukan ini maka indikator tersebut dapat hilang dan Raspberry Pi dapat beroperasi dengan normal.

## 💻 Deploy Situs Penerima Data Hasil Deteksi 

Bagian ini menjelaskan langkah-langkah untuk membuat situs web untuk menerima data hasil deteksi dari Raspberry Pi dan dapat diakses dari mana saja.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5** | Untuk mengirim data dummy ke web |
| **Personal Computer** | Untuk membuat situs web penerima data hasil deteksi|


#### Perangkat Lunak (Software)
| Perangkat Lunak | Fungsi |
| :--- | :--- |
| **GitHub** | Untuk menyimpan kode situs |
| **Railway App** | Platform untuk menjalankan aplikasi web |
| **Turso** | Platform database gratis |

### 2. Mempersiapkan akun dan tools untuk deploy
1. Buat akun github untuk mengunggah kode situs.
2. Buat repository kosong seperti gambar di bawah.
    <div align="center">
      <img src="assets/Gambar-37.png" width="70%" alt="Tampilan halaman github" />
    </div>

2. Buka folder `Website` di IDE dan login ke akun github yang sama.
    ```
    trash-vision/
    ├── Source Code/
    │   └── Website/
    ```
3. Buka terminal dan jalankan perintah berikut satu per satu.
    ```bash
    # Inisialisasi Git di folder proyek
    git init
    # Tambahkan semua file
    git add .
    # Commit pertama
    git commit -m "Initial commit: Trash Vision Website"
    # Hubungkan ke repository GitHub yang baru dibuat
    # GANTI URL di bawah dengan URL repository Anda
    git remote add origin https://github.com/USERNAME-ANDA/trash-vision-website.git
    # Upload kode ke GitHub
    git push -u origin master
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>

    ```bash
    info: please complete authentication in your browser...
    Enumerating objects: 31, done.
    Counting objects: 100% (31/31), done.
    Delta compression using up to 8 threads
    Compressing objects: 100% (26/26), done.
    Writing objects: 100% (31/31), 176.69 KiB | 9.82 MiB/s, done.
    Total 31 (delta 0), reused 0 (delta 0), pack-reused 0 (from 0)
    To https://github.com/13222025/trash-vision-website.git
    * [new branch]      master -> master
    branch 'master' set up to track 'origin/master'.
    ```
    </details>

4. Buat akun Turso dari situs [turso.tech](https://turso.tech).
5. Login ke akun turso menggunakan akun github yang telah dibuat.
    <div align="center">
      <img src="assets/Gambar-36.png" width="50%" alt="Tampilan Situs Turso" />
    </div>

6. Buat database baru dengan **Create Token**

    <div align="center">
      <img src="assets/Gambar-40.png" width="50%" alt="Tampilan Situs Turso" />
    </div>

7. Salin token turso 

8. Buat akun railway dari situs [railway.app](https://railway.app).
9. Login ke akun railway menggunakan akun github yang telah dibuat.

    <div align="center">
      <img src="assets/Gambar-34.png" width="70%" alt="Tampilan halaman utama railway.app" />
    </div>
10. Buat project baru dengan **New** -> **Github Repository** -> **Pilih Repository**

    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    <div align="center">
      <img src="assets/Gambar-39.png" width="50%" alt="Tampilan Situs Rasilway" />
    </div>

    Website yang berhasil dideploy akan tampak seperti berikut. 
    <div align="center">
      <img src="assets/Gambar-38.png" width="50%" alt="Tampilan Situs Rasilway" />
    </div>

    </details>

11. Klik blok tersebut -> **Variables** -> **New Variable** -> masukkan kedua variabel yang telah didapatkan dari turso.
    ```
    # Variable Pertama
    TURSO_URL = ""
    # Variable Kedua
    TURSO_TOKEN = ""
    ```

    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Variabel yang berhasil ditambahkan akan seperti berikut.
    <div align="center">
      <img src="assets/Gambar-41.png" width="90%" alt="Tampilan Variabel" />
    </div>

    </details>

12. Klik tombol **Deploy**

13. Klik blok tersebut -> **Settings** -> **Networking** -> **Generate Domain**
    <div align="center">
      <img src="assets/Gambar-42.png" width="90%" alt="Tampilan Variabel" />
    </div>
14. Buka link yang telah didapatkan untuk mengakses situs web.

### 2. Uji Coba data dummy
1. Buka terminal pada Raspberry Pi dan jalankan kode berkut.
    ```bash
    cd Documents/"Sistem Deteksi"/
    source SD_venv/bin/activate
    pip install requests
    ```
2. Salin isi folder `POST Dummy` ke folder `Sistem Deteksi`.
    ```
    trash-vision/
    ├── Source Code/
    │   └── POST Dummy/
    │       └── frame_001.png
            └── send_data_dummy.py
    ```
3. Jalankan file `send_data_dummy.py`

    <details>
    <summary> 🖼️ Output yang diharapkan</summary>

    Data yang berhasil dikirim ke situs web akan seperti berikut.
    <div align="center">
      <img src="assets/Gambar-43.png" width="90%" alt="Tampilan Web" />
    </div>
    <div align="center">
      <img src="assets/Gambar-44.png" width="90%" alt="Tampilan Web" />
    </div>
    </details>


## ⚙️ Setup awal Sistem Pendeteksi Sampah 

Bagian ini menjelaskan langkah-langkah untuk mempersiapkan Sistem Pendeteksi Sampah.

### 1. Persiapan Alat

#### Perangkat Keras (Hardware)
| Perangkat Keras | Fungsi |
| :--- | :--- |
| **Raspberry Pi 5 yang telah dihubungkan dengan semua komponen sebelumnya** | Sebagai unit komputasi utama|
| **Personal Computer** | Untuk mengakses SSH dan menjalankan beberapa perintah pada Raspberry Pi 5| 

### 2. Menginstall library yang dibutuhkan
1. Buka terminal Raspberry Pi jalankan perintah berikut
    ```bash
    cd Documents/"Sistem Deteksi"/
    source SD_venv/bin/activate
    ```
    ```bash
    pip install lap
    pip install opencv-python
    pip install ultralytics
    ```

2. Pindahkan seluruh kode folder `Main Program` ke dalam folder `Sistem Deteksi` dan model AI ke folder `Sistem Deteksi/Model AI` yang berada di direktori berikut.
    ```
    trash-vision/
    ├── Source Code/
    │   └── Main Program/
    │       └── Detection_Program_V9.py
    │       └── tracker_module.py
    │       └── TA-V5.hef
    │       └── TA-V5.txt
    ```

### 3. Menjalankan Program Utama di Raspberry Pi
1. Jalankan program utama.
    ```bash
    python Detection_Program_V9.py -m "Model AI/TA-V5.hef" -l "Model AI/TA-V5.txt" -r fullhd -p yes -a continuous -b Tes123
    ```
    <details>
    <summary> <img src="https://cdn.simpleicons.org/gnometerminal/4CAF50" width="18" height="18" style="vertical-align: middle;"/> Output yang diharapkan</summary>
    
    Program dapat dihentikan dengan menekan tombol `q` ataupun `Ctrl + C` pada terminal.
    
    ```bash
    ========== HASIL AKHIR ==========
      Botol               : 3
      Kaleng              : 2
      TOTAL SAMPAH        : 5
    =================================
    [UPDATE] Counting final berhasil: botol:3 kaleng:2 total:5
    [SIMPAN] Data final berhasil disimpan ke hasil_akhir.json
    [BACKUP] hasil_akhir.json disimpan di: Backup/Tes123/hasil_akhir.json
    [BACKUP] Semua data tersimpan di folder: Backup/Tes123
    ```
    </details>

2. Hasil dari program yang berhasil dijalankan akan seperti berikut pada website.
    <div align="center">
      <img src="assets/Gambar-45.png" width="90%" alt="Tampilan Variabel" />
    </div>

### 4. Menjalankan Program Utama di SSH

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

4. Hasil dari program yang berhasil dijalankan akan seperti berikut pada website.
    <div align="center">
      <img src="assets/Gambar-46.png" width="90%" alt="Tampilan Variabel" />
    </div>

## ⚙️ Dokumentasi Modul Edge Device

  <div align="center">
    <img src="assets/Gambar-48.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-49.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-50.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-51.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-52.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-53.png" width="50%" alt="Tampilan Modul" />
  </div>

## ⚙️ Dokumentasi Modul Edge Device Terpasang pada Drone UAV

  <div align="center">
    <img src="assets/Gambar-54.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-55.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-56.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-57.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-58.png" width="50%" alt="Tampilan Modul" />
    <img src="assets/Gambar-59.png" width="50%" alt="Tampilan Modul" />
  </div>