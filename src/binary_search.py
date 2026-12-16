#logic binary search
# Binary Search versi iteratif & rekursif + pengukuran running time
import random
import time


def binary_search_iteratif(data, target):
    """Cari target di list terurut dengan perulangan. Kembalikan index, atau -1 jika tidak ada."""
    low, high = 0, len(data) - 1
    while low <= high:
        mid = (low + high) // 2
        if data[mid] == target:
            return mid
        if data[mid] < target:
            low = mid + 1      # target di setengah kanan
        else:
            high = mid - 1     # target di setengah kiri
    return -1


def binary_search_rekursif(data, target, low=0, high=None):
    """Cari target di list terurut dengan memanggil diri sendiri. Kembalikan index, atau -1 jika tidak ada."""
    if high is None:
        high = len(data) - 1
    if low > high:             # base case: data habis, target tidak ada
        return -1
    mid = (low + high) // 2
    if data[mid] == target:
        return mid
    if data[mid] < target:
        return binary_search_rekursif(data, target, mid + 1, high)
    return binary_search_rekursif(data, target, low, mid - 1)


def ukur_waktu(fungsi, data, targets):
    """Rata-rata waktu SATU kali pencarian, dalam mikrodetik (µs)."""
    mulai = time.perf_counter()
    for t in targets:
        fungsi(data, t)
    return (time.perf_counter() - mulai) / len(targets) * 1e6


SKENARIO = ["terbaik", "rata-rata", "terburuk"]


def buat_targets(data, skenario, ulang=1000, seed=42):
    """Daftar target pencarian sesuai skenario (diulang karena 1 pencarian terlalu cepat untuk diukur)."""
    rng = random.Random(seed)
    if skenario == "terbaik":     # target tepat di tengah -> ketemu di langkah pertama, O(1)
        return [data[(len(data) - 1) // 2]] * ulang
    if skenario == "terburuk":    # target TIDAK ada -> data dibelah sampai habis, ~log2(n) langkah
        # target acak di celah antara dua harga berbeda, supaya efek cache CPU sama dengan rata-rata
        celah = [(a + b) / 2 for a, b in zip(data, data[1:]) if a != b] or [data[-1] + 1]
        return [rng.choice(celah) for _ in range(ulang)]
    if skenario == "rata-rata":   # target acak yang ada di data
        return [rng.choice(data) for _ in range(ulang)]
    raise ValueError(f"skenario harus salah satu dari {SKENARIO}")


def bandingkan(data, skenario="rata-rata", ulang=1000, seed=42):
    """Jalankan kedua versi dengan target yang sama. Kembalikan (µs iteratif, µs rekursif)."""
    targets = buat_targets(data, skenario, ulang, seed)
    return (
        ukur_waktu(binary_search_iteratif, data, targets),
        ukur_waktu(binary_search_rekursif, data, targets),
    )


if __name__ == "__main__":
    # Cek kebenaran dulu dengan data kecil
    contoh = [1, 3, 5, 7, 9, 11]
    for i, x in enumerate(contoh):
        assert binary_search_iteratif(contoh, x) == i == binary_search_rekursif(contoh, x)
    for x in [0, 4, 12]:
        assert binary_search_iteratif(contoh, x) == -1 == binary_search_rekursif(contoh, x)
    assert binary_search_iteratif([], 5) == -1 == binary_search_rekursif([], 5)
    assert binary_search_iteratif(contoh, buat_targets(contoh, "terbaik", 1)[0]) == (len(contoh) - 1) // 2
    assert binary_search_rekursif(contoh, buat_targets(contoh, "terburuk", 1)[0]) == -1
    print("Tes kebenaran lolos\n")

    # Ukur running time dengan data asli, untuk 3 skenario
    from data_loader import load_clean, get_sorted

    df = load_clean()
    print(f"{'n':>9} {'skenario':>10} {'iteratif (µs)':>15} {'rekursif (µs)':>15}")
    for n in [1, 10, 100, 1000, 10000, 100000, len(df)]:
        harga = get_sorted(df, "price", n=n)["price"].tolist()
        for sk in SKENARIO:
            it, rek = bandingkan(harga, sk)
            print(f"{n:>9,} {sk:>10} {it:>15.3f} {rek:>15.3f}")
        print()

