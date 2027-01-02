# Specs - Dokumentasi CloudFormation v3-atlas

## Arsitektur
- Jekyll GitHub Pages: `_layouts/default.html` (CSS/JS tunggal bersih tanpa tumpukan tema lama), panduan `README.md`, data detail `assets/svc/<service>.json` (323 file, 2.002 resource), indeks properti lazy `assets/search-props.json` (7.821 properti unik dari `tools/build-search-index.py`), contoh `examples/*.yaml`.
- Marker versi terlihat di header: `v3-atlas`. URL cache-bust: `?tab=<id>&v=20270102v3`.

## Spesifikasi tab & navigasi (perbaikan cacat tab HP)
1. Empat tab adalah `<a class="tab-btn" href="?tab=<id>&v=20270102v3" role="tab">` dengan handler mandiri tepat sesudah `<nav class="tab-bar">`.
2. Klik kiri normal menutup detail/overlay/modal/popover, membersihkan seleksi teks, memperbarui `aria-selected`, scroll instan ke `0,0`, dan `history.pushState`. Klik tengah / `Ctrl+click` / `Cmd+click` tetap dibiarkan membuka tab baru.
3. Mendukung `popstate` dan `hashchange` penuh agar tombol Back/Forward HP bekerja konsisten antara detail resource dan tab.
4. Mendukung navigasi keyboard ARIA tablist (`ArrowLeft`, `ArrowRight`, `Home`, `End`).
5. Guard anti ghost-click 350ms pada `#open-cmd` sesudah perpindahan tab mencegah ketukan pasca-scroll membuka Command Palette tanpa sengaja di HP.
6. Saat detail resource terbuka, tidak ada tab atas yang menyala aktif palsu (`aria-selected="false"` pada keempat tab).
7. Layar pendek / HP landscape (`max-height: 540px`): `.tab-bar` otomatis `position: static`.
8. Semua kontrol interaktif HP memenuhi target sentuh >=44px dengan jarak >=8px; semua tombol & header `border-width: 0px`.

## Data & kejujuran
- 323 file service, tepat 2.002 resource type resmi, 7.821 nama properti unik di `assets/search-props.json` (100% dari `assets/svc/*.json`).
- `Fn::GetAtt` ditandai jelas sebagai simpulan dari `readOnlyProperties` skema resmi, bukan daftar resmi lengkap AWS.
- `WAJIB BERSYARAT` ditandai jelas sebagai simpulan dari pola frasa deskripsi skema resmi.
- 6 contoh di `examples/*.yaml` ditandai jelas sudah lolos sintaks YAML & `cfn-lint`, tetapi belum dideploy ke akun AWS sungguhan.
