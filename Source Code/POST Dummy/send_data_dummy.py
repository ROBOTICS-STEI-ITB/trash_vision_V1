import requests
import os
# from datetime import datetime # (Opsional) Buka komentar ini jika ingin timestamp otomatis

def send_trash_data():
    # URL tujuan dari gambar Postman
    url = "https://trash-vision-website-production.up.railway.app/api/kirim-data"
    
    # Path ke file gambar (pastikan file ini ada di direktori yang sama, atau ubah ke path absolut)
    image_filename = "frame_001.png"
    
    # Payload berupa teks (Text fields)
    payload = {
        "gps": "-6.89288463, 107.6113098",
        "latitude": "-6.89288463",
        "longitude": "107.6113098",
        "location_name": "Jalan Ganesha",
        "plastic_bottle_count": "1",
        "can_count": "0",
        "leaf_pile_area_m2": "0",
        "mixed_waste_area_m2": "0",
        "timestamp": "2026-06-09 16:53:25" 
        # Tips: Untuk menggunakan waktu saat ini secara otomatis di Raspi, gunakan:
        # "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Mengecek apakah file gambar ada sebelum mengirim
    if not os.path.exists(image_filename):
        print(f"Error: File gambar '{image_filename}' tidak ditemukan.")
        return

    # Membuka file gambar sebagai binary read ('rb')
    with open(image_filename, 'rb') as img_file:
        # Format files dictionary untuk multipart/form-data: 
        # 'key_di_postman': ('nama_file', objek_file, 'tipe_mime')
        files = {
            "gambar": (image_filename, img_file, "image/jpeg")
        }
        
        print("Mengirim data ke server...")
        try:
            # Melakukan POST request
            response = requests.post(url, data=payload, files=files)
            
            # Menampilkan hasil
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            
        except requests.exceptions.RequestException as e:
            print(f"Gagal mengirim request: {e}")

if __name__ == "__main__":
    send_trash_data()
