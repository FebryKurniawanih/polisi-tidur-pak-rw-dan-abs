# polisi-tidur-pak-rw-dan-abs

Film short vertikal: Pak RW bikin polisi tidur karena bokem kebut-kebutan, lalu penjelasan cara kerja rem ABS.

- `naskah.md`: naskah, catatan produksi, dan fakta bersumber
- `storyboard.md`: storyboard 14 adegan dan daftar aset
- `bokem_3d/bokem1.blend`, `bokem2.blend`: figur 3D dengan rangka tulang (Blender 5.3)
- `bokem_3d/1_berdiri.png`, `2_naik_motor_kaget.png`: gambar pratinjau
- `bokem_3d/buat_bokem.py`, `render.py`: skrip pembuat figur dan render

Membuat ulang figur (Python 3.13):

```
pip install bpy==5.3.1 scikit-image scipy
python bokem_3d/buat_bokem.py 1
python bokem_3d/buat_bokem.py 2
```

## Pratinjau bokem

![Bokem berdiri](bokem_3d/bokem_berdiri.jpg)

![Bokem naik motor, kaget](bokem_3d/bokem_naik_motor.jpg)
