# Cleaning data Amazon Products Dataset 2023 (Kaggle: asaniczka)
import pandas as pd

KOLOM = ["asin", "title", "price", "stars", "reviews"]  # nama, harga, rating, jumlah ulasan


def load_clean(path="data/amazon_products.csv"):
    """Baca CSV lalu bersihkan: hanya kolom yang dipakai, tanpa data kosong/rusak/duplikat."""
    df = pd.read_csv(path, usecols=KOLOM)

    # Paksa kolom angka jadi numerik; nilai yang tidak valid jadi NaN lalu dibuang
    for kol in ["price", "stars", "reviews"]:
        df[kol] = pd.to_numeric(df[kol], errors="coerce")
    df["title"] = df["title"].str.strip()
    df = df.dropna()

    df = df[
        (df["title"] != "")
        & (df["price"] > 0)              # harga 0 = produk tanpa harga, tidak bisa dicari
        & df["stars"].between(0, 5)
        & (df["reviews"] >= 0)
    ]
    df = df.drop_duplicates(subset="asin")  # asin = ID unik produk Amazon
    df["reviews"] = df["reviews"].astype(int)
    return df.reset_index(drop=True)


def get_sorted(df, key="price", n=None, seed=42):
    """Ambil n produk acak (input size), lalu urutkan berdasarkan key. Syarat wajib binary search."""
    if key not in ("price", "stars"):
        raise ValueError("key harus 'price' atau 'stars'")
    if n is not None:
        df = df.sample(n=min(n, len(df)), random_state=seed)
    return df.sort_values(key, kind="mergesort").reset_index(drop=True)


if __name__ == "__main__":
    import sys

    df = load_clean(sys.argv[1] if len(sys.argv) > 1 else "data/amazon_products.csv")
    assert df.notna().all().all() and (df["price"] > 0).all()
    s = get_sorted(df, "price", n=1000)
    assert s["price"].is_monotonic_increasing
    print(f"{len(df):,} produk setelah cleaning")
    print(s.head())
