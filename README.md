# polisi-tidur-pak-rw-dan-abs

Film short vertikal: Pak RW bikin polisi tidur karena bokem kebut-kebutan, lalu penjelasan cara kerja rem ABS.

- `naskah.md`: naskah, catatan produksi, dan fakta bersumber
- `storyboard.md`: storyboard 14 adegan dan daftar aset
- `keputusan.md`: keputusan, aturan produksi, kekurangan aset, dan langkah berikutnya
- `bokem_3d/bokem1.blend`, `bokem2.blend`: figur 3D dengan rangka tulang (Blender 5.3)
- `bokem_3d/1_berdiri.png`, `2_naik_motor_kaget.png`: gambar pratinjau
- `bokem_3d/buat_bokem.py`, `render.py`: skrip pembuat figur dan render

Membuat ulang figur (Python 3.13):

```
pip install bpy==5.3.1 scikit-image scipy
python bokem_3d/buat_bokem.py 1
python bokem_3d/buat_bokem.py 2
```

## Pratinjau jalan kampung dan roda ABS

Dibuat oleh `buat_jalan.py`, `buat_abs.py`, dan `buat_kecil.py` di folder `aset_3d`.

![Jalan kampung](aset_3d/pratinjau_jalan.jpg)

![Roda ABS](aset_3d/pratinjau_abs.jpg)

![Ayam, layangan, kerikil](aset_3d/pratinjau_kecil.jpg)

## Pratinjau bokem

![Bokem berdiri](bokem_3d/bokem_berdiri.jpg)

![Bokem naik motor, kaget](bokem_3d/bokem_naik_motor.jpg)
