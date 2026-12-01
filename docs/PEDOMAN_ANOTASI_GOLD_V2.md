# Pedoman Anotasi Gold v2 — versi 2.3

## Status dan tujuan

Pedoman operasional untuk meninjau dataset tests/data/anotasi_gold_v2.json. Dataset tetap **draf, belum gold final**. Pedoman ini menjaga anotasi konsisten dan dapat ditelusuri; bukan spesifikasi runtime baru dan bukan klaim bahwa seluruh frame telah diverifikasi terhadap keluaran sistem.

Acuan normatif: docs/SPESIFIKASI_FRAME_DAN_LEKSIKAL_V2.md. Protokol penilaian: docs/PROTOKOL_EVALUASI_KUALITAS_V2.md. Korpus sumber: tests/data/percakapan_bebas.json.

## 1. Prinsip wajib

1. Anotasi menggambarkan bukti teks dan riwayat sesi, bukan tebakan tentang maksud tersembunyi.
2. Fungsi sintaksis, peran semantik, dan referensi wacana adalah tiga dimensi berbeda.
3. Target frame v2 tidak boleh disamakan dengan keluaran Parser/Semantic Interpreter v1.
4. Jangan menambahkan fakta dunia, objek, pelaku, alasan, waktu, atau lokasi yang tidak didukung teks/konteks.
5. Jika bukti tidak cukup, gunakan status tidak ditentukan/ambigu/unavailable sesuai kasus; jangan memaksa label.
6. Kriteria respons menjelaskan makna yang harus dipertahankan dan hal yang dilarang, bukan kalimat balasan yang harus disalin.
7. Setiap perubahan harus dapat ditelusuri ke session ID, turn ID, teks, riwayat, alasan editorial, dan Git history.

## 2. Identitas dan sumber record

Setiap record wajib memiliki ID unik dan stabil; session_id yang cocok persis dengan ID sesi sumber; turn_id berbasis 1 sesuai posisi giliran; text identik dengan sumber; history berisi semua teks sebelum giliran target dalam sesi yang sama, berurutan; parser_observation yang memisahkan label sumber dari bukti runtime; serta target_frame_v2, context_target_v2, dan response_criteria yang terpisah.

Satu pasangan session/turn hanya boleh memiliki satu record. Teks sama di dua sesi berbeda tetap dua record karena konteksnya berbeda. Jangan mengurutkan riwayat berdasarkan kemiripan isi; gunakan urutan sumber.

## 3. Parser observation dan status bukti

- Status dari korpus sumber (cocok, sebagian, tidak_cocok) boleh dicatat sebagai label sumber.
- verified_by_parser_test: true hanya boleh dipakai jika tes benar-benar menjalankan Parser pada teks record dan membandingkan klaim yang dinyatakan.
- Jika hanya label korpus yang tersedia, pattern dan functions harus null dan penjelasan harus menyebut bahwa struktur belum diverifikasi.
- Jangan mengubah status Parser menjadi bukti bahwa seluruh struktur klausa/konstituen sudah benar.
- target_frame_v2.parse_status mengikuti pemetaan kontrak: cocok→complete, sebagian→partial, tidak_cocok→unavailable. Pemetaan ini adalah target anotasi, bukan pengganti tes Parser.
- Provenance frame harus jujur tentang kontrak sumber, status, fungsi, pola, span, dan batas yang tersedia.

## 4. Aturan frame dan sintaksis

- Sumber target adalah spesifikasi frame v2. Pertahankan daftar klausa, predikat, argumen, adjung, relasi, unknown token, uncertainty, dan provenance sesuai struktur.
- Setiap klausa memiliki ID unik lokal; setiap relasi hanya menunjuk ID klausa yang ada.
- Fungsi sintaksis ditulis sesuai bukti Parser atau analisis yang secara eksplisit ditandai sebagai target belum terverifikasi.
- Predikat memiliki fungsi sintaksis P pada catatan sintaksis jika fungsi itu memang menjadi bagian anotasi sintaksis. P bukan semantic role.
- Jangan membuat klausa atau unsur sintaksis pada kasus unavailable/partial bila Parser tidak mengeluarkannya dan bukti target tidak cukup.
- Pada kalimat majemuk, anotasi setiap klausa dan edge relasinya. Jangan meratakan predikat atau memindahkan negasi antar-klausa.
- Penanda negasi dipisahkan dari lema predikat; polarity dan scope hanya diisi sejauh bukti mendukung.
- Kata tanya dicatat sebagai target pertanyaan dan unsur klausa hanya bila fungsi/struktur didukung; jangan mengarang jawaban.

## 5. Aturan semantic role dan lexical sense

- Semua semantic role tetap null dengan status undetermined sampai ada bukti yang memenuhi spesifikasi (sense verified, konstruksi, frasa, dan konteks).
- Jangan menyimpulkan agent dari S, patient/theme dari O, location/time dari K, atau role lain hanya dari fungsi sintaksis/POS/preposisi.
- Jika ada beberapa kandidat yang sama-sama didukung, gunakan status ambiguous dan catat kandidat; jangan memilih satu.
- Predicate sense tetap undetermined selama tidak ada sense verified yang cocok. Sense tidak boleh diciptakan dari intuisi anotator.
- assigned hanya untuk satu role yang didukung bukti dan konsisten dengan taksonomi final.

## 6. Aturan referensi dan konteks wacana

Nilai referensi pada mention:
- explicit: mention dinyatakan langsung pada giliran ini; entity_id harus null.
- resolved: anafora memiliki satu antecedent yang didukung; entity_id wajib menunjuk entitas pada context_target_v2.entities.
- ambiguous: lebih dari satu antecedent layak; entity_id null dan kandidat dipertahankan.
- unresolved: tidak ada antecedent yang cukup didukung; entity_id null.

Nilai context_target_v2.reference_expectation:
- not_required: tidak ada anafora yang perlu diresolusikan pada giliran saat ini. Ini berlaku meskipun giliran saat ini menyebut entitas eksplisit yang dapat menjadi kandidat bagi giliran berikutnya.
- resolved: ada anafora dan targetnya satu entitas.
- ambiguous: ada anafora dengan beberapa kandidat yang layak.
- unresolved: ada anafora tetapi kandidat memadai tidak tersedia/terputus.

Aturan tambahan:
- Entitas yang disebut eksplisit boleh dicatat untuk menjaga state wacana berikutnya; pencatatan entitas tidak membuat mention eksplisit menjadi resolved.
- Gunakan entity ID secara konsisten dalam satu sesi/riwayat. Jangan menggabungkan entitas berbeda hanya karena gender/pronomina atau kedekatan.
- Jangan mewariskan antecedent melewati pesan perantara yang menurut target memutus konteks.
- Pertanyaan lengkap dengan predikat/topik sendiri tidak mewarisi topik lama sebagai argumen jawaban.
- Jangan membawa entitas lintas sesi.
- Jika bukti state runtime belum diuji, catat sebagai target anotasi dan jangan menyebutnya perilaku runtime yang sudah terbukti.

## 7. Unknown, null, empty, partial, unavailable

- Token tidak dikenal yang terlihat harus dipertahankan pada unknown_tokens; jangan mengarang lemma/POS/fungsi.
- null berarti nilai tidak tersedia/tidak dapat ditetapkan.
- Array kosong berarti komponen telah diperiksa dan tidak ada item yang didukung.
- undetermined berarti bukti belum cukup; ambiguous berarti beberapa analisis didukung; unavailable berarti komponen tidak dapat disediakan.
- Partial tidak boleh dinaikkan menjadi complete hanya karena anotator dapat menebak struktur.
- Unavailable tidak boleh diberi klausa buatan untuk memaksa struktur semantik.

## 8. Kriteria respons

Setiap record memiliki kriteria respons yang menjaga predikat, argumen, negasi, target pertanyaan, relasi klausa, dan rujukan yang didukung; melarang tambahan fakta/referen tanpa bukti; mengizinkan klarifikasi bila referen/isi penting unresolved atau ambiguous; tidak menuntut satu string, awalan, gaya, atau template tertentu; dan tidak memberi nilai pada respons hanya karena tidak kosong atau terdengar lancar.

Kriteria harus dapat dinilai dan spesifik pada record. Hindari kriteria generik yang tidak memberi pembeda.

## 9. Prosedur pemeriksaan konsistensi

Sebelum mengubah status dataset:
1. Jalankan pemeriksaan struktural: field wajib, tipe, enum, ID unik, session/turn, riwayat, dan cakupan.
2. Periksa lintas-record untuk fenomena yang sama: nilai status, entity ID, kandidat, aturan negasi, dan konvensi respons.
3. Periksa target frame terhadap spesifikasi normatif dan pisahkan klaim Parser yang terverifikasi dari label korpus.
4. Catat setiap inkonsistensi sebagai temuan; koreksi hanya jika sumber dan aturan memberi keputusan yang jelas.
5. Kasus yang masih diperdebatkan tetap unresolved/undetermined dan dicatat untuk adjudikasi.
6. Setelah perubahan, jalankan seluruh tes, tinjau diff, dan simpan bukti CI.

### Adjudikasi

Untuk tinjauan dua anotator, masing-masing memberi anotasi tanpa melihat keputusan pihak lain; perbedaan dibandingkan per field; alasan dan sumber dicatat; adjudikator memilih hanya bila bukti memadai; jika tidak, ambiguous/undetermined dipertahankan. Simpan versi awal, keputusan akhir, alasan, dan tanggal pada riwayat review.

Dataset saat ini belum memiliki anotasi independen dua orang; karena itu pedoman ini tidak mengklaim inter-annotator agreement atau gold final.

## 10. Checklist ringkas per record

- [ ] session_id/turn_id/text/history tepat dan unik.
- [ ] Status Parser dibedakan antara label sumber dan hasil tes aktual.
- [ ] parse_status dan semantic_status tidak melebih-lebihkan bukti.
- [ ] Klausa/predikat/argumen/adjung/relasi tidak direka.
- [ ] Fungsi sintaksis tidak dipakai sebagai semantic role.
- [ ] Sense dan role tanpa bukti tetap undetermined.
- [ ] Negasi, unknown, ambiguity, dan unresolved dipertahankan.
- [ ] Entity ID hanya dipakai pada reference resolved.
- [ ] reference_expectation konsisten dengan anafora pada giliran saat ini.
- [ ] response_criteria terukur dan bukan jawaban template.
- [ ] Uncertainty, null, dan array kosong digunakan konsisten.

## Batas

Pedoman ini mengatur anotasi 22 giliran korpus saat ini. Ia tidak menambah cakupan bahasa, tidak menetapkan sense/role yang belum verified, tidak mengubah runtime, kamus, KB/Retrieval, atau korpus sumber, dan tidak menghasilkan skor kualitas.
