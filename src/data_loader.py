import os
import pandas as pd


def muat_dan_bersihkan_data(
    path_produk: str = "data/amazon_products.csv",
) -> pd.DataFrame:
    if not os.path.exists(path_produk):
        raise FileNotFoundError(f"File dataset tidak ditemukan di: {path_produk}")

    df = pd.read_csv(path_produk, usecols=["title", "price"])
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["title", "price"])
    df = df[df["price"] > 0].copy().reset_index(drop=True)
    return df


def siapkan_data_terurut(
    df: pd.DataFrame, kolom: str = "price"
) -> tuple[pd.DataFrame, list[float]]:
    if kolom not in df.columns:
        raise ValueError(f"Kolom '{kolom}' tidak ditemukan di dataset.")

    df_urut = df.sort_values(by=kolom, ascending=True, kind="mergesort").reset_index(
        drop=True
    )
    array_nilai = df_urut[kolom].tolist()
    return df_urut, array_nilai


if __name__ == "__main__":
    df_bersih = muat_dan_bersihkan_data()
    print(f"Total data bersih: {len(df_bersih):,} baris")

    _, arr_harga = siapkan_data_terurut(df_bersih, kolom="price")
    print(f"Rentang harga: ${arr_harga[0]:.2f} - ${arr_harga[-1]:.2f}")