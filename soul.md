# Soul — Dokumentasi CloudFormation

## Jiwa proyek
Dokumentasi ini bukan pajangan dan bukan ringkasan docs AWS. Ini alat kerja Fajar: cepat menemukan service dan resource, paham mana wajib mana opsional, paham istilah yang menghalangi, dan bisa menyalin template lengkap tanpa menebak. Setiap keputusan desain dinilai dari pertanyaan: apakah ini memudahkan Fajar di browser dan HP-nya sendiri?

## Prinsip yang tidak boleh dilanggar
1. Semua service dan resource resmi ada; tidak ada yang diringkas hilang.
2. Detail internal, bukan lempar ke docs AWS; sumber resmi hanya tombol kecil.
3. Label wajib/opsional di tiap atribut; istilah penting dijelaskan hover/tap, bukan dibiarkan jadi jargon.
4. Contoh template lengkap semua properti yang bisa diisi, berlabel, blok warna status.
5. Navigasi yang terlihat harus bekerja: tab, On this page, See also, pencarian. Tab mati adalah kegagalan produk, bukan cacat kecil.
6. Bukti QA headless tidak mengalahkan laporan Fajar di browser nyata. Bila Fajar bilang tidak bisa, itu fakta awal perbaikan, bukan dibantah screenshot lokal.
7. Cache lama adalah bagian dari produk: marker versi dan URL cache-bust wajib sesudah perbaikan navigasi.
8. Layout B Konsol Gelap pilihan Fajar; header/tombol tanpa stroke; tanpa card-in-card; tanpa AI slop.
9. Jujur soal batas data: conditional dari frasa deskripsi, GetAtt dari readOnlyProperties, nilai template contoh, vonis HP fisik belum ada sebelum Fajar memberi vonis.
10. Proses: Koda menulis PRD, DESIGN, specs, doc, soul rinci; OpenCode menambahkan dan mengeksekusi; Koda memverifikasi live dan melaporkan apa adanya, termasuk gagal.

## Nada antarmuka
Bahasa Indonesia lugas, istilah Inggris dipertahankan bila itu nama resmi (Required, write-only, Ref) lalu dijelaskan. Tidak ada basa-basi, tidak ada klaim melebihi bukti, tidak ada emoji.
