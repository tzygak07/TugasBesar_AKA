import os
import pandas as pd


def muat_dan_bersihkan_data(
    path_produk: str = "data/amazon_products.csv",
    path_kategori: str = "data/amazon_categories.csv",
) -> pd.DataFrame:
    if not os.path.exists(path_produk):
        raise FileNotFoundError(f"File dataset tidak ditemukan di: {path_produk}")

    kolom_pakai = ["asin", "title", "stars", "reviews", "price", "category_id"]
    df = pd.read_csv(path_produk, usecols=kolom_pakai)

    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["stars"] = pd.to_numeric(df["stars"], errors="coerce")
    df["reviews"] = pd.to_numeric(df["reviews"], errors="coerce").fillna(0).astype(int)

    df = df.dropna(subset=["title", "price", "stars"])
    df = df[(df["price"] > 0) & (df["stars"] > 0)].copy()

    if os.path.exists(path_kategori):
        df_kat = pd.read_csv(path_kategori)
        mapping_kat = dict(zip(df_kat["id"], df_kat["category_name"]))
        df["category"] = df["category_id"].map(mapping_kat).fillna("Lainnya")
    else:
        df["category"] = "Lainnya"

    df = df.drop(columns=["category_id"]).reset_index(drop=True)
    return df


def siapkan_data_terurut(
    df: pd.DataFrame, kolom: str = "price"
) -> tuple[pd.DataFrame, list[float]]:
    df_urut = df.sort_values(by=kolom, ascending=True, kind="mergesort").reset_index(
        drop=True
    )
    array_nilai = df_urut[kolom].tolist()
    return df_urut, array_nilai


def ambil_detail_produk(df_urut: pd.DataFrame, indeks: int) -> dict | None:
    if indeks < 0 or indeks >= len(df_urut):
        return None

    baris = df_urut.iloc[indeks]
    return {
        "asin": baris["asin"],
        "title": baris["title"],
        "category": baris["category"],
        "price": float(baris["price"]),
        "stars": float(baris["stars"]),
        "reviews": int(baris["reviews"]),
    }


if __name__ == "__main__":
    df_bersih = muat_dan_bersihkan_data()
    print(f"Total data bersih: {len(df_bersih):,} baris")

    df_harga, arr_harga = siapkan_data_terurut(df_bersih, kolom="price")
    print(f"Rentang harga: ${arr_harga[0]:.2f} - ${arr_harga[-1]:.2f}")
    print("Contoh produk pertama:", ambil_detail_produk(df_harga, 0))