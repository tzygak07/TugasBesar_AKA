# Aplikasi perbandingan Binary Search iteratif vs rekursif (Streamlit)
# Jalankan dari folder utama proyek: python -m streamlit run app.py
import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit import config

from src.binary_search import jalankan_benchmark
from src.data_loader import muat_dan_bersihkan_data, siapkan_data_terurut

# Palet "Pink Terang": latar terang agar jelas di proyektor, semua pasangan teks lolos WCAG AA
WARNA = {"latar": "#FFF8FB", "panel": "#FFFFFF", "teks": "#1F1418", "redup": "#6B5761",
         "aksen": "#C2185B", "garis": "#EBD7E1", "batas": "#9E7F8E", "teori": "#9C8993"}
TEMA = {
    "base": "light",
    "primaryColor": WARNA["aksen"],
    "backgroundColor": WARNA["latar"],
    "secondaryBackgroundColor": WARNA["panel"],
    "textColor": WARNA["teks"],
    "borderColor": WARNA["batas"],  # batas input 3,4:1, syarat kontras non-teks 3:1
    "dataframeBorderColor": WARNA["garis"],
    "showWidgetBorder": True,
    "showSidebarBorder": True,
    "baseRadius": "8px",
}
if config.get_option("theme.primaryColor") != TEMA["primaryColor"]:
    # Tema terkirim ke browser sebelum kode ini jalan, jadi halaman dimuat ulang sekali per server
    for nama, nilai in TEMA.items():
        config.set_option(f"theme.{nama}", nilai)
    st.rerun()

KEDUANYA = "Keduanya (Perbandingan)"
LABEL_SKENARIO = {"average": "Average Case", "best": "Best Case", "worst": "Worst Case"}
PILIHAN_SKENARIO = {"average": "Average Case (Target Acak)", "best": "Best Case (Target di Tengah)",
                    "worst": "Worst Case (Target Tidak Ada)"}
OPSI_N = [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000]
ULANG = 10000
AMBANG_SAMA = 0.05  # selisih di bawah 5% masih dalam gangguan pengukuran


def ribuan(x):
    """Angka dengan titik pemisah ribuan, gaya Indonesia: 1393564 -> 1.393.564."""
    return f"{x:,.0f}".replace(",", ".")


def desimal(x, digit=1):
    return f"{x:,.{digit}f}".replace(",", "_").replace(".", ",").replace("_", ".")


st.set_page_config(page_title="Analisis Kompleksitas Binary Search", layout="wide")
# Cincin fokus bawaan (pink transparan) hanya sekitar 2:1, jadi diganti garis gelap yang jelas
st.html(f"""<style>
button:focus-visible, [role="tab"]:focus-visible, [data-tag]:focus-visible {{
  outline: 2px solid {WARNA["teks"]} !important; outline-offset: 2px; }}
</style>""")


@st.cache_resource(show_spinner="Memuat dan mengurutkan dataset Amazon...")
def siapkan_dataset() -> list[float]:
    df_bersih = muat_dan_bersihkan_data()
    _, daftar_harga = siapkan_data_terurut(df_bersih, kolom="price")
    return daftar_harga


def buat_grafik(df_hasil, pilihan_algoritma, skenario):
    fig = go.Figure()
    garis = []
    if pilihan_algoritma in ["Iteratif", KEDUANYA]:
        garis.append(("Iteratif", "waktu_iteratif_ns", WARNA["aksen"]))
    if pilihan_algoritma in ["Rekursif", KEDUANYA]:
        garis.append(("Rekursif", "waktu_rekursif_ns", WARNA["teks"]))
    for nama, kolom, warna in garis:
        fig.add_scatter(x=df_hasil["n"], y=df_hasil[kolom], name=nama, mode="lines+markers",
                        line=dict(color=warna, width=3), marker=dict(size=8))

    acuan = df_hasil[garis[0][1]]
    if skenario == "best":
        teori_y, teori_nama = [acuan.mean()] * len(df_hasil), "Teori O(1)"
    else:
        log_n = df_hasil["n"].map(lambda n: math.log2(n + 1))
        c = (acuan * log_n).sum() / (log_n ** 2).sum()  # kuadrat terkecil untuk c · log₂ n
        teori_y, teori_nama = c * log_n, "Teori c · log₂ n"
    fig.add_scatter(x=df_hasil["n"], y=teori_y, name=teori_nama, mode="lines",
                    line=dict(color=WARNA["teori"], width=2, dash="dash"))

    fig.update_layout(template="plotly_white", paper_bgcolor=WARNA["panel"], plot_bgcolor=WARNA["panel"],
                      font=dict(color=WARNA["teks"]), margin=dict(l=10, r=10, t=10, b=10), height=430,
                      separators=",.", hovermode="x unified",
                      legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title_text=""))
    fig.update_xaxes(type="log", dtick=1, title="Ukuran Input (n), skala logaritmik", gridcolor=WARNA["garis"])
    fig.update_yaxes(title="Running Time (nanodetik)", gridcolor=WARNA["garis"], rangemode="tozero")
    return fig


try:
    arr_harga = siapkan_dataset()
except FileNotFoundError as e:
    st.error(f"{e}. Pastikan file amazon_products.csv sudah berada di folder data/.")
    st.stop()
N = len(arr_harga)

with st.sidebar:
    st.header("Pengaturan uji")
    st.caption(f"Total dataset terurut yang siap diuji: {ribuan(N)} produk.")
    # Fitur 2: pilih iteratif, rekursif, atau keduanya
    pilihan_algoritma = st.radio("1. Pilih Algoritma", [KEDUANYA, "Iteratif", "Rekursif"], index=0)
    # Fitur 3: input size
    opsi_n_valid = [n for n in OPSI_N if n <= N]
    daftar_n = st.multiselect(
        "2. Tentukan Ukuran Input (n)", opsi_n_valid, format_func=ribuan,
        default=[n for n in [1, 10, 20, 100, 1000, 10000, 100000, 1000000] if n <= N])
    skenario = st.selectbox("3. Skenario Pengujian", list(PILIHAN_SKENARIO), format_func=PILIHAN_SKENARIO.get)
    jalan = st.button("Jalankan Pengujian", type="primary", width="stretch")

# Fitur 1: antarmuka utama
st.caption("Tugas Besar Analisis Kompleksitas Algoritma")
st.title("Analisis Perbandingan Algoritma Binary Search: Iteratif vs Rekursif")
st.write("Studi Kasus Pencarian Harga Produk pada Dataset Amazon")

if jalan:
    if not daftar_n:
        st.warning("Pilih minimal satu ukuran input (n) terlebih dahulu.")
    else:
        with st.spinner("Mengukur running time algoritma..."):
            hasil = jalankan_benchmark(data_terurut=arr_harga, daftar_n=sorted(daftar_n),
                                       skenario=skenario, ulang=ULANG)
        st.session_state["hasil"] = (pd.DataFrame(hasil), pilihan_algoritma, skenario)

if "hasil" not in st.session_state:
    st.write("Belum ada hasil. Atur pengujian di sidebar, lalu klik **Jalankan Pengujian**.")
else:
    df_hasil, algo, sk = st.session_state["hasil"]
    label_skenario = LABEL_SKENARIO[sk]
    keduanya = algo == KEDUANYA
    if keduanya:
        persen = df_hasil["selisih_ns"] / df_hasil["waktu_iteratif_ns"]
        df_hasil = df_hasil.assign(lebih_cepat=persen.map(
            lambda s: "Hampir sama" if abs(s) < AMBANG_SAMA else ("Iteratif" if s > 0 else "Rekursif")))
    st.divider()

    # Ringkasan: algoritma pemenang, hanya jika keduanya diuji
    if keduanya:
        menang = df_hasil["lebih_cepat"].value_counts()
        it, rek = menang.get("Iteratif", 0), menang.get("Rekursif", 0)
        juara = "Iteratif" if it > rek else "Rekursif" if rek > it else "Seimbang"
        detail = (f"Masing-masing lebih cepat di {it} ukuran n." if juara == "Seimbang"
                  else f"Lebih cepat di {max(it, rek)} dari {len(df_hasil)} ukuran n.")
        detail += f" Rekursif rata-rata {persen.mean():+.0%} dibanding iteratif."
        with st.columns([3, 2])[0]:
            st.html(f'<div style="border:2px solid {WARNA["aksen"]};border-radius:10px;padding:16px 20px;'
                    f'background:{WARNA["panel"]}"><div style="font-size:14px;color:{WARNA["redup"]}">'
                    f'Paling efisien, {label_skenario}</div><div style="font-size:34px;font-weight:700;'
                    f'color:{WARNA["aksen"] if juara != "Seimbang" else WARNA["teks"]}">{juara}</div>'
                    f'<div style="font-size:14px;color:{WARNA["redup"]};line-height:1.45">{detail} '
                    f'Memori: iteratif O(1), rekursif O(log n).</div></div>')

    # Fitur 4: tabel perbandingan running time
    st.subheader(f"Tabel Perbandingan Running Time: {label_skenario}" if keduanya
                 else f"Tabel Running Time ({algo}): {label_skenario}")
    if algo == "Iteratif":
        kolom_tampil = ["n", "target", "jumlah_langkah", "waktu_iteratif_ns"]
    elif algo == "Rekursif":
        kolom_tampil = ["n", "target", "langkah_rekursif", "waktu_rekursif_ns"]
    else:
        kolom_tampil = ["n", "target", "jumlah_langkah", "waktu_iteratif_ns", "waktu_rekursif_ns",
                        "selisih_ns", "lebih_cepat"]
    nama_kolom_target = "Sampel Target" if sk == "average" else "Target Harga ($)"
    nama_kolom_langkah = "Rata-rata Langkah" if sk == "average" else "Jumlah Langkah"
    nama_kolom = {
        "n": "Ukuran Input (n)", "target": nama_kolom_target,
        "jumlah_langkah": nama_kolom_langkah, "langkah_rekursif": nama_kolom_langkah,
        "waktu_iteratif_ns": "Running Time Iteratif (ns)", "waktu_rekursif_ns": "Running Time Rekursif (ns)",
        "selisih_ns": "Selisih Rekursif - Iteratif (ns)", "lebih_cepat": "Lebih Cepat",
    }
    tampil = df_hasil[kolom_tampil].rename(columns=nama_kolom)
    format_kolom = {
        "Ukuran Input (n)": ribuan,
        nama_kolom_target: lambda v: desimal(v, 2) if isinstance(v, (int, float)) else str(v).replace(",", "."),
        nama_kolom_langkah: lambda v: ribuan(v) if float(v).is_integer() else desimal(v, 2),
    }
    for k in tampil.columns:
        if k.endswith("(ns)"):
            format_kolom[k] = lambda v: desimal(v)
    st.dataframe(tampil.style.format(format_kolom), hide_index=True)
    with st.sidebar:
        st.divider()
        st.download_button("Unduh hasil (CSV)", df_hasil.to_csv(index=False), "running_time.csv", "text/csv",
                           width="stretch")

    # Fitur 5: grafik running time
    st.subheader("Visualisasi Grafik Running Time")
    st.plotly_chart(buat_grafik(df_hasil, algo, sk))
    st.caption("Catatan: Sumbu-X memakai skala logaritmik agar rentang n=1 hingga n=1.000.000 tetap terbaca jelas, "
               "sehingga pola pertumbuhan O(log n) tampak mendekati garis lurus.")

st.subheader("Kompleksitas teoritis")
st.table(pd.DataFrame({
    "Aspek": ["Waktu, kasus terbaik", "Waktu, rata-rata dan terburuk", "Memori tambahan"],
    "Iteratif": ["O(1)", "O(log n)", "O(1)"],
    "Rekursif": ["O(1)", "O(log n), T(n) = T(n/2) + O(1)", "O(log n), tumpukan pemanggilan"],
}).set_index("Aspek"))