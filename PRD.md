# PRD — Dokumentasi AWS CloudFormation (Bahasa Indonesia)

## 1. Masalah konkret
Fajar belajar dan memakai AWS CloudFormation, tetapi dokumentasi resmi AWS berbahasa Inggris, tersebar per resource, dan klik resource melempar ke docs AWS. Ia butuh satu situs Bahasa Indonesia yang memuat semua service dan resource resmi, bisa dicari per service/resource, detailnya internal, contoh templatenya lengkap, dan navigasinya benar-benar bekerja di browser nyata — bukan hanya lolos QA lokal.

Kegagalan nyata yang melahirkan PRD ini (31 Des 2026):
1. Awalnya tidak ada tab pencarian per service.
2. Klik `AWS::EC2::VPC` melempar ke docs AWS, bukan detail internal.
3. Pencarian `EC2::vpc` di tab Cari Service menghasilkan 0 hasil.
4. Contoh template awalnya hanya kerangka properti wajib, bukan semua properti wajib + opsional.
5. Tidak ada navigasi On this page (Syntax, Properties, Return values, Examples, See also).
6. Label Required/Optional tidak ada di tiap atribut; istilah write-only tidak dijelaskan.
7. Panel template sulit dibaca: sempit, tombol salin raksasa, tanpa pembeda warna status properti.
8. Tab Cari Service/Cari Resource/Panduan/Contoh Template dilaporkan Fajar tetap tidak bisa diklik di browsernya walau QA headless lokal PASS. Ini kegagalan paling serius: bukti QA tidak sama dengan pengalaman pengguna.

## 2. Tujuan utama (bisa dicek)
1. Semua 323 namespace service dan 2.002 resource type resmi AWS ada di situs, dari skema resource provider resmi.
2. Pencarian menerima `EC2`, `vpc`, `EC2::vpc`, `AWS::EC2::VPC` di tab Cari Service maupun Cari Resource.
3. Klik resource membuka detail internal di situs ini; docs AWS hanya tombol kecil sumber resmi.
4. Detail tiap resource: On this page, Syntax, Properties berlabel WAJIB/OPSIONAL/WAJIB BERSYARAT/read-only, Return values (Ref, Fn::GetAtt), Examples template lengkap semua properti yang bisa diisi berlabel, See also internal.
5. Istilah penting (write-only, create-only, read-only, required, optional, conditional, Ref, Fn::GetAtt, DependsOn, DeletionPolicy, UpdateReplacePolicy, Type, Properties, Syntax, Return values, ARN, IAM, Tag, enum, pattern, default) punya penjelasan hover desktop dan tap HP.
6. Empat tab utama bekerja dari keadaan apa pun: halaman awal, detail resource terbuka, sudah scroll jauh, desktop dan HP, termasuk sesudah deploy baru (cache lama tidak boleh membuat tab mati tanpa jalan keluar).
7. Layout B Konsol Gelap pilihan Fajar: tema gelap fokus kode, panel template kanan selalu terlihat di desktop, blok warna per status properti, header dan tombol tanpa stroke/border, tanpa card-in-card.

## 3. Target pengguna
- Utama: Fajar, siswa RPL belajar CloudFormation untuk LKS dan kerja cloud.
- Sekunder: siapa pun berbahasa Indonesia yang butuh referensi CloudFormation cepat.
- Bukan target: pengganti resmi dokumentasi AWS; bila berbeda, dokumentasi resmi AWS yang berlaku.

## 4. Nilai utama
Satu halaman Bahasa Indonesia: cari service/resource apa pun, lihat wajib/opsionalnya, salin template lengkapnya, tanpa dilempar ke docs Inggris.

## 5. Kebutuhan fungsional
| No | Kebutuhan | Perilaku yang bisa diuji |
|---|---|---|
| F1 | Tab Cari Service 323 | Klik dari keadaan apa pun membuka panel pencarian service, detail tertutup, scroll ke atas |
| F2 | Tab Cari Resource 2.002 | Sama, membuka panel pencarian resource |
| F3 | Tab Panduan | Membuka daftar isi bab panduan |
| F4 | Tab Contoh Template | Membuka contoh template hemat |
| F5 | Pencarian fleksibel | `EC2::vpc` menghasilkan tepat AWS::EC2::VPC + service AWS::EC2 |
| F6 | Detail internal | `#resource/AWS%3A%3AEC2%3A%3AVPC` menampilkan detail VPC internal |
| F7 | Label properti | Tiap atribut punya label WAJIB/OPSIONAL/BERSYARAT/read-only |
| F8 | Template lengkap | Semua properti writable tampil berlabel, YAML valid, tombol salin dan perbesar |
| F9 | Tooltip istilah | Hover/tap write-only membuka penjelasan Bahasa Indonesia |
| F10 | Return values | Ref dari primaryIdentifier, GetAtt dari readOnlyProperties skema resmi, dilabeli jujur |
| F11 | See also | Tautan resource terkait internal, bukan lempar AWS |
| F12 | Cache-bust | URL versi baru `?tab=...&v=...` memuat isi terbaru; marker versi terlihat di header |

## 6. Kebutuhan non-fungsional
- Halaman utama tidak memuat data 2.002 resource sekaligus; data per service dimuat malas dari `assets/svc/*.json`.
- OverflowX 0 di desktop dan HP 412px; nol pageerror.
- Font scaling dan viewport HP pendek/tinggi tidak memotong tab.
- Header/tombol tanpa stroke; tab aktif jelas tanpa seleksi teks biru.
- Deploy GitHub Pages; URL live dikirim, bukan file HTML.

## 7. Ruang lingkup dan batasan
- Data properti dari skema resmi cfn-lint; deskripsi properti tetap Inggris dari skema, label dan penjelasan antarmuka Bahasa Indonesia.
- Conditional disimpulkan hanya dari frasa deskripsi resmi, dilabeli apa adanya.
- GetAtt dari readOnlyProperties bukan daftar GetAtt resmi lengkap, dilabeli jujur.
- Contoh template nilai masuk akal; properti saling eksklusif harus dipilih/dihapus sebelum deploy, ditulis di kepala template.
- Tidak deploy ke akun AWS sungguhan dari situs ini.

## 8. Alur pengguna utama
1. Buka situs, tab Cari Service terbuka.
2. Ketik `EC2::vpc`, hasil resource dan service muncul.
3. Klik Detail internal, detail VPC terbuka internal.
4. Baca Properties, hover write-only, lihat panel template blok warna.
5. Salin template atau perbesar.
6. Klik tab Panduan, detail tertutup, panel panduan terbuka, halaman di atas.
Keadaan gagal: pencarian kosong menampilkan saran kata lain; data service gagal dimuat menampilkan pesan dan tombol sumber resmi; JS utama gagal tab tetap bekerja lewat handler mandiri dan href `?tab=`.

## 9. Kriteria selesai tab (perbaikan 31 Des 2026)
- Klik asli (mouse/tap) keempat tab dari detail terbuka: panel benar, detail tertutup, hash bersih atau query tab benar, scrollY 0, aria-selected benar, seleksi teks kosong.
- Diverifikasi pada HTML publik yang diunduh dari GitHub Pages sesudah deploy, bukan hanya file lokal lama.
- Marker versi baru terlihat, URL cache-bust diberikan ke Fajar.
- Vonis akhir tetap browser/HP fisik Fajar; sebelum itu bahasa wajib: belum ada vonis Fajar.
