"""Dataset seed Lumira.

Data prodi disusun manual sebagai seed demo. Daftar prodi dan nama prodi
mengacu pada struktur fakultas UGM, tetapi deskripsi, mata kuliah, bobot klaster,
profil RIASEC, dan angka penerimaan adalah ilustratif sampai pipeline scraping +
verifikasi dijalankan. Semua record seed ditandai is_illustrative / data_confidence.
"""

import hashlib
from typing import Any


def rv(r: int, i: int, a: int, s: int, e: int, c: int) -> dict[str, int]:
    return {"R": r, "I": i, "A": a, "S": s, "E": e, "C": c}


def derive_personality(riasec: dict[str, int]) -> dict[str, int]:
    return {
        "O": min(100, round(30 + 0.35 * riasec["A"] + 0.25 * riasec["I"])),
        "C": min(100, round(25 + 0.65 * riasec["C"])),
        "E": min(100, round(25 + 0.65 * riasec["E"])),
        "A": min(100, round(25 + 0.65 * riasec["S"])),
        "S": min(100, round(55 + 0.25 * (100 - riasec["E"]))),
    }


COURSE_POOLS: dict[str, list[str]] = {
    "matematika": ["Kalkulus I", "Kalkulus II", "Aljabar Linear", "Persamaan Diferensial", "Analisis Real", "Metode Numerik", "Statistika Matematika", "Riset Operasi", "Teori Bilangan", "Pemodelan Matematika"],
    "fisika": ["Fisika Dasar I", "Fisika Dasar II", "Mekanika", "Termodinamika", "Elektromagnetika", "Fisika Kuantum", "Fisika Statistik", "Instrumentasi", "Fisika Komputasi", "Gelombang dan Optik"],
    "kimia": ["Kimia Dasar I", "Kimia Dasar II", "Kimia Organik I", "Kimia Organik II", "Kimia Anorganik", "Kimia Fisika", "Kimia Analitik", "Biokimia", "Kimia Material", "Kimia Polimer"],
    "bio": ["Biologi Sel", "Biologi Molekuler", "Genetika", "Anatomi Tumbuhan", "Fisiologi", "Ekologi", "Mikrobiologi", "Bioteknologi", "Sistematika", "Biologi Konservasi"],
    "bumi": ["Geologi Dasar", "Geografi Fisik", "Geomorfologi", "Klimatologi", "Hidrologi", "Penginderaan Jauh", "Sistem Informasi Geografis", "Mitigasi Bencana", "Oseanografi", "Geokimia"],
    "komputasi": ["Algoritma dan Struktur Data", "Basis Data", "Jaringan Komputer", "Sistem Operasi", "Rekayasa Perangkat Lunak", "Kecerdasan Artifisial", "Pembelajaran Mesin", "Keamanan Informasi", "Pemrograman Web", "Teori Komputasi"],
    "ekonomi": ["Pengantar Ekonomi Mikro", "Pengantar Ekonomi Makro", "Ekonometrika", "Ekonomi Publik", "Ekonomi Moneter", "Ekonomi Internasional", "Ekonomi Pembangunan", "Ekonomi Sumber Daya", "Ekonomi Digital", "Sejarah Ekonomi"],
    "bisnis": ["Manajemen Pemasaran", "Manajemen Keuangan", "Manajemen Operasi", "Manajemen Sumber Daya Manusia", "Kewirausahaan", "Perilaku Organisasi", "Manajemen Strategis", "Riset Pemasaran", "Bisnis Digital", "Etika Bisnis"],
    "hukum": ["Pengantar Ilmu Hukum", "Hukum Pidana", "Hukum Perdata", "Hukum Tata Negara", "Hukum Administrasi", "Hukum Internasional", "Hukum Acara", "Filsafat Hukum", "Hukum Bisnis", "Hukum Lingkungan"],
    "politik": ["Pengantar Ilmu Politik", "Sistem Politik Indonesia", "Kebijakan Publik", "Hubungan Internasional", "Administrasi Publik", "Demokrasi dan Pemilu", "Politik Lokal", "Analisis Kebijakan", "Diplomasi", "Tata Kelola"],
    "komunikasi": ["Teori Komunikasi", "Jurnalistik", "Public Relations", "Komunikasi Pemasaran", "Media Digital", "Komunikasi Antarbudaya", "Produksi Media", "Riset Komunikasi", "Komunikasi Politik", "Manajemen Krisis"],
    "bahasa": ["Linguistik Umum", "Sastra Indonesia", "Teori Sastra", "Penerjemahan", "Semantik dan Pragmatik", "Bahasa dan Budaya", "Kepenulisan Kreatif", "Sejarah Sastra", "Morfologi", "Sosiolinguistik"],
    "sejarah": ["Sejarah Indonesia", "Sejarah Asia Tenggara", "Sejarah Dunia", "Filsafat Ilmu", "Logika", "Historiografi", "Sejarah Sosial", "Metode Sejarah", "Sejarah Politik", "Sejarah Kebudayaan"],
    "seni": ["Dasar-Dasar Desain", "Estetika", "Seni Rupa", "Desain Komunikasi Visual", "Fotografi", "Tipografi", "Sejarah Seni", "Media Eksperimental", "Desain Interaktif", "Kritik Seni"],
    "psikologi": ["Psikologi Umum", "Psikologi Sosial", "Psikologi Perkembangan", "Psikologi Klinis", "Psikometri", "Metode Penelitian Kualitatif", "Psikologi Industri", "Neuropsikologi", "Psikologi Pendidikan", "Psikologi Budaya"],
    "pertanian": ["Agronomi", "Ilmu Tanah", "Proteksi Tanaman", "Teknologi Pangan", "Agribisnis", "Penyuluhan Pertanian", "Ekologi Pertanian", "Peternakan Dasar", "Pascapanen", "Pembangunan Pedesaan"],
    "klinik": ["Anatomi", "Fisiologi", "Farmakologi", "Epidemiologi", "Keperawatan Dasar", "Gizi Kesehatan", "Kesehatan Masyarakat", "Diagnostik Klinik", "Kesehatan Global", "Kedokteran Pencegahan"],
    "arsitektur": ["Perancangan Arsitektur I", "Perancangan Arsitektur II", "Struktur Bangunan", "Sejarah Arsitektur", "Perencanaan Kota", "Arsitektur Lanskap", "Teknologi Bangunan", "Perumahan dan Permukiman", "Studio Desain", "Arsitektur Tropis"],
    "akuntansi": ["Akuntansi Keuangan I", "Akuntansi Keuangan II", "Akuntansi Manajemen", "Audit", "Perpajakan", "Sistem Informasi Akuntansi", "Akuntansi Sektor Publik", "Analisis Laporan Keuangan", "Etika Profesi", "Akuntansi Biaya"],
    "pendidikan": ["Psikologi Pendidikan", "Kurikulum dan Pembelajaran", "Evaluasi Pembelajaran", "Manajemen Pendidikan", "Bimbingan Konseling", "Sosiologi Pendidikan", "Teknologi Pembelajaran", "Pendidikan Inklusif", "Filsafat Pendidikan", "Metode Pengajaran"],
}

COMMON_COURSES = {
    1: [("Pendidikan Pancasila", 2), ("Bahasa Indonesia", 2), ("Bahasa Inggris Akademik", 2)],
    2: [("Kewarganegaraan", 2), ("Metodologi Penelitian", 3)],
    7: [("Seminar", 2)],
    8: [("Kuliah Kerja Nyata", 3), ("Skripsi / Tugas Akhir", 4)],
}


def _program(
    slug: str,
    name: str,
    jenjang: str,
    faculty: str,
    rumpun: str,
    riasec: dict[str, int],
    subjects: dict[str, float],
    clusters: dict[str, float],
    careers: list[str],
    description: str,
    tracks: list[str] | None = None,
    smk: list[str] | None = None,
) -> dict[str, Any]:
    total = sum(clusters.values())
    normalized = {key: round(value / total, 3) for key, value in clusters.items()}
    if tracks is None:
        tracks = ["MIPA"] if rumpun == "saintek" else ["MIPA", "IPS", "Bahasa"]
    return {
        "slug": slug,
        "name": name,
        "jenjang": jenjang,
        "faculty": faculty,
        "rumpun": rumpun,
        "riasec": riasec,
        "personality": derive_personality(riasec),
        "relevant_subjects": subjects,
        "cluster_weights": normalized,
        "career_prospects": careers,
        "description": description,
        "required_tracks": tracks,
        "smk_jurusan": smk or [],
        "data_updated_at": "2025-08-01",
        "data_confidence": "seed",
    }


PROGRAMS: list[dict[str, Any]] = [
    _program("biologi", "Biologi", "S1", "Fakultas Biologi", "saintek", rv(60, 95, 45, 55, 25, 50), {"Biologi": 2, "Kimia": 1.5, "Matematika": 1, "Bahasa Inggris": 1}, {"bio": 0.35, "kimia": 0.2, "bumi": 0.15, "klinik": 0.1, "matematika": 0.1, "komputasi": 0.1}, ["Peneliti biologi", "Analis laboratorium", "Konsultan lingkungan", "Dosen"], "Mempelajari kehidupan dari tingkat molekul hingga ekosistem, dengan penekanan pada penelitian laboratorium dan lapangan."),
    _program("ekonomi", "Ekonomi", "S1", "Fakultas Ekonomi dan Bisnis", "soshum", rv(20, 60, 25, 45, 75, 85), {"Matematika": 2, "Ekonomi": 2, "Bahasa Inggris": 1, "Bahasa Indonesia": 1}, {"ekonomi": 0.45, "bisnis": 0.2, "akuntansi": 0.15, "matematika": 0.1, "politik": 0.1}, ["Analis ekonomi", "Peneliti kebijakan", "Perbankan", "Konsultan"], "Menganalisis bagaimana masyarakat mengalokasikan sumber daya, serta kebijakan yang memengaruhi pertumbuhan dan kesejahteraan."),
    _program("manajemen", "Manajemen", "S1", "Fakultas Ekonomi dan Bisnis", "soshum", rv(25, 50, 30, 60, 90, 70), {"Matematika": 1.5, "Ekonomi": 1.5, "Bahasa Inggris": 1.5, "Bahasa Indonesia": 1}, {"bisnis": 0.4, "ekonomi": 0.25, "akuntansi": 0.15, "komunikasi": 0.1, "psikologi": 0.1}, ["Manajer", "Konsultan bisnis", "Analis pemasaran", "Wirausaha"], "Mempelajari cara mengelola organisasi, strategi, pemasaran, dan sumber daya manusia."),
    _program("akuntansi", "Akuntansi", "S1", "Fakultas Ekonomi dan Bisnis", "soshum", rv(25, 50, 20, 40, 60, 95), {"Matematika": 2, "Ekonomi": 1.5, "Bahasa Inggris": 1, "Bahasa Indonesia": 1}, {"akuntansi": 0.5, "ekonomi": 0.2, "bisnis": 0.15, "matematika": 0.1, "hukum": 0.05}, ["Akuntan", "Auditor", "Analis keuangan", "Konsultan pajak"], "Fokus pada penyusunan, pemeriksaan, dan analisis laporan keuangan serta kepatuhan pajak."),
    _program("farmasi", "Farmasi", "S1", "Fakultas Farmasi", "saintek", rv(55, 85, 30, 60, 35, 75), {"Kimia": 2, "Biologi": 2, "Matematika": 1.5, "Bahasa Inggris": 1}, {"kimia": 0.4, "klinik": 0.25, "bio": 0.2, "matematika": 0.1, "bisnis": 0.05}, ["Apoteker", "Peneliti obat", "Quality control industri", "Regulatory affairs"], "Mempelajari obat dari molekul hingga pelayanan kefarmasian: kimia, farmakologi, formulasi, dan penggunaan obat yang aman."),
    _program("filsafat", "Filsafat", "S1", "Fakultas Filsafat", "soshum", rv(20, 90, 85, 60, 40, 35), {"Bahasa Indonesia": 2, "Bahasa Inggris": 1.5, "Sosiologi": 1, "Sejarah": 1}, {"sejarah": 0.4, "bahasa": 0.2, "politik": 0.15, "psikologi": 0.1, "pendidikan": 0.15}, ["Peneliti", "Penulis", "Analis kebijakan", "Dosen"], "Melatih penalaran kritis atas pertanyaan mendasar tentang pengetahuan, nilai, dan manusia."),
    _program("geografi", "Geografi", "S1", "Fakultas Geografi", "saintek", rv(65, 75, 40, 50, 35, 60), {"Geografi": 2, "Matematika": 1.5, "Fisika": 1, "Biologi": 1, "Bahasa Inggris": 1}, {"bumi": 0.4, "komputasi": 0.2, "pertanian": 0.15, "matematika": 0.1, "politik": 0.15}, ["Analis SIG", "Perencana wilayah", "Peneliti lingkungan", "Konsultan"], "Mempelajari ruang, tempat, dan interaksi manusia dengan lingkungan."),
    _program("ilmu-hukum", "Ilmu Hukum", "S1", "Fakultas Hukum", "soshum", rv(25, 75, 35, 65, 80, 70), {"Bahasa Indonesia": 2, "Bahasa Inggris": 1.5, "Sosiologi": 1, "Sejarah": 1.5, "Matematika": 1}, {"hukum": 0.5, "politik": 0.2, "ekonomi": 0.1, "komunikasi": 0.1, "sejarah": 0.1}, ["Advokat", "Notaris", "Hakim atau jaksa", "Legal officer"], "Mempelajari norma, institusi, dan praktik hukum di Indonesia serta hukum internasional."),
    _program("sastra-indonesia", "Sastra Indonesia", "S1", "Fakultas Ilmu Budaya", "soshum", rv(20, 65, 95, 55, 35, 40), {"Bahasa Indonesia": 2.5, "Bahasa Inggris": 1, "Sejarah": 1, "Sosiologi": 0.5}, {"bahasa": 0.55, "seni": 0.15, "sejarah": 0.1, "pendidikan": 0.1, "komunikasi": 0.1}, ["Penulis", "Editor", "Penerjemah", "Guru"], "Mendalami bahasa, sastra, dan budaya Indonesia melalui teks dan kajian kritis."),
    _program("sastra-inggris", "Sastra Inggris", "S1", "Fakultas Ilmu Budaya", "soshum", rv(20, 70, 85, 60, 45, 45), {"Bahasa Inggris": 2.5, "Bahasa Indonesia": 1.5, "Sejarah": 1, "Sosiologi": 0.5}, {"bahasa": 0.5, "komunikasi": 0.15, "sejarah": 0.15, "seni": 0.1, "pendidikan": 0.1}, ["Penerjemah", "Editor", "Staf hubungan internasional", "Pengajar"], "Mempelajari bahasa dan sastra Inggris serta tradisi budaya Anglophone."),
    _program("sastra-jepang", "Sastra Jepang", "S1", "Fakultas Ilmu Budaya", "soshum", rv(20, 65, 85, 60, 50, 50), {"Bahasa Inggris": 2, "Bahasa Indonesia": 1.5, "Sejarah": 1}, {"bahasa": 0.55, "sejarah": 0.15, "komunikasi": 0.1, "seni": 0.1, "pendidikan": 0.1}, ["Penerjemah", "Staf perusahaan Jepang", "Pengajar", "Industri pariwisata"], "Mempelajari bahasa, sastra, dan budaya Jepang."),
    _program("sejarah", "Sejarah", "S1", "Fakultas Ilmu Budaya", "soshum", rv(25, 85, 75, 55, 40, 45), {"Sejarah": 2, "Bahasa Indonesia": 2, "Bahasa Inggris": 1, "Sosiologi": 0.5}, {"sejarah": 0.5, "bahasa": 0.15, "politik": 0.1, "seni": 0.1, "pendidikan": 0.15}, ["Sejarawan", "Kurator", "Peneliti", "Penulis"], "Meneliti masa lalu untuk memahami perubahan sosial, politik, dan budaya."),
    _program("antropologi-budaya", "Antropologi Budaya", "S1", "Fakultas Ilmu Budaya", "soshum", rv(30, 80, 70, 75, 45, 40), {"Sosiologi": 2, "Sejarah": 1.5, "Bahasa Indonesia": 1.5, "Geografi": 1}, {"sejarah": 0.3, "psikologi": 0.2, "bahasa": 0.15, "politik": 0.15, "seni": 0.1, "pendidikan": 0.1}, ["Antropolog", "Peneliti sosial", "Fasilitator komunitas", "NGO"], "Mempelajari manusia, budaya, dan masyarakat melalui riset lapangan."),
    _program("ilmu-komunikasi", "Ilmu Komunikasi", "S1", "Fakultas Ilmu Sosial dan Ilmu Politik", "soshum", rv(25, 55, 70, 85, 80, 40), {"Bahasa Indonesia": 2, "Bahasa Inggris": 1.5, "Sosiologi": 1.5, "Matematika": 1}, {"komunikasi": 0.5, "psikologi": 0.15, "seni": 0.15, "politik": 0.1, "bisnis": 0.1}, ["Jurnalis", "Public relations", "Content strategist", "Analis media"], "Mempelajari produksi, distribusi, dan dampak pesan di media dan masyarakat."),
    _program("ilmu-hubungan-internasional", "Ilmu Hubungan Internasional", "S1", "Fakultas Ilmu Sosial dan Ilmu Politik", "soshum", rv(25, 80, 50, 65, 85, 50), {"Bahasa Inggris": 2.5, "Sosiologi": 1.5, "Sejarah": 1.5, "Bahasa Indonesia": 1}, {"politik": 0.45, "ekonomi": 0.2, "hukum": 0.15, "komunikasi": 0.1, "sejarah": 0.1}, ["Diplomat", "Analis geopolitik", "NGO internasional", "Korporasi"], "Menganalisis hubungan antarnegara, diplomasi, keamanan, dan ekonomi global."),
    _program("manajemen-kebijakan-publik", "Manajemen dan Kebijakan Publik", "S1", "Fakultas Ilmu Sosial dan Ilmu Politik", "soshum", rv(25, 80, 40, 80, 75, 65), {"Sosiologi": 2, "Bahasa Indonesia": 1.5, "Matematika": 1.5, "Ekonomi": 1}, {"politik": 0.45, "hukum": 0.2, "ekonomi": 0.15, "komunikasi": 0.1, "pendidikan": 0.1}, ["Analis kebijakan", "ASN", "Konsultan publik", "Peneliti"], "Mempelajari formulasi dan implementasi kebijakan publik serta pelayanan publik."),
    _program("sosiologi", "Sosiologi", "S1", "Fakultas Ilmu Sosial dan Ilmu Politik", "soshum", rv(25, 80, 55, 85, 55, 45), {"Sosiologi": 2.5, "Bahasa Indonesia": 1.5, "Matematika": 1, "Geografi": 1}, {"psikologi": 0.25, "politik": 0.25, "pendidikan": 0.2, "sejarah": 0.15, "komunikasi": 0.15}, ["Peneliti sosial", "Analis program", "NGO", "Pengajar"], "Mempelajari struktur sosial, perubahan masyarakat, dan ketimpangan."),
    _program("politik-dan-pemerintahan", "Politik dan Pemerintahan", "S1", "Fakultas Ilmu Sosial dan Ilmu Politik", "soshum", rv(30, 80, 40, 70, 85, 55), {"Sosiologi": 2, "Sejarah": 1.5, "Bahasa Indonesia": 1.5, "Bahasa Inggris": 1}, {"politik": 0.5, "hukum": 0.15, "sejarah": 0.15, "komunikasi": 0.1, "ekonomi": 0.1}, ["Analis politik", "ASN", "Konsultan pemilu", "Peneliti"], "Mempelajari kekuasaan, pemerintahan, partai, dan perilaku politik."),
    _program("kehutanan", "Kehutanan", "S1", "Fakultas Kehutanan", "saintek", rv(80, 75, 35, 55, 45, 55), {"Biologi": 2, "Kimia": 1.5, "Matematika": 1.5, "Fisika": 1}, {"pertanian": 0.35, "bio": 0.25, "bumi": 0.2, "ekonomi": 0.1, "politik": 0.1}, ["Pengelola hutan", "Konsultan lingkungan", "Peneliti", "Rimbawan"], "Mempelajari ekologi hutan, pengelolaan sumber daya, dan konservasi."),
    _program("pendidikan-dokter", "Pendidikan Dokter", "S1", "Fakultas Kedokteran, Kesehatan Masyarakat, dan Keperawatan", "saintek", rv(65, 90, 30, 90, 45, 70), {"Kimia": 2, "Biologi": 2, "Matematika": 1.5, "Fisika": 1, "Bahasa Inggris": 1}, {"klinik": 0.45, "bio": 0.25, "kimia": 0.15, "psikologi": 0.1, "matematika": 0.05}, ["Dokter", "Dokter spesialis", "Peneliti kesehatan", "Akademisi"], "Mempelajari ilmu kedokteran dan praktik klinik untuk pelayanan kesehatan."),
    _program("ilmu-keperawatan", "Ilmu Keperawatan", "S1", "Fakultas Kedokteran, Kesehatan Masyarakat, dan Keperawatan", "saintek", rv(60, 70, 35, 95, 40, 65), {"Biologi": 2, "Kimia": 1.5, "Matematika": 1, "Bahasa Inggris": 1}, {"klinik": 0.45, "bio": 0.2, "psikologi": 0.2, "pendidikan": 0.1, "kimia": 0.05}, ["Perawat", "Manajer layanan kesehatan", "Konsultan kesehatan", "Dosen"], "Fokus pada asuhan keperawatan individu dan komunitas."),
    _program("gizi-kesehatan", "Gizi Kesehatan", "S1", "Fakultas Kedokteran, Kesehatan Masyarakat, dan Keperawatan", "saintek", rv(55, 80, 40, 85, 35, 65), {"Biologi": 2, "Kimia": 1.5, "Matematika": 1.5, "Bahasa Inggris": 1}, {"klinik": 0.35, "bio": 0.25, "kimia": 0.15, "pendidikan": 0.15, "psikologi": 0.1}, ["Ahli gizi", "Konsultan nutrisi", "Peneliti", "Quality control pangan"], "Mempelajari hubungan makanan, zat gizi, dan kesehatan."),
    _program("kesehatan-masyarakat", "Kesehatan Masyarakat", "S1", "Fakultas Kedokteran, Kesehatan Masyarakat, dan Keperawatan", "saintek", rv(30, 80, 35, 80, 60, 65), {"Biologi": 1.5, "Matematika": 1.5, "Sosiologi": 1.5, "Kimia": 1, "Bahasa Inggris": 1}, {"klinik": 0.3, "psikologi": 0.2, "politik": 0.2, "bio": 0.15, "matematika": 0.15}, ["Epidemiolog", "Analis kesehatan", "Manajer program", "ASN"], "Mempelajari kesehatan populasi, epidemiologi, dan kebijakan kesehatan."),
    _program("kedokteran-gigi", "Kedokteran Gigi", "S1", "Fakultas Kedokteran Gigi", "saintek", rv(70, 85, 45, 80, 40, 75), {"Kimia": 2, "Biologi": 2, "Fisika": 1, "Matematika": 1}, {"klinik": 0.5, "bio": 0.2, "kimia": 0.15, "seni": 0.1, "matematika": 0.05}, ["Dokter gigi", "Spesialis", "Peneliti", "Pengelola klinik"], "Mempelajari kesehatan mulut, gigi, dan praktik kedokteran gigi."),
    _program("matematika", "Matematika", "S1", "Fakultas Matematika dan Ilmu Pengetahuan Alam", "saintek", rv(35, 95, 45, 35, 30, 80), {"Matematika": 3, "Fisika": 1, "Kimia": 0.5, "Bahasa Inggris": 1}, {"matematika": 0.55, "komputasi": 0.2, "fisika": 0.1, "ekonomi": 0.1, "pendidikan": 0.05}, ["Analis data", "Aktuaris", "Peneliti", "Dosen"], "Mendalami struktur, logika, dan pemodelan matematika."),
    _program("fisika", "Fisika", "S1", "Fakultas Matematika dan Ilmu Pengetahuan Alam", "saintek", rv(70, 95, 45, 30, 30, 60), {"Fisika": 2.5, "Matematika": 2.5, "Kimia": 1, "Bahasa Inggris": 1}, {"fisika": 0.4, "matematika": 0.3, "komputasi": 0.15, "kimia": 0.1, "bumi": 0.05}, ["Peneliti", "Analis data", "Engineer", "Dosen"], "Mempelajari hukum dasar alam, energi, dan materi."),
    _program("kimia", "Kimia", "S1", "Fakultas Matematika dan Ilmu Pengetahuan Alam", "saintek", rv(65, 95, 40, 35, 30, 60), {"Kimia": 2.5, "Matematika": 2, "Fisika": 1.5, "Biologi": 1}, {"kimia": 0.5, "bio": 0.15, "fisika": 0.15, "matematika": 0.1, "klinik": 0.1}, ["Kimiawan", "Analis laboratorium", "Quality control", "Peneliti"], "Mempelajari sifat dan reaksi zat, sintesis, dan analisis."),
    _program("statistika", "Statistika", "S1", "Fakultas Matematika dan Ilmu Pengetahuan Alam", "saintek", rv(30, 90, 35, 40, 40, 85), {"Matematika": 3, "Ekonomi": 1, "Bahasa Inggris": 1, "Fisika": 0.5}, {"matematika": 0.4, "komputasi": 0.3, "ekonomi": 0.15, "psikologi": 0.1, "bio": 0.05}, ["Data scientist", "Statistikawan", "Aktuaris", "Analis risiko"], "Mempelajari pengumpulan dan analisis data untuk pengambilan keputusan."),
    _program("ilmu-komputer", "Ilmu Komputer", "S1", "Fakultas Matematika dan Ilmu Pengetahuan Alam", "saintek", rv(50, 95, 55, 35, 45, 75), {"Matematika": 2.5, "Fisika": 1.5, "Bahasa Inggris": 1.5, "Kimia": 0.5}, {"komputasi": 0.55, "matematika": 0.2, "fisika": 0.1, "bisnis": 0.1, "seni": 0.05}, ["Software engineer", "Data engineer", "AI engineer", "Product manager"], "Mempelajari algoritma, rekayasa perangkat lunak, dan sistem cerdas."),
    _program("geofisika", "Geofisika", "S1", "Fakultas Matematika dan Ilmu Pengetahuan Alam", "saintek", rv(75, 90, 35, 35, 35, 60), {"Fisika": 2.5, "Matematika": 2, "Kimia": 1, "Geografi": 1}, {"fisika": 0.35, "bumi": 0.35, "matematika": 0.15, "komputasi": 0.1, "kimia": 0.05}, ["Geofisikawan", "Eksplorasi energi", "Mitigasi bencana", "Peneliti"], "Mempelajari struktur bumi dan fenomena fisiknya dengan metode pengukuran."),
    _program("budidaya-pertanian", "Budidaya Pertanian", "S1", "Fakultas Pertanian", "saintek", rv(85, 70, 35, 55, 45, 55), {"Biologi": 2, "Kimia": 1.5, "Matematika": 1.5, "Fisika": 1}, {"pertanian": 0.55, "bio": 0.2, "kimia": 0.1, "ekonomi": 0.1, "bumi": 0.05}, ["Agronom", "Manajer kebun", "Peneliti", "Penyuluh"], "Mempelajari budidaya tanaman, tanah, dan sistem produksi pangan."),
    _program("ilmu-tanah", "Ilmu Tanah", "S1", "Fakultas Pertanian", "saintek", rv(80, 80, 30, 45, 35, 60), {"Biologi": 1.5, "Kimia": 1.5, "Geografi": 1.5, "Matematika": 1}, {"pertanian": 0.45, "bumi": 0.2, "kimia": 0.15, "bio": 0.15, "ekonomi": 0.05}, ["Ahli tanah", "Konsultan pertanian", "Peneliti", "Analis lingkungan"], "Mempelajari tanah sebagai sumber daya untuk pertanian dan lingkungan."),
    _program("proteksi-tanaman", "Proteksi Tanaman", "S1", "Fakultas Pertanian", "saintek", rv(80, 80, 30, 45, 35, 55), {"Biologi": 2.5, "Kimia": 1.5, "Matematika": 1, "Fisika": 0.5}, {"pertanian": 0.5, "bio": 0.3, "kimia": 0.15, "ekonomi": 0.05}, ["Ahli proteksi tanaman", "Quality control perkebunan", "Pengendali hama", "Peneliti"], "Mempelajari hama, penyakit tanaman, dan pengelolaannya."),
    _program("penyuluhan-komunikasi-pertanian", "Penyuluhan dan Komunikasi Pertanian", "S1", "Fakultas Pertanian", "saintek", rv(65, 55, 35, 90, 70, 50), {"Biologi": 1.5, "Sosiologi": 1.5, "Bahasa Indonesia": 1.5, "Ekonomi": 1, "Matematika": 1}, {"pertanian": 0.35, "pendidikan": 0.25, "psikologi": 0.2, "komunikasi": 0.15, "ekonomi": 0.05}, ["Penyuluh", "Fasilitator", "Peneliti sosial", "Manajer program"], "Mempelajari komunikasi dan pemberdayaan masyarakat tani."),
    _program("peternakan", "Peternakan", "S1", "Fakultas Peternakan", "saintek", rv(85, 65, 30, 55, 45, 55), {"Biologi": 2, "Kimia": 1.5, "Matematika": 1, "Fisika": 1}, {"pertanian": 0.5, "bio": 0.3, "klinik": 0.1, "ekonomi": 0.1}, ["Manajer peternakan", "Ahli nutrisi ternak", "Peneliti", "Wirausaha"], "Mempelajari produksi ternak, gizi, kesehatan, dan bisnis peternakan."),
    _program("psikologi", "Psikologi", "S1", "Fakultas Psikologi", "soshum", rv(25, 80, 55, 95, 50, 50), {"Matematika": 1.5, "Biologi": 1.5, "Sosiologi": 1.5, "Bahasa Indonesia": 1.5, "Bahasa Inggris": 1}, {"psikologi": 0.55, "pendidikan": 0.15, "sejarah": 0.1, "komunikasi": 0.1, "matematika": 0.1}, ["Psikolog (setelah pendidikan profesi)", "HR", "Peneliti", "Konselor"], "Mempelajari perilaku, kognisi, emosi, dan proses mental manusia."),
    _program("teknik-sipil", "Teknik Sipil", "S1", "Fakultas Teknik", "saintek", rv(90, 75, 35, 45, 50, 70), {"Matematika": 2.5, "Fisika": 2.5, "Kimia": 1, "Bahasa Inggris": 1}, {"fisika": 0.3, "matematika": 0.25, "bumi": 0.15, "komputasi": 0.15, "arsitektur": 0.15}, ["Civil engineer", "Project manager", "Konsultan konstruksi", "ASN"], "Mempelajari perancangan dan pembangunan infrastruktur."),
    _program("teknik-mesin", "Teknik Mesin", "S1", "Fakultas Teknik", "saintek", rv(95, 80, 35, 35, 45, 65), {"Matematika": 2.5, "Fisika": 2.5, "Kimia": 1, "Bahasa Inggris": 1}, {"fisika": 0.35, "matematika": 0.25, "komputasi": 0.15, "kimia": 0.1, "bisnis": 0.15}, ["Mechanical engineer", "Manufaktur", "Maintenance", "Konsultan"], "Mempelajari sistem mekanik, energi, material, dan manufaktur."),
    _program("teknik-elektro", "Teknik Elektro", "S1", "Fakultas Teknik", "saintek", rv(85, 90, 40, 35, 45, 70), {"Matematika": 2.5, "Fisika": 2.5, "Kimia": 1, "Bahasa Inggris": 1}, {"fisika": 0.35, "komputasi": 0.25, "matematika": 0.25, "bisnis": 0.1, "kimia": 0.05}, ["Electrical engineer", "Otomasi", "Telekomunikasi", "Energi"], "Mempelajari sistem listrik, elektronika, dan energi."),
    _program("teknik-industri", "Teknik Industri", "S1", "Fakultas Teknik", "saintek", rv(65, 85, 35, 45, 65, 80), {"Matematika": 2.5, "Fisika": 2, "Kimia": 1, "Bahasa Inggris": 1.5}, {"matematika": 0.25, "bisnis": 0.25, "komputasi": 0.2, "fisika": 0.2, "psikologi": 0.1}, ["Industrial engineer", "Supply chain", "Konsultan", "Manajer operasi"], "Mempelajari desain sistem produksi, logistik, dan perbaikan proses."),
    _program("teknik-kimia", "Teknik Kimia", "S1", "Fakultas Teknik", "saintek", rv(70, 85, 35, 35, 45, 70), {"Kimia": 2.5, "Matematika": 2.5, "Fisika": 2, "Bahasa Inggris": 1}, {"kimia": 0.4, "fisika": 0.2, "matematika": 0.2, "bisnis": 0.1, "komputasi": 0.1}, ["Process engineer", "Quality control", "EPC", "Migas"], "Mempelajari proses kimia dalam skala industri."),
    _program("arsitektur", "Arsitektur", "S1", "Fakultas Teknik", "saintek", rv(70, 65, 90, 45, 55, 60), {"Matematika": 2, "Fisika": 2, "Bahasa Indonesia": 1, "Bahasa Inggris": 1, "Kimia": 0.5}, {"arsitektur": 0.55, "seni": 0.2, "fisika": 0.1, "bumi": 0.1, "politik": 0.05}, ["Arsitek", "Desainer interior", "Perencana kota", "Konsultan"], "Mempelajari perancangan bangunan dan ruang yang fungsional dan bermakna."),
    _program("teknik-geodesi", "Teknik Geodesi", "S1", "Fakultas Teknik", "saintek", rv(80, 80, 35, 40, 40, 75), {"Matematika": 2.5, "Fisika": 2, "Geografi": 1.5, "Bahasa Inggris": 1}, {"bumi": 0.3, "komputasi": 0.25, "matematika": 0.25, "fisika": 0.15, "arsitektur": 0.05}, ["Surveyor", "GIS engineer", "Konsultan pemetaan", "ASN"], "Mempelajari pengukuran bumi, pemetaan, dan informasi spasial."),
    _program("teknik-geologi", "Teknik Geologi", "S1", "Fakultas Teknik", "saintek", rv(85, 85, 35, 40, 45, 60), {"Fisika": 2, "Kimia": 1.5, "Matematika": 1.5, "Geografi": 1, "Biologi": 0.5}, {"bumi": 0.55, "fisika": 0.2, "kimia": 0.15, "matematika": 0.1}, ["Geolog", "Eksplorasi tambang", "Konsultan geoteknik", "Migas"], "Mempelajari batuan, struktur bumi, dan sumber daya geologi."),
    _program("teknik-nuklir", "Teknik Nuklir", "S1", "Fakultas Teknik", "saintek", rv(70, 95, 40, 30, 40, 75), {"Fisika": 2.5, "Matematika": 2.5, "Kimia": 1.5, "Bahasa Inggris": 1}, {"fisika": 0.5, "matematika": 0.2, "kimia": 0.15, "komputasi": 0.1, "klinik": 0.05}, ["Nuclear engineer", "Analis keselamatan", "Dosen", "Peneliti"], "Mempelajari teknologi nuklir untuk energi, kesehatan, dan industri."),
    _program("teknik-pertanian", "Teknik Pertanian", "S1", "Fakultas Teknologi Pertanian", "saintek", rv(85, 75, 35, 45, 50, 60), {"Matematika": 2, "Fisika": 2, "Biologi": 1.5, "Kimia": 1}, {"pertanian": 0.35, "fisika": 0.25, "komputasi": 0.15, "matematika": 0.15, "ekonomi": 0.1}, ["Agricultural engineer", "Konsultan irigasi", "Manufaktur alat", "ASN"], "Mempelajari mesin, irigasi, dan teknologi untuk sistem pertanian."),
    _program("teknologi-pangan", "Teknologi Pangan dan Hasil Pertanian", "S1", "Fakultas Teknologi Pertanian", "saintek", rv(65, 80, 40, 50, 45, 70), {"Kimia": 2, "Biologi": 2, "Matematika": 1.5, "Fisika": 1}, {"pertanian": 0.35, "kimia": 0.25, "bio": 0.15, "bisnis": 0.15, "klinik": 0.1}, ["Food technologist", "Quality control", "Product development", "Peneliti"], "Mempelajari pengolahan, pengawetan, dan keamanan pangan."),
    _program("teknologi-industri-pertanian", "Teknologi Industri Pertanian", "S1", "Fakultas Teknologi Pertanian", "saintek", rv(65, 75, 35, 50, 65, 75), {"Matematika": 1.5, "Ekonomi": 1.5, "Kimia": 1.5, "Biologi": 1.5}, {"pertanian": 0.35, "bisnis": 0.25, "kimia": 0.15, "ekonomi": 0.15, "komputasi": 0.1}, ["Manajer produksi", "Supply chain", "Quality control", "Wirausaha"], "Mempelajari manajemen industri pengolahan hasil pertanian."),
    _program("kedokteran-hewan", "Kedokteran Hewan", "S1", "Fakultas Kedokteran Hewan", "saintek", rv(70, 85, 35, 75, 40, 65), {"Biologi": 2.5, "Kimia": 1.5, "Matematika": 1, "Fisika": 0.5}, {"klinik": 0.4, "bio": 0.3, "pertanian": 0.15, "kimia": 0.1, "psikologi": 0.05}, ["Dokter hewan", "Peneliti", "Industri peternakan", "Karantina"], "Mempelajari kesehatan hewan, penyakit zoonosis, dan produksi ternak."),
    _program("teknologi-rekayasa-perangkat-lunak", "Teknologi Rekayasa Perangkat Lunak", "D4", "Sekolah Vokasi", "vokasi", rv(50, 90, 55, 40, 55, 80), {"Matematika": 2, "Fisika": 1, "Bahasa Inggris": 1.5}, {"komputasi": 0.6, "matematika": 0.15, "seni": 0.1, "bisnis": 0.1, "komunikasi": 0.05}, ["Software developer", "Web developer", "QA engineer", "DevOps"], "Pendidikan vokasi yang fokus pada rekayasa perangkat lunak dan aplikasi.", tracks=["MIPA", "IPS", "Bahasa"], smk=["Rekayasa Perangkat Lunak", "Teknik Komputer dan Jaringan", "Multimedia", "Sistem Informasi Jaringan dan Aplikasi"]),
    _program("teknologi-rekayasa-elektro", "Teknologi Rekayasa Elektro", "D4", "Sekolah Vokasi", "vokasi", rv(85, 80, 35, 40, 45, 70), {"Matematika": 2, "Fisika": 1.5, "Bahasa Inggris": 1}, {"fisika": 0.35, "komputasi": 0.25, "matematika": 0.2, "bisnis": 0.1, "komunikasi": 0.1}, ["Teknisi listrik", "Automation engineer", "Maintenance", "Wirausaha"], "Vokasi untuk instalasi, otomasi, dan pemeliharaan sistem elektro.", tracks=["MIPA", "IPS", "Bahasa"], smk=["Teknik Instalasi Tenaga Listrik", "Teknik Elektronika Industri", "Teknik Otomasi Industri"]),
    _program("teknologi-rekayasa-mesin", "Teknologi Rekayasa Mesin", "D4", "Sekolah Vokasi", "vokasi", rv(95, 75, 30, 35, 45, 65), {"Matematika": 2, "Fisika": 2, "Bahasa Inggris": 1}, {"fisika": 0.35, "matematika": 0.2, "komputasi": 0.15, "bisnis": 0.15, "kimia": 0.15}, ["Teknisi mesin", "Supervisor produksi", "Maintenance", "Wirausaha"], "Vokasi untuk manufaktur, perawatan mesin, dan produksi.", tracks=["MIPA", "IPS", "Bahasa"], smk=["Teknik Pemesinan", "Teknik Mekanik Industri", "Teknik Pengelasan"]),
    _program("teknologi-rekayasa-konstruksi", "Teknologi Rekayasa Konstruksi", "D4", "Sekolah Vokasi", "vokasi", rv(90, 70, 30, 45, 50, 75), {"Matematika": 2, "Fisika": 2, "Bahasa Inggris": 1}, {"arsitektur": 0.35, "fisika": 0.25, "matematika": 0.2, "bumi": 0.1, "bisnis": 0.1}, ["Site engineer", "Drafter", "Pengawas proyek", "Kontraktor"], "Vokasi untuk pelaksanaan dan pengawasan konstruksi bangunan.", tracks=["MIPA", "IPS", "Bahasa"], smk=["Desain Pemodelan dan Informasi Bangunan", "Konstruksi Gedung", "Teknik Sipil"]),
    _program("d4-akuntansi", "Akuntansi", "D4", "Sekolah Vokasi", "vokasi", rv(25, 50, 20, 45, 60, 95), {"Matematika": 1.5, "Ekonomi": 1, "Bahasa Inggris": 1.5, "Bahasa Indonesia": 1}, {"akuntansi": 0.55, "ekonomi": 0.2, "bisnis": 0.15, "hukum": 0.05, "matematika": 0.05}, ["Staf akuntansi", "Auditor junior", "Staf pajak", "Pengelola keuangan"], "Vokasi akuntansi terapan untuk praktik keuangan dan perpajakan.", tracks=["MIPA", "IPS", "Bahasa"], smk=["Akuntansi", "Akuntansi dan Keuangan Lembaga", "Perbankan"]),
    _program("d4-bahasa-inggris", "Bahasa Inggris", "D4", "Sekolah Vokasi", "vokasi", rv(25, 65, 80, 65, 50, 55), {"Bahasa Inggris": 2.5, "Bahasa Indonesia": 1.5, "Sejarah": 0.5, "Sosiologi": 0.5}, {"bahasa": 0.55, "komunikasi": 0.2, "bisnis": 0.1, "seni": 0.1, "pendidikan": 0.05}, ["Penerjemah", "Staf administrasi", "Customer service internasional", "Content writer"], "Vokasi bahasa Inggris untuk komunikasi profesional dan penerjemahan.", tracks=["MIPA", "IPS", "Bahasa"], smk=["Bahasa Inggris", "Usaha Perjalanan Wisata", "Perhotelan"]),
]

def _roman(index: int) -> str:
    return ["I", "II", "III", "IV", "V", "VI"][min(index, 5)]


def generate_courses(program: dict[str, Any]) -> list[dict[str, Any]]:
    weights = program["cluster_weights"]
    counters: dict[str, int] = {}

    def pick(cluster: str) -> tuple[str, str]:
        used = counters.get(cluster, 0)
        counters[cluster] = used + 1
        pool = COURSE_POOLS[cluster]
        name = pool[used % len(pool)]
        if used >= len(pool):
            name = f"{name} {_roman((used // len(pool)) - 1)}"
        return name, cluster

    courses: list[dict[str, Any]] = []
    plan = {1: 2, 2: 3, 3: 5, 4: 5, 5: 5, 6: 5, 7: 4, 8: 1}
    eligible = {key: value for key, value in weights.items() if value >= 0.1} or dict(weights)
    for semester in range(1, 9):
        if semester in COMMON_COURSES:
            for name, credits in COMMON_COURSES[semester]:
                courses.append({"semester": semester, "name": name, "credits": credits, "cluster_slug": None})
        used: set[str] = set()
        for _ in range(plan[semester]):
            candidates = {key: value for key, value in eligible.items() if key not in used} or eligible
            cluster = max(candidates, key=lambda key: candidates[key])
            if len(used) >= len(eligible):
                used.clear()
            used.add(cluster)
            name, cluster_slug = pick(cluster)
            credits = 2 + (len(courses) % 3)
            courses.append({"semester": semester, "name": name, "credits": credits, "cluster_slug": cluster_slug})
    return courses


def generate_admissions(program: dict[str, Any]) -> list[dict[str, Any]]:
    seed = int(hashlib.md5(program["slug"].encode()).hexdigest()[:8], 16)
    total_capacity = 32 + seed % 48
    rows = []
    for idx, (jalur, share) in enumerate([("SNBP", 0.3), ("SNBT", 0.4), ("MANDIRI", 0.3)]):
        capacity = max(8, round(total_capacity * share))
        ratio = 2 + ((seed >> (idx * 5)) % 13)
        applicants = capacity * ratio
        rows.append(
            {
                "year": 2025,
                "jalur": jalur,
                "capacity": capacity,
                "applicants": applicants,
                "notes": "Angka ilustratif untuk demo; verifikasi ke portal SNPMB/UGM.",
                "is_illustrative": True,
            }
        )
    return rows
