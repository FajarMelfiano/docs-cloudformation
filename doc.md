# Doc - Cara Kerja dan Cara Memakai Dokumentasi CloudFormation

## Untuk pembaca
1. Buka https://fajarmelfiano.github.io/docs-cloudformation/ (atau URL cache-bust terbaru `https://fajarmelfiano.github.io/docs-cloudformation/?tab=service&v=20270102v3` dan pastikan marker `v3-atlas` terlihat di bawah judul).
2. **Cari Service (323):** ketik `EC2`, `vpc`, `EC2::vpc`, atau `AWS::EC2::VPC`. Klik **Lihat resource** untuk membuka daftar resource service langsung di tempat.
3. **Cari Resource (2.002), Properti (7.821), & Istilah (34):** pilih mode pencarian di atas kotak cari untuk mencari resource, nama properti lintas seluruh resource (mis. `CidrBlock`, `MasterUserPassword`), atau istilah glosarium (`write-only`, `drift`, `rollback`).
4. **Pencarian cepat keyboard (desktop):** tekan `/` atau `Ctrl+K` (`Cmd+K` di Mac), pilih hasil dengan panah atas/bawah, tekan `Enter` untuk membuka, `Esc` untuk menutup.
5. **Detail resource:** berisi ringkasan fakta skema Bahasa Indonesia, saringan properti, `Syntax`, `Properties`, `Return values` (`Ref` dan simpulan `Fn::GetAtt`), `Examples`, `See also`, serta **Panel Template blok warna** (dengan mode `Semua properti` / `Wajib saja`, tombol `Salin`, dan `Perbesar`).
6. **Panduan (26 bab) & Contoh (6 YAML):** tab Panduan memuat daftar bab + artikel lengkap; tab Contoh memuat pratinjau YAML, salin YAML/perintah CLI, catatan biaya, dan status jujur belum dideploy ke akun AWS sungguhan.

## Untuk pengembang
- Sumber: repo `FajarMelfiano/docs-cloudformation`, Jekyll GitHub Pages, layout `_layouts/default.html`, panduan `README.md`, data `assets/svc/*.json`, indeks properti `assets/search-props.json`, generator `tools/build-detail-data.py` & `tools/build-search-index.py`, contoh `examples/*.yaml`.
- Dokumen arah: `PRD.md`, `DESIGN.md`, `specs.md`, `doc.md`, `soul.md`, `BRAINSTORMING-PANEL-TEMPLATE.md`, `BRAINSTORMING-IMPROVISASI.md`.
- Regenerasi indeks properti sesudah pembaruan `assets/svc/*.json`:
  ```bash
  python3 tools/build-search-index.py
  ```

## Troubleshooting
- Tampilan terasa lama sesudah update: cek marker `v3-atlas` di bawah judul; bila belum muncul, buka URL cache-bust `?tab=service&v=20270102v3` atau muat ulang paksa.
- Mode tanpa JavaScript: halaman otomatis menyembunyikan kontrol JS dan menampilkan seluruh 26 bab panduan beserta inventaris 323 service dengan banner `<noscript>`.
- Template contoh tidak bisa langsung deploy apa adanya: isi parameter tanpa default, pilih salah satu bila ada properti saling eksklusif, cek Region tujuan, dan jalankan change set dulu.
