# Brainstorming panel Template lengkap

Masalah dari screenshot Fajar: panel sempit, tombol salin oranye raksasa mendominasi,
semua baris YAML sama warna sehingga mata tidak bisa memilah properti mana yang
wajib, opsional, atau bersyarat tanpa membaca komentar satu per satu.

## Tiga arah

1. **Pita warna per blok properti (dipilih).** Setiap baris properti dan baris
   bersarang di bawahnya mendapat latar tint + garis kiri sesuai status:
   WAJIB oranye, OPSIONAL biru-abu, WAJIB BERSYARAT kuning, read-only abu.
   Create-only dan write-only adalah sifat tambahan, jadi ditandai garis kedua
   ungu (create-only) dan merah muda (write-only) agar tidak menimpa warna status.
   Legenda di atas kode memakai warna yang sama dan bisa di-hover/di-tap.
2. Chip label besar di kanan tiap baris. Jelas, tetapi memakan lebar panel dan
   mengulang komentar yang sudah ada.
3. Kelompok terpisah: blok wajib di atas, opsional di bawah. Memilah cepat,
   tetapi memecah urutan template asli dan properti bersarang jadi sulit diikuti.

## Keputusan turunan

- Arah 1, karena warna bekerja sebelum teks dibaca dan urutan YAML tetap utuh.
- Kode seperti editor: nomor baris redup sticky, syntax highlighting
  (key biru muda, string hijau, angka/boolean ungu, komentar abu italic),
  font mono 13,5px line-height 1,75, tanpa wrap paksa; geser menyamping bila perlu.
- Tombol Salin dan Perbesar kecil di header panel; status "Tersalin" kecil,
  bukan tombol raksasa. Perbesar membuka panel selebar layar, Esc menutup.
- Kepala komentar template dipadatkan; penjelasan pindah ke legenda.
