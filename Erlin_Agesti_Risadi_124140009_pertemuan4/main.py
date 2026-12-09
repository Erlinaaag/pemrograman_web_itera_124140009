"""Program utama yang menggunakan modul math_operations."""

import math_operations
from math_operations import (
    celsius_ke_fahrenheit,
    celsius_ke_kelvin,
    keliling_lingkaran,
    luas_lingkaran,
)


def garis(judul):
    """Mencetak judul bagian.

    Parameter:
        judul (str): teks judul.
    """
    print(f"\n=== {judul} ===")


def main():
    """Menguji seluruh fungsi pada modul math_operations."""
    print(f"Konstanta PI = {math_operations.PI}")

    garis("Persegi")
    for sisi in (4, 7.5):
        print(f"Sisi {sisi}: luas = {math_operations.luas_persegi(sisi):.2f}, "
              f"keliling = {math_operations.keliling_persegi(sisi):.2f}")

    garis("Persegi Panjang")
    for p, l in ((5, 3), (10, 2.5)):
        print(f"{p} x {l}: "
              f"luas = {math_operations.luas_persegi_panjang(p, l):.2f}, "
              f"keliling = {math_operations.keliling_persegi_panjang(p, l):.2f}")

    garis("Lingkaran")
    for r in (7, 10.5):
        print(f"Jari-jari {r}: luas = {luas_lingkaran(r):.2f}, "
              f"keliling = {keliling_lingkaran(r):.2f}")

    garis("Konversi Suhu")
    for c in (0, 37, 100):
        print(f"{c} C = {celsius_ke_fahrenheit(c):.2f} F = "
              f"{celsius_ke_kelvin(c):.2f} K")


if __name__ == "__main__":
    main()
