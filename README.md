# Aplikasi Absen

Aplikasi absensi sederhana berbasis web, satu file (`index.html`), tanpa server.

## Fitur
- **Absen hari ini**: tombol Masuk / Pulang dengan jam otomatis; status Telat jika lewat batas jam masuk.
- **Izin / Sakit / Alpa** dengan keterangan, serta reset absen per orang.
- **Anggota**: tambah/hapus anggota (ID, nama, kelas/divisi, shift).
- **Shift kerja, termasuk lintas hari**: atur shift di Pengaturan (default Pagi 08:00–17:00, Sore 16:00–00:00).
  Karyawan yang masuk sore dan pulang lewat tengah malam tetap bisa absen pulang besoknya; pulang dicatat
  ke tanggal masuk dengan tanda "(+1 hari)". Shift default "Otomatis" memilih shift dari jam absen masuk.
- **Periode gaji 26–25**: setiap periode berjalan dari tanggal 26 sampai tanggal 25 bulan berikutnya
  (dinamai sesuai bulan tanggal 25-nya, mis. 26 Nov–25 Des = periode Desember).
- **Lembur otomatis**: lembur = jam pulang aktual − jam pulang shift karyawan itu. Saldo lembur
  per orang dijumlahkan per periode dan otomatis mulai dari 0 lagi setiap tanggal 26.
- **Rekap**: rekap per periode 26–25 (atau rentang manual) dan per kelas/divisi, persentase kehadiran, total lembur, unduh CSV (bisa dibuka di Excel).
- **Riwayat harian** untuk tanggal mana saja.
- **Pengaturan**: daftar shift (jam masuk & pulang), backup & pulihkan data (JSON), hapus semua data.

## Cara pakai
Buka `index.html` di browser. Data tersimpan di browser perangkat itu (localStorage),
jadi lakukan backup secara berkala lewat tab **Pengaturan**.
