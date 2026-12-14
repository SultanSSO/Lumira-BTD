"""Instrumen tes dan metadata klaster topik.

Butir disusun internal sebagai draf untuk MVP. Sebelum rilis publik, butir perlu
diuji validitas dan reliabilitasnya oleh psikolog/konselor, dan dibandingkan
dengan instrumen domain publik (O*NET Interest Profiler, IPIP) sesuai PRD.
"""

LIKERT = [
    {"value": 1, "label": "Sangat tidak setuju"},
    {"value": 2, "label": "Tidak setuju"},
    {"value": 3, "label": "Netral"},
    {"value": 4, "label": "Setuju"},
    {"value": 5, "label": "Sangat setuju"},
]

RIASEC_DIMENSIONS = {
    "R": {"name": "Realistis", "description": "Suka bekerja dengan alat, mesin, atau aktivitas fisik."},
    "I": {"name": "Investigatif", "description": "Suka meneliti, menganalisis, dan memecahkan masalah."},
    "A": {"name": "Artistik", "description": "Suka menciptakan karya dan mengekspresikan ide."},
    "S": {"name": "Sosial", "description": "Suka membantu, mengajar, dan bekerja dengan orang lain."},
    "E": {"name": "Enterprise", "description": "Suka memimpin, memengaruhi, dan berwirausaha."},
    "C": {"name": "Konvensional", "description": "Suka keteraturan, data, dan prosedur yang jelas."},
}

_RIASEC_ITEMS = {
    "R": [
        "Saya suka membongkar dan merakit benda untuk melihat cara kerjanya.",
        "Saya menikmati pekerjaan yang banyak bergerak dan menggunakan tangan.",
        "Saya tertarik menggunakan perkakas atau mesin.",
        "Saya suka bekerja di luar ruangan, di lapangan.",
        "Saya senang memperbaiki peralatan yang rusak.",
        "Saya lebih suka tugas praktik daripada teori.",
    ],
    "I": [
        "Saya suka mencari tahu penyebab suatu fenomena.",
        "Saya menikmati membaca artikel atau laporan ilmiah.",
        "Saya suka memecahkan soal yang menuntut logika.",
        "Saya tertarik melakukan eksperimen di laboratorium.",
        "Saya senang menganalisis data untuk menemukan pola.",
        "Saya suka mempelajari cara kerja alam dan teknologi.",
    ],
    "A": [
        "Saya suka menulis cerita, puisi, atau naskah.",
        "Saya menikmati kegiatan menggambar, mendesain, atau membuat visual.",
        "Saya tertarik bermain musik atau menyanyi.",
        "Saya senang menciptakan sesuatu yang belum pernah ada.",
        "Saya suka menghadiri pameran seni atau pertunjukan.",
        "Saya lebih suka tugas yang memberi ruang berekspresi.",
    ],
    "S": [
        "Saya suka membantu orang lain menyelesaikan masalahnya.",
        "Saya menikmati menjelaskan sesuatu sampai orang paham.",
        "Saya senang mendengarkan cerita dan keluh kesah orang lain.",
        "Saya tertarik ikut kegiatan sosial atau relawan.",
        "Saya suka bekerja dalam kelompok yang saling mendukung.",
        "Saya ingin pekerjaan yang berdampak langsung pada orang lain.",
    ],
    "E": [
        "Saya suka memimpin sebuah tim atau kegiatan.",
        "Saya menikmati bernegosiasi dan meyakinkan orang.",
        "Saya tertarik membangun usaha sendiri.",
        "Saya nyaman berbicara di depan banyak orang.",
        "Saya suka mengambil keputusan dengan cepat.",
        "Saya termotivasi oleh target dan persaingan.",
    ],
    "C": [
        "Saya suka mengatur data dalam tabel atau spreadsheet.",
        "Saya nyaman bekerja dengan angka dan perhitungan rinci.",
        "Saya suka mengikuti prosedur yang sudah jelas.",
        "Saya senang merapikan dokumen dan arsip.",
        "Saya suka membuat jadwal dan memastikan semuanya berjalan sesuai rencana.",
        "Saya teliti dalam memeriksa detail pekerjaan.",
    ],
}

RIASEC_ITEMS = [
    {"id": f"{dim.lower()}{idx + 1}", "dim": dim, "text": text}
    for dim, texts in _RIASEC_ITEMS.items()
    for idx, text in enumerate(texts)
]

BIGFIVE_TRAITS = {
    "O": {"name": "Keterbukaan", "description": "Terbuka pada ide dan pengalaman baru."},
    "C": {"name": "Keteraturan", "description": "Terorganisir, disiplin, dan teliti."},
    "E": {"name": "Ekstraversi", "description": "Mudah bergaul dan mendapat energi dari interaksi."},
    "A": {"name": "Keramahan", "description": "Peduli, mudah percaya, dan kooperatif."},
    "S": {"name": "Stabilitas Emosi", "description": "Tenang dan tahan terhadap tekanan."},
}

_BIGFIVE_ITEMS = {
    "O": [
        "Saya suka mencoba hal-hal yang belum pernah saya lakukan.",
        "Saya sering mendapat ide baru dari hal yang sederhana.",
        "Saya menikmati diskusi tentang seni, budaya, atau filsafat.",
        "Saya penasaran dengan cara berpikir orang dari latar belakang berbeda.",
    ],
    "C": [
        "Saya menyelesaikan tugas sesuai tenggat.",
        "Saya membuat rencana sebelum mengerjakan sesuatu.",
        "Barang dan catatan saya tersusun rapi.",
        "Saya memeriksa ulang pekerjaan sebelum dikumpulkan.",
    ],
    "E": [
        "Saya mudah memulai percakapan dengan orang baru.",
        "Saya merasa berenergi saat berada di keramaian.",
        "Saya suka menjadi orang pertama yang mencoba sesuatu di kelompok.",
        "Saya senang berbagi cerita di depan orang banyak.",
    ],
    "A": [
        "Saya mudah mempercayai orang lain.",
        "Saya berusaha memahami sudut pandang orang yang berbeda.",
        "Saya lebih suka mencari jalan tengah saat terjadi konflik.",
        "Saya bersedia menyisihkan waktu untuk membantu teman.",
    ],
    "S": [
        "Saya tetap tenang ketika menghadapi tekanan.",
        "Suasana hati saya tidak mudah berubah.",
        "Saya bisa berpikir jernih saat keadaan tidak sesuai rencana.",
        "Saya cepat pulih setelah mengalami kegagalan.",
    ],
}

BIGFIVE_ITEMS = [
    {"id": f"{trait.lower()}{idx + 1}", "trait": trait, "text": text}
    for trait, texts in _BIGFIVE_ITEMS.items()
    for idx, text in enumerate(texts)
]

CLUSTERS = [
    {
        "slug": "matematika",
        "name": "Matematika & Logika",
        "description": "Kalkulus, aljabar, pembuktian, dan penalaran formal.",
        "example_courses": ["Kalkulus", "Aljabar Linear", "Analisis Real"],
    },
    {
        "slug": "fisika",
        "name": "Fisika & Rekayasa",
        "description": "Mekanika, energi, gelombang, dan penerapannya pada teknologi.",
        "example_courses": ["Fisika Dasar", "Mekanika", "Termodinamika"],
    },
    {
        "slug": "kimia",
        "name": "Kimia & Material",
        "description": "Struktur zat, reaksi, bahan, dan proses laboratorium.",
        "example_courses": ["Kimia Organik", "Kimia Fisika", "Kimia Material"],
    },
    {
        "slug": "bio",
        "name": "Biologi & Makhluk Hidup",
        "description": "Sel, genetika, ekologi, dan proses kehidupan.",
        "example_courses": ["Biologi Sel", "Genetika", "Ekologi"],
    },
    {
        "slug": "bumi",
        "name": "Bumi & Lingkungan",
        "description": "Geologi, iklim, ruang, dan dinamika lingkungan.",
        "example_courses": ["Geologi Dasar", "Klimatologi", "Penginderaan Jauh"],
    },
    {
        "slug": "komputasi",
        "name": "Komputer & Data",
        "description": "Pemrograman, algoritma, sistem, dan kecerdasan artifisial.",
        "example_courses": ["Algoritma", "Basis Data", "Pembelajaran Mesin"],
    },
    {
        "slug": "ekonomi",
        "name": "Ekonomi & Keuangan",
        "description": "Pasar, kebijakan ekonomi, keuangan, dan pembangunan.",
        "example_courses": ["Mikroekonomi", "Makroekonomi", "Ekonometrika"],
    },
    {
        "slug": "bisnis",
        "name": "Manajemen & Bisnis",
        "description": "Strategi, pemasaran, operasi, dan kewirausahaan.",
        "example_courses": ["Manajemen Pemasaran", "Manajemen Operasi", "Kewirausahaan"],
    },
    {
        "slug": "hukum",
        "name": "Hukum & Regulasi",
        "description": "Norma, peradilan, kontrak, dan kebijakan publik.",
        "example_courses": ["Hukum Pidana", "Hukum Perdata", "Hukum Tata Negara"],
    },
    {
        "slug": "politik",
        "name": "Politik & Kebijakan",
        "description": "Kekuasaan, pemerintahan, diplomasi, dan analisis kebijakan.",
        "example_courses": ["Ilmu Politik", "Kebijakan Publik", "Hubungan Internasional"],
    },
    {
        "slug": "komunikasi",
        "name": "Komunikasi & Media",
        "description": "Pesan, media, jurnalistik, dan hubungan publik.",
        "example_courses": ["Teori Komunikasi", "Jurnalistik", "Public Relations"],
    },
    {
        "slug": "bahasa",
        "name": "Bahasa & Sastra",
        "description": "Linguistik, sastra, penerjemahan, dan budaya teks.",
        "example_courses": ["Linguistik", "Teori Sastra", "Penerjemahan"],
    },
    {
        "slug": "sejarah",
        "name": "Sejarah & Filsafat",
        "description": "Masa lalu, gagasan besar, logika, dan refleksi kritis.",
        "example_courses": ["Sejarah Indonesia", "Filsafat Ilmu", "Logika"],
    },
    {
        "slug": "seni",
        "name": "Seni & Desain",
        "description": "Visual, estetika, media, dan proses kreatif.",
        "example_courses": ["Dasar Desain", "Estetika", "Desain Komunikasi Visual"],
    },
    {
        "slug": "psikologi",
        "name": "Psikologi & Perilaku",
        "description": "Pikiran, emosi, perilaku manusia, dan pengukurannya.",
        "example_courses": ["Psikologi Umum", "Psikologi Sosial", "Psikometri"],
    },
    {
        "slug": "pertanian",
        "name": "Pertanian & Pangan",
        "description": "Tanah, tanaman, ternak, pangan, dan sistem pertanian.",
        "example_courses": ["Agronomi", "Ilmu Tanah", "Teknologi Pangan"],
    },
    {
        "slug": "klinik",
        "name": "Klinik & Kesehatan",
        "description": "Tubuh manusia, penyakit, perawatan, dan kesehatan publik.",
        "example_courses": ["Anatomi", "Farmakologi", "Epidemiologi"],
    },
    {
        "slug": "arsitektur",
        "name": "Arsitektur & Perencanaan",
        "description": "Bangunan, ruang kota, struktur, dan desain lingkungan.",
        "example_courses": ["Perancangan Arsitektur", "Struktur Bangunan", "Perencanaan Kota"],
    },
    {
        "slug": "akuntansi",
        "name": "Akuntansi & Audit",
        "description": "Pencatatan keuangan, pelaporan, audit, dan perpajakan.",
        "example_courses": ["Akuntansi Keuangan", "Audit", "Perpajakan"],
    },
    {
        "slug": "pendidikan",
        "name": "Pendidikan & Sosial",
        "description": "Cara orang belajar, mengajar, dan kebijakan sosial.",
        "example_courses": ["Psikologi Pendidikan", "Kurikulum", "Evaluasi Pembelajaran"],
    },
]
