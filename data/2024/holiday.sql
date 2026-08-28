
    CREATE TABLE IF NOT EXISTS `tbl_states` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `name_ms` VARCHAR(191) NOT NULL,
        `name_en` VARCHAR(191) NOT NULL,
        `stars_letter_assign` VARCHAR(191) DEFAULT NULL,
        `is_friday_holiday` TINYINT(1) DEFAULT 0
    );
    

    INSERT IGNORE INTO `tbl_states` (`id`, `name_ms`, `name_en`, `stars_letter_assign`, `is_friday_holiday`)
    VALUES (1, "Johor", "Johor", "J", 1), (2, "Kedah", "Kedah", "H", 1), (3, "Kelantan", "Kelantan", "D", 1), (4, "Melaka", "Melaka", "M", 0), (5, "Negeri Sembilan", "Negeri Sembilan", "N", 0), (6, "Pahang", "Pahang", "C", 0), (7, "Perak", "Perak", "K", 0), (8, "Perlis", "Perlis", "P", 0), (9, "Pulau Pinang", "Penang", "B", 0), (10, "Sabah", "Sabah", "S", 0), (11, "Sarawak", "Sarawak", "W", 0), (12, "Selangor", "Selangor", "A", 0), (13, "Terengganu", "Terengganu", "T", 1), (14, "Wilayah Persekutuan Kuala Lumpur", "Federal Territory of Kuala Lumpur", NULL, 0), (15, "Wilayah Persekutuan Labuan", "Federal Territory of Labuan", NULL, 0), (16, "Wilayah Persekutuan Putrajaya", "Federal Territory of Putrajaya", NULL, 0);
    

    CREATE TABLE IF NOT EXISTS `tbl_holidays` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `name_ms` VARCHAR(255) NOT NULL,
        `name_en` VARCHAR(255) NOT NULL,
        `federal_holiday` TINYINT(1) NOT NULL,
        `state_holiday` TINYINT(1) NOT NULL,
        `is_replacement` TINYINT(1) NOT NULL DEFAULT 0,
        `date` DATE,
        `include_states` JSON,
        `exclude_states` JSON,
        UNIQUE KEY `unique_date_name` (`date`, `name_ms`)
    );
    

    INSERT IGNORE INTO `tbl_holidays` (`name_ms`, `name_en`, `federal_holiday`, `state_holiday`, `is_replacement`, `date`, `include_states`, `exclude_states`)
    VALUES
    ("Tahun Baharu", "New Year", 0, 1, 0, "2024-01-01", '[4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16]', '[1, 2, 3, 8, 13]'),
    ("Hari Keputeraan Yang diPertuan Besar Negeri Sembilan", "YDPB Negeri Sembilan's Birthday", 0, 1, 0, "2024-01-14", '[5]', '[1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Cuti Hari Keputeraan Yang diPertuan Besar Negeri Sembilan", "YDPB Negeri Sembilan's Birthday Holiday", 0, 1, 1, "2024-01-15", '[5]', '[1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Thaipusam", "Thaipusam", 0, 1, 0, "2024-01-25", '[1, 5, 7, 9, 12, 14, 16]', '[2, 3, 4, 6, 8, 10, 11, 13, 15]'),
    ("Hari Wilayah Persekutuan", "Federal Territory Day", 0, 1, 0, "2024-02-01", '[14, 15, 16]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]'),
    ("Israk dan Mikraj", "Israk and Mikraj", 0, 1, 0, "2024-02-08", '[2, 5, 8, 13]', '[1, 3, 4, 6, 7, 9, 10, 11, 12, 14, 15, 16]'),
    ("Tahun Baharu Cina", "Chinese New Year", 1, 0, 0, "2024-02-10", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Tahun Baharu Cina (Hari Kedua)", "Chinese New Year Holiday", 1, 1, 0, "2024-02-11", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Cuti Tahun Baharu Cina", "Chinese New Year Holiday", 1, 1, 1, "2024-02-12", '[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[1, 2]'),
    ("Hari Pengisytiharan Tarikh Kemerdekaan", "Independence Declaration Day", 0, 1, 0, "2024-02-20", '[4]', '[1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Ulang Tahun Pertabalan Sultan Terengganu", "Installation of Sultan Terengganu", 0, 1, 0, "2024-03-04", '[13]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Awal Ramadan", "Awal Ramadan", 0, 1, 0, "2024-03-12", '[1, 2, 4]', '[3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Johor", "Sultan of Johor's Birthday", 0, 1, 0, "2024-03-23", '[1]', '[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Nuzul AlQuran", "Nuzul Al-Quran", 0, 1, 0, "2024-03-28", '[3, 6, 7, 8, 9, 12, 13, 14, 15, 16]', '[1, 2, 4, 5, 10, 11]'),
    ("Good Friday", "Good Friday", 0, 1, 0, "2024-03-29", '[10, 11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16]'),
    ("Hari Raya Puasa", "Hari Raya Aidilfitri", 1, 0, 0, "2024-04-10", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Raya Puasa (Hari Kedua)", "Hari Raya Aidilfitri Holiday", 1, 0, 0, "2024-04-11", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Keputeraan Sultan Terengganu", "Sultan of Terengganu's Birthday", 0, 1, 0, "2024-04-26", '[13]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Pekerja", "Labour Day", 1, 0, 0, "2024-05-01", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Ulang Tahun Keputeraan Raja Perlis", "Raja Perlis' Birthday", 0, 1, 0, "2024-05-17", '[8]', '[1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Wesak", "Wesak Day", 1, 0, 0, "2024-05-22", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Hol Almarhum Sultan Ahmad Shah AlMusta'in Billah", "Hari Hol Almarhum Sultan Ahmad Shah AlMusta'in Billah", 0, 1, 0, "2024-05-22", '[6]', '[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Pesta Kaamatan (Pesta Menuai)", "Harvest Festival", 0, 1, 0, "2024-05-30", '[10, 15]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 16]'),
    ("Pesta Kaamatan (Pesta Menuai)", "Harvest Festival", 0, 1, 0, "2024-05-31", '[10, 15]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 16]'),
    ("Perayaan Hari Gawai Dayak", "Hari Gawai", 0, 1, 0, "2024-06-01", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Perayaan Hari Gawai Dayak", "Hari Gawai", 0, 1, 0, "2024-06-02", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Rasmi Seri Paduka Baginda Yang diPertuan Agong", "Agong's Birthday", 1, 0, 0, "2024-06-03", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Cuti Perayaan Hari Gawai Dayak", "Hari Gawai Holiday", 0, 1, 1, "2024-06-04", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Hari Arafah", "Arafat Day", 0, 1, 0, "2024-06-16", '[3, 13]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Raya Qurban", "Hari Raya Haji", 1, 0, 0, "2024-06-17", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Raya Qurban (Hari Kedua)", "Hari Raya Haji Holiday", 1, 1, 0, "2024-06-18", '[2, 3, 8, 13]', '[1, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Kedah", "Sultan of Kedah's Birthday", 0, 1, 0, "2024-06-30", '[2]', '[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Awal Muharam (Maal Hijrah)", "Awal Muharam (Maal Hijrah)", 1, 0, 0, "2024-07-07", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Ulang Tahun Perisytiharan Tapak Warisan Dunia", "Georgetown World Heritage City Day", 0, 1, 0, "2024-07-07", '[9]', '[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16]'),
    ("Cuti Awal Muharam (Maal Hijrah)", "Awal Muharam (Maal Hijrah) Holiday", 1, 0, 1, "2024-07-08", '[4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]', '[1, 2, 3, 13]'),
    ("Cuti Hari Ulang Tahun Perisytiharan Tapak Warisan Dunia", "Georgetown World Heritage City Day Holiday", 0, 1, 1, "2024-07-08", '[9]', '[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Pulau Pinang", "Penang Governor's Birthday", 0, 1, 0, "2024-07-13", '[9]', '[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Kemerdekaan Sarawak", "Sarawak Day", 0, 1, 0, "2024-07-22", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Pahang", "Sultan of Pahang's Birthday", 0, 1, 0, "2024-07-30", '[6]', '[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Hol Almarhum Sultan Iskandar", "Hari Hol Johor", 0, 1, 0, "2024-08-11", '[1]', '[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Melaka", "Melaka Governor's Birthday", 0, 1, 0, "2024-08-24", '[4]', '[1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Melaka", "Melaka Governor's Birthday", 0, 1, 0, "2024-08-26", '[4]', '[1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Kebangsaan", "Merdeka Day", 1, 0, 0, "2024-08-31", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Cuti Hari Kebangsaan", "Merdeka Day Holiday", 1, 0, 1, "2024-09-01", '[3, 13]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Keputeraan Nabi Muhammad S.A.W. (Maulidur Rasul)", "Prophet Muhammad's Birthday", 1, 0, 0, "2024-09-16", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Malaysia", "Malaysia Day", 1, 0, 0, "2024-09-16", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Keputeraan Sultan Kelantan", "Sultan of Kelantan's Birthday", 0, 1, 0, "2024-09-29", '[3]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Kelantan", "Sultan of Kelantan's Birthday", 0, 1, 0, "2024-09-30", '[3]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Sabah", "Sabah Governor's Birthday", 0, 1, 0, "2024-10-05", '[10]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Sarawak", "Sarawak Governor's Birthday", 0, 1, 0, "2024-10-12", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Hari Deepavali", "Deepavali", 1, 0, 0, "2024-10-31", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]', '[11]'),
    ("Hari Keputeraan Sultan Perak", "Sultan of Perak's Birthday", 0, 1, 0, "2024-11-01", '[7]', '[1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Selangor", "Sultan of Selangor's Birthday", 0, 1, 0, "2024-12-11", '[12]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16]'),
    ("Christmas Eve", "Christmas Eve", 0, 1, 0, "2024-12-24", '[10]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16]'),
    ("Hari Krismas", "Christmas Day", 1, 0, 0, "2024-12-25", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]');
    