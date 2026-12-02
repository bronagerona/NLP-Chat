# REKAP PENGUJIAN V2

## Pemulihan arsitektur V3 — Tahap 0: pembekuan dan baseline (2026-12-02)

### Keputusan
- `docs/CHECKLIST_V3.md` menjadi satu-satunya antrean pekerjaan aktif untuk pemulihan arsitektur.
- `docs/CHECKLIST_V2.md` dan rekap V2 tetap dipertahankan sebagai riwayat; item V2 tidak dikerjakan paralel selama pemulihan.
- Implementasi fitur baru dan integrasi Answer Tool ditangguhkan. Tidak ada perubahan kode runtime atau penghapusan komponen pada tahap ini.

### Baseline yang diverifikasi
- Repository: `bronagerona/NLP-Chat`.
- Branch aktif: `main`.
- HEAD pada saat pembekuan: `6da436d15ba1523c0bef577e06f6142ceb3916a5`.
- Commit tersebut menambahkan `docs/CHECKLIST_V3.md`.
- GitHub Actions workflow `NLP-Chat checks`, run `46792559193`, status `completed`, conclusion `success`.
- Branch `main` menunjuk ke commit baseline tersebut sebelum pencatatan status Tahap 0 ini.

### Komponen yang masuk cakupan audit
Komponen yang sudah diketahui dari pekerjaan sebelumnya dan wajib diperiksa terhadap implementasi serta pemanggilan aktual: Parser, Semantic Interpreter, Intent Recognition, Dialog Manager, Answer Tool, Response Generator, Chatbot/orchestrator. Inventarisasi Tahap 1 harus menambahkan modul runtime lain yang ditemukan; daftar ini bukan klaim bahwa seluruh repository sudah diaudit.

### Batas
- Tahap 0 hanya membekukan pekerjaan dan merekam baseline. Tahap ini tidak memutuskan komponen mana yang dipertahankan, digabungkan, atau dihapus.
- Tidak ada komponen yang dinyatakan perlu hanya karena sudah ada.
- Tidak ada perubahan kamus.
- Larangan KB/Retrieval runtime dan sistem dialog template tetap berlaku.

### Status
Tahap 0 dicentang di `docs/CHECKLIST_V3.md` berdasarkan baseline dan CI yang diverifikasi. Tahap berikutnya adalah Tahap 1.1: inventarisasi seluruh modul dan jalur runtime yang benar-benar ada.
