Analisis Perbandingan Binary Search: Iteratif vs Rekursif

Tugas Besar mata kuliah Analisis Kompleksitas Algoritma, semester ganjil 2026/2027.

Proyek ini membandingkan efisiensi algoritma Binary Search versi iteratif dan rekursif untuk mencari harga produk pada dataset Amazon Products 2023. Perbandingan dilakukan secara teoritis (kelas kompleksitas waktu dan memori) dan secara eksperimen (pengukuran running time pada berbagai ukuran input), lalu ditampilkan dalam aplikasi web Streamlit.

Anggota Kelompok
Nama	NIM
Azman Fathary Baswara	103012500360
Farrel Raza Sigak Amrullah	103012530052
Jati Bintang Samudera Kharisma Putra	103012500307
Studi Kasus

Dataset berisi sekitar 1,4 juta produk Amazon. Data harga dibersihkan, lalu diurutkan dari termurah ke termahal. Binary Search kemudian dipakai untuk mencari harga tertentu di data yang sudah terurut. Setiap langkah membuang separuh data, sehingga pencarian di 1,4 juta produk hanya butuh sekitar 21 langkah.

Fitur Aplikasi
Antarmuka utama berbasis web (Streamlit).
Pilihan algoritma: iteratif, rekursif, atau keduanya.
Pilihan ukuran input (n), dari 1 sampai 1.000.000.
Tabel perbandingan running time, jumlah langkah, dan algoritma yang lebih cepat.
Grafik running time dengan garis acuan teori O(log n).

Hasil pengujian juga bisa diunduh sebagai file CSV dari sidebar.

Skenario Pengujian
Skenario	Target pencarian	Kompleksitas waktu
Best case	Harga tepat di tengah data	O(1)
Average case	Harga acak yang ada di data	O(log n)
Worst case	Harga yang tidak ada di data	O(log n)

Setiap pengukuran diulang 10.000 kali, lalu diambil rata-ratanya dalam satuan nanodetik.

Kompleksitas Teoritis
Aspek	Iteratif	Rekursif
Waktu, kasus terbaik	O(1)	O(1)
Waktu, rata-rata dan terburuk	O(log n)	O(log n), dari T(n) = T(n/2) + O(1)
Memori tambahan	O(1)	O(log n), untuk tumpukan pemanggilan fungsi
Struktur Proyek
.
├── data/                  dataset (tidak ikut di-push ke GitHub)
├── src/
│   ├── __init__.py
│   ├── binary_search.py   binary search iteratif, rekursif, dan fungsi benchmark
│   └── data_loader.py     pembersihan dan pengurutan data
├── app.py                 aplikasi Streamlit
├── requirements.txt
└── README.md
Dataset

Amazon Products Dataset 2023 (1.4M Products), dari Kaggle: https://www.kaggle.com/datasets/asaniczka/amazon-products-dataset-2023-1-4m-products

Unduh dataset dari tautan di atas.
Ekstrak, lalu taruh file amazon_products.csv di folder data/.
Cara Menjalankan

Butuh Python 3.10 atau lebih baru. Jalankan semua perintah dari folder utama proyek.

python -m pip install -r requirements.txt
python -m streamlit run app.py

Aplikasi akan terbuka di browser. Pilih algoritma, ukuran input, dan skenario di sidebar, lalu klik Jalankan Pengujian.

Untuk menguji modul tanpa aplikasi:

python src/data_loader.py
python src/binary_search.py
Teknologi
Python
pandas, untuk membaca dan mengolah dataset
Streamlit, untuk aplikasi web
Plotly, untuk grafik running time
