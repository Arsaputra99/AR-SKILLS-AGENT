
# Aliran Data

Konsep tingkat tinggi. Kontrak JSON rinci belum ditetapkan.

```mermaid
flowchart TD
  IN[data/input] --> S1[01 Trend Research] --> S2[02 Content Strategy] --> S3[03 Research]
  S3 --> S4[04 Story Architecture] --> S5[05 Script Writing] --> S6[06 Hook & Retention]
  S6 --> S7[07 Voice Over]
  S6 --> S8[08 Visual Prompt]
  S7 --> S9[09 Storyboard]
  S8 --> S9
  S9 --> S10[10 Video Editing] --> S11[11 SEO Metadata] --> S12[12 Quality Control]
  S12 -->|lolos dan disetujui| S13[13 Publishing]
  S12 -.->|perlu revisi| S5
  S13 --> OUT[data/output]
```

## Prinsip Aliran
1. Setiap proyek konten memiliki identitas unik yang dibawa di semua tahap.
2. Tiap tahap menyimpan hasilnya sendiri dan tidak menimpa hasil tahap lain.
3. Data divalidasi sebelum dipakai tahap berikutnya.
4. Sumber riset ikut terbawa agar klaim dapat diperiksa.
5. Revisi dari Quality Control dapat diarahkan ke tahap mana pun yang bermasalah; garis putus-putus hanya contoh.
