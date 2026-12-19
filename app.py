import math
import numbers

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.binary_search import jalankan_benchmark
from src.data_loader import muat_dan_bersihkan_data, siapkan_data_terurut

WARNA = {
    "latar": "#FFF8FB",
    "panel": "#FFFFFF",
    "teks": "#1F1418",
    "redup": "#6B5761",
    "aksen": "#C2185B",
    "garis": "#EBD7E1",
    "batas": "#9E7F8E",
    "teori": "#9C8993",
}

KEDUANYA = "Keduanya (Perbandingan)"
LABEL_SKENARIO = {
    "average": "Average Case",
    "best": "Best Case",
    "worst": "Worst Case",
}
PILIHAN_SKENARIO = {
    "average": "Average Case",
    "best": "Best Case",
    "worst": "Worst Case",
}
OPSI_N = [1, 10, 20, 50, 100, 500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000]
ULANG = 10000
AMBANG_SAMA = 0.05


def ribuan(x):
    return f"{x:,.0f}".replace(",", ".")


def desimal(x, digit=1):
    return f"{x:,.{digit}f}".replace(",", "_").replace(".", ",").replace("_", ".")


st.set_page_config(page_title="Analisis Kompleksitas Binary Search", layout="wide")
st.html(
    f"""<style>
button:focus-visible, [role="tab"]:focus-visible, [data-tag]:focus-visible {{
  outline: 2px solid {WARNA["teks"]} !important;
  outline-offset: 2px;
}}
</style>"""
)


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
        fig.add_scatter(
            x=df_hasil["n"],
            y=df_hasil[kolom],
            name=nama,
            mode="lines+markers",
            line=dict(color=warna, width=3),
            marker=dict(size=8),
        )

    acuan = df_hasil[garis[0][1]]
    if skenario == "best":
        teori_y = [acuan.mean()] * len(df_hasil)
        teori_nama = f"Teori Ω(1) (fit {garis[0][0]})"
    else:
        log_n = df_hasil["n"].map(lambda n: math.log2(n + 1))
        c = (acuan * log_n).sum() / (log_n ** 2).sum()
        teori_y = c * log_n
        teori_nama = f"Teori c·log₂(n+1) (fit {garis[0][0]})"

    fig.add_scatter(
        x=df_hasil["n"],
        y=teori_y,
        name=teori_nama,
        mode="lines",
        line=dict(color=WARNA["teori"], width=2, dash="dash"),
    )

    judul_grafik = (
        f"Perbandingan Running Time Binary Search ({LABEL_SKENARIO[skenario]})"
        if pilihan_algoritma == KEDUANYA
        else f"Running Time Binary Search {pilihan_algoritma} ({LABEL_SKENARIO[skenario]})"
    )

    fig.update_layout(
        title=dict(text=judul_grafik, x=0, y=0.96, yanchor="top"),
        template="plotly_white",
        paper_bgcolor=WARNA["panel"],
        plot_bgcolor=WARNA["panel"],
        font=dict(color=WARNA["teks"]),
        margin=dict(l=10, r=10, t=75, b=10),
        height=450,
        separators=",.",
        hovermode="x unified",
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title_text=""),
    )
    fig.update_xaxes(
        type="log",
        dtick=1,
        title="Ukuran Input (n), skala logaritmik",
        gridcolor=WARNA["garis"],
    )
    fig.update_yaxes(
        title="Running Time (nanodetik)",
        gridcolor=WARNA["garis"],
        rangemode="tozero",
    )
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
    pilihan_algoritma = st.radio(
        "1. Pilih Algoritma",
        [KEDUANYA, "Iteratif", "Rekursif"],
        index=0,
    )
    opsi_n_valid = [n for n in OPSI_N if n <= N]
    daftar_n = st.multiselect(
        "2. Tentukan Ukuran Input (n)",
        opsi_n_valid,
        format_func=ribuan,
        default=[
            n for n in [1, 10, 20, 100, 1000, 10000, 100000, 1000000] if n <= N
        ],
    )
    skenario = st.selectbox(
        "3. Skenario Pengujian",
        list(PILIHAN_SKENARIO),
        format_func=PILIHAN_SKENARIO.get,
    )
    jalan = st.button("Jalankan Pengujian", type="primary", width="stretch")

st.caption("Tugas Besar Analisis Kompleksitas Algoritma")
st.title("Analisis Perbandingan Algoritma Binary Search: Iteratif vs Rekursif")
st.write("Studi Kasus Pencarian Harga Produk pada Dataset Amazon")

if jalan:
    if not daftar_n:
        st.warning("Pilih minimal satu ukuran input (n) terlebih dahulu.")
    else:
        with st.spinner("Mengukur running time algoritma..."):
            hasil = jalankan_benchmark(
                data_terurut=arr_harga,
                daftar_n=sorted(daftar_n),
                skenario=skenario,
                ulang=ULANG,
            )
        st.session_state["hasil"] = (pd.DataFrame(hasil), pilihan_algoritma, skenario)

if "hasil" not in st.session_state:
    st.write(
        "Belum ada hasil. Atur pengujian di sidebar, lalu klik **Jalankan Pengujian**."
    )
else:
    df_hasil, algo, sk = st.session_state["hasil"]
    label_skenario = LABEL_SKENARIO[sk]
    keduanya = algo == KEDUANYA

    if (pilihan_algoritma, sorted(daftar_n), skenario) != (
        algo,
        df_hasil["n"].tolist(),
        sk,
    ):
        st.info(
            "Pengaturan di sidebar berubah. Klik Jalankan Pengujian untuk memperbarui hasil."
        )

    if keduanya:
        waktu_iter = df_hasil["waktu_iteratif_ns"].replace(0, float("nan"))
        persen = df_hasil["selisih_ns"] / waktu_iter
        df_hasil = df_hasil.assign(
            lebih_cepat=persen.map(
                lambda s: "Data tidak valid"
                if pd.isna(s)
                else (
                    "Hampir sama"
                    if abs(s) < AMBANG_SAMA
                    else ("Iteratif" if s > 0 else "Rekursif")
                )
            )
        )

    st.divider()

    if keduanya:
        menang = df_hasil["lebih_cepat"].value_counts()
        it = int(menang.get("Iteratif", 0))
        rek = int(menang.get("Rekursif", 0))
        sama = int(menang.get("Hampir sama", 0))
        tidak_valid = int(menang.get("Data tidak valid", 0))
        total_n = len(df_hasil)

        if it > rek:
            juara = "Iteratif"
            detail = f"Lebih cepat di {it} dari {total_n} ukuran n"
        elif rek > it:
            juara = "Rekursif"
            detail = f"Lebih cepat di {rek} dari {total_n} ukuran n"
        else:
            juara = "Seimbang"
            if sama == total_n:
                detail = f"Hampir sama di seluruh {total_n} ukuran n"
            elif tidak_valid == total_n:
                detail = "Data waktu tidak mencukupi untuk perbandingan"
            elif it == 0:
                detail = f"Tidak ada yang unggul jelas di {total_n} ukuran n"
            else:
                detail = f"Masing-masing lebih cepat di {it} dari {total_n} ukuran n"

        if 0 < sama < total_n:
            detail += f" ({sama} hampir sama)."
        else:
            detail += "."

        rata = persen.mean()
        if pd.isna(rata):
            detail += " Rata-rata selisih persentase tidak dapat dihitung."
        elif abs(rata) < 0.005:
            detail += " Rata-rata waktu keduanya hampir setara."
        elif rata > 0:
            detail += (
                f" Waktu rekursif rata-rata {abs(rata):.0%} lebih lama dibanding iteratif."
            )
        else:
            detail += (
                f" Waktu rekursif rata-rata {abs(rata):.0%} lebih cepat dibanding iteratif."
            )

        warna_juara = WARNA["aksen"] if juara != "Seimbang" else WARNA["teks"]
        with st.columns([3, 2])[0]:
            st.html(
                f'<div style="border:2px solid {WARNA["aksen"]};border-radius:10px;'
                f'padding:16px 20px;background:{WARNA["panel"]}">'
                f'<div style="font-size:14px;color:{WARNA["redup"]}">'
                f"Paling efisien, {label_skenario}</div>"
                f'<div style="font-size:34px;font-weight:700;color:{warna_juara}">'
                f"{juara}</div>"
                f'<div style="font-size:14px;color:{WARNA["redup"]};line-height:1.45">'
                f"{detail} Memori: iteratif O(1), rekursif O(log n).</div></div>"
            )

    st.subheader(
        f"Tabel Perbandingan Running Time: {label_skenario}"
        if keduanya
        else f"Tabel Running Time ({algo}): {label_skenario}"
    )

    if algo == "Iteratif":
        kolom_tampil = ["n", "target", "jumlah_langkah", "waktu_iteratif_ns"]
    elif algo == "Rekursif":
        kolom_tampil = ["n", "target", "langkah_rekursif", "waktu_rekursif_ns"]
    else:
        kolom_tampil = [
            "n",
            "target",
            "jumlah_langkah",
            "waktu_iteratif_ns",
            "waktu_rekursif_ns",
            "selisih_ns",
            "lebih_cepat",
        ]

    nama_kolom_target = "Sampel Target" if sk == "average" else "Target Harga ($)"
    nama_kolom_langkah = "Rata-rata Langkah" if sk == "average" else "Jumlah Langkah"
    nama_kolom = {
        "n": "Ukuran Input (n)",
        "target": nama_kolom_target,
        "jumlah_langkah": nama_kolom_langkah,
        "langkah_rekursif": nama_kolom_langkah,
        "waktu_iteratif_ns": "Running Time Iteratif (ns)",
        "waktu_rekursif_ns": "Running Time Rekursif (ns)",
        "selisih_ns": "Selisih Rekursif - Iteratif (ns)",
        "lebih_cepat": "Lebih Cepat",
    }
    tampil = df_hasil[kolom_tampil].rename(columns=nama_kolom)
    format_kolom = {
        "Ukuran Input (n)": ribuan,
        nama_kolom_target: lambda v: (
            desimal(v, 2)
            if isinstance(v, numbers.Real) and not isinstance(v, bool)
            else str(v).replace(",", ".")
        ),
        nama_kolom_langkah: (lambda v: desimal(v, 2)) if sk == "average" else ribuan,
    }
    for k in tampil.columns:
        if k.endswith("(ns)"):
            format_kolom[k] = lambda v: desimal(v)

    st.dataframe(tampil.style.format(format_kolom), hide_index=True, width="stretch")

    with st.sidebar:
        st.divider()
        st.download_button(
            "Unduh hasil (CSV)",
            df_hasil.to_csv(index=False),
            "running_time.csv",
            "text/csv",
            width="stretch",
        )

    st.subheader("Visualisasi Grafik Running Time")
    st.plotly_chart(buat_grafik(df_hasil, algo, sk), width="stretch")

    if sk == "best":
        st.caption(
            "Catatan: Pada Best Case, target selalu berada di tengah sehingga jumlah langkah tetap 1. "
            "Sumbu-X memakai skala logaritmik dan sumbu-Y dimulai dari nol agar garis tampak datar."
        )
    else:
        st.caption(
            "Catatan: Sumbu-X memakai skala logaritmik agar rentang n=1 hingga n=1.000.000 tetap "
            "terbaca jelas, sehingga pola pertumbuhan O(log n) tampak mendekati garis lurus."
        )

st.subheader("Kompleksitas teoritis")
st.table(
    pd.DataFrame(
        {
            "Aspek": [
                "Waktu, kasus terbaik",
                "Waktu, kasus rata-rata",
                "Waktu, kasus terburuk",
                "Memori tambahan",
            ],
            "Iteratif": ["Ω(1)", "Θ(log n)", "O(log n)", "O(1)"],
            "Rekursif": [
                "Ω(1)",
                "Θ(log n)",
                "O(log n), T(n) = T(n/2) + O(1)",
                "O(log n), tumpukan pemanggilan",
            ],
        }
    ).set_index("Aspek")
)