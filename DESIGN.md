# DESIGN - Dokumentasi CloudFormation Layout B Konsol Gelap (Evolusi v3-atlas)

## Arah terpilih
Evolusi Layout B Konsol Gelap Fokus Kode (**v3-atlas**, hasil brainstorming 2 Jan 2027 di `BRAINSTORMING-IMPROVISASI.md`): mempertahankan identitas Konsol Gelap dan panel template kanan blok warna pilihan Melfin, sambil memperbaiki tuntas UX HP, hierarki visual, pencarian lintas properti/istilah, dan kejujuran data.

## Token
- Latar utama `#090e17`, permukaan konten `#0f1623`, permukaan interaktif `#162033`, elevasi/hover `#1f2e47`, panel kode `#060a12` / `#040810`.
- Aksen tunggal utama amber `#f59e0b` (hover `#fbbf24`, teks di atas aksen `#0b111c`, kontras 8.80:1).
- Teks utama `#e5ecf4` (16.23:1), teks sekunder `#9db0c9` (8.18:1), label redup `#7a8fa8` (4.91-5.45:1) - seluruh pasangan lolos WCAG AA >=4.5:1.
- Header, tab bar, dan semua tombol **tanpa stroke/border** (`border: 0`), dibedakan lewat warna solid, spasi, dan kontras; fokus keyboard memakai `:focus-visible`.
- Tanpa card-in-card, tanpa neon, tanpa glassmorphism berlapis, tanpa all-pill (`8px` tombol/tab/input, `10-12px` blok/panel, `5px` badge status).

## Struktur halaman & UX HP penentu
1. **Header brand (`.site-head`, ikut scroll / tidak sticky):** brand AWS, judul, subjudul `323 service / 2.002 resource resmi` + marker `v3-atlas`, dan tombol `Cari cepat (Ctrl K)`. Karena ikut scroll, layar HP tidak lagi termakan 238px header.
2. **Tab bar (`.tab-bar`, sticky tipis di desktop & HP portrait):** empat tautan `<a class="tab-btn" href="?tab=...&v=20270102v3" role="tab">`. Di HP grid 2x2 tinggi ~114px, target sentuh >=44px dengan jarak 8px, `user-select: none`, `touch-action: manipulation`, dan `position: static` otomatis pada layar pendek/landscape (`max-height: 540px`).
3. **Ruang kerja per tab (saat JS aktif):**
   - `Cari Service (323)`: pencarian fleksibel (`EC2`, `vpc`, `EC2::vpc`), chip populer, huruf A-Z, pagination ringan, dan laci pratinjau resource inline.
   - `Cari Resource (2.002)`: 3 mode terpadu (**Resource 2.002**, **Properti 7.821** lazy-load `assets/search-props.json`, **Istilah 34** glosarium).
   - `Panduan (26)`: daftar isi bab + artikel panduan lengkap (`#isi`).
   - `Contoh (6)`: pemilih + viewer YAML syntax-highlighted, salin YAML & perintah CLI, dengan banner jujur belum dideploy ke akun AWS sungguhan.
4. **Command Palette (`Ctrl+K` / `/`):** pencarian cepat lintas Resource, Service, Properti, Istilah, dan Bab Panduan dengan navigasi keyboard `↑` `↓` `Enter` `Esc`.
5. **Fallback No-JS:** saat JavaScript nonaktif, kontrol JS disembunyikan dan seluruh 26 bab panduan + inventaris 323 service langsung terbaca penuh disertai banner `<noscript>`.

## Detail resource & panel template blok warna
- Breadcrumb (`← Kembali`, jalur service/resource, tombol kecil `Sumber resmi AWS`), deskripsi resmi AWS dengan rendering markdown inline bersih, dan strip ringkasan fakta skema Bahasa Indonesia (jumlah wajib/bersyarat/opsional/read-only, create-only, write-only, Ref, simpulan GetAtt).
- Saring properti di dalam halaman detail (input teks + tombol filter status).
- Kanan desktop sticky: `On this page` dan panel `Template lengkap` blok warna status (WAJIB oranye, OPSIONAL biru-abu, BERSYARAT kuning, read-only abu, garis kedua create-only ungu & write-only merah muda) + toggle `Wajib saja`, tombol `Salin` (feedback `"Tersalin"` bekerja di HP & desktop), dan `Perbesar` fullscreen (`Esc` menutup).
- Di HP: `On this page` horizontal inline (bukan double-sticky), tabel properti berubah jadi baris tumpuk berlabel, panel template di bawah dengan target sentuh >=44px.

## Tooltip glosarium
- 34 istilah CloudFormation inti Bahasa Indonesia + contoh. Hover desktop, bottom-sheet tap HP dengan tombol tutup 44x44px dan `overscroll-behavior: contain`, `Esc` menutup.
