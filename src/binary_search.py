#logic binary search
import random
import time
from typing import Callable


def binary_search_iteratif(arr: list[float], target: float) -> tuple[int, int]:
    low = 0
    high = len(arr) - 1
    langkah = 0

    while low <= high:
        langkah += 1
        mid = (low + high) // 2

        if arr[mid] == target:
            return mid, langkah
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1, langkah


def binary_search_rekursif(
    arr: list[float],
    target: float,
    low: int,
    high: int,
    langkah: int = 0,
) -> tuple[int, int]:
    if low > high:
        return -1, langkah

    langkah += 1
    mid = (low + high) // 2

    if arr[mid] == target:
        return mid, langkah
    elif arr[mid] < target:
        return binary_search_rekursif(arr, target, mid + 1, high, langkah)
    else:
        return binary_search_rekursif(arr, target, low, mid - 1, langkah)


def ukur_waktu(fungsi: Callable, ulang: int = 10000) -> float:
    mulai = time.perf_counter_ns()
    for _ in range(ulang):
        fungsi()
    selesai = time.perf_counter_ns()

    return (selesai - mulai) / ulang


def ambil_target_skenario(arr: list[float], skenario: str) -> float:
    if not arr:
        return -1.0

    if skenario == "best":
        mid = (0 + len(arr) - 1) // 2
        return arr[mid]
    elif skenario == "average":
        return random.choice(arr)
    else:
        return arr[-1] + 100.0


def jalankan_benchmark(
    data_terurut: list[float],
    daftar_n: list[int],
    skenario: str = "average",
    ulang: int = 10000,
    target_manual: float | None = None,
) -> list[dict]:
    hasil_benchmark = []
    panjang_maks = len(data_terurut)

    for n in daftar_n:
        if n > panjang_maks or n <= 0:
            continue

        sub_arr = data_terurut[:n]

        if target_manual is not None:
            target = target_manual
        else:
            target = ambil_target_skenario(sub_arr, skenario)

        idx_iter, langkah_iter = binary_search_iteratif(sub_arr, target)
        idx_rek, langkah_rek = binary_search_rekursif(
            sub_arr, target, 0, len(sub_arr) - 1
        )

        waktu_iter_ns = ukur_waktu(
            lambda: binary_search_iteratif(sub_arr, target),
            ulang=ulang,
        )
        waktu_rek_ns = ukur_waktu(
            lambda: binary_search_rekursif(sub_arr, target, 0, len(sub_arr) - 1),
            ulang=ulang,
        )

        selisih_ns = waktu_rek_ns - waktu_iter_ns

        hasil_benchmark.append(
            {
                "n": n,
                "target": target,
                "indeks": idx_iter,
                "ditemukan": idx_iter != -1,
                "waktu_iteratif_ns": round(waktu_iter_ns, 2),
                "waktu_rekursif_ns": round(waktu_rek_ns, 2),
                "jumlah_langkah": langkah_iter,
                "langkah_rekursif": langkah_rek,
                "selisih_ns": round(selisih_ns, 2),
            }
        )

    return hasil_benchmark


if __name__ == "__main__":
    contoh_data = [float(i * 2) for i in range(1, 1000001)]
    hasil = jalankan_benchmark(
        contoh_data,
        daftar_n=[10, 1000, 1000000],
        skenario="worst",
        ulang=5000,
    )
    for baris in hasil:
        print(baris)
