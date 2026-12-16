"""
Structured educational content for VIDYA Modules:
- Module 1: Daily Dharma Reflections
- Module 3: Tri Hita Karana Learning Topics (Parahyangan, Pawongan, Palemahan)
- Module 4: Case-Based Learning Scenarios
- Module 5: Adaptive Knowledge Assessments (MCQ, True/False, Scenario; Easy/Medium/Hard)
- Module 7: Dharma Action Practical Activities
- Section 10: RAG Evaluation Benchmark Suite
"""

from typing import Any, Dict, List

SEED_DAILY_REFLECTIONS: List[Dict[str, Any]] = [
    {
        "pillar": "parahyangan",
        "sanskrit_quote": "Devan bhavayatanena te deva bhavayantu vah, parasparam bhavayantah sreyah param avapsyatha.",
        "translation_id": "Dengan Yadnya peliharalah keteraturan suci semesta, dan keteraturan itu akan memelihara dirimu; dengan saling memelihara satu sama lain, engkau mencapai kebaikan tertinggi.",
        "source_citation": "Bhagavad Gita III.11",
        "reflection_message": "Bhakti kepada Tuhan tidak berhenti pada doa pribadi, tetapi tampak dari ketulusan kita menjaga keseimbangan hidup melalui karya yang jujur dan tanpa pamrih.",
        "daily_practice_tip": "Awali aktivitas hari ini dengan doa hening 2 menit dan niatkan pekerjaan atau belajar Anda sebagai persembahan tulus (Karma Yoga).",
    },
    {
        "pillar": "pawongan",
        "sanskrit_quote": "Sa ya eso 'nima aitad atmyam idam sarvam, tat satyam, sa atma, tat tvam asi svetaketo.",
        "translation_id": "Intisari halus itu menjiwai seluruh semesta ini; Ia adalah Kebenaran, Ia adalah Atman, dan Engkau adalah Itu (Tat Twam Asi).",
        "source_citation": "Chandogya Upanishad VI.8.7",
        "reflection_message": "Setiap orang yang kita temui hari ini membawa percikan suci kehidupan yang sama. Menghormati martabat sesama adalah bentuk penghormatan kepada Sang Pencipta.",
        "daily_practice_tip": "Praktikkan Wacika Parisudha hari ini: dengarkan lawan bicara dengan empati penuh dan hindari ucapan yang merendahkan di dunia nyata maupun ruang digital.",
    },
    {
        "pillar": "palemahan",
        "sanskrit_quote": "Mata bhumih putro aham prthivyah.",
        "translation_id": "Bumi adalah Ibuku, dan aku adalah putra dari Ibu Pertiwi.",
        "source_citation": "Atharvaveda XII.1.12 (Bhumi Sukta)",
        "reflection_message": "Sebagaimana seorang anak merawat ibunya dengan penuh kasih, demikian pula manusia berkewajiban menjaga tanah, air, udara, dan pepohonan dari kerusakan.",
        "daily_practice_tip": "Kurangi minimal satu penggunaan plastik sekali pakai hari ini dan pilah sampah organik serta anorganik di rumah atau kampus Anda.",
    },
]


SEED_LEARNING_TOPICS: List[Dict[str, Any]] = [
    # ================= PARAHYANGAN =================
    {
        "pillar": "parahyangan",
        "slug": "tattwa-sraddha-dan-bhakti-dalam-parahyangan",
        "title": "Tattwa, Panca Sraddha, dan Bhakti Sejati",
        "subtitle": "Memahami fondasi filosofis ketuhanan Hindu dan kesadaran spiritual sehari-hari",
        "difficulty": "beginner",
        "order_index": 1,
        "estimated_minutes": 15,
        "introduction": "Parahyangan merupakan pilar pertama Tri Hita Karana yang menekankan keharmonisan hubungan vertikal antara manusia (Bhuana Alit) dengan Tuhan Yang Maha Esa (Ida Sang Hyang Widhi Wasa / Brahman). Hubungan ini bukan didasari ketakutan, melainkan kesadaran filosofis (Tattwa) dan cinta kasih yang tulus (Bhakti).",
        "concept_explanation": "Dalam pendidikan agama Hindu, kerangka ajaran bertumpu pada tiga aspek yang menyatu: Tattwa (filsafat kebenaran), Susila (etika), dan Acara (praktik keagamaan). Fondasi Tattwa dalam Parahyangan dirangkum dalam Panca Sraddha—lima keyakinan dasar terhadap Brahman, Atman, Karmaphala, Punarbhawa, dan Moksa.\n\nBhakti yang matang tidak memisahkan ritual dari moralitas. Sebagaimana ditegaskan dalam Bhagavad Gita XII.13-14, seorang bhakta yang dikasihi Tuhan adalah pribadi yang bebas dari kebencian terhadap seluruh makhluk, rendah hati, mampu mengendalikan diri, dan teguh keyakinannya.",
        "philosophical_references_json": [
            {
                "source": "Bhagavad Gita XII.13-14",
                "type": "primary_scripture",
                "insight": "Kualitas bhakti kepada Tuhan tercermin melalui ketiadaan kebencian (advesta sarva-bhutanam), persahabatan, welas asih, dan ketenangan batin.",
            },
            {
                "source": "Filsafat Hindu: Tattwa, Panca Sraddha, dan Purusartha",
                "type": "academic_interpretation",
                "insight": "Kesatuan Tattwa, Susila, dan Acara mencegah praktik beragama jatuh menjadi ritualisme mekanis tanpa pemaknaan batin.",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Doa Tri Sandhya dan Kesadaran Diri",
                "description": "Melaksanakan sembahyang dengan memahami arti mantra penyucian batin, bukan sekadar rutinitas tergesa-gesa.",
            },
            {
                "title": "Kejujuran Akademik & Profesional sebagai Bhakti",
                "description": "Menolak kecurangan saat ujian atau bekerja karena menyadari hukum Karmaphala dan kehadiran Tuhan yang Wyapi-Wyapaka.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Refleksi Konseptual: Mengapa pelaksanaan Acara (upacara/ritual) perlu disertai pemahaman Tattwa dan pengamalan Susila? Tuliskan contoh nyata dalam kehidupan Anda sebagai pelajar atau masyarakat.",
            "guiding_keywords": ["tattwa", "susila", "ketulusan", "makna", "perilaku"],
        },
        "related_tutor_questions_json": [
            "Apa hubungan antara Panca Sraddha dengan pilar Parahyangan?",
            "Bagaimana ciri bhakta yang mulia menurut Bhagavad Gita Bab XII?",
            "Mengapa Tattwa, Susila, dan Acara diibaratkan sebagai satu kesatuan utuh?",
        ],
    },
    {
        "pillar": "parahyangan",
        "slug": "yadnya-hari-suci-dan-tanggung-jawab-spiritual",
        "title": "Makna Yadnya, Hari Suci Hindu, dan Kesucian Tempat Ibadah",
        "subtitle": "Menghayati Satvika Yadnya, makna filosofis Hari Suci Nyepi, dan etika di tempat suci",
        "difficulty": "intermediate",
        "order_index": 2,
        "estimated_minutes": 18,
        "introduction": "Yadnya sering disalahpahami hanya sebagai upacara besar yang membutuhkan biaya tinggi. Padahal, pustaka suci Hindu menjelaskan Yadnya sebagai setiap pengorbanan suci yang dilakukan secara tulus ikhlas, sadar makna, dan selaras dengan dharma demi memelihara keseimbangan semesta.",
        "concept_explanation": "Dalam Bhagavad Gita III.10-14 dijelaskan konsep Cakra Yadnya—bahwa manusia, alam, dan keteraturan kosmik saling menopang melalui semangat memberi tanpa pamrih. Berdasarkan kualitas batinnya, Satvika Yadnya adalah persembahan yang tulus sesuai kemampuan dan berlandaskan sastra, tanpa keinginan pamer.\n\nDemikian pula perayaan hari suci seperti Nyepi dengan Catur Brata Penyepian (Amati Geni, Amati Karya, Amati Lelungan, Amati Lelanguan) mendidik umat untuk melakukan introspeksi batin (mulat sarira), mengendalikan hawa nafsu, sekaligus menghormati ketenangan ruang bersama dan pemulihan alam.",
        "philosophical_references_json": [
            {
                "source": "Bhagavad Gita III.10-14",
                "type": "primary_scripture",
                "insight": "Cakra Yadnya mengajarkan siklus timbal balik spiritual dan ekologis yang memelihara keberlangsungan hidup seluruh makhluk.",
            },
            {
                "source": "Pedoman Kesucian Tempat Suci & Etika Yadnya",
                "type": "customary_guideline",
                "insight": "Kemegahan materi upacara tidak menentukan nilai spiritual bhakti; ketulusan, kesucian batin, dan kebersihan tempat suci adalah yang utama.",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Etika Sembahyang di Pura",
                "description": "Menjaga ketenangan batin, tidak membuat konten media sosial yang mengganggu kekhusyukan umat, dan membawa pulang sampah pembungkus sarana sembahyang.",
            },
            {
                "title": "Jnana Yadnya dalam Pendidikan",
                "description": "Berbagi ilmu pengetahuan dan membimbing teman belajar dengan tulus sebagai wujud persembahan pengetahuan suci.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Identifikasi Praktis: Sebutkan bagaimana keempat pantangan dalam Catur Brata Penyepian dapat dilatih sebagai kebiasaan pengendalian diri di era digital sehari-hari!",
            "guiding_keywords": ["amati geni", "pengendalian diri", "introspeksi", "hening", "ketulusan"],
        },
        "related_tutor_questions_json": [
            "Apa yang dimaksud dengan Cakra Yadnya dalam Bhagavad Gita Bab III?",
            "Apa makna filosofis Catur Brata Penyepian bagi pengendalian diri?",
            "Bagaimana penerapan Satvika Yadnya yang ramah lingkungan (Green Yadnya)?",
        ],
    },
    {
        "pillar": "parahyangan",
        "slug": "integrasi-catur-purusartha-dan-disiplin-spiritual",
        "title": "Catur Purusartha dan Tanggung Jawab Spiritual Modern",
        "subtitle": "Menyelaraskan Dharma, Artha, Kama, dan Moksa di tengah tantangan zaman",
        "difficulty": "advanced",
        "order_index": 3,
        "estimated_minutes": 20,
        "introduction": "Spiritualitas Hindu tidak menolak kemajuan ilmu pengetahuan, teknologi, maupun kesejahteraan ekonomi. Melalui kerangka Catur Purusartha, agama Hindu memberikan kompas etis agar kemajuan duniawi tetap berpijak pada kesadaran spiritual.",
        "concept_explanation": "Catur Purusartha merumuskan empat tujuan hidup manusia yang utuh: Dharma (kebenaran dan kebajikan moral), Artha (kecukupan materi dan sumber daya), Kama (kebahagiaan estetis dan pemenuhan kebutuhan yang wajar), serta Moksa (kebebasan rohani dan kedamaian batin tertinggi).\n\nUrutan ini bersifat filosofis: Dharma diletakkan paling awal sebagai fondasi yang memandu cara seseorang memperoleh Artha dan menikmati Kama. Sebagaimana diajarkan dalam Isha Upanishad Mantra 1 (Tena tyaktena bhunjitha ma grdhah), manusia hendaknya mencukupi kebutuhan hidup dengan penuh kesadaran tanpa keserakahan.",
        "philosophical_references_json": [
            {
                "source": "Isha Upanishad Mantra 1",
                "type": "primary_scripture",
                "insight": "Segala sesuatu di semesta diliputi Tuhan; nikmatilah hidup dengan semangat kecukupan dan jangan merampas hak pihak lain dengan keserakahan.",
            },
            {
                "source": "Filsafat Hindu: Tattwa, Panca Sraddha, dan Purusartha",
                "type": "academic_interpretation",
                "insight": "Pencapaian kesejahteraan duniawi (Jagadhita) dan kebebasan rohani (Moksa) berjalan beriringan ketika Artha dan Kama dikendalikan oleh Dharma.",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Etika Kewirausahaan Berlandaskan Dharma",
                "description": "Membangun usaha yang jujur, memberi upah adil bagi pekerja, dan tidak merusak lingkungan demi keuntungan jangka pendek.",
            },
            {
                "title": "Keseimbangan Batin Digital (Svadhyaya & Dhyana)",
                "description": "Menyediakan waktu hening untuk refleksi diri setiap hari agar tidak terjebak kecemasan komparasi sosial.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Studi Reflektif: Berikan satu contoh keputusan karier atau keuangan di mana prinsip Dharma harus menjadi pengendali atas Artha dan Kama!",
            "guiding_keywords": ["dharma", "artha", "kama", "kejujuran", "keberlanjutan"],
        },
        "related_tutor_questions_json": [
            "Mengapa Dharma menjadi landasan bagi Artha dan Kama dalam Catur Purusartha?",
            "Bagaimana ajaran Isha Upanishad Mantra 1 mencegah sikap serakah?",
        ],
    },
    # ================= PAWONGAN =================
    {
        "pillar": "pawongan",
        "slug": "tat-twam-asi-dan-ahimsa-fondasi-kemanusiaan",
        "title": "Tat Twam Asi dan Ahimsa: Fondasi Etika Kemanusiaan",
        "subtitle": "Membangun empati universal, anti-kekerasan, dan penghormatan martabat sesama",
        "difficulty": "beginner",
        "order_index": 1,
        "estimated_minutes": 15,
        "introduction": "Pawongan adalah pilar kedua Tri Hita Karana yang mengatur keharmonisan hubungan antarmanusia. Mengapa manusia wajib saling mengasihi dan menghormati? Filsafat Hindu menjawab pertanyaan ini dari akar ontologis terdalam melalui ajaran Tat Twam Asi.",
        "concept_explanation": "Bersumber dari Chandogya Upanishad VI.8.7, Mahavakya 'Tat Twam Asi' berarti 'Engkau adalah Itu'—menegaskan bahwa percikan hidup suci (Atman) di dalam diri setiap manusia berasal dari sumber Ilahi yang tunggal. Konsekuensi etisnya sangat jelas: merendahkan atau menyakiti orang lain berarti mencederai kesucian diri sendiri.\n\nPrinsip ini diwujudkan secara nyata melalui Ahimsa (anti-kekerasan). Dalam Sarasamuccaya Sloka 135 disebutkan 'Ahimsa Paramo Dharmah'—tidak menyakiti makhluk lain melalui pikiran, ucapan, maupun tindakan adalah kebajikan dharma tertinggi. Dalam Bhagavad Gita V.18, orang berpengetahuan sejati (Vidya) senantiasa memandang semua makhluk dengan kesetaraan dan kerendahan hati (Sama-darsinah).",
        "philosophical_references_json": [
            {
                "source": "Chandogya Upanishad VI.8.7",
                "type": "primary_scripture",
                "insight": "Mahavakya Tat Twam Asi menjadi dasar kesatuan spiritual dan empati universal antarmanusia.",
            },
            {
                "source": "Bhagavad Gita V.18 & Sarasamuccaya Sloka 135",
                "type": "primary_scripture",
                "insight": "Pengetahuan sejati melahirkan kerendahan hati, kesetaraan pandangan, dan komitmen menolak kekerasan (Ahimsa).",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Mencegah Perundungan (Bullying) di Sekolah & Kampus",
                "description": "Membela teman yang dikucilkan dan menolak ikut menyebarkan ejekan di grup percakapan karena menghargai martabat sesama.",
            },
            {
                "title": "Pelayanan Kemanusiaan Lintas Identitas",
                "description": "Membantu korban bencana atau warga yang kesulitan tanpa memandang latar belakang suku, agama, atau status sosial.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Latihan Empati: Bagaimana prinsip Tat Twam Asi membantu kita merespons perbedaan pendapat yang tajam tanpa jatuh pada kebencian atau kekerasan verbal?",
            "guiding_keywords": ["tat twam asi", "ahimsa", "empati", "dialog", "menghormati"],
        },
        "related_tutor_questions_json": [
            "Apa arti dan sumber pustaka suci ajaran Tat Twam Asi?",
            "Bagaimana hubungan antara Ahimsa dalam Sarasamuccaya dengan pencegahan perundungan?",
            "Apa makna Sama-darsinah dalam Bhagavad Gita V.18?",
        ],
    },
    {
        "pillar": "pawongan",
        "slug": "susila- dan-tri-kaya-parisudha-etika-komunikasi".replace(" ", ""),
        "title": "Susila dan Tri Kaya Parisudha dalam Interaksi Sosial",
        "subtitle": "Menyucikan pikiran (Manacika), perkataan (Wacika), dan perbuatan (Kayika)",
        "difficulty": "intermediate",
        "order_index": 2,
        "estimated_minutes": 16,
        "introduction": "Keharmonisan sosial dalam Pawongan dimulai dari disiplin etika personal. Kitab Sarasamuccaya merumuskan panduan praktis bernama Tri Kaya Parisudha agar pikiran, ucapan, dan tindakan manusia membawa kebaikan bagi masyarakat.",
        "concept_explanation": "Sarasamuccaya Sloka 2 mengingatkan bahwa keistimewaan lahir sebagai manusia adalah kemampuan sadar untuk memilih perbuatan baik (subhakarma) dan melebur kecenderungan buruk (asubhakarma). Dalam Sloka 73-80, disiplin tersebut dirinci menjadi tiga:\n1. Manacika Parisudha: Menjaga kejernihan pikiran dari sifat iri hati, dengki, prasangka buruk, dan niat mencelakai orang lain.\n2. Wacika Parisudha: Menjaga kemurnian tutur kata—tidak berkata kasar, tidak memfitnah, tidak menyebar disinformasi/hoaks, dan menepati janji.\n3. Kayika Parisudha: Menjaga keluhuran tindakan nyata—tidak menyakiti, tidak mengambil hak orang lain, dan giat menolong sesama.",
        "philosophical_references_json": [
            {
                "source": "Sarasamuccaya Sloka 2 & Sloka 73-80",
                "type": "primary_scripture",
                "insight": "Kemuliaan manusia terletak pada kesanggupan menyelaraskan pikiran, ucapan, dan perbuatan ke dalam kebajikan (subhakarma).",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Literasi & Etika Ruang Digital (Wacika Parisudha)",
                "description": "Memverifikasi kebenaran berita sebelum membagikannya dan menyampaikan kritik secara santun serta konstruktif.",
            },
            {
                "title": "Integritas Amanah Organisasi (Kayika Parisudha)",
                "description": "Mengelola dana kegiatan mahasiswa atau masyarakat secara transparan dan akuntabel.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Refleksi Diri: Di antara Manacika, Wacika, dan Kayika Parisudha, aspek mana yang menurut Anda paling menantang untuk dijaga di era media sosial saat ini, dan apa langkah praktis Anda?",
            "guiding_keywords": ["manacika", "wacika", "kayika", "media sosial", "hoaks", "santun"],
        },
        "related_tutor_questions_json": [
            "Jelaskan tiga bagian Tri Kaya Parisudha menurut kitab Sarasamuccaya!",
            "Bagaimana menerapkan Wacika Parisudha dalam komunikasi di media sosial?",
        ],
    },
    {
        "pillar": "pawongan",
        "slug": "gotong-royong-menyama-braya-dan-harmoni-multikultural",
        "title": "Gotong Royong, Menyama Braya, dan Masyarakat Multikultural",
        "subtitle": "Merawat persaudaraan, musyawarah, dan toleransi di tengah kemajemukan",
        "difficulty": "intermediate",
        "order_index": 3,
        "estimated_minutes": 18,
        "introduction": "Indonesia adalah masyarakat majemuk yang kaya akan keberagaman agama, suku, bahasa, dan tradisi. Pilar Pawongan mengajarkan cara membangun kohesi sosial melalui semangat kekeluargaan, gotong royong, dan penghormatan timbal balik.",
        "concept_explanation": "Secara universal, filsafat Hindu mengenal semboyan 'Vasudhaiva Kutumbakam' (seluruh penghuni bumi adalah satu keluarga). Dalam konteks kearifan lokal masyarakat Bali, nilai universal tersebut hidup dalam tradisi 'Menyama Braya' (menganggap sesama warga sebagai saudara) serta asas musyawarah 'Paras-Paros Sarpanaya, Salunglung Sabayantaka' (saling menghargai dalam suka maupun duka).\n\nPenting dipahami dalam tata kelola pengetahuan agama: bentuk adat gotong royong di tiap daerah (seperti ngayah atau banjar di Bali, mapalus, atau gugur gunung di daerah lain) bersifat kontekstual sesuai desa-kala-patra, namun semuanya berakar pada prinsip etika Hindu yang sama: pelayanan sosial (Seva), keadilan, dan penolakan terhadap intoleransi.",
        "philosophical_references_json": [
            {
                "source": "Pedoman Kerukunan Sosial & Masyarakat Multikultural",
                "type": "customary_guideline",
                "insight": "Penyelesaian konflik sosial dilakukan melalui musyawarah setara, komunikasi nir-kekerasan, dan semangat persaudaraan lintas identitas.",
            },
            {
                "source": "Falsafah Tri Hita Karana Bab III (Pawongan)",
                "type": "academic_interpretation",
                "insight": "Vasudhaiva Kutumbakam dan Menyama Braya memperkuat solidaritas sosial dalam masyarakat multikultural.",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Kolaborasi Lintas Iman di Lingkungan Tempat Tinggal",
                "description": "Saling menjaga ketertiban dan keamanan lingkungan saat umat beragama lain melaksanakan hari besar keagamaannya.",
            },
            {
                "title": "Musyawarah Penyelesaian Konflik Warga",
                "description": "Mengutamakan dialog terbuka dan mufakat yang adil ketika terjadi kesalahpahaman antarwarga.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Rencana Kolaborasi: Tuliskan satu bentuk kegiatan gotong royong atau solidaritas lintas budaya/agama yang dapat dilakukan di lingkungan tempat tinggal atau kampus Anda!",
            "guiding_keywords": ["gotong royong", "toleransi", "musyawarah", "persaudaraan", "multikultural"],
        },
        "related_tutor_questions_json": [
            "Bagaimana nilai Menyama Braya dan Vasudhaiva Kutumbakam memperkuat toleransi?",
            "Apa perbedaan antara prinsip etika Hindu universal dengan tradisi adat lokal (desa-kala-patra)?",
        ],
    },
    # ================= PALEMAHAN =================
    {
        "pillar": "palemahan",
        "slug": "filosofi-ekologi-hindu-dan-kearifan-subak",
        "title": "Filosofi Ekologi Hindu dan Kearifan Sistem Subak",
        "subtitle": "Memahami Bhuana Agung, Bhumi Sukta, dan tata kelola air berkelanjutan",
        "difficulty": "beginner",
        "order_index": 1,
        "estimated_minutes": 17,
        "introduction": "Palemahan adalah pilar ketiga Tri Hita Karana yang menegaskan kewajiban manusia merawat keharmonisan dengan alam lingkungan. Dalam pandangan Hindu, manusia (Bhuana Alit) dan alam semesta (Bhuana Agung) tersusun dari lima unsur dasar yang sama (Panca Maha Bhuta).",
        "concept_explanation": "Atharvaveda XII.1.12 (Bhumi Sukta) menyatakan deklarasi ekologis yang sangat mendalam: 'Mata bhumih putro aham prthivyah' (Bumi adalah Ibuku, dan aku adalah putra dari Ibu Pertiwi). Alam tidak dipandang sebagai objek mati untuk dikuras habis, melainkan ruang hidup yang menopang seluruh makhluk.\n\nSalah satu contoh implementasi nyata Tri Hita Karana dalam tata kelola ekosistem adalah sistem irigasi tradisional Subak di Bali (diakui UNESCO tahun 2012). Subak mengintegrasikan penghormatan spiritual atas anugerah kesuburan (Parahyangan), pembagian air secara adil dan musyawarah antarpetani (Pawongan), serta konservasi daerah aliran sungai dari hutan hulu hingga sawah terasering (Palemahan).",
        "philosophical_references_json": [
            {
                "source": "Atharvaveda XII.1.12 & XII.1.35 (Bhumi Sukta)",
                "type": "primary_scripture",
                "insight": "Relasi manusia dan bumi adalah relasi anak dengan ibu; pemanfaatan alam wajib disertai pemulihan agar tidak merusak titik vital ekosistem.",
            },
            {
                "source": "Kearifan Ekologis Bali: Sistem Subak",
                "type": "academic_interpretation",
                "insight": "Subak merupakan model sosio-ekologis kontekstual Bali yang menyatukan keadilan distribusi air dan pelestarian hidrologi.",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Konservasi Air Bersih Rumah Tangga",
                "description": "Menghemat penggunaan air tanah, membuat sumur resapan/biopori, dan tidak mencemari saluran air dengan limbah kimia.",
            },
            {
                "title": "Mendukung Pertanian Lokal Berkelanjutan",
                "description": "Menghargai pangan lokal, mengurangi pemborosan makanan (food waste), dan menjaga kelestarian lahan produktif.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Analisis Sistem: Jelaskan bagaimana ketiga pilar Tri Hita Karana (Parahyangan, Pawongan, Palemahan) bekerja secara serentak di dalam sistem Subak!",
            "guiding_keywords": ["subak", "air", "keadilan", "ekosistem", "bhumi sukta"],
        },
        "related_tutor_questions_json": [
            "Apa bunyi dan makna ekologis Atharvaveda Bhumi Sukta XII.1.12?",
            "Bagaimana sistem Subak menerapkan ketiga pilar Tri Hita Karana sekaligus?",
        ],
    },
    {
        "pillar": "palemahan",
        "slug": "tumpek-wariga-sad-kertih-dan-konservasi-biodiversitas",
        "title": "Tumpek Wariga, Sad Kertih, dan Konservasi Keanekaragaman Hayati",
        "subtitle": "Etika pelestarian flora, hutan (Wana Kertih), sumber air (Danu Kertih), dan laut (Segara Kertih)",
        "difficulty": "intermediate",
        "order_index": 2,
        "estimated_minutes": 18,
        "introduction": "Pelestarian keanekaragaman hayati (biodiversitas) bukan sekadar isu teknis lingkungan, melainkan bagian integral dari kesadaran dharma. Tradisi tekstual Lontar maupun ritual ekologis Hindu mengajarkan penghormatan aktif terhadap tumbuh-tumbuhan, satwa, hutan, dan perairan.",
        "concept_explanation": "Dalam tradisi Hindu di Bali, perayaan Tumpek Wariga (Tumpek Uduh) merupakan ungkapan syukur kepada Tuhan (manifestasi Sang Hyang Sangkara) atas kehidupan tumbuh-tumbuhan yang menyediakan oksigen dan pangan. Umat tidak menyembah pohon sebagai Tuhan, melainkan memuliakan anugerah kehidupan pada flora melalui perawatan dan penanaman pohon.\n\nLebih luas lagi, naskah Lontar Purana Bali mengajarkan Sad Kertih—enam pilar penyucian dan pelestarian yang mencakup Atma Kertih, Jana Kertih, Danu Kertih (konservasi air tawar/sungai/danau), Segara Kertih (konservasi pesisir & laut), Wana Kertih (konservasi hutan & biodiversitas), dan Jagat Kertih.",
        "philosophical_references_json": [
            {
                "source": "Yajurveda XXXVI.17 (Shanti Mantra)",
                "type": "primary_scripture",
                "insight": "Doa kedamaian Veda mencakup kedamaian bagi bumi, air, tanaman obat (osadhayah), dan pepohonan hutan (vanaspatayah).",
            },
            {
                "source": "Kajian Lontar Purana Bali: Sad Kertih & Kearifan Tumpek Wariga",
                "type": "traditional_lontar",
                "insight": "Wana Kertih, Danu Kertih, dan Segara Kertih memberikan kerangka kearifan lokal Nusantara untuk perlindungan biodiversitas darat dan perairan.",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Gerakan Menanam Pohon Lokal & Tanaman Produktif",
                "description": "Menanam pohon peneduh atau tanaman obat keluarga di pekarangan dan merawatnya secara berkelanjutan.",
            },
            {
                "title": "Perlindungan Ekosistem Sungai dan Pesisir",
                "description": "Terlibat dalam pembersihan mangrove dan sungai serta menolak perburuan satwa dilindungi.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Pemetaan Ekologis: Pilih salah satu dari Wana Kertih, Danu Kertih, atau Segara Kertih, lalu identifikasi satu masalah lingkungan di daerah Anda dan solusi konkretnya!",
            "guiding_keywords": ["wana kertih", "danu kertih", "segara kertih", "tumpek wariga", "pohon"],
        },
        "related_tutor_questions_json": [
            "Apa makna edukatif dan ekologis perayaan Tumpek Wariga?",
            "Jelaskan keenam unsur Sad Kertih dalam naskah Lontar Purana Bali!",
        ],
    },
    {
        "pillar": "palemahan",
        "slug": "pengelolaan-sampah-green-yadnya-dan-hidup-berkelanjutan",
        "title": "Pengelolaan Sampah, Green Yadnya, dan Gaya Hidup Berkelanjutan",
        "subtitle": "Mentransformasi nilai Palemahan menjadi kebiasaan ekologis harian yang terukur",
        "difficulty": "intermediate",
        "order_index": 3,
        "estimated_minutes": 16,
        "introduction": "Tantangan paling nyata terhadap pilar Palemahan di masyarakat modern adalah krisis timbulan sampah plastik dan pencemaran lingkungan. Bagaimana nilai Tri Hita Karana menjawab persoalan praktis pengelolaan sampah di rumah, kampus, dan tempat ibadah?",
        "concept_explanation": "Kajian akademik dan pedoman keagamaan kontemporer menekankan konsep 'Green Yadnya' dan pengelolaan sampah berbasis sumber. Membuang sampah plastik atau limbah ke sungai bertentangan langsung dengan prinsip Danu Kertih dan kesucian Palemahan.\n\nLangkah transformasi praktis meliputi:\n1. Pengurangan dari Hulu (Reduce): Mengganti kantong dan kemasan plastik sekali pakai pada kegiatan sosial maupun keagamaan dengan bahan alami seperti daun pisang, bambu, dan janur.\n2. Pemilahan Berbasis Sumber: Memisahkan sampah organik (sisa makanan, bunga, canang, dedaunan) untuk diolah menjadi kompos/eco-enzyme, dari sampah anorganik daur ulang dan residu.\n3. Konsumsi Berkesadaran: Menerapkan etika Isha Upanishad (kecukupan tanpa pemborosan energi, listrik, air, dan pangan).",
        "philosophical_references_json": [
            {
                "source": "Kajian Lontar Sad Kertih & Pedoman Green Yadnya",
                "type": "customary_guideline",
                "insight": "Pemilahan limbah organik upacara untuk dikomposkan dan penghentian plastik sekali pakai menjaga kesucian tempat suci sekaligus kelestarian alam.",
            },
            {
                "source": "Jurnal Pendidikan Hindu: Implementasi THK & Krisis Iklim",
                "type": "academic_interpretation",
                "insight": "Aksi ekologis nyata berbasis sumber mengubah pengetahuan filosofis Palemahan menjadi karakter keberlanjutan.",
            },
        ],
        "real_life_examples_json": [
            {
                "title": "Pengomposan Limbah Organik Rumah Tangga & Canang",
                "description": "Menyediakan lubang biopori atau komposter untuk mengembalikan sisa organik ke tanah secara bersih dan bermartabat.",
            },
            {
                "title": "Kampus & Kegiatan Komunitas Bebas Plastik Sekali Pakai",
                "description": "Mewajibkan penggunaan botol minum guna ulang (tumbler) pada setiap kegiatan kemahasiswaan dan sosial.",
            },
        ],
        "interactive_activity_json": {
            "prompt": "Audit Kebiasaan Harian: Sebutkan dua jenis sampah yang paling sering Anda hasilkan dalam seminggu terakhir dan bagaimana strategi Anda mengurangi atau mengolahnya berdasarkan prinsip Palemahan!",
            "guiding_keywords": ["pemilahan", "organik", "plastik", "kompos", "berkelanjutan"],
        },
        "related_tutor_questions_json": [
            "Bagaimana penerapan Green Yadnya dalam pengelolaan sampah kegiatan keagamaan?",
            "Mengapa membuang limbah ke sungai bertentangan dengan ajaran Sad Kertih dan Palemahan?",
        ],
    },
]


SEED_CASE_STUDIES: List[Dict[str, Any]] = [
    {
        "pillar": "parahyangan",
        "slug": "seremonialisme-dan-etika-kesucian-pura-di-era-media-sosial",
        "title": "Antara Konten Media Sosial dan Kekhusyukan di Tempat Suci",
        "category": "Menghormati Tempat Suci & Makna Upacara",
        "difficulty": "intermediate",
        "context_location": "Area Utama Tempat Ibadah (Mandala Utama Pura)",
        "scenario_text": "Pada sebuah hari raya keagamaan, sekelompok pemuda datang ke Pura dengan busana yang sangat mewah demi membuat konten video pendek untuk media sosial. Selama persembahyangan berlangsung, beberapa di antaranya sibuk mengambil rekaman di area utama sehingga mengganggu konsentrasi umat lain yang sedang berdoa. Usai sembahyang, mereka meninggalkan bungkus plastik makanan dan botol minuman di pelataran luar Pura, serta mengejek seorang warga sederhana yang hanya membawa persembahan canang kecil buatan sendiri.",
        "analysis_prompts_json": [
            "Identifikasi pilar utama Tri Hita Karana yang dilanggar beserta keterkaitannya dengan dua pilar lainnya!",
            "Bagaimana pandangan pustaka suci Hindu (Tattwa/Bhagavad Gita) mengenai kualitas persembahan (Satvika Yadnya) dibandingkan kemewahan materi?",
            "Langkah edukatif apa yang sebaiknya dilakukan pengurus tempat suci dan komunitas pemuda?"
        ],
        "key_principles_json": [
            "Kesatuan Tattwa, Susila, dan Acara dalam beragama",
            "Prinsip Satvika Yadnya (ketulusan hati tanpa pamer, bukan kemewahan materi)",
            "Etika menghormati kesucian dan kebersihan tempat suci",
            "Keterkaitan Parahyangan dengan Pawongan (tidak merendahkan sesama) dan Palemahan (tidak meninggalkan sampah plastik)"
        ],
        "recommended_actions_json": [
            "Menetapkan zona bebas perekaman konten komersial/hiburan di area utama persembahyangan demi menjaga kekhusyukan batin.",
            "Mengedukasi generasi muda tentang makna filosofis Satvika Yadnya bahwa ketulusan bhakti jauh lebih mulia daripada kemegahan tampilan luar.",
            "Menyediakan fasilitas pemilahan sampah organik/anorganik dan papan edukasi Green Yadnya di area luar tempat suci."
        ],
        "search_query_hint": "Etika kesucian tempat suci Pura Satvika Yadnya Tattwa Susila Acara Green Yadnya",
    },
    {
        "pillar": "parahyangan",
        "slug": "menjaga-disiplin-spiritual-dan-integritas-akademik",
        "title": "Dilema Integritas Akademik dan Tanggung Jawab Spiritual",
        "category": "Disiplin Spiritual & Karmaphala",
        "difficulty": "beginner",
        "context_location": "Lingkungan Perguruan Tinggi",
        "scenario_text": "Raka dikenal rajin mengikuti kegiatan persembahyangan bersama di kampus. Namun menjelang ujian akhir semester dan pengumpulan tugas riset, Raka diajak oleh teman-temannya untuk membeli jawaban bocoran dan memalsukan data penelitian agar mendapat nilai sempurna demi beasiswa. Temannya berkata, 'Yang penting nanti setelah lulus kita berdana punia yang banyak untuk menebusnya.'",
        "analysis_prompts_json": [
            "Analisis pernyataan teman Raka berdasarkan ajaran Panca Sraddha (khususnya Karmaphala) dan Catur Purusartha!",
            "Mengapa tanggung jawab spiritual (Parahyangan) tidak dapat dipisahkan dari kejujuran tindakan sehari-hari?"
        ],
        "key_principles_json": [
            "Panca Sraddha: Widhi Tattwa (Tuhan Maha Mengetahui/Wyapi-Wyapaka) dan hukum Karmaphala",
            "Catur Purusartha: pencapaian Artha/prestasi wajib dilandasi Dharma (kejujuran)",
            "Yadnya atau dana punia tidak dapat dijadikan alat transaksi untuk membenarkan kecurangan"
        ],
        "recommended_actions_json": [
            "Menolak tegas ajakan kecurangan dan pemalsuan data ilmiah dengan tetap bersikap santun.",
            "Mempersiapkan ujian melalui usaha belajar yang jujur (Svadhyaya) sebagai bentuk tanggung jawab spiritual.",
            "Mengingatkan teman secara bijak bahwa integritas karakter adalah bagian dari pengamalan Dharma."
        ],
        "search_query_hint": "Panca Sraddha Karmaphala Catur Purusartha Dharma Artha tanggung jawab spiritual",
    },
    {
        "pillar": "pawongan",
        "slug": "konflik-intoleransi-dan-diskriminasi-di-komunitas-majemuk",
        "title": "Meredam Intoleransi dan Diskriminasi di Lingkungan Pemukiman Multikultural",
        "category": "Konflik Sosial, Intoleransi & Gotong Royong",
        "difficulty": "intermediate",
        "context_location": "Perumahan Kota Multikultural",
        "scenario_text": "Di sebuah kompleks perumahan yang dihuni warga dari berbagai suku dan agama, muncul ketegangan setelah beredar pesan berantai di grup percakapan warga yang menuduh kelompok warga pendatang tertentu tidak peduli lingkungan dan berbeda tradisi. Sebagian warga mengusulkan agar warga pendatang tersebut dikucilkan dari kegiatan kemasyarakatan dan dilarang menggunakan balai warga untuk acara silaturahmi mereka.",
        "analysis_prompts_json": [
            "Bagaimana ajaran Tat Twam Asi, Ahimsa, dan Tri Kaya Parisudha memandang penyebaran prasangka serta pengucilan sosial tersebut?",
            "Solusi dialogis apa yang selaras dengan pilar Pawongan untuk memulihkan kerukunan warga?"
        ],
        "key_principles_json": [
            "Tat Twam Asi (Chandogya Upanishad VI.8.7) dan Sama-darsinah (Bhagavad Gita V.18): kesetaraan martabat manusia tanpa diskriminasi",
            "Wacika Parisudha (Sarasamuccaya): menolak fitnah, disinformasi, dan ujaran kebencian",
            "Ahimsa dan Vasudhaiva Kutumbakam / Menyama Braya: membangun persaudaraan dalam masyarakat multikultural"
        ],
        "recommended_actions_json": [
            "Menghentikan penyebaran pesan provokatif yang belum terverifikasi dan mengajak pengurus warga melakukan klarifikasi faktual.",
            "Mengadakan forum musyawarah warga yang setara dan inklusif untuk menyepakati tata tertib penggunaan balai warga secara adil bagi semua kelompok.",
            "Menginisiasi kegiatan kerja bakti dan gotong royong bersama lintas suku/agama guna membangun kepercayaan dan keakraban warga."
        ],
        "search_query_hint": "Tat Twam Asi Ahimsa Wacika Parisudha diskriminasi toleransi multikultural Menyama Braya",
    },
    {
        "pillar": "pawongan",
        "slug": "perundungan-siber-dan-eksklusivisme-di-kalangan-pelajar",
        "title": "Menghadapi Perundungan Siber (Cyberbullying) di Kelompok Belajar",
        "category": "Susila, Etika Komunikasi & Empati",
        "difficulty": "beginner",
        "context_location": "Ruang Digital & Sekolah Menengah",
        "scenario_text": "Seorang siswa baru dari keluarga kurang mampu menjadi sasaran ejekan di media sosial kelas karena logat bicaranya dan pakaian seragamnya yang sederhana. Foto siswa tersebut diedit menjadi meme olok-olok hingga ia merasa tertekan dan enggan masuk sekolah.",
        "analysis_prompts_json": [
            "Jelaskan pelanggaran etika yang terjadi ditinjau dari ajaran Tri Kaya Parisudha dan Bhagavad Gita V.18!",
            "Langkah nyata apa yang harus diambil oleh teman sekelas dan pendidik?"
        ],
        "key_principles_json": [
            "Tri Kaya Parisudha (Manacika, Wacika, Kayika): larangan menghina dan menyakiti batin sesama",
            "Ahimsa Paramo Dharmah: kekerasan verbal/psikologis di ruang digital melanggar dharma kemanusiaan",
            "Bhagavad Gita V.18 & XII.13: pendidikan sejati (Vidya) melahirkan kerendahan hati (Vinaya) dan welas asih (Karuna)"
        ],
        "recommended_actions_json": [
            "Melaporkan dan menghapus konten perundungan serta mendampingi siswa korban secara empatik.",
            "Memfasilitasi mediasi edukatif agar pelaku menyadari dampak perbuatannya dan meminta maaf secara tulus.",
            "Menyusun kesepakatan kelas tentang etika komunikasi digital berlandaskan rasa saling menghormati."
        ],
        "search_query_hint": "Tri Kaya Parisudha Wacika Parisudha Ahimsa Bhagavad Gita V.18 perundungan",
    },
    {
        "pillar": "palemahan",
        "slug": "pencemaran-sungai-dan-krisis-pengelolaan-sampah-komunitas",
        "title": "Pencemaran Sungai Akibat Sampah Rumah Tangga dan Limbah Plastik",
        "category": "Pencemaran Lingkungan & Pengelolaan Sampah",
        "difficulty": "intermediate",
        "context_location": "Daerah Aliran Sungai Pinggiran Kota",
        "scenario_text": "Sebuah sungai yang dulunya jernih dan menjadi sumber air irigasi petani hilir kini dipenuhi tumpukan sampah plastik rumah tangga, limbah cucian usaha kecil, serta sisa sarana upacara yang masih terbungkus kantong kresek plastik. Saat musim hujan, tumpukan sampah menyumbat saluran air hingga memicu banjir dan penyakit kulit bagi warga sekitar.",
        "analysis_prompts_json": [
            "Analisis permasalahan ini menggunakan konsep Palemahan, Bhumi Sukta, dan ajaran Lontar Sad Kertih!",
            "Rancang solusi terpadu yang melibatkan rumah tangga, pelaku usaha, dan komunitas keagamaan!"
        ],
        "key_principles_json": [
            "Danu Kertih (Lontar Sad Kertih): kewajiban menjaga kesucian dan kelestarian sumber air tawar dan sungai",
            "Atharvaveda Bhumi Sukta XII.1.12: kewajiban merawat bumi dan ekosistem tanpa melukai daya dukungnya",
            "Green Yadnya & Pemilahan Sampah Sumber: memisahkan limbah organik dari plastik sekali pakai"
        ],
        "recommended_actions_json": [
            "Membangun sistem pemilahan sampah dari rumah tangga (organik untuk kompos/eco-enzyme, anorganik ke bank sampah).",
            "Menerapkan pedoman Green Yadnya: melarang membuang bungkus plastik ke sungai dan menggunakan wadah alami ramah lingkungan.",
            "Mewajibkan instalasi pengolahan air limbah sederhana bagi usaha kecil serta melakukan aksi bersih sungai dan penanaman vegetasi sempadan sungai."
        ],
        "search_query_hint": "Palemahan Sad Kertih Danu Kertih pengelolaan sampah plastik sungai Green Yadnya",
    },
    {
        "pillar": "palemahan",
        "slug": "alih-fungsi-lahan-hulu-dan-keberlanjutan-pertanian-subak",
        "title": "Ancaman Deforestasi Hulu dan Konflik Distribusi Air Pertanian",
        "category": "Konservasi Hutan & Pertanian Berkelanjutan",
        "difficulty": "advanced",
        "context_location": "Kawasan Hulu Hutan dan Persawahan Subak",
        "scenario_text": "Pembukaan lahan pepohonan secara masif di kawasan perbukitan hulu untuk bangunan komersial tanpa area resapan menyebabkan debit mata air menurun drastis saat musim kemarau. Akibatnya, petani di bagian hilir kekurangan pasokan air irigasi, muncul sengketa perebutan air antarpetani, dan penggunaan pupuk kimia berlebihan semakin menurunkan kesuburan tanah.",
        "analysis_prompts_json": [
            "Bagaimana kerusakan di kawasan hulu tersebut menunjukkan keterkaitan erat antara Palemahan, Pawongan, dan Parahyangan?",
            "Prinsip kearifan ekologis Hindu apa yang dapat dijadikan dasar solusi jangka panjang?"
        ],
        "key_principles_json": [
            "Wana Kertih & Danu Kertih: kelestarian hutan hulu menentukan keberlanjutan siklus air hilir",
            "Isha Upanishad Mantra 1: larangan mengeksploitasi alam secara serakah (ma grdhah)",
            "Filosofi Subak & Tumpek Wariga: keadilan distribusi air melalui musyawarah (Pawongan), konservasi lanskap & reboisasi (Palemahan), serta rasa syukur atas kesuburan alam (Parahyangan)"
        ],
        "recommended_actions_json": [
            "Melakukan moratorium pembukaan lahan di zona resapan hulu dan menjalankan program reboisasi partisipatif (semangat Tumpek Wariga & Wana Kertih).",
            "Menghidupkan kembali musyawarah tata kelola air yang adil dan proporsional antarpetani hulu-hilir seperti prinsip Subak.",
            "Beralih secara bertahap ke praktik pertanian berkelanjutan dengan pupuk organik guna memulihkan kesehatan tanah."
        ],
        "search_query_hint": "Subak Wana Kertih Tumpek Wariga Isha Upanishad konservasi hutan pertanian berkelanjutan",
    },
]


SEED_ASSESSMENTS: List[Dict[str, Any]] = [
    {
        "slug": "evaluasi-parahyangan-tattwa-sraddha-yadnya",
        "title": "Evaluasi Pilar Parahyangan",
        "description": "Mengukur pemahaman filosofis tentang Tattwa, Panca Sraddha, makna Yadnya, hari suci, dan tanggung jawab spiritual.",
        "pillar": "parahyangan",
        "assessment_stage": "practice",
        "duration_minutes": 12,
        "is_adaptive": True,
        "questions": [
            {
                "pillar": "parahyangan",
                "question_type": "multiple_choice",
                "difficulty": "easy",
                "order_index": 1,
                "question_text": "Dalam struktur dasar ajaran Agama Hindu, aspek filsafat atau pemahaman tentang kebenaran hakiki disebut...",
                "options_json": [
                    {"id": "A", "text": "Tattwa"},
                    {"id": "B", "text": "Susila"},
                    {"id": "C", "text": "Acara"},
                    {"id": "D", "text": "Parampara"},
                ],
                "correct_option_id": "A",
                "explanation": "Tiga kerangka dasar Agama Hindu terdiri atas Tattwa (filsafat/kebenaran hakiki), Susila (etika/moralitas), dan Acara (praktik ritual/upacara).",
                "source_reference": "Filsafat Hindu: Tattwa, Panca Sraddha, dan Purusartha — Hal. 1",
            },
            {
                "pillar": "parahyangan",
                "question_type": "true_false",
                "difficulty": "easy",
                "order_index": 2,
                "question_text": "Menurut pedoman Satvika Yadnya, semakin mahal dan mewah biaya materi sebuah upacara, maka semakin tinggi pula nilai spiritual bhakti seseorang di hadapan Tuhan.",
                "options_json": [
                    {"id": "BENAR", "text": "Benar"},
                    {"id": "SALAH", "text": "Salah"},
                ],
                "correct_option_id": "SALAH",
                "explanation": "Pernyataan tersebut salah. Satvika Yadnya ditentukan oleh ketulusan hati, kesesuaian kemampuan, landasan sastra, dan ketiadaan pamrih pamer—bukan oleh kemewahan materi.",
                "source_reference": "Pedoman Kesucian Tempat Suci & Etika Yadnya — Hal. 1 (merujuk Bhagavad Gita XVII.11)",
            },
            {
                "pillar": "parahyangan",
                "question_type": "multiple_choice",
                "difficulty": "medium",
                "order_index": 3,
                "question_text": "Ajaran 'Cakra Yadnya' dalam Bhagavad Gita Bab III Sloka 10–14 menjelaskan bahwa...",
                "options_json": [
                    {"id": "A", "text": "Yadnya hanya wajib dilakukan oleh para rohaniawan di tempat suci"},
                    {"id": "B", "text": "Manusia, keteraturan kosmik, dan alam saling memelihara melalui siklus pengorbanan suci tanpa pamrih"},
                    {"id": "C", "text": "Aktivitas kerja duniawi harus ditinggalkan seluruhnya demi mencapai Moksa"},
                    {"id": "D", "text": "Hujan dan pangan semata-mata fenomena fisik yang tidak memiliki makna etis"},
                ],
                "correct_option_id": "B",
                "explanation": "Bhagavad Gita III.10–14 menggambarkan Cakra Yadnya sebagai siklus timbal balik spiritual dan ekologis antara Tuhan, manusia, dan alam melalui karya tulus berlandaskan dharma.",
                "source_reference": "Bhagavad Gita Bab III Sloka 10–14 — Hal. 1",
            },
            {
                "pillar": "parahyangan",
                "question_type": "scenario",
                "difficulty": "medium",
                "order_index": 4,
                "scenario_context": "Dewa melaksanakan Catur Brata Penyepian. Selain tidak menyalakan api secara fisik, ia melatih dirinya untuk meredam kemarahan, ego, dan dorongan membalas komentar negatif orang lain.",
                "question_text": "Praktik pengendalian batin yang dilakukan Dewa paling tepat mencerminkan pemaknaan filosofis dari...",
                "options_json": [
                    {"id": "A", "text": "Amati Geni"},
                    {"id": "B", "text": "Amati Lelungan"},
                    {"id": "C", "text": "Artha Purusartha"},
                    {"id": "D", "text": "Segara Kertih"},
                ],
                "correct_option_id": "A",
                "explanation": "Secara filosofis, Amati Geni bukan hanya tidak menyalakan api fisik, melainkan juga mengendalikan api kemarahan dan hawa nafsu (krodha) di dalam batin.",
                "source_reference": "Kearifan Ekologis Bali: Makna Hari Suci Nyepi — Hal. 3",
            },
            {
                "pillar": "parahyangan",
                "question_type": "multiple_choice",
                "difficulty": "hard",
                "order_index": 5,
                "question_text": "Dalam Bhagavad Gita XII.13–14, kualitas pertama yang disebutkan sebagai ciri seorang bhakta yang sangat dikasihi Tuhan adalah...",
                "options_json": [
                    {"id": "A", "text": "Menguasai hafalan seluruh kitab tata bahasa tanpa cela"},
                    {"id": "B", "text": "Advesta sarva-bhutanam — tidak membenci makhluk mana pun, bersahabat, dan penuh welas asih"},
                    {"id": "C", "text": "Mengasingkan diri dari masyarakat dan menolak tanggung jawab sosial"},
                    {"id": "D", "text": "Mengutamakan pencapaian Artha di atas Dharma"},
                ],
                "correct_option_id": "B",
                "explanation": "Bhagavad Gita XII.13 membuka ciri bhakta mulia dengan 'Advesta sarva-bhutanam, maitrah karuna eva ca'—tidak membenci semua makhluk, bersahabat, dan penuh welas asih.",
                "source_reference": "Bhagavad Gita Bab XII Sloka 13–14 — Hal. 3",
            },
        ],
    },
    {
        "slug": "evaluasi-pawongan-tat-twam-asi-susila",
        "title": "Evaluasi Pilar Pawongan",
        "description": "Mengukur pemahaman mengenai Tat Twam Asi, Ahimsa, Tri Kaya Parisudha, gotong royong, dan harmoni masyarakat multikultural.",
        "pillar": "pawongan",
        "assessment_stage": "practice",
        "duration_minutes": 12,
        "is_adaptive": True,
        "questions": [
            {
                "pillar": "pawongan",
                "question_type": "multiple_choice",
                "difficulty": "easy",
                "order_index": 1,
                "question_text": "Mahavakya 'Tat Twam Asi' yang menjadi landasan filosofis empati dan kesetaraan antarmanusia bersumber dari kitab...",
                "options_json": [
                    {"id": "A", "text": "Chandogya Upanishad VI.8.7"},
                    {"id": "B", "text": "Arthasastra Bab I"},
                    {"id": "C", "text": "Natyasastra"},
                    {"id": "D", "text": "Ayurveda Samhita"},
                ],
                "correct_option_id": "A",
                "explanation": "Ajaran Tat Twam Asi disampaikan dalam dialog filosofis antara Maharsi Uddalaka Aruni dan Svetaketu pada Chandogya Upanishad Bab VI Bagian 8 Mantra 7.",
                "source_reference": "Upanishad: Chandogya Upanishad VI.8.7 — Hal. 1",
            },
            {
                "pillar": "pawongan",
                "question_type": "true_false",
                "difficulty": "easy",
                "order_index": 2,
                "question_text": "Menahan diri dari menyebarkan fitnah, ujaran kebencian, dan berita bohong (hoaks) di ruang digital merupakan wujud pengamalan Wacika Parisudha.",
                "options_json": [
                    {"id": "BENAR", "text": "Benar"},
                    {"id": "SALAH", "text": "Salah"},
                ],
                "correct_option_id": "BENAR",
                "explanation": "Wacika Parisudha dalam kitab Sarasamuccaya adalah penyucian perkataan/komunikasi: tidak berkata kasar, tidak memfitnah, tidak berbohong, dan menepati janji.",
                "source_reference": "Veda dan Sarasamuccaya Sloka 73–80 — Hal. 1",
            },
            {
                "pillar": "pawongan",
                "question_type": "multiple_choice",
                "difficulty": "medium",
                "order_index": 3,
                "question_text": "Apa pesan utama dari Sarasamuccaya Sloka 2 mengenai kelahiran sebagai manusia?",
                "options_json": [
                    {"id": "A", "text": "Manusia berhak menguasai makhluk hidup lain tanpa batas"},
                    {"id": "B", "text": "Hanya kelahiran sebagai manusia yang memiliki kesadaran etis untuk melebur perbuatan buruk ke dalam perbuatan baik (subhakarma)"},
                    {"id": "C", "text": "Nasib manusia tidak dipengaruhi oleh perbuatannya sendiri"},
                    {"id": "D", "text": "Etika sosial hanya berlaku bagi kelompok masyarakat yang satu suku"},
                ],
                "correct_option_id": "B",
                "explanation": "Sarasamuccaya Sloka 2 menegaskan bahwa kelahiran sebagai manusia adalah kesempatan mulia untuk memilih subhakarma (perbuatan baik) dan memperbaiki asubhakarma.",
                "source_reference": "Veda dan Sarasamuccaya Sloka 2 — Hal. 1",
            },
            {
                "pillar": "pawongan",
                "question_type": "scenario",
                "difficulty": "medium",
                "order_index": 4,
                "scenario_context": "Di sebuah kampus multikultural, terjadi kesalahpahaman antarmahasiswa berbeda daerah. Ketua himpunan mengundang kedua pihak duduk setara untuk berdialog secara damai tanpa saling menyudutkan.",
                "question_text": "Pendekatan penyelesaian masalah tersebut mencerminkan integrasi prinsip...",
                "options_json": [
                    {"id": "A", "text": "Ahimsa, Tat Twam Asi, dan musyawarah persaudaraan"},
                    {"id": "B", "text": "Dominasi mayoritas atas minoritas"},
                    {"id": "C", "text": "Amati Lelungan secara harfiah"},
                    {"id": "D", "text": "Eksklusivisme adat lokal"},
                ],
                "correct_option_id": "A",
                "explanation": "Menyelesaikan konflik secara nir-kekerasan (Ahimsa), menghargai kesetaraan martabat (Tat Twam Asi), dan mengedepankan musyawarah merupakan inti pilar Pawongan.",
                "source_reference": "Pedoman Kerukunan Sosial & Masyarakat Multikultural — Hal. 2",
            },
            {
                "pillar": "pawongan",
                "question_type": "multiple_choice",
                "difficulty": "hard",
                "order_index": 5,
                "question_text": "Istilah 'Panditah sama-darsinah' dalam Bhagavad Gita V.18 mengajarkan bahwa orang yang memiliki pengetahuan sejati (Vidya) dan kerendahan hati (Vinaya) akan...",
                "options_json": [
                    {"id": "A", "text": "Membedakan perlakuan hukum berdasarkan kasta dan kekayaan"},
                    {"id": "B", "text": "Memandang dengan kesadaran spiritual yang setara terhadap semua manusia dan makhluk hidup tanpa diskriminasi"},
                    {"id": "C", "text": "Menyeragamkan seluruh adat istiadat lokal di dunia"},
                    {"id": "D", "text": "Menolak bekerja sama dengan komunitas di luar kelompoknya"},
                ],
                "correct_option_id": "B",
                "explanation": "Bhagavad Gita V.18 menyatakan bahwa orang bijak yang berbekal Vidya dan Vinaya memandang secara setara (sama-darsinah) karena melihat kehadiran Ilahi pada semua makhluk.",
                "source_reference": "Bhagavad Gita Bab V Sloka 18 — Hal. 2",
            },
        ],
    },
    {
        "slug": "evaluasi-palemahan-ekologi-subak-berkelanjutan",
        "title": "Evaluasi Pilar Palemahan",
        "description": "Mengukur pemahaman filosofi ekologi Hindu, Bhumi Sukta, Subak, Tumpek Wariga, Sad Kertih, dan pengelolaan lingkungan berkelanjutan.",
        "pillar": "palemahan",
        "assessment_stage": "practice",
        "duration_minutes": 12,
        "is_adaptive": True,
        "questions": [
            {
                "pillar": "palemahan",
                "question_type": "multiple_choice",
                "difficulty": "easy",
                "order_index": 1,
                "question_text": "Pernyataan suci 'Mata bhumih putro aham prthivyah' (Bumi adalah Ibuku, dan aku adalah putra dari Ibu Pertiwi) terdapat di dalam...",
                "options_json": [
                    {"id": "A", "text": "Atharvaveda XII.1.12 (Bhumi Sukta)"},
                    {"id": "B", "text": "Kamasutra"},
                    {"id": "C", "text": "Sulvasutra"},
                    {"id": "D", "text": "Tarka Sangraha"},
                ],
                "correct_option_id": "A",
                "explanation": "Atharvaveda Kanda XII Sukta 1 Mantra 12 (Bhumi Sukta) memuat deklarasi ekologis Veda tentang relasi kasih sayang manusia sebagai putra Ibu Pertiwi.",
                "source_reference": "Veda dan Sarasamuccaya: Atharvaveda Bhumi Sukta — Hal. 3",
            },
            {
                "pillar": "palemahan",
                "question_type": "true_false",
                "difficulty": "easy",
                "order_index": 2,
                "question_text": "Dalam perayaan Tumpek Wariga, umat Hindu menyembah batang pohon sebagai Tuhan tertinggi, bukan menghormati anugerah kehidupan Tuhan pada tumbuh-tumbuhan.",
                "options_json": [
                    {"id": "BENAR", "text": "Benar"},
                    {"id": "SALAH", "text": "Salah"},
                ],
                "correct_option_id": "SALAH",
                "explanation": "Salah. Pada Tumpek Wariga, umat Hindu bersyukur kepada Tuhan (manifestasi Sang Hyang Sangkara) yang menganugerahkan kehidupan pada flora serta berkomitmen merawat tumbuh-tumbuhan.",
                "source_reference": "Kearifan Ekologis Bali: Tumpek Wariga — Hal. 2",
            },
            {
                "pillar": "palemahan",
                "question_type": "multiple_choice",
                "difficulty": "medium",
                "order_index": 3,
                "question_text": "Dalam naskah Lontar Purana Bali tentang Sad Kertih, upaya menjaga kelestarian sumber air tawar (mata air, sungai, dan danau) serta kelestarian hutan disebut...",
                "options_json": [
                    {"id": "A", "text": "Danu Kertih dan Wana Kertih"},
                    {"id": "B", "text": "Artha Kertih dan Kama Kertih"},
                    {"id": "C", "text": "Wacika Kertih dan Manacika Kertih"},
                    {"id": "D", "text": "Sancita dan Prarabdha"},
                ],
                "correct_option_id": "A",
                "explanation": "Dalam Sad Kertih, Danu Kertih adalah pelestarian sumber air tawar (danau/sungai/mata air), sedangkan Wana Kertih adalah pelestarian hutan dan pepohonan.",
                "source_reference": "Kajian Lontar Nusantara: Sad Kertih — Hal. 1",
            },
            {
                "pillar": "palemahan",
                "question_type": "scenario",
                "difficulty": "medium",
                "order_index": 4,
                "scenario_context": "Panitia kegiatan keagamaan di sebuah pura mengganti seluruh bungkus plastik konsumsi dengan daun pisang dan keranjang bambu, serta mengolah sisa bunga/janur menjadi kompos.",
                "question_text": "Langkah panitia tersebut paling tepat merepresentasikan implementasi...",
                "options_json": [
                    {"id": "A", "text": "Green Yadnya yang menyelaraskan bhakti (Parahyangan) dengan kelestarian alam (Palemahan)"},
                    {"id": "B", "text": "Pengurangan nilai sakral upacara keagamaan"},
                    {"id": "C", "text": "Penolakan terhadap seluruh tradisi leluhur"},
                    {"id": "D", "text": "Pencarian keuntungan komersial semata"},
                ],
                "correct_option_id": "A",
                "explanation": "Green Yadnya mengintegrasikan kesucian persembahan (Parahyangan) dengan tanggung jawab ekologis (Palemahan) melalui pengurangan plastik sekali pakai dan pengomposan organik.",
                "source_reference": "Pedoman Kesucian Tempat Suci & Green Yadnya — Hal. 2",
            },
            {
                "pillar": "palemahan",
                "question_type": "multiple_choice",
                "difficulty": "hard",
                "order_index": 5,
                "question_text": "Bagaimana Isha Upanishad Mantra 1 ('Isavasyam idam sarvam... tena tyaktena bhunjitha ma grdhah') memberikan landasan filosofis bagi pembangunan berkelanjutan?",
                "options_json": [
                    {"id": "A", "text": "Melarang manusia menggunakan sumber daya alam sama sekali"},
                    {"id": "B", "text": "Mengajarkan bahwa alam diliputi kehadiran Tuhan sehingga manusia harus mencukupi kebutuhan secara bijak tanpa keserakahan yang merusak hak makhluk/generasi lain"},
                    {"id": "C", "text": "Menganjurkan eksploitasi sumber daya alam sebesar-besarnya sebelum habis"},
                    {"id": "D", "text": "Menyatakan bahwa kelestarian alam hanya berlaku bagi masyarakat agraris tradisional"},
                ],
                "correct_option_id": "B",
                "explanation": "Isha Upanishad Mantra 1 menyatukan kesadaran sakralitas semesta (Isavasyam) dengan etika konsumsi proporsional tanpa keserakahan (tena tyaktena bhunjitha, ma grdhah).",
                "source_reference": "Upanishad: Isha Upanishad Mantra 1 — Hal. 2",
            },
        ],
    },
    {
        "slug": "evaluasi-komprehensif-tri-hita-karana",
        "title": "Evaluasi Komprehensif Tri Hita Karana (Pre-Test & Post-Test)",
        "description": "Asesmen menyeluruh yang menguji pemahaman integratif Parahyangan, Pawongan, Palemahan, analisis studi kasus, serta tata kelola pengetahuan Hindu.",
        "pillar": "comprehensive",
        "assessment_stage": "pretest",
        "duration_minutes": 20,
        "is_adaptive": True,
        "questions": [
            {
                "pillar": "parahyangan",
                "question_type": "multiple_choice",
                "difficulty": "easy",
                "order_index": 1,
                "question_text": "Secara etimologis, istilah 'Tri Hita Karana' berarti...",
                "options_json": [
                    {"id": "A", "text": "Tiga penyebab terciptanya kebahagiaan dan keharmonisan hidup"},
                    {"id": "B", "text": "Tiga tingkatan kasta dalam masyarakat kuno"},
                    {"id": "C", "text": "Tiga waktu pelaksanaan doa harian"},
                    {"id": "D", "text": "Tiga kitab sejarah kerajaan Nusantara"},
                ],
                "correct_option_id": "A",
                "explanation": "Tri berarti tiga, Hita berarti kebahagiaan/kesejahteraan/keharmonisan, dan Karana berarti penyebab: tiga penyebab keharmonisan hidup (Parahyangan, Pawongan, Palemahan).",
                "source_reference": "Falsafah Tri Hita Karana Bab I — Hal. 1",
            },
            {
                "pillar": "pawongan",
                "question_type": "multiple_choice",
                "difficulty": "easy",
                "order_index": 2,
                "question_text": "Manakah di antara berikut ini yang merupakan tiga unsur Tri Kaya Parisudha?",
                "options_json": [
                    {"id": "A", "text": "Manacika, Wacika, dan Kayika"},
                    {"id": "B", "text": "Dharma, Artha, dan Kama"},
                    {"id": "C", "text": "Sancita, Prarabdha, dan Kriyamana"},
                    {"id": "D", "text": "Utpeti, Stiti, dan Pralina"},
                ],
                "correct_option_id": "A",
                "explanation": "Tri Kaya Parisudha terdiri atas Manacika (pikiran yang suci), Wacika (perkataan yang suci), dan Kayika (perbuatan yang suci).",
                "source_reference": "Veda dan Sarasamuccaya Sloka 73–80 — Hal. 1",
            },
            {
                "pillar": "palemahan",
                "question_type": "multiple_choice",
                "difficulty": "medium",
                "order_index": 3,
                "question_text": "Sistem irigasi Subak di Bali diakui UNESCO sebagai manifestasi utuh Tri Hita Karana karena...",
                "options_json": [
                    {"id": "A", "text": "Menggunakan mesin pompa modern di seluruh sawah"},
                    {"id": "B", "text": "Mengintegrasikan pura pertanian (Parahyangan), musyawarah pembagian air yang adil (Pawongan), dan konservasi ekosistem hidrologi sawah (Palemahan)"},
                    {"id": "C", "text": "Mewajibkan seluruh umat Hindu di dunia bertani padi"},
                    {"id": "D", "text": "Menghapuskan peran musyawarah petani"},
                ],
                "correct_option_id": "B",
                "explanation": "Subak memadukan penghormatan spiritual pada pura pertanian, keadilan sosial melalui awig-awig/sangkepan petani, dan pelestarian lanskap ekologis.",
                "source_reference": "Kearifan Ekologis Bali: Sistem Subak — Hal. 1",
            },
            {
                "pillar": "pawongan",
                "question_type": "true_false",
                "difficulty": "medium",
                "order_index": 4,
                "question_text": "Praktik adat lokal seperti Subak atau Tumpek Wariga di Bali merupakan ekspresi kontekstual (desa-kala-patra) dari nilai Hindu, sehingga perlu dibedakan secara proporsional dari teks pustaka suci primer (Sruti/Smrti).",
                "options_json": [
                    {"id": "BENAR", "text": "Benar"},
                    {"id": "SALAH", "text": "Salah"},
                ],
                "correct_option_id": "BENAR",
                "explanation": "Benar. Tata kelola pengetahuan agama Hindu membedakan pustaka suci universal (Veda, Upanishad, Bhagavad Gita) dengan kearifan adat lokal (desa-kala-patra) yang memperkaya implementasinya.",
                "source_reference": "Kearifan Ekologis Bali & Pedoman Tata Kelola Pengetahuan — Hal. 1",
            },
            {
                "pillar": "parahyangan",
                "question_type": "scenario",
                "difficulty": "hard",
                "order_index": 5,
                "scenario_context": "Seorang pengusaha muda menolak proyek yang mengharuskannya menyuap pejabat dan membuang limbah pabrik ke sungai, meskipun proyek itu menjanjikan keuntungan besar. Ia memilih proyek dengan keuntungan wajar yang legal, jujur, dan memiliki instalasi pengolahan limbah.",
                "question_text": "Keputusan pengusaha tersebut menunjukkan keberhasilan mengintegrasikan...",
                "options_json": [
                    {"id": "A", "text": "Dharma sebagai pengendali Artha (Parahyangan), integritas sosial (Pawongan), dan Danu Kertih/perlindungan sungai (Palemahan)"},
                    {"id": "B", "text": "Kama di atas Dharma dan Moksa"},
                    {"id": "C", "text": "Asubhakarma demi kemajuan ekonomi"},
                    {"id": "D", "text": "Penolakan terhadap seluruh aktivitas ekonomi"},
                ],
                "correct_option_id": "A",
                "explanation": "Keputusan tersebut menyatukan ketiga pilar Tri Hita Karana: ketaatan pada Dharma & Karmaphala (Parahyangan), kejujuran publik (Pawongan), dan pencegahan pencemaran sungai (Palemahan).",
                "source_reference": "Filsafat Hindu Catur Purusartha & Lontar Sad Kertih — Hal. 1–2",
            },
            {
                "pillar": "palemahan",
                "question_type": "multiple_choice",
                "difficulty": "hard",
                "order_index": 6,
                "question_text": "Manakah pernyataan yang PALING TEPAT mengenai evaluasi dan pencatatan kegiatan Dharma Action dalam pendidikan nilai Hindu?",
                "options_json": [
                    {"id": "A", "text": "Jumlah kegiatan adalah ukuran mutlak tingkat kesucian rohani seseorang di hadapan Tuhan"},
                    {"id": "B", "text": "Catatan partisipasi dan refleksi merupakan sarana pemantauan belajar dan pembiasaan diri (Svadhyaya), bukan ukuran nilai ketaatan spiritual seseorang"},
                    {"id": "C", "text": "Hanya kegiatan upacara besar yang layak dicatat sebagai implementasi Dharma"},
                    {"id": "D", "text": "Aksi menjaga kebersihan lingkungan tidak berkaitan dengan ajaran agama"},
                ],
                "correct_option_id": "B",
                "explanation": "Dalam pedagogi pendidikan Hindu yang etis, dokumentasi aksi dan skor evaluasi adalah indikator proses belajar dan refleksi diri, tidak boleh disamakan dengan ukuran kesucian spiritual seseorang.",
                "source_reference": "Jurnal Pendidikan Hindu: Prinsip Evaluasi Pembelajaran Nilai Hindu — Hal. 2",
            },
        ],
    },
]


SEED_DHARMA_ACTIVITIES: List[Dict[str, Any]] = [
    # PARAHYANGAN
    {
        "pillar": "parahyangan",
        "category": "Spiritual reflection",
        "title": "Refleksi Hening & Pemaknaan Doa Harian (Svadhyaya & Dhyana)",
        "description": "Meluangkan waktu hening untuk berdoa atau bermeditasi dengan menghayati arti filosofis mantra penyucian batin, dilanjutkan menulis jurnal introspeksi diri (mulat sarira).",
        "philosophical_basis": "Kesatuan Tattwa dan Acara: doa yang disertai kesadaran makna memperkuat kejernihan pikiran (Manacika Parisudha) dan ketenangan batin.",
        "practical_steps_json": [
            "Siapkan ruang yang bersih dan tenang selama 10–15 menit.",
            "Laksanakan doa sesuai keyakinan/Tri Sandhya dan baca terjemahan maknanya secara perlahan.",
            "Catat satu hal yang patut disyukuri dan satu sikap diri yang ingin diperbaiki hari ini."
        ],
        "reflection_prompt": "Apa perubahan ketenangan pikiran atau pemahaman baru yang Anda rasakan setelah menghayati makna doa secara sadar?",
        "estimated_duration": "15–20 menit",
    },
    {
        "pillar": "parahyangan",
        "category": "Religious learning activities",
        "title": "Kajian Sloka Pustaka Suci & Diskusi Makna Kontekstual",
        "description": "Membaca minimal satu sloka terverifikasi dari Bhagavad Gita, Upanishad, atau Sarasamuccaya di Pustaka Pengetahuan VIDYA dan mendiskusikan relevansinya bagi kehidupan sehari-hari.",
        "philosophical_basis": "Jnana Yadnya: mempelajari dan merenungkan ilmu pengetahuan suci dengan kerendahan hati (Vidya-vinaya-sampanne).",
        "practical_steps_json": [
            "Pilih satu dokumen kategori Pustaka Suci di Hindu Knowledge Library.",
            "Baca teks terjemahan beserta penjelasan konteks filosofisnya.",
            "Tuliskan intisari pesan etisnya dengan kalimat Anda sendiri."
        ],
        "reflection_prompt": "Sloka atau konsep apa yang Anda pelajari, dan bagaimana konsep tersebut membantu Anda mengambil keputusan yang lebih bijak?",
        "estimated_duration": "30 menit",
    },
    {
        "pillar": "parahyangan",
        "category": "Understanding religious values",
        "title": "Praktik Green & Satvika Yadnya di Rumah atau Tempat Suci",
        "description": "Menyiapkan sarana persembahyangan atau membantu kebersihan tempat ibadah dengan ketulusan hati dan menggunakan bahan-bahan alami tanpa plastik sekali pakai.",
        "philosophical_basis": "Satvika Yadnya (ketulusan tanpa pamer) yang terintegrasi dengan penghormatan kesucian tempat ibadah.",
        "practical_steps_json": [
            "Gunakan wadah alami (daun, bambu, atau wadah guna ulang) saat membawa sarana sembahyang.",
            "Pastikan tidak ada sampah plastik yang tertinggal usai bersembahyang.",
            "Renungkan makna rasa syukur di balik persembahan sederhana yang tulus."
        ],
        "reflection_prompt": "Bagaimana pengalaman Anda menjaga ketulusan batin sekaligus kebersihan ruang suci dalam kegiatan ini?",
        "estimated_duration": "30–60 menit",
    },
    # PAWONGAN
    {
        "pillar": "pawongan",
        "category": "Community service",
        "title": "Gotong Royong & Pelayanan Komunitas (Seva / Ngayah Sosial)",
        "description": "Berpartisipasi aktif dalam kerja bakti lingkungan, kegiatan sosial kampus, atau membantu fasilitas umum bersama warga sekitar.",
        "philosophical_basis": "Menyama Braya dan Kayika Parisudha: mewujudkan persaudaraan melalui kerja sama nyata demi kebaikan bersama.",
        "practical_steps_json": [
            "Bergabung dalam kegiatan gotong royong di lingkungan RT/banjar/kampus.",
            "Bekerja sama secara inklusif dan ramah dengan seluruh warga.",
            "Catat pembelajaran sosial yang diperoleh dari kolaborasi tersebut."
        ],
        "reflection_prompt": "Nilai kebersamaan atau empati apa yang paling berkesan saat Anda berkolaborasi dengan warga atau rekan-rekan?",
        "estimated_duration": "60–120 menit",
    },
    {
        "pillar": "pawongan",
        "category": "Mutual assistance",
        "title": "Pendampingan Belajar Sebaya (Peer Mentoring)",
        "description": "Membantu teman, adik kelas, atau anak-anak di lingkungan sekitar yang mengalami kesulitan memahami materi pelajaran secara sabar dan tanpa merendahkan.",
        "philosophical_basis": "Tat Twam Asi & Jnana Seva: berbagi pengetahuan dengan menghormati martabat dan potensi setiap insan.",
        "practical_steps_json": [
            "Identifikasi teman atau adik belajar yang membutuhkan bantuan penjelasan materi.",
            "Dampingi dengan bahasa yang santun dan memotivasi (Wacika Parisudha).",
            "Evaluasi bersama pemahaman yang telah dicapai."
        ],
        "reflection_prompt": "Bagaimana praktik mendampingi orang lain melatih kesabaran, kerendahan hati, dan pemahaman Anda sendiri?",
        "estimated_duration": "45–60 menit",
    },
    {
        "pillar": "pawongan",
        "category": "Social awareness activities",
        "title": "Kampanye Komunikasi Nir-Kekerasan & Literasi Digital Santun",
        "description": "Menjalankan disiplin Wacika Parisudha selama satu minggu penuh di ruang nyata maupun media sosial serta membagikan konten edukatif yang menyejukkan dan membangun toleransi.",
        "philosophical_basis": "Ahimsa & Wacika Parisudha (Sarasamuccaya Sloka 75-78): ucapan yang jujur, santun, dan tidak menyakiti makhluk lain.",
        "practical_steps_json": [
            "Periksa kebenaran setiap informasi sebelum membagikannya di grup percakapan.",
            "Gunakan bahasa yang menghormati martabat lawan bicara ketika berbeda pendapat.",
            "Refleksikan dampak komunikasi positif terhadap suasana pergaulan Anda."
        ],
        "reflection_prompt": "Situasi komunikasi apa yang paling menguji kesabaran Anda, dan bagaimana prinsip Ahimsa serta Wacika Parisudha membantu Anda meresponsnya?",
        "estimated_duration": "Harian (30 menit evaluasi)",
    },
    # PALEMAHAN
    {
        "pillar": "palemahan",
        "category": "Tree planting",
        "title": "Penanaman & Perawatan Tanaman (Implementasi Tumpek Wariga & Wana Kertih)",
        "description": "Menanam pohon peneduh, tanaman buah, atau tanaman obat keluarga di pekarangan/lingkungan sekitar dan berkomitmen merawat pertumbuhannya.",
        "philosophical_basis": "Atharvaveda Bhumi Sukta, Wana Kertih, dan nilai ekologis Tumpek Wariga dalam merawat flora penyangga kehidupan.",
        "practical_steps_json": [
            "Pilih bibit tanaman lokal, peneduh, atau tanaman produktif yang sesuai lahan.",
            "Tanam menggunakan media kompos organik dan jadwalkan penyiraman rutin.",
            "Dokumentasikan jenis tanaman dan lokasi penanamannya."
        ],
        "reflection_prompt": "Tanaman apa yang Anda tanam/rawat, dan bagaimana tindakan ini mengubah cara pandang Anda terhadap keterhubungan manusia dengan alam?",
        "estimated_duration": "45–90 menit",
    },
    {
        "pillar": "palemahan",
        "category": "Waste sorting",
        "title": "Pemilahan Sampah Berbasis Sumber & Pengomposan Organik",
        "description": "Memisahkan sampah organik, anorganik daur ulang, dan residu di rumah atau tempat kos, serta mengolah limbah organik menjadi kompos atau eco-enzyme.",
        "philosophical_basis": "Palemahan & Danu Kertih: mencegah timbulan sampah mencemari tanah dan perairan dengan mengembalikan unsur organik secara selaras ke alam.",
        "practical_steps_json": [
            "Sediakan minimal dua wadah terpisah untuk sampah organik dan anorganik.",
            "Masukkan sisa sayuran, buah, atau bunga/daun ke komposter atau lubang biopori.",
            "Salurkan plastik/kertas bersih ke bank sampah atau fasilitas daur ulang."
        ],
        "reflection_prompt": "Apa tantangan praktis saat memulai pemilahan sampah dari sumber, dan solusi kebiasaan apa yang berhasil Anda terapkan?",
        "estimated_duration": "20–30 menit rutin",
    },
    {
        "pillar": "palemahan",
        "category": "Environmental cleaning",
        "title": "Aksi Bersih Lingkungan Air / Taman & Pengurangan Plastik Sekali Pakai",
        "description": "Melakukan pembersihan area selokan, sempadan sungai, pantai, atau taman publik bersama komunitas sekaligus menerapkan gaya hidup bebas plastik sekali pakai.",
        "philosophical_basis": "Danu Kertih, Segara Kertih, dan Isha Upanishad Mantra 1 (gaya hidup cukup dan bertanggung jawab terhadap ruang hidup bersama).",
        "practical_steps_json": [
            "Kumpulkan sampah plastik yang mencemari saluran air atau ruang terbuka hijau dengan perlengkapan aman.",
            "Pilah sampah yang terkumpul agar tidak sekadar berpindah tempat.",
            "Biasakan membawa botol minum dan tas belanja guna ulang setiap bepergian."
        ],
        "reflection_prompt": "Apa temuan Anda mengenai jenis sampah terbanyak di lokasi kegiatan, dan perubahan gaya hidup apa yang ingin Anda pertahankan?",
        "estimated_duration": "60 menit",
    },
]


RAG_EVALUATION_BENCHMARK: List[Dict[str, Any]] = [
    {
        "query": "Apa pengertian Tri Hita Karana dan sebutkan ketiga pilarnya?",
        "expected_pillar": "general",
        "expected_doc_slugs": ["falsafah-tri-hita-karana-harmoni-tiga-pilar"],
        "ground_truth_keywords": ["tiga", "kebahagiaan", "keharmonisan", "parahyangan", "pawongan", "palemahan"],
    },
    {
        "query": "Apa makna Cakra Yadnya dalam Bhagavad Gita Bab III?",
        "expected_pillar": "parahyangan",
        "expected_doc_slugs": ["bhagavad-gita-yadnya-kesetaraan-dan-bhakti"],
        "ground_truth_keywords": ["bhagavad gita", "yadnya", "hujan", "makanan", "siklus", "memelihara"],
    },
    {
        "query": "Jelaskan arti dan sumber pustaka suci ajaran Tat Twam Asi dalam pilar Pawongan!",
        "expected_pillar": "pawongan",
        "expected_doc_slugs": [
            "upanishad-tat-twam-asi-dan-isavasya",
            "falsafah-tri-hita-karana-harmoni-tiga-pilar",
        ],
        "ground_truth_keywords": ["chandogya upanishad", "atman", "engkau adalah itu", "empati", "pawongan"],
    },
    {
        "query": "Apa saja tiga bagian Tri Kaya Parisudha dalam kitab Sarasamuccaya?",
        "expected_pillar": "pawongan",
        "expected_doc_slugs": ["veda-dan-sarasamuccaya-susila-ahimsa-bhumi-sukta"],
        "ground_truth_keywords": ["sarasamuccaya", "manacika", "wacika", "kayika", "pikiran", "perkataan", "perbuatan"],
    },
    {
        "query": "Bagaimana sistem Subak di Bali mengimplementasikan Tri Hita Karana dan bagaimana kaitannya dengan Sad Kertih?",
        "expected_pillar": "palemahan",
        "expected_doc_slugs": [
            "kearifan-ekologis-bali-subak-tumpek-wariga-nyepi",
            "kajian-lontar-sad-kertih-dan-tata-susila",
        ],
        "ground_truth_keywords": ["subak", "unesco", "irigasi", "parahyangan", "pawongan", "palemahan", "air"],
    },
    {
        "query": "Bagaimana pandangan Veda dalam Bhumi Sukta tentang hubungan manusia dengan bumi?",
        "expected_pillar": "palemahan",
        "expected_doc_slugs": ["veda-dan-sarasamuccaya-susila-ahimsa-bhumi-sukta"],
        "ground_truth_keywords": ["atharvaveda", "mata bhumih", "ibu pertiwi", "bumi"],
    },
]
