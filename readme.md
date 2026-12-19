# Analisis Perbandingan Algoritma Binary Search: Iteratif vs Rekursif

**Tugas Besar Analisis Kompleksitas Algoritma (AKA)**  
**Kelas:** IF-49-08

## 👥 Anggota Kelompok

| No | Nama | NIM |
| :-: | :--- | :--- |
| 1 | Azman Fathary Baswara | 103012500360 |
| 2 | Farrel Raza Sigak Amrullah | 103012530052 |
| 3 | Jati Bintang Samudera Kharisma Putra | 103012500307 |

---

## 📖 Deskripsi Proyek

Proyek ini merupakan aplikasi web interaktif berbasis **Streamlit** untuk menganalisis dan membandingkan performa algoritma **Binary Search** versi **Iteratif** dan **Rekursif** pada studi kasus pencarian harga produk (`price`) menggunakan dataset produk **Amazon**.

Pengukuran waktu eksekusi (*running time*) dilakukan dalam skala **nanodetik** menggunakan `time.perf_counter_ns()` dan divisualisasikan secara interaktif dengan **Plotly** menggunakan sumbu-X berskala logaritmik agar tren pertumbuhan $O(\log n)$ dapat diamati dengan jelas dari $n = 1$ hingga $n = 1.000.000$.

---

## ✨ Fitur Utama

1. **Pilihan Metode Algoritma:** Pengujian dapat dijalankan untuk **Iteratif**, **Rekursif**, atau **Keduanya (Perbandingan)**.
2. **Ukuran Input Dinamis ($n$):** Mendukung variasi ukuran input melompat mulai dari `1`, `10`, `20`, `50`, `100`, hingga `1.000.000` data produk terurut.
3. **3 Skenario Pengujian:**
   - **Best Case:** Target berada tepat di indeks tengah ($\Omega(1)$, 1 langkah).
   - **Average Case:** Mengambil `10.000` sampel target acak dengan `seed = 42` agar hasil pengujian dapat direproduksi secara konsisten ($\Theta(\log n)$).
   - **Worst Case:** Target tidak berada di dalam dataset ($O(\log n)$, $\lfloor \log_2 n \rfloor + 1$ langkah).
4. **Ringkasan Efisiensi & Tabel Perbandingan:** Menampilkan kartu perbandingan algoritma paling efisien (dengan ambang batas **"Hampir sama" sebesar 5%**), jumlah/rata-rata langkah, *running time* (ns), selisih waktu, serta tombol **Unduh hasil (CSV)** (`running_time.csv`).
5. **Visualisasi Grafik Interaktif:** Grafik *running time* berbasis Plotly dengan garis referensi teoritis ($\Omega(1)$ dan $c \cdot \log_2(n+1)$) serta skala sumbu-Y dimulai dari nol.

---

## 🧮 Kompleksitas Teoritis

| Aspek | Iteratif | Rekursif |
| :--- | :--- | :--- |
| **Waktu — Kasus Terbaik** | $\Omega(1)$ | $\Omega(1)$ |
| **Waktu — Kasus Rata-rata** | $\Theta(\log n)$ | $\Theta(\log n)$ |
| **Waktu — Kasus Terburuk** | $O(\log n)$ | $O(\log n),\; T(n) = T(n/2) + O(1)$ |
| **Memori Tambahan (Space)** | $O(1)$ | $O(\log n)$ *(call stack)* |

---

## 🔬 Metodologi Pengukuran (*Benchmarking*)

- **Pra-pemrosesan & Pengurutan Data:** Dataset dibersihkan dari nilai kosong dan harga $\le 0$, lalu diurutkan satu kali menggunakan `mergesort` di luar blok pengukuran agar waktu *sorting* $O(n \log n)$ tidak mengotori *running time* pencarian.
- **Warm-up Cache:** Sebelum pengukuran dimulai, masing-masing algoritma menjalankan pemanasan hingga 100 eksekusi awal untuk meminimalkan bias *cold cache*.
- **Median of 5 Trials (`trial = 5`):** Setiap ukuran $n$ diukur dalam 5 *batch* (masing-masing `10.000` pencarian), lalu diambil nilai tengah (*median*) untuk menyaring lonjakan gangguan sistem operasi (*OS jitter*).
- **Fixed Random Seed (`seed = 42`):** Skenario *Average Case* menggunakan generator lokal `random.Random(42)` sehingga sampel target acak selalu konsisten antar pengujian.

---

## 📂 Struktur Folder

```text
TugasBesar_AKA/
├── .streamlit/
│   └── config.toml          # Konfigurasi tema tampilan Streamlit
├── data/
│   └── amazon_products.csv  # Dataset Amazon (letakkan secara lokal, tidak di-commit jika besar)
├── src/
│   ├── __init__.py
│   ├── binary_search.py     # Implementasi Binary Search iteratif, rekursif, & benchmarking
│   └── data_loader.py       # Pemuatan, pembersihan, dan pengurutan dataset
├── app.py                   # Antarmuka utama Streamlit & visualisasi Plotly
├── requirements.txt         # Daftar dependensi Python
└── readme.md
```

---

## 🚀 Cara Menjalankan Proyek

### 1. Prasyarat
- **Python 3.10+**
- Dataset `amazon_products.csv` (memiliki kolom `title` dan `price`) diletakkan di dalam folder `data/amazon_products.csv`

### 2. Clone Repository
```bash
git clone https://github.com/tzygak07/TugasBesar_AKA.git
cd TugasBesar_AKA
```

### 3. Buat & Aktifkan Virtual Environment *(opsional, disarankan)*

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependensi
```bash
pip install -r requirements.txt
```

### 5. Jalankan Aplikasi Streamlit
```bash
python -m streamlit run app.py
```
Setelah berjalan, browser akan membuka aplikasi secara otomatis di `http://localhost:8501`.

### 6. Pengujian Modul Secara Terpisah *(opsional)*
Untuk mengecek pemuatan dataset dan *benchmark* melalui terminal:
```bash
# Memerlukan file data/amazon_products.csv
python src/data_loader.py

# Menggunakan data dummy bawaan (dapat dijalankan tanpa dataset CSV)
python src/binary_search.py
```

---

## 📦 Dependensi Utama
- `streamlit`
- `pandas`
- `plotly`

---

## 📝 Catatan Analisis
Pada skala nanodetik, perbedaan *running time* antara **Iteratif** dan **Rekursif** bisa sangat tipis sehingga sesekali dipengaruhi oleh *OS jitter* atau *CPU cache*. Namun, dari hasil pengujian dan teori asimtotik, keduanya berada di kelas waktu yang sama ($\Theta(\log n)$), sedangkan versi **Iteratif** tetap lebih unggul secara konsisten dari sisi penggunaan memori tambahan ($O(1)$ vs $O(\log n)$).
