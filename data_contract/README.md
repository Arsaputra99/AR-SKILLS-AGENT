# AR SKILLS AGENT — ZIP 02: Data Contract (v1.0.1)

Standar data untuk 13 Skill. Hanya pustaka bawaan Python 3.10+, tanpa API berbayar.
Semua isi ada di folder `data_contract/`, jadi tidak menimpa file ZIP 01.

## Isi
- `schemas/common` — Global Data Schema · `project_config` · `error` · `message` (protokol antar-Skill)
- `schemas/<skill>` — bentuk `data` tiap Skill (13 file)
- `schemas/<skill>.input` / `.output` — kontrak masuk/keluar tiap Skill
- `schemas/contracts.json` — urutan dan dependensi
- `ar_data_contract/` — validator Python + aturan antar-data
- `examples/long` (600 dtk, 16:9) dan `examples/short` (60 dtk, 9:16) — **data rekaan**
- `tests/`, `tools/`, `TEST_REPORT.md`

## Alur data
| # | Skill | Menerima output dari (nomor) |
|---|---|---|
| 1 | trend_research | config saja |
| 2 | content_strategy | 1 |
| 3 | research | 2 |
| 4 | story_architecture | 2, 3 |
| 5 | script_writing | 3, 4 |
| 6 | hook_retention | 4, 5 |
| 7 | voice_over | 5, 6 |
| 8 | visual_prompt | 5, 7 |
| 9 | storyboard | 7, 8 |
| 10 | video_editing | 7, 9 |
| 11 | seo_metadata | 2, 5, 10 |
| 12 | quality_control | 3, 5, 7, 8, 9, 10, 11 |
| 13 | publishing | 10, 11, 12 |

## Envelope
`schema_version, project_id, content_id, content_format, skill_name, status, created_at, errors`
ditambah `config` + `payload` (input) atau `data` (output).

| status | data | errors | diteruskan |
|---|---|---|---|
| success | wajib | kosong | ya |
| needs_review | wajib | minimal 1 | tidak |
| failed | null | minimal 1 | tidak |

## Pemakaian
```python
from ar_data_contract import validate_input, validate_output, build_input
validate_output(output, input_envelope)   # ContractError jika tidak valid
nxt = build_input("content_strategy", config,
                  {"trend_research": (output, input_envelope)}, output["content_id"], "long")
```
CLI, dari dalam `data_contract/`:
`python -m ar_data_contract project_config examples/long/project_config.json`
Tes: `python -m unittest`

## Penanganan error
Kode, tingkat (`warning/error/fatal`), dan `retryable` ada di `schemas/error.schema.json`.
Buat dengan `make_error()`. `ContractError.code` berisi `invalid_json`, `schema_validation_failed`,
`cross_reference_failed`, atau `missing_dependency`. Maksimal 3 percobaan per pesan.

## Versi
Perubahan kompatibel (mis. field opsional baru) menaikkan 1.x. Perubahan yang merusak memakai
`urn:arsk:schema:2:` dan `schema_version` 2.0.0. Karena field asing ditolak, semua Skill harus memakai skema yang sama.

## Asumsi (mohon diperiksa)
- Video panjang 16:9; Shorts 9:16, maksimal 60 dtk; toleransi total durasi ±5%.
- Publishing butuh QC `approved` dan persetujuan manusia bila `manual_publish_approval` aktif.
- Contoh memakai `privacy_status: private`.

## Integrasi
- ZIP 01: diselaraskan dengan `config/settings.json`; diperiksa oleh `tests/test_foundation.py` di root.
- ZIP 03: tiap Skill cukup membaca input tervalidasi dan menghasilkan envelope output.
- ZIP 04: memakai `contracts.json`, `build_input`, `message`. Orchestrator tidak dibuat di sini.

## Batasan
Validator hanya mendukung keyword yang dipakai skema ini (keyword lain memunculkan error).
Kontrak memeriksa bentuk dan konsistensi data, bukan kebenaran fakta atau isi file media.
