# Arsitektur

Dokumen ini menjelaskan rancangan. Yang sudah ada: fondasi dan Data Contract (`data_contract/`). Skill dan orchestrator belum dibuat.

## Arsitektur Modular
Setiap skill punya satu tanggung jawab, berada di folder sendiri di dalam `skills/`, dan dapat diuji atau diganti tanpa mengubah skill lain.

## Input dan Output JSON
Skill menerima data JSON dan menghasilkan data JSON. Output satu skill menjadi bahan input skill berikutnya. Struktur setiap data akan divalidasi dengan skema di `data_contract/schemas/`.

## Hubungan Antar-skill
Alur utama bersifat berurutan dari Trend Research sampai Publishing. Quality Control dapat mengembalikan hasil ke skill sebelumnya untuk diperbaiki. Skill tidak saling memanggil secara langsung.

## Peran Orchestrator (masa depan)
- Menentukan urutan skill sesuai format (panjang atau Shorts)
- Memvalidasi JSON sebelum diteruskan
- Mencatat status, menangani kegagalan, dan mengulang tahap tertentu
- Meminta persetujuan manusia sebelum publikasi

## Pemisahan Tanggung Jawab

| Lapisan | Lokasi | Isi |
|---|---|---|
| Instruksi AI | `skills/` | Panduan dan aturan kerja AI |
| Kode otomatisasi | `orchestrator/`, `.github/workflows/`, `tests/` | Program yang menjalankan dan memeriksa alur |
| Data produksi | `data/` | Input dan hasil kerja; tidak dikomit |
| Konfigurasi | `config/` | Pengaturan tanpa rahasia |

## Prinsip
- Rahasia (API key, token) tidak pernah disimpan di repository.
- Fakta, sumber, dan data tren tidak boleh dikarang.
- Target biaya API tahap awal RM0.
