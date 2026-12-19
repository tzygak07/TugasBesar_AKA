import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.binary_search import jalankan_benchmark
from src.data_loader import muat_dan_bersihkan_data, siapkan_data_terurut

st.set_page_config(
    page_title="Analisis Kompleksitas Binary Search",
    layout="wide",
)


@st.cache_data(show_spinner="Memuat dan mengurutkan dataset Amazon...")
def siapkan_dataset() -> list[float]:
    df_bersih = muat_dan_bersihkan_data()
    _, daftar_harga = siapkan_data_terurut(df_bersih, kolom="price")
    return daftar_harga


def buat_grafik(
    df_hasil: pd.DataFrame, pilihan_algoritma: str, label_skenario: str
) -> go.Figure:
    fig = go.Figure()

    if pilihan_algoritma in ["Iteratif", "Keduanya (Perbandingan)"]:
        fig.add_trace(
            go.Scatter(
                x=df_hasil["n"],
                y=df_hasil["waktu_iteratif_ns"],
                mode="lines+markers",
                name="Iteratif",
                line=dict(color="#1f77b4", width=3),
                marker=dict(size=8),
            )
        )

    if pilihan_algoritma in ["Rekursif", "Keduanya (Perbandingan)"]:
        fig.add_trace(
            go.Scatter(
                x=df_hasil["n"],
                y=df_hasil["waktu_rekursif_ns"],
                mode="lines+markers",
                name="Rekursif",
                line=dict(color="#ff7f0e", width=3),
                marker=dict(size=8),
            )
        )

    fig.update_layout(
        title=f"Perbandingan Running Time Binary Search ({label_skenario})",
        xaxis_title="Ukuran Input (n)",
        yaxis_title="Running Time (nanodetik)",
        xaxis_type="log",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=40, t=60, b=40),
        height=430,
    )
    return fig


st.title("Analisis Perbandingan Algoritma Binary Search: Iteratif vs Rekursif")
st.write(
    "Studi Kasus Pencarian Harga Produk pada Dataset Amazon (Tugas Besar Analisis Kompleksitas Algoritma)"
)

try:
    arr_harga = siapkan_dataset()
except FileNotFoundError as e:
    st.error(f"{e}. Pastikan file amazon_products.csv sudah berada di folder data/.")
    st.stop()

st.caption(f"Total dataset terurut yang siap diuji: {len(arr_harga):,} produk.")
st.divider()

col1, col2, col3 = st.columns([1.2, 2, 1.3])

with col1:
    pilihan_algoritma = st.radio(
        "1. Pilih Algoritma",
        options=["Keduanya (Perbandingan)", "Iteratif", "Rekursif"],
        index=0,
    )

with col2:
    opsi_n = [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000]
    opsi_n_valid = [n for n in opsi_n if n <= len(arr_harga)]

    daftar_n = st.multiselect(
        "2. Tentukan Ukuran Input (n)",
        options=opsi_n_valid,
        default=[n for n in [1, 10, 20, 100, 1000, 10000, 100000, 1000000] if n <= len(arr_harga)],
    )

with col3:
    skenario = st.selectbox(
        "3. Skenario Pengujian",
        options=["average", "best", "worst"],
        format_func=lambda x: {
            "average": "Average Case (Target Acak)",
            "best": "Best Case (Target di Tengah)",
            "worst": "Worst Case (Target Tidak Ada)",
        }[x],
    )

if st.button("Jalankan Pengujian", type="primary"):
    if not daftar_n:
        st.warning("Pilih minimal satu ukuran input (n) terlebih dahulu.")
        st.stop()

    label_skenario = {
        "average": "Average Case",
        "best": "Best Case",
        "worst": "Worst Case",
    }[skenario]

    with st.spinner("Mengukur running time algoritma..."):
        hasil = jalankan_benchmark(
            data_terurut=arr_harga,
            daftar_n=sorted(daftar_n),
            skenario=skenario,
            ulang=10000,
        )
        df_hasil = pd.DataFrame(hasil)

    st.subheader(f"Tabel Perbandingan Running Time — {label_skenario}")

    if pilihan_algoritma == "Iteratif":
        kolom_tampil = ["n", "target", "jumlah_langkah", "waktu_iteratif_ns"]
    elif pilihan_algoritma == "Rekursif":
        kolom_tampil = ["n", "target", "langkah_rekursif", "waktu_rekursif_ns"]
    else:
        kolom_tampil = [
            "n",
            "target",
            "jumlah_langkah",
            "waktu_iteratif_ns",
            "waktu_rekursif_ns",
            "selisih_ns",
        ]

    st.dataframe(
        df_hasil[kolom_tampil].rename(
            columns={
                "n": "Ukuran Input (n)",
                "target": "Target Harga ($)",
                "jumlah_langkah": "Jumlah Langkah",
                "langkah_rekursif": "Jumlah Langkah",
                "waktu_iteratif_ns": "Running Time Iteratif (ns)",
                "waktu_rekursif_ns": "Running Time Rekursif (ns)",
                "selisih_ns": "Selisih Waktu (ns)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Visualisasi Grafik Running Time")
    fig = buat_grafik(df_hasil, pilihan_algoritma, label_skenario)
    st.plotly_chart(fig, use_container_width=True)