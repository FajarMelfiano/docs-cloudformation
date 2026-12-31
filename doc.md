# Doc — Cara Kerja dan Cara Memakai Dokumentasi CloudFormation

## Untuk pembaca
1. Buka https://fajarmelfiano.github.io/docs-cloudformation/
2. Tab Cari Service: ketik EC2, vpc, EC2::vpc, atau AWS::EC2::VPC.
3. Tab Cari Resource: ketik nama resource atau type lengkap.
4. Klik Detail internal untuk properti, wajib/opsional, return values, contoh template lengkap, resource terkait.
5. Hover atau tap label seperti write-only untuk penjelasan. Write-only artinya nilai bisa diisi saat resource dibuat/diubah tetapi tidak bisa dibaca kembali, biasanya password.
6. Panel template kanan: blok oranye WAJIB, biru-abu OPSIONAL, kuning WAJIB BERSYARAT, ungu create-only, merah muda write-only. Salin atau Perbesar dari header panel.
7. Tab Panduan untuk bab konsep sampai cleanup; Contoh Template untuk YAML hemat siap pakai.
Bila tampilan terasa lama sesudah perbaikan, buka URL versi: https://fajarmelfiano.github.io/docs-cloudformation/?tab=service&v=20261231tab2 dan cek marker tab-v2 di bawah judul.

## Untuk pengembang
- Sumber: repo FajarMelfiano/docs-cloudformation, Jekyll GitHub Pages, layout `_layouts/default.html`, panduan `README.md`, data `assets/svc/*.json`, generator `tools/build-detail-data.py`, contoh `examples/`.
- Dokumen arah: PRD.md, DESIGN.md, specs.md, soul.md, BRAINSTORMING-PANEL-TEMPLATE.md.
- Aturan kerja Fajar: Koda membuat dokumen PRD/DESIGN/specs/doc/soul rinci jelas lengkap; OpenCode menambahkan dan mengeksekusi; Koda memverifikasi hasil live.
- Deploy GitHub Pages langsung sesudah verifikasi; kirim URL live dan screenshot, jangan kirim file HTML.
- Header dan tombol tanpa stroke; jangan card-in-card; jangan klaim selesai dari QA lokal bila Fajar melaporkan gagal di browsernya.

## Troubleshooting
- Tab tidak bereaksi: cek marker tab-v2; bila tidak ada, browser memegang cache lama, buka URL versi di atas atau hard refresh. Bila marker ada tetapi tab gagal, catat tab mana, keadaan halaman (detail terbuka atau tidak), browser dan perangkat, lalu perbaiki handler mandiri di header.
- Pencarian kosong: coba bentuk lain EC2, vpc, EC2::vpc, AWS::EC2::VPC.
- Detail kosong: data JSON service gagal dimuat; cek jaringan dan tombol sumber resmi AWS di detail.
- Template tidak bisa deploy apa adanya: properti opsional boleh dihapus, properti saling eksklusif wajib dipilih salah satu, nilai contoh diganti nilai nyata.
