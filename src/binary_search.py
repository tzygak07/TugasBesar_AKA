import random
import statistics
import time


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


def ambil_target_skenario(arr: list[float], skenario: str) -> float:
    if not arr:
        return -1.0

    if skenario == "best":
        mid = (len(arr) - 1) // 2
        return arr[mid]
    if skenario == "average":
        return random.choice(arr)
    if skenario == "worst":
        return arr[-1] + 100.0

    raise ValueError(f"Skenario tidak dikenali: {skenario}")


def ukur_eksekusi(
    sub_arr: list[float],
    daftar_target: list[float],
    mode: str,
    trial: int = 5,
) -> tuple[float, float]:
    if trial <= 0:
        raise ValueError("Nilai trial harus lebih dari 0.")

    high = len(sub_arr) - 1
    jumlah = len(daftar_target)
    sampel_warmup = daftar_target[: min(100, jumlah)]
    daftar_waktu = []
    total_langkah = 0

    if mode == "iteratif":
        for t in sampel_warmup:
            binary_search_iteratif(sub_arr, t)
        for ke in range(trial):
            mulai = time.perf_counter_ns()
            for t in daftar_target:
                _, langkah = binary_search_iteratif(sub_arr, t)
                if ke == 0:
                    total_langkah += langkah
            selesai = time.perf_counter_ns()
            daftar_waktu.append((selesai - mulai) / jumlah)
    elif mode == "rekursif":
        for t in sampel_warmup:
            binary_search_rekursif(sub_arr, t, 0, high)
        for ke in range(trial):
            mulai = time.perf_counter_ns()
            for t in daftar_target:
                _, langkah = binary_search_rekursif(sub_arr, t, 0, high)
                if ke == 0:
                    total_langkah += langkah
            selesai = time.perf_counter_ns()
            daftar_waktu.append((selesai - mulai) / jumlah)
    else:
        raise ValueError(f"Mode tidak dikenali: {mode}")

    return statistics.median(daftar_waktu), total_langkah / jumlah


def jalankan_benchmark(
    data_terurut: list[float],
    daftar_n: list[int],
    skenario: str = "average",
    ulang: int = 10000,
    target_manual: float | None = None,
    seed: int | None = 42,
    trial: int = 5,
) -> list[dict]:
    if ulang <= 0:
        raise ValueError("Nilai ulang harus lebih dari 0.")
    if trial <= 0:
        raise ValueError("Nilai trial harus lebih dari 0.")

    rng = random.Random(seed)
    hasil_benchmark = []
    panjang_maks = len(data_terurut)

    for n in daftar_n:
        if n > panjang_maks or n <= 0:
            continue

        sub_arr = data_terurut[:n]

        if target_manual is not None:
            daftar_target = [target_manual] * ulang
            label_target: float | str = round(target_manual, 2)
            idx_iter, _ = binary_search_iteratif(sub_arr, target_manual)
            ditemukan = idx_iter != -1
        elif skenario == "average":
            daftar_target = [rng.choice(sub_arr) for _ in range(ulang)]
            label_target = f"Acak ({ulang:,} sampel)"
            idx_iter = None
            ditemukan = True
        else:
            target = ambil_target_skenario(sub_arr, skenario)
            daftar_target = [target] * ulang
            label_target = round(target, 2)
            idx_iter, _ = binary_search_iteratif(sub_arr, target)
            ditemukan = idx_iter != -1

        waktu_iter_ns, langkah_iter = ukur_eksekusi(
            sub_arr, daftar_target, "iteratif", trial=trial
        )
        waktu_rek_ns, langkah_rek = ukur_eksekusi(
            sub_arr, daftar_target, "rekursif", trial=trial
        )
        selisih_ns = waktu_rek_ns - waktu_iter_ns

        if target_manual is None and skenario == "average":
            jml_langkah_iter: float | int = round(langkah_iter, 2)
            jml_langkah_rek: float | int = round(langkah_rek, 2)
        else:
            jml_langkah_iter = int(round(langkah_iter))
            jml_langkah_rek = int(round(langkah_rek))

        hasil_benchmark.append(
            {
                "n": n,
                "target": label_target,
                "indeks": idx_iter,
                "ditemukan": ditemukan,
                "waktu_iteratif_ns": round(waktu_iter_ns, 2),
                "waktu_rekursif_ns": round(waktu_rek_ns, 2),
                "jumlah_langkah": jml_langkah_iter,
                "langkah_rekursif": jml_langkah_rek,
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