# Specs — Perbaikan Tab dan Dokumentasi CloudFormation

## Arsitektur
- Jekyll GitHub Pages, satu layout `_layouts/default.html` berisi CSS dan JS inline, isi panduan `README.md`, data detail `assets/svc/<service>.json` (323 file, 2.002 resource), contoh `examples/*.yaml`.
- Indeks pencarian dibangun dari inventaris `<details>` di artikel; markdown di dalam details yang tidak di-parse Kramdown di-parse JS jadi tautan internal.
- Detail resource dirender JS dari JSON per service yang dimuat malas; hash `#resource/<type-encoded>`.

## Spesifikasi tab (inti perbaikan)
1. Tab adalah `<a href="?tab=<id>&v=20261231tab2">`, bukan button tanpa href, supaya kegagalan JS tidak membuat tab mati total.
2. Handler tab mandiri dipasang tepat sesudah header, sebelum artikel besar dan script utama, supaya error script utama tidak membunuh tab.
3. Klik tab: `preventDefault`, tutup detail (`detail-wrap` tidak aktif, isi detail kosong, spy putus, popover tutup, overflow body normal), aktifkan panel tujuan, aria-selected, hapus seleksi teks, scroll 0,0, pushState query tab versi.
4. Muat halaman dengan `?tab=panduan` membuka panel panduan; hash `#resource/...` tetap membuka detail.
5. Marker `tab-v2` di subjudul header membuktikan isi baru termuat, membedakan dari cache lama.
6. Script utama tidak memasang handler klik tab kedua yang bertabrakan.

## Akar masalah yang harus dibuktikan/disingkirkan OpenCode
- Cache HTML GitHub Pages `Cache-Control: max-age=600`: browser Fajar bisa memegang HTML lama sampai 10 menit; URL cache-bust dan marker versi adalah jalan keluar yang terlihat.
- Error JS sebelum handler tab lama terpasang: handler lama ada di script utama sesudah parsing inventaris 2.002 resource; error apa pun di sana membunuh tab. Handler mandiri di header menghilangkan ketergantungan itu.
- Overlay menutupi tab: periksa z-index header 50, onpage 40, term-pop 90/400, to-top 60, panel fullscreen 300; tab harus bisa diklik saat detail terbuka dan sesudah scroll.
- Klik hanya mengganti panel di bawah detail: sudah diperbaiki commit a05985f, tetapi Fajar tetap melaporkan gagal, jadi jangan klaim selesai dari QA lokal saja.

## Verifikasi wajib
1. Unduh HTML publik sesudah deploy, pastikan HTTP 200, marker tab-v2, href tab, handler mandiri ada.
2. Headless Chrome klik mouse asli keempat tab dari detail VPC, S3, Lambda, RDS, IAM terbuka dan scrollY>0: panel benar, detail tertutup, scrollY 0, aria benar, seleksi kosong, overflowX 0, nol pageerror, desktop dan HP 412px.
3. Pencarian `EC2::vpc` tetap 1 resource + 1 service; detail VPC template blok warna dan tooltip write-only tetap ada.
4. Screenshot tab sesudah klik dan detail.
5. Laporkan commit, URL cache-bust, batas jujur vonis browser Fajar belum ada.

## Data dan label
- 323 file service, tepat 2.002 resource, 19.186 properti tingkat atas berlabel.
- Return values dari primaryIdentifier dan readOnlyProperties skema resmi.
- Template contoh: semua properti writable, YAML valid, set properti persis skema.
