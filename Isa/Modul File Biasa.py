# Data tarif per golongan listrik
# Format: batas blok 1, batas blok 2, tarif per blok (1, 2, 3), biaya beban, ppj, denda
DATA_GOLONGAN = {
    "R-1/900VA": {
        "batas_1": 100,
        "batas_2": 300,
        "tarif_blok": (500, 1000, 1500),
        "biaya_beban": 25000,
        "ppj": 0.10,          # 10%
        "denda": 15000,
    },
    "R-1/1300VA": {
        "batas_1": 100,
        "batas_2": 300,
        "tarif_blok": (1200, 1444.70, 1700),
        "biaya_beban": 35000,
        "ppj": 0.10,          # 10%
        "denda": 25000,
    },
    "R-2/3500VA": {
        "batas_1": 150,
        "batas_2": 400,
        "tarif_blok": (1500, 1750, 2000),
        "biaya_beban": 60000,
        "ppj": 0.12,          # 12%
        "denda": 50000,
    },
}


def pecah_3_blok(kwh, batas_1, batas_2):
    """Memecah pemakaian kWh menjadi 3 blok progresif."""
    if kwh < 0:
        raise ValueError("Pemakaian kWh tidak boleh negatif.")

    blok_1 = min(kwh, batas_1)
    blok_2 = max(0, min(kwh, batas_2) - batas_1)
    blok_3 = max(0, kwh - batas_2)

    # Multiple return: mengembalikan 3 nilai blok kWh
    return blok_1, blok_2, blok_3


def hitung_tagihan_listrik(golongan, kwh, terlambat=False):
    """
    Menghitung tagihan listrik dan mengembalikan banyak nilai (multiple return).
    Urutan return: total_tagihan, biaya_kwh, ppj, denda, biaya_beban, rincian
    """
    if golongan not in DATA_GOLONGAN:
        raise KeyError(f"Golongan '{golongan}' tidak tersedia.")

    data = DATA_GOLONGAN[golongan]

    # 1. Pecah pemakaian menjadi 3 blok kWh
    b1, b2, b3 = pecah_3_blok(kwh, data["batas_1"], data["batas_2"])

    # 2. Hitung biaya per blok dan total biaya kWh
    t1, t2, t3 = data["tarif_blok"]
    biaya_b1 = b1 * t1
    biaya_b2 = b2 * t2
    biaya_b3 = b3 * t3
    biaya_kwh = biaya_b1 + biaya_b2 + biaya_b3

    # 3. Hitung PPJ dari (biaya kWh + biaya beban)
    biaya_beban = data["biaya_beban"]
    ppj = (biaya_kwh + biaya_beban) * data["ppj"]

    # 4. Hitung denda dan total tagihan
    denda = data["denda"] if terlambat else 0
    total_tagihan = biaya_kwh + biaya_beban + ppj + denda

    rincian = {
        "golongan": golongan,
        "kwh": kwh,
        "blok_kwh": (b1, b2, b3),
        "biaya_blok": (biaya_b1, biaya_b2, biaya_b3),
        "biaya_kwh": biaya_kwh,
        "biaya_beban": biaya_beban,
        "ppj": ppj,
        "denda": denda,
        "total_tagihan": total_tagihan,
    }

    # 5. Multiple return
    return total_tagihan, biaya_kwh, ppj, denda, biaya_beban, rincian


def cetak_struk(rincian):
    """Menampilkan rincian tagihan secara sederhana."""
    b1, b2, b3 = rincian["blok_kwh"]
    bb1, bb2, bb3 = rincian["biaya_blok"]

    print("=== STRUK TAGIHAN LISTRIK ===")
    print("Golongan      :", rincian["golongan"])
    print("Total kWh     :", rincian["kwh"])
    print(f"  Blok 1      : {b1} kWh (Rp {bb1:,.2f})")
    print(f"  Blok 2      : {b2} kWh (Rp {bb2:,.2f})")
    print(f"  Blok 3      : {b3} kWh (Rp {bb3:,.2f})")
    print(f"Biaya kWh     : Rp {rincian['biaya_kwh']:,.2f}")
    print(f"Biaya Beban   : Rp {rincian['biaya_beban']:,.2f}")
    print(f"PPJ           : Rp {rincian['ppj']:,.2f}")
    print(f"Denda         : Rp {rincian['denda']:,.2f}")
    print(f"Total Tagihan : Rp {rincian['total_tagihan']:,.2f}")


# Bagian ini hanya jalan kalau file dijalankan langsung, tidak saat di-import
if __name__ == "__main__":
    total, biaya_kwh, nilai_ppj, nilai_denda, beban, info = hitung_tagihan_listrik(
        golongan="R-1/1300VA",
        kwh=350,
        terlambat=True,
    )
    cetak_struk(info)
