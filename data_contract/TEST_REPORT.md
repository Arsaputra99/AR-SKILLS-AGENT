# Test Report — ZIP 02 (2026-12-24, riwayat v1.0.0)

Hasil perbaikan v1.0.1 divalidasi oleh workflow `extract-repair-01-02.yml`.

Dokumen valid diuji: 83. Variasi data rusak yang harus ditolak: 346.

## python -m unittest -v
```
test_message_and_failed_output (tests.test_contracts.Examples.test_message_and_failed_output) ... ok
test_positive_schema (tests.test_contracts.Examples.test_positive_schema) ... ok
test_production_data_and_compatibility (tests.test_contracts.Examples.test_production_data_and_compatibility) ... ok
test_cross_reference_rules (tests.test_contracts.Rejection.test_cross_reference_rules) ... ok
test_failed_dependency_blocks_next_skill (tests.test_contracts.Rejection.test_failed_dependency_blocks_next_skill) ... ok
test_message_to_wrong_skill (tests.test_contracts.Rejection.test_message_to_wrong_skill) ... ok
test_mutations_rejected (tests.test_contracts.Rejection.test_mutations_rejected) ... ok
test_short_over_limit_rejected (tests.test_contracts.Rejection.test_short_over_limit_rejected) ... ok
test_all_json_parses (tests.test_contracts.SyntaxAndSchema.test_all_json_parses) ... ok
test_bad_syntax_rejected (tests.test_contracts.SyntaxAndSchema.test_bad_syntax_rejected) ... ok
test_schema_declarations_and_refs (tests.test_contracts.SyntaxAndSchema.test_schema_declarations_and_refs) ... ok
test_thirteen_skills_have_contracts (tests.test_contracts.SyntaxAndSchema.test_thirteen_skills_have_contracts) ... ok

----------------------------------------------------------------------
Ran 12 tests in 0.114s

OK
```
## Pembanding Ajv 6.15.0
```
schemas compiled: 43; documents compared: 429; mismatches: 0
```
## Cakupan
Sintaks JSON, referensi skema, field wajib, tipe, penolakan data tidak valid, kompatibilitas 13 Skill
(long dan short), aturan antar-data, dan contoh produksi.

## Belum diuji
- Meta-schema Draft 2020-12 resmi dan pustaka `jsonschema` (tidak tersedia, tanpa internet).
  Ajv 6 adalah mesin draft-07.
- Integrasi dengan ZIP 01 (file tidak tersedia).
