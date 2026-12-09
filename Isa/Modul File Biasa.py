from dataclasses import dataclass
from typing import Dict, Tuple


__all__ = [
    "AturanGolongan",
    "DATA_GOLONGAN",
    "pecah_blok_kwh",
    "hitung_biaya_blok",
    "hitung_tagihan",
    "tampilkan_ringkasan",
]


@dataclass(frozen=True)
class AturanGolongan:
    """Menyimpan aturan tarif untuk setiap golongan pelanggan listrik."""

    batas_blok_1: float  # Batas atas pemakaian blok 1 (kWh)
    batas_blok_2: float  # Batas atas pemakaian blok 2 (kWh)
    tarif_blok: Tuple[float, float, float]  # Tarif per kWh: (blok 1, blok 2, blok 3)
    biaya_beban: float  # Biaya beban tetap per bulan (Rp)
    tarif_ppj: float  # Persentase PPJ, contoh 0.10 = 10%
    denda_terlambat: float  # Biaya denda jika melewati jatuh tempo (Rp)


DATA_GOLONGAN: Dict[str, AturanGolongan] = {
    "R-1/900VA": AturanGolongan(
        batas_blok_1=100,
        batas_blok_2=300,
        tarif_blok=(500.0, 1000.0, 1500.0),
        biaya_beban=25000.0,
        tarif_ppj=0.10,
        denda_terlambat=15000.0,
    ),
    "R-1/1300VA": AturanGolongan(
        batas_blok_1=100,
        batas_blok_2=300,
        tarif_blok=(1200.0, 1444.70, 1700.0),
        biaya_beban=35000.0,
        tarif_ppj=0.10,
        denda_terlambat=25000.0,
    ),
    "R-2/3500VA": AturanGolongan(
        batas_blok_1=150,
        batas_blok_2=400,
        tarif_blok=(1500.0, 1750.0, 2000.0),
        biaya_beban=60000.0,
        tarif_ppj=0.12,
        denda_terlambat=50000.0,
    ),
}


def pecah_blok_kwh(
    total_kwh: float,
    batas_1: float,
    batas_2: float,
) -> Tuple[float, float, float]:
    """Memecah pemakaian kWh menjadi 3 blok progresif."""
    if total_kwh < 0:
        raise ValueError("Pemakaian kWh tidak boleh bernilai negatif.")
    if batas_2 <= batas_1:
        raise ValueError("Batas blok 2 harus lebih besar dari batas blok 1.")

    blok_1 = min(total_kwh, batas_1)
    blok_2 = max(0.0, min(total_kwh, batas_2) - batas_1)
    blok_3 = max(0.0, total_kwh - batas_2)

    return blok_1, blok_2, blok_3


def hitung_biaya_blok(
    kwh_blok: Tuple[float, float, float],
    tarif_blok: Tuple[float, float, float],
) -> Tuple[float, float, float, float]:
    """Menghitung biaya tiap blok kWh dan total biaya pemakaian kWh."""
    biaya_1 = kwh_blok[0] * tarif_blok[0]
    biaya_2 = kwh_blok[1] * tarif_blok[1]
    biaya_3 = kwh_blok[2] * tarif_blok[2]
    total_biaya_kwh = biaya_1 + biaya_2 + biaya_3

    return biaya_1, biaya_2, biaya_3, total_biaya_kwh


def hitung_tagihan(
    golongan: str,
    total_kwh: float,
    terlambat: bool = False,
) -> Tuple[float, float, float, float, float, Dict]:
    """
    Menghitung total tagihan listrik dan mengembalikan banyak nilai (multiple return).

    Urutan return:
      1. total_tagihan   (float)
      2. total_biaya_kwh (float)
      3. ppj             (float)
      4. denda           (float)
      5. biaya_beban     (float)
      6. rincian         (dict)
    """
    if golongan not in DATA_GOLONGAN:
        daftar_golongan = ", ".join(DATA_GOLONGAN.keys())
        raise KeyError(f"Golongan '{golongan}' tidak ditemukan. Pilih: {daftar_golongan}")

    aturan = DATA_GOLONGAN[golongan]

    # Langkah 1: Pecah pemakaian menjadi 3 blok progresif
    kwh_blok = pecah_blok_kwh(total_kwh, aturan.batas_blok_1, aturan.batas_blok_2)

    # Langkah 2: Hitung biaya per blok dan total biaya kWh
    biaya_1, biaya_2, biaya_3, total_biaya_kwh = hitung_biaya_blok(kwh_blok, aturan.tarif_blok)

    # Langkah 3: Hitung PPJ dari (biaya pemakaian kWh + biaya beban)
    dasar_ppj = total_biaya_kwh + aturan.biaya_beban
    ppj = dasar_ppj * aturan.tarif_ppj

    # Langkah 4: Hitung denda keterlambatan dan total tagihan akhir
    denda = aturan.denda_terlambat if terlambat else 0.0
    total_tagihan = dasar_ppj + ppj + denda

    rincian = {
        "golongan": golongan,
        "total_kwh": total_kwh,
        "kwh_blok": {
            "blok_1": kwh_blok[0],
            "blok_2": kwh_blok[1],
            "blok_3": kwh_blok[2],
        },
        "biaya_blok": {
            "blok_1": biaya_1,
            "blok_2": biaya_2,
            "blok_3": biaya_3,
        },
        "biaya_beban": aturan.biaya_beban,
        "total_biaya_kwh": total_biaya_kwh,
        "tarif_ppj": aturan.tarif_ppj,
        "ppj": ppj,
        "terlambat": terlambat,
        "denda": denda,
        "total_tagihan": total_tagihan,
    }

    return total_tagihan, total_biaya_kwh, ppj, denda, aturan.biaya_beban, rincian


def tampilkan_ringkasan(rincian: Dict) -> None:
    """Menampilkan hasil perhitungan tagihan dengan format yang rapi."""
    print("=" * 46)
    print(f"RINCIAN TAGIHAN LISTRIK ({rincian['golongan']})")
    print("=" * 46)
    print(f"Pemakaian kWh     : {rincian['total_kwh']} kWh")
    print(f"  - Blok 1        : {rincian['kwh_blok']['blok_1']} kWh -> Rp {rincian['biaya_blok']['blok_1']:,.2f}")
    print(f"  - Blok 2        : {rincian['kwh_blok']['blok_2']} kWh -> Rp {rincian['biaya_blok']['blok_2']:,.2f}")
    print(f"  - Blok 3        : {rincian['kwh_blok']['blok_3']} kWh -> Rp {rincian['biaya_blok']['blok_3']:,.2f}")
    print("-" * 46)
    print(f"Biaya Pemakaian   : Rp {rincian['total_biaya_kwh']:,.2f}")
    print(f"Biaya Beban       : Rp {rincian['biaya_beban']:,.2f}")
    print(f"PPJ ({rincian['tarif_ppj'] * 100:.0f}%)        : Rp {rincian['ppj']:,.2f}")
    print(f"Denda Telat       : Rp {rincian['denda']:,.2f}")
    print("-" * 46)
    print(f"TOTAL TAGIHAN     : Rp {rincian['total_tagihan']:,.2f}")
    print("=" * 46)


if __name__ == "__main__":
    total, biaya_kwh, nilai_ppj, nilai_denda, beban, detail = hitung_tagihan(
        golongan="R-1/1300VA",
        total_kwh=350,
        terlambat=True,
    )
    tampilkan_ringkasan(detail)