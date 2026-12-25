# Aliran Data

Sumber acuan: `data_contract/schemas/contracts.json`. Diagram ini mengikuti file tersebut.

```mermaid
flowchart TD
  S1[01 trend_research]
  S2[02 content_strategy]
  S3[03 research]
  S4[04 story_architecture]
  S5[05 script_writing]
  S6[06 hook_retention]
  S7[07 voice_over]
  S8[08 visual_prompt]
  S9[09 storyboard]
  S10[10 video_editing]
  S11[11 seo_metadata]
  S12[12 quality_control]
  S13[13 publishing]
  S1 --> S2
  S2 --> S3
  S2 --> S4
  S3 --> S4
  S3 --> S5
  S4 --> S5
  S4 --> S6
  S5 --> S6
  S5 --> S7
  S6 --> S7
  S5 --> S8
  S7 --> S8
  S7 --> S9
  S8 --> S9
  S7 --> S10
  S9 --> S10
  S2 --> S11
  S5 --> S11
  S10 --> S11
  S3 --> S12
  S5 --> S12
  S7 --> S12
  S8 --> S12
  S9 --> S12
  S10 --> S12
  S11 --> S12
  S10 --> S13
  S11 --> S13
  S12 --> S13
```

## Prinsip Aliran
1. Setiap konten memiliki `project_id` dan `content_id` yang dibawa di semua tahap.
2. Tiap tahap menyimpan hasilnya sendiri dan tidak menimpa hasil tahap lain.
3. Data divalidasi sebelum dipakai tahap berikutnya.
4. Sumber riset ikut terbawa agar klaim dapat diperiksa.
5. Publishing butuh Quality Control `approved` dan persetujuan manusia bila diwajibkan.
