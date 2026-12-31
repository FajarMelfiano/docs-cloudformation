# DESIGN — Dokumentasi CloudFormation Layout B Konsol Gelap

## Arah terpilih
Layout B Konsol Gelap Fokus Kode, dipilih Fajar 31 Des 2026 dari tiga arah brainstorming (A Meja Referensi, B Konsol Gelap, C Buku Panduan Lapang). Preview: https://fajarmelfiano.github.io/docs-cloudformation-layout-preview/

## Token
- Latar `#0b111c`, panel `#0f1726`, panel naik `#1b2740`, aksen oranye `#f59e0b`, teks `#dbe4f0`, redup `#8fa1ba`.
- Header tipis sticky gelap tanpa stroke; tombol tanpa stroke/border, dibedakan warna solid dan kontras.
- Tanpa card-in-card; panel transparan di atas latar, hasil pencarian blok solid `#111c2f`.

## Struktur halaman
1. Header: brand AWS, judul, subjudul jumlah service/resource + marker versi, nav empat tab pill.
2. Detail resource (bila terbuka) di bawah header.
3. Panel tab aktif: Cari Service, Cari Resource, Panduan, Contoh Template.
4. Artikel panduan lengkap.
5. Footer sumber resmi, tombol Ke atas, popover istilah.

## Tab utama
- Empat tab adalah tautan `<a class=tab-btn href=?tab=...&v=...>` agar tetap bekerja bila JS utama gagal; JS mencegah reload dan mengganti panel langsung.
- Tab aktif oranye solid teks gelap; tidak aktif biru gelap teks terang; `user-select:none` agar tidak ada seleksi teks biru seperti screenshot Fajar.
- Klik tab menutup detail, membersihkan hash resource, scroll ke atas, fokus keyboard terlihat.
- HP: tab grid 2x2, semua terlihat tanpa geser.

## Detail resource
- Kiri: judul type, deskripsi, badge, Syntax, Properties, Return values, Examples, See also.
- Kanan desktop sticky: On this page (Syntax, Properties, Return values, Examples, See also) dan panel Template lengkap selalu terlihat.
- HP: On this page sticky horizontal, isi, lalu panel template.
- Properties: kolom Wajib atau Opsional; label WAJIB oranye/merah, OPSIONAL hijau/biru, BERSYARAT kuning-cokelat, read-only abu, create-only cyan, write-only ungu; semua label bisa hover/tap penjelasan.

## Panel template blok warna
- WAJIB pita oranye, OPSIONAL biru-abu, WAJIB BERSYARAT kuning, read-only abu; garis kedua ungu create-only, merah muda write-only; baris bersarang mewarisi warna induk.
- Legenda warna di atas kode, hover/tap penjelasan.
- Syntax highlighting YAML: key biru muda, string hijau, angka ungu, boolean merah muda, komentar abu italic, label status berwarna tegas.
- Nomor baris sticky, font mono 13.5px line-height 1.75, panel lebar 520px desktop.
- Tombol Salin dan Perbesar kecil di header panel; status Tersalin kecil; Perbesar overlay selebar layar, Esc menutup.

## Tooltip istilah
- Hover desktop, tap HP bottom-sheet, klik mengunci, Esc/×/klik luar menutup, fokus keyboard membuka.
- Popover terang di atas tema gelap agar kontras; judul, penjelasan Bahasa Indonesia, contoh.

## Kemungkinan terburuk yang wajib dicek
Viewport HP pendek dan tinggi, desktop kecil dan besar, landscape, font scaling 125–150%, kata type terpanjang, tabel properti sempit, panel template baris panjang, cache lama sesudah deploy, reduced-motion, koneksi lambat memuat JSON service.
