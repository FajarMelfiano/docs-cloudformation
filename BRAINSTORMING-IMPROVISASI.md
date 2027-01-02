# Brainstorming Improvisasi Total — Dokumentasi AWS CloudFormation (Bahasa Indonesia)

Dokumen ini mencatat hasil riset referensi dokumentasi nyata, proses brainstorming terstruktur (divergent thinking, SCAMPER, clustering, convergent thinking), keputusan arah terpilih, serta peta perbaikan untuk setiap item sebelum eksekusi langsung ke production GitHub Pages.

## 1. Klarifikasi Masalah & Audit Kondisi Live (Sebelum Improvisasi)

- **Target utama:** Fajar (siswa RPL belajar AWS CloudFormation untuk LKS dan kerja cloud) serta pembaca Bahasa Indonesia yang butuh referensi cepat di HP maupun desktop.
- **Kondisi live (`tab-v2`, Layout B Konsol Gelap):**
  - Data kuat: 323 namespace service, 2.002 resource type resmi AWS dari skema `cfn-lint` 1.64.0, template lengkap berblok warna, tooltip glosarium hover/tap.
  - **Cacat kritis yang ditemukan dari audit kode & screenshot live:**
    1. **Chrome sticky HP menelan layar:** `header.top` sticky (~238px di HP 412px) ditambah `.onpage` sticky hardcoded `top: 238px` (~115px) memakan **353px** layar portrait dan hampir **100% layar landscape / font scaling 150%**. Saat font 150%, `.onpage` bertabrakan dengan header.
    2. **Target sentuh gagal >=44px di banyak kontrol HP:** tombol huruf A-Z (`32x32px`), tombol legenda template (`~24px`), tombol `Salin`/`Perbesar` (`~30px`), badge istilah (`~22px`), tombol tutup popover (`30x30px`), chip populer (`~34px`), tombol `On this page` (`~34px`).
    3. **Cacat navigasi tab & state:** `popstate` (tombol Back HP/browser) tidak ditangani; saat detail resource terbuka, tab sebelumnya tetap menyala oranye seolah masih aktif; tombol `Ke atas` bulat melayang menutupi baris kode YAML di kanan bawah; `.tpl-status` ("Tersalin") disembunyikan (`display: none`) di layar `<=820px` sehingga salin di HP tanpa umpan balik!
    4. **Visual belum kelas atas / terasa berulang:** dua blok CSS lama (tema terang) dan baru (Layout B) saling timpa; hampir semua komponen memakai `border-radius: 999px` (all-pill); teks deskripsi resmi dari JSON masih menampilkan sintaks markdown mentah (backtick dan `*retain*`); masih terdapat karakter em-dash di UI dan daftar isi; seluruh artikel panduan 5.458 baris terus tampil penuh di bawah tab Cari Service sehingga DOM berat dan orientasi pembaca kacau.
    5. **Penemuan terbatas:** belum bisa mencari berdasarkan nama properti lintas 2.002 resource atau mencari istilah glosarium; keyboard desktop belum mendukung `Ctrl+K` dan navigasi panah hasil (`↑`/`↓`/`Enter`).
    6. **Kejujuran & kedalaman isi:** tab Contoh Template hanya tautan ke file `.yaml` mentah tanpa pratinjau/salin di tempat dan belum menandai secara eksplisit bahwa contoh belum dideploy ke akun AWS sungguhan; beberapa bagian detail resource hanya menampilkan deskripsi Inggris tanpa ringkasan struktur properti Bahasa Indonesia berbasis fakta skema.

## 2. Riset Referensi Dokumentasi Nyata & Keputusan Adopsi

| Referensi Nyata | Pola Kuat yang Diamati | Keputusan Adopsi (Tanpa Kloning) |
|---|---|---|
| **Stripe Docs** | Split dua kolom: narasi/skema di kiri, kode sticky di kanan; status feedback salin langsung di tombol. | **Adopsi & adaptasi:** pertahankan panel template kanan sticky di desktop (evolusi Layout B), perbaiki feedback salin agar bekerja di HP + desktop, tambah tombol mode tampilan (Semua properti vs Wajib & Bersyarat saja). |
| **Cloudflare Docs & Tailwind CSS Docs** | Pencarian cepat terpadu berkategori dengan pintasan keyboard (`Ctrl+K` / `/`), navigasi panah `↑↓ Enter`, palet gelap slate dengan kontras WCAG tinggi tanpa hitam murni `#000`. | **Adopsi & adaptasi:** tambah pencarian lintas Service, Resource, Properti (indeks lazy `assets/search-props.json`), dan Istilah Glosarium; tambah `Ctrl+K` & `/` + panah `↑↓ Enter`. Tidak meniru warna ungu/biru generik mereka; tetap jati diri Konsol Gelap + aksen amber AWS. |
| **HashiCorp Terraform Registry** | Klasifikasi atribut skema yang ketat (Required / Optional / Read-only), filter cepat di tabel argumen panjang, tautan relasi antar-resource. | **Adopsi & adaptasi:** tambah kotak saring properti + filter status (Semua / Wajib / Bersyarat / Opsional / Read-only) di halaman detail resource agar resource besar seperti `AWS::EC2::Instance` cepat dipindai. |
| **MDN Web Docs** | Struktur pembaca panjang (`65–72ch`), glosarium kontekstual, fallback HTML semantik yang tetap terbaca penuh tanpa JS. | **Adopsi & adaptasi:** pastikan `<article id="isi">` tetap utuh di HTML untuk no-JS, sementara saat JS aktif tab Panduan menyajikan navigasi bab + fokus bacaan bersih tanpa membebani tab Cari. |
| **Riset Mobile Sticky & Zoom 150%** | Memisahkan brand header (ikut scroll) dari bar tab sticky tipis; mematikan sticky di layar pendek/landscape (`max-height: 520px`); ukuran tap >=44px dengan jarak >=8px; `min-height` fleksibel tanpa tinggi tetap agar font 150% tidak meluber. | **Adopsi penuh:** ini kunci perbaikan UX HP dan cacat tab HP secara struktural. |

## 3. Divergent Thinking (12 Ide Mentah)

1. Pisahkan brand header (non-sticky, ikut scroll) dari bar navigasi 4 tab sticky sehingga ruang layar HP lega.
2. Matikan `position: sticky` pada layar pendek / HP landscape (`max-height: 520px`) agar konten selalu dapat dibaca utuh.
3. Ganti semua bentuk all-pill `999px` dengan skala radius konsol rekayasa yang tegas (`8px` tombol/tab, `10px` input/panel, `5px` badge status).
4. Buat indeks pencarian properti terpisah (`assets/search-props.json`, lazy-load saat dipakai) agar bisa cari mis. `CidrBlock` atau `ManageMasterUserPassword` lintas 2.002 resource tanpa memperlambat muat awal.
5. Buat modal/bar Command Search (`Ctrl+K` / `/`) yang mencari Service, Resource, Properti, Istilah, dan Bab Panduan sekaligus dengan navigasi keyboard penuh.
6. Saat klik "Lihat resource" pada sebuah service di tab Cari Service, tampilkan daftar resource service itu secara langsung dalam laci/panel pratinjau cepat (inline drawer), tidak memaksa scroll ribuan baris ke bawah.
7. Render deskripsi markdown dari skema AWS menjadi inline code dan emphasis bersih (tanpa backtick/bintang mentah) dan beri ringkasan fakta skema Bahasa Indonesia di bagian atas detail resource.
8. Tambah filter properti di dalam detail resource (ketik nama properti + filter status Wajib/Bersyarat/Opsional/Read-only).
9. Tambah toggle tampilan di panel template: "Semua properti" vs "Wajib & Bersyarat" supaya pengguna bisa menyalin kerangka minimal maupun kerangka lengkap.
10. Tab Contoh Template interaktif: klik contoh langsung memuat YAML dengan syntax highlighting, tombol salin, perintah CLI deploy, poin hemat biaya, dan label jujur "belum dideploy ke AWS".
11. *(Ide berani)* Pisahkan mode tampilan halaman jadi dua "ruang kerja": ruang Referensi (Service/Resource/Detail/Contoh) dan ruang Panduan (artikel panjang 26 bab), memakai `content-visibility: auto` dan pagination ringan agar HP selalu 60fps.
12. Perkaya glosarium hover/tap dari 21 menjadi 34+ istilah CloudFormation inti + tambah sub-tab/pencarian glosarium langsung sehingga istilah bisa dicari meski tidak sedang membuka detail resource.

## 4. SCAMPER pada 3 Ide Kunci

### Ide A: Pemisahan Header & Tab Sticky Adaptif (Ide 1 + 2)
- **Modify:** Di HP portrait, brand ikut scroll dan tab bar sticky 2x2 kompak (~96px, tombol min 44px, gap 8px). Di HP landscape / viewport pendek (`max-height: 540px`), tab bar menjadi `position: static` agar layar baca tidak terpotong.
- **Eliminate:** Hapus double-sticky (`.onpage` sticky di bawah header sticky pada HP) dan hapus `top: 238px` hardcoded. Pada HP, `On this page` cukup menjadi bar horizontal statis di atas konten detail + tombol kembali ke atas yang tidak menghalangi kode.

### Ide B: Pencarian Terpadu Multi-Dimensi + Properti Lazy (Ide 4 + 5 + 12)
- **Combine:** Gabungkan pencarian Resource, Service, Properti (lazy JSON), dan Istilah Glosarium dalam antarmuka yang jelas: kotak cari cepat di tab Cari Service & Cari Resource tetap fokus sesuai tab, PLUS tombol `Cari cepat (Ctrl+K)` di header/bar atas untuk pencarian lintas semua kategori sekaligus.
- **Adapt:** Adaptasi perilaku ARIA combobox/listbox (`↑`, `↓`, `Enter`, `Esc`) di desktop agar tangan tidak perlu pindah ke mouse.

### Ide C: Ruang Kerja Terpisah & Pratinjau Contoh Interaktif (Ide 6 + 10 + 11)
- **Put to other use:** Elemen `<article id="isi">` tetap dirender di HTML statis sebagai jaminan fallback no-JS 100% terbaca; saat JS aktif, CSS class `.js-ready` hanya menampilkan `#isi` ketika tab `Panduan` aktif (atau saat user membuka bagian inventaris), sehingga tab `Cari Service`, `Cari Resource`, dan `Contoh Template` ringan, fokus, dan bebas kekacauan ribuan baris di bawahnya.
- **Substitute:** Ganti kartu link mentah di tab Contoh Template dengan pemilih contoh + viewer YAML ber-highlight + tombol salin + status jujur belum dideploy AWS.

## 5. Clustering Ide

1. **Klaster 1: Ergonomi HP & Keandalan Navigasi** (Ide 1, 2, 11 + SCAMPER A) — memperbaiki cacat tab HP, target sentuh >=44px, font 150%, landscape, `popstate`, dan performa DOM.
2. **Klaster 2: Identitas Visual Konsol Gelap Berkelas** (Ide 3, 7) — membersihkan CSS ganda, menertibkan radius non-pill, nol stroke tombol/header, nol card-in-card, tipografi & markdown rendering bersih, nol em-dash.
3. **Klaster 3: Penemuan Cepat & Keyboard DevEx** (Ide 4, 5, 6, 8, 12 + SCAMPER B) — indeks properti lazy, pencarian istilah, filter properti di detail, pratinjau resource service inline, pintasan `Ctrl+K` / `/`.
4. **Klaster 4: Panel Template & Kejujuran Isi** (Ide 9, 10 + SCAMPER C) — mode Semua vs Wajib di panel template, feedback salin HP/desktop, viewer contoh template dengan tanda jujur belum dideploy, GetAtt/Conditional ditandai simpulan, pendalaman isi panduan Bahasa Indonesia.

## 6. Convergent Thinking: Perbandingan 3 Arah Final

| Kriteria | Arah 1: Konsol Kerja Ergonomis (Evolusi Layout B) | Arah 2: Buku Referensi 3-Kolom Permanen | Arah 3: Command-First Launcher |
|---|---|---|---|
| **Kesesuaian dengan pilihan Melfin (Layout B)** | Sangat tinggi: mempertahankan Konsol Gelap + panel kode kanan + 4 tab utama, menyembuhkan semua cacat HP & visual. | Sedang: mengubah 4 tab menjadi sidebar tree; menyempitkan panel kode di desktop 1280px. | Rendah: menghilangkan eksplorasi visual 4 tab yang sudah dikenal. |
| **UX HP (portrait, landscape, font 150%)** | Terbaik: tab 2x2 langsung tersentuh (>=44px), tanpa hamburger berlapis, tanpa double-sticky. | Lemah: butuh drawer keluar-masuk berkali-kali di HP. | Sedang: bergantung pada mengetik di keyboard HP terus-menerus. |
| **Performa & Fallback No-JS** | Terbaik: no-JS langsung tampil panduan utuh; JS memisahkan tampilan ruang kerja + lazy JSON properti. | Baik, tapi sidebar 323 item selalu berat di DOM. | Lemah untuk no-JS. |
| **Kecepatan Penemuan Desktop** | Sangat tinggi: 4 tab + filter + `Ctrl+K` lintas Resource/Service/Properti/Istilah. | Tinggi untuk browsing, sedang untuk cari properti. | Sangat tinggi untuk power user, buruk untuk pemula. |

## 7. Arah Terpilih & Design Read (Antislop)

- **Arah Terpilih:** **Arah 1 — Konsol Kerja Ergonomis (Evolusi Layout B Konsol Gelap)**, dipadukan dengan pencarian properti/istilah (`Ctrl+K`) dan ruang baca Panduan yang bersih.
- **Design Read (Antislop):**
  > Reading this as: technical developer documentation web app for Indonesian CloudFormation learners and practitioners, in a refined dark-console reference style, dial ENERGY 2 / RHYTHM 2 / MOTION 1.
- **Keputusan Desain Satu Baris (Antislop R-31):**
  - **Warna:** Latar slate dalam `#090e17`, panel `#0f1623`, permukaan interaktif `#182438`, satu aksen utama amber `#f59e0b` (selaras identitas AWS dan Layout B pilihan Melfin) dengan rasio kontras teks >4.5:1 di seluruh komponen.
  - **Tipografi:** Stack sans teknikal (`"IBM Plex Sans", "Segoe UI", system-ui, sans-serif`) dan mono (`"JetBrains Mono", "Cascadia Code", ui-monospace, monospace`) dengan `tabular-nums` untuk angka/baris kode; tanpa Google Fonts eksternal agar cepat & aman offline.
  - **Bentuk & Tanpa Stroke:** Nol `border` pada semua tombol, tab, dan header (hanya pemisahan warna solid & spasi); variasi radius tegas (`8px` tombol/tab, `10px` input/panel, `5px` badge status) agar tidak terjebak gaya all-pill.
  - **Tata Letak:** Brand header ikut scroll, tab bar sticky tipis (statis di landscape/layar pendek), ruang kerja terpisah per tab saat JS aktif (artikel penuh tetap ada di HTML untuk no-JS), detail resource 2 kolom dengan panel template blok warna di kanan desktop.
  - **Gerak (MOTION 1):** Hanya transisi warna/latar cepat 150ms pada hover/active dan fokus yang jelas (`:focus-visible`), hormati penuh `prefers-reduced-motion`; tidak ada animasi masuk berlebihan.
  - **Kejujuran Data:** Semua 323 namespace dan 2.002 resource 100% dari `assets/svc/*.json` (skema `cfn-lint` 1.64.0); indeks pencarian properti dibuat otomatis dari JSON yang sama; contoh ditandai belum dideploy ke AWS; GetAtt & Conditional ditandai simpulan.
