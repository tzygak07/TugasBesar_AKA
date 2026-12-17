# Aplikasi perbandingan Binary Search iteratif vs rekursif (Streamlit)
# Jalankan dari folder utama proyek: python -m streamlit run app.py
import time

import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit import config

# Tema pink-hitam, diatur dari kode supaya tidak perlu .streamlit/config.toml
TEMA = {
    "base": "dark",
    "primaryColor": "#FF4FA3",
    "backgroundColor": "#0A0A0A",
    "secondaryBackgroundColor": "#1A1118",
    "textColor": "#F5F0F3",
}
if config.get_option("theme.primaryColor") != TEMA["primaryColor"]:
    # Tema dikirim ke browser sebelum kode ini jalan, jadi setelah diatur halaman dimuat ulang sekali
    # (hanya terjadi pada pembukaan pertama setelah server menyala)
    for nama, nilai in TEMA.items():
        config.set_option(f"theme.{nama}", nilai)
    st.rerun()

from src.binary_search import (
    SKENARIO,
    binary_search_iteratif,
    binary_search_rekursif,
    buat_targets,
    ukur_waktu,
)
from src.data_loader import get_sorted, load_clean

ALGORITMA = {"Iteratif": binary_search_iteratif, "Rekursif": binary_search_rekursif}
WARNA = {"Iteratif": "#FF4FA3", "Rekursif": "#F5F0F3"}  # pink & putih agar kontras di latar hitam
KEY = {"Harga (price)": "price", "Rating (stars)": "stars"}

st.set_page_config(page_title="Binary Search Amazon Products", layout="wide")


@st.cache_resource(show_spinner="Membaca dan membersihkan dataset (sekali saja)...")
def ambil_data():
    return load_clean("data/amazon_products.csv")


@st.cache_resource(show_spinner="Mengurutkan seluruh data...")
def data_terurut(key):
    urut = get_sorted(ambil_data(), key)
    return urut, urut[key].tolist()


# ---------- 1. Antarmuka utama ----------
st.title("Binary Search: Iteratif vs Rekursif")
st.caption("Studi kasus: Amazon Products Dataset 2023 (Kaggle). Pencarian produk berdasarkan harga atau rating.")

try:
    df = ambil_data()
except FileNotFoundError:
    st.error("File `data/amazon_products.csv` tidak ditemukan. Unduh dari Kaggle lalu taruh di folder `data/`.")
    st.stop()

with st.sidebar:
    st.header("Pengaturan")
    st.metric("Jumlah produk (setelah cleaning)", f"{len(df):,}")
    key_label = st.radio("Urutkan dan cari berdasarkan", list(KEY))
    key = KEY[key_label]
    # ---------- 2. User memilih iteratif / rekursif ----------
    pilih_algo = st.multiselect("Algoritma", list(ALGORITMA), default=list(ALGORITMA))

if not pilih_algo:
    st.warning("Pilih minimal satu algoritma di sidebar.")
    st.stop()

tab_uji, tab_cari = st.tabs(["Uji Running Time", "Cari Produk"])

with tab_uji:
    # ---------- 3. User menentukan input size ----------
    teks = st.text_input(
        "Input size (n), pisahkan dengan koma",
        "1, 10, 100, 1000, 10000, 100000, 1000000",
        help=f"Bilangan bulat 1 sampai {len(df):,}",
    )
    kol1, kol2 = st.columns(2)
    pilih_sk = kol1.multiselect("Skenario", SKENARIO, default=SKENARIO)
    ulang = kol2.number_input("Pengulangan per pengukuran", 100, 100_000, 1000, step=100,
                              help="Satu pencarian terlalu cepat untuk diukur, jadi diulang lalu dirata-rata")

    galat = None
    if st.button("Jalankan pengujian", type="primary"):
        try:
            ukuran = sorted({int(x) for x in teks.split(",") if x.strip()})
        except ValueError:
            galat = "Input size harus bilangan bulat dipisah koma, contoh: 1, 10, 100"
        else:
            if not ukuran or ukuran[0] < 1 or ukuran[-1] > len(df):
                galat = f"Setiap input size harus di antara 1 dan {len(df):,}"
            elif not pilih_sk:
                galat = "Pilih minimal satu skenario."
        if galat:
            st.error(galat)
        else:
            hasil = []
            progres = st.progress(0.0, "Mengukur...")
            for i, n in enumerate(ukuran):
                data = get_sorted(df, key, n=n)[key].tolist()
                for sk in pilih_sk:
                    targets = buat_targets(data, sk, ulang)  # target sama untuk kedua algoritma -> adil
                    for nama in pilih_algo:
                        waktu = ukur_waktu(ALGORITMA[nama], data, targets)
                        hasil.append({"n": n, "Skenario": sk, "Algoritma": nama, "Waktu (µs)": waktu})
                progres.progress((i + 1) / len(ukuran), f"Selesai n = {n:,}")
            progres.empty()
            st.session_state["hasil"] = pd.DataFrame(hasil)
            st.session_state["hasil_key"] = key_label

    if "hasil" in st.session_state:
        hasil = st.session_state["hasil"]
        st.divider()
        st.caption(f"Hasil terakhir untuk data terurut berdasarkan {st.session_state['hasil_key']}.")

        # ---------- 4. Tabel perbandingan running time ----------
        st.subheader("Tabel perbandingan running time (µs per pencarian)")
        urut_sk = hasil.assign(Skenario=pd.Categorical(hasil["Skenario"], SKENARIO, ordered=True))  # terbaik, rata-rata, terburuk
        tabel = urut_sk.pivot_table(index=["n", "Skenario"], columns="Algoritma", values="Waktu (µs)", observed=True).reset_index()
        tabel.columns.name = None
        st.dataframe(tabel.style.format({nama: "{:.3f}" for nama in pilih_algo if nama in tabel}), hide_index=True)
        st.download_button("Unduh hasil (CSV)", hasil.to_csv(index=False), "running_time.csv", "text/csv")

        # ---------- 5. Visualisasi grafik running time ----------
        st.subheader("Grafik running time")
        log_x = st.checkbox("Sumbu n skala logaritmik", value=True,
                            help="Dengan skala log, kurva O(log n) tampak seperti garis lurus")
        fig = px.line(hasil, x="n", y="Waktu (µs)", color="Algoritma", color_discrete_map=WARNA,
                      facet_col="Skenario", category_orders={"Skenario": SKENARIO},
                      markers=True, log_x=log_x, labels={"n": "Input size (n)"}, template="plotly_dark")
        fig.for_each_annotation(lambda a: a.update(text="Skenario " + a.text.split("=")[-1]))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend_title_text="")
        fig.update_xaxes(gridcolor="#2A1F27")
        fig.update_yaxes(gridcolor="#2A1F27")
        st.plotly_chart(fig)

    st.divider()
    with st.expander("Ringkasan kompleksitas teoritis"):
        st.table(pd.DataFrame({
            "Aspek": ["Waktu, kasus terbaik", "Waktu, rata-rata dan terburuk", "Memori"],
            "Iteratif": ["O(1)", "O(log n)", "O(1)"],
            "Rekursif": ["O(1)", "O(log n)", "O(log n), tumpukan pemanggilan fungsi"],
        }).set_index("Aspek"))

with tab_cari:
    st.write(f"Cari satu produk berdasarkan **{key_label}** di seluruh data yang sudah diurutkan.")
    urut, nilai = data_terurut(key)
    target = st.number_input(f"Masukkan {key_label}", min_value=0.0, value=float(nilai[len(nilai) // 2]),
                             step=0.01 if key == "price" else 0.1, format="%.2f")
    if st.button("Cari", type="primary"):
        target = round(target, 2)  # samakan pembulatan dengan data CSV (2 desimal)
        for nama in pilih_algo:
            mulai = time.perf_counter()
            idx = ALGORITMA[nama](nilai, target)
            durasi = (time.perf_counter() - mulai) * 1e6
            if idx == -1:
                st.warning(f"**{nama}**: tidak ada produk dengan {key_label} = {target} ({durasi:.2f} µs)")
            else:
                st.success(f"**{nama}**: ditemukan di index {idx:,} dalam {durasi:.2f} µs")
        if idx != -1:
            st.dataframe(urut.iloc[[idx]], hide_index=True)
