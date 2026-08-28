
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
    ("Tahun Baru 2020", "New Year Holiday", 0, 1, 0, "2020-01-01", '[4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16]', '[1, 2, 3, 8, 13]'),
    ("Hari Keputeraan Yang diPertuan Besar Negeri Sembilan", "YDPB Negeri Sembilan's Birthday", 0, 1, 0, "2020-01-14", '[5]', '[1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Tahun Baru Cina", "Chinese New Year", 1, 0, 0, "2020-01-25", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Tahun Baru Cina (Hari Kedua)", "Chinese New Year Holiday", 1, 1, 0, "2020-01-26", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Cuti Tahun Baru Cina", "Chinese New Year Holiday", 1, 1, 1, "2020-01-27", '[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[1, 2]'),
    ("Hari Wilayah Persekutuan", "Federal Territory Day", 0, 1, 0, "2020-02-01", '[14, 15, 16]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]'),
    ("Hari Thaipusam", "Thaipusam", 0, 1, 0, "2020-02-08", '[1, 5, 7, 9, 12, 14, 16]', '[2, 3, 4, 6, 8, 10, 11, 13, 15]'),
    ("Hari Ulang Tahun Pertabalan Sultan Terengganu", "Installation of Sultan Terengganu", 0, 1, 0, "2020-03-04", '[13]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Israk dan Mikraj", "Israk and Mikraj", 0, 1, 0, "2020-03-22", '[2, 5, 8, 13]', '[1, 3, 4, 6, 7, 9, 10, 11, 12, 14, 15, 16]'),
    ("Cuti Israk dan Mikraj", "Israk and Mikraj Holiday", 0, 1, 1, "2020-03-23", '[5, 8]', '[1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Johor", "Sultan of Johor's Birthday", 0, 1, 0, "2020-03-23", '[1]', '[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Good Friday", "Good Friday", 0, 1, 0, "2020-04-10", '[10, 11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16]'),
    ("Hari Perisytiharan Melaka Sebagai Bandaraya Bersejarah", "Melaka Historical City Day", 0, 1, 0, "2020-04-15", '[4]', '[1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Awal Ramadan", "Awal Ramadan", 0, 1, 0, "2020-04-24", '[1, 2, 4]', '[3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Cuti Awal Ramadan", "Awal Ramadan Holiday", 0, 1, 1, "2020-04-26", '[1, 2]', '[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Terengganu", "Sultan of Terengganu's Birthday", 0, 1, 0, "2020-04-26", '[13]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Pekerja", "Labour Day", 1, 0, 0, "2020-05-01", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Cuti Hari Pekerja", "Labour Day Holiday", 1, 0, 1, "2020-05-03", '[1, 2]', '[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Wesak", "Wesak Day", 1, 0, 0, "2020-05-07", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Nuzul AlQuran", "Nuzul Al-Quran", 0, 1, 0, "2020-05-10", '[3, 6, 7, 8, 9, 12, 13, 14, 15, 16]', '[1, 2, 4, 5, 10, 11]'),
    ("Cuti Hari Nuzul AlQuran", "Nuzul Al-Quran Holiday", 0, 1, 1, "2020-05-11", '[6, 7, 8, 9, 12, 14, 15, 16]', '[1, 2, 3, 4, 5, 10, 11, 13]'),
    ("Hari Hol", "Hari Hol", 0, 1, 0, "2020-05-22", '[6]', '[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Raya Puasa", "Hari Raya Aidilfitri", 1, 0, 0, "2020-05-24", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Raya Puasa (Hari Kedua)", "Hari Raya Aidilfitri Holiday", 1, 0, 0, "2020-05-25", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Cuti Hari Raya Puasa", "Hari Raya Aidilfitri Holiday", 1, 0, 1, "2020-05-26", '[4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]', '[1, 2, 3, 13]'),
    ("Pesta Kaamatan (Pesta Menuai)", "Harvest Festival", 0, 1, 0, "2020-05-30", '[10, 15]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 16]'),
    ("Pesta Kaamatan (Pesta Menuai)", "Harvest Festival", 0, 1, 0, "2020-05-31", '[10, 15]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 16]'),
    ("Cuti Pesta Kaamatan (Pesta Menuai)", "Harvest Festival Holiday", 0, 1, 1, "2020-06-01", '[10, 15]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 16]'),
    ("Perayaan Hari Gawai Dayak", "Hari Gawai", 0, 1, 0, "2020-06-01", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Perayaan Hari Gawai Dayak", "Hari Gawai", 0, 1, 0, "2020-06-02", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Seri Paduka Baginda Yang diPertuan Agong", "Agong's Birthday", 1, 0, 0, "2020-06-08", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Keputeraan Sultan Kedah", "Sultan of Kedah's Birthday", 0, 1, 0, "2020-06-21", '[2]', '[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Ulang Tahun Perisytiharan Tapak Warisan Dunia", "Georgetown World Heritage City Day", 0, 1, 0, "2020-07-07", '[9]', '[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Pulau Pinang", "Penang Governor's Birthday", 0, 1, 0, "2020-07-11", '[9]', '[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Ulang Tahun Keputeraan Raja Perlis", "Raja Perlis' Birthday", 0, 1, 0, "2020-07-17", '[8]', '[1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Kemerdekaan Sarawak", "Sarawak Day", 0, 1, 0, "2020-07-22", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Hari Arafah", "Arafat Day", 0, 1, 0, "2020-07-30", '[13]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Pahang", "Sultan of Pahang's Birthday", 0, 1, 0, "2020-07-30", '[6]', '[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Raya Qurban", "Hari Raya Haji", 1, 0, 0, "2020-07-31", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Raya Qurban (Hari Kedua)*", "Hari Raya Haji Holiday", 1, 0, 0, "2020-08-01", '[3, 13]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Raya Qurban (Hari Kedua)", "Hari Raya Haji Holiday", 0, 1, 0, "2020-08-01", '[2, 8]', '[1, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Cuti Hari Raya Qurban", "Hari Raya Haji Holiday", 1, 0, 1, "2020-08-02", '[1, 2]', '[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Cuti Hari Raya Qurban (Hari Kedua)*", "Hari Raya Haji Holiday Holiday", 1, 0, 1, "2020-08-02", '[3, 13]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Awal Muharam (Maal Hijrah)", "Awal Muharam (Maal Hijrah)", 1, 0, 0, "2020-08-20", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Kebangsaan", "Merdeka Day", 1, 0, 0, "2020-08-31", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Malaysia", "Malaysia Day", 1, 0, 0, "2020-09-16", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Hol Almarhum Sultan Iskandar", "Hari Hol Johor", 0, 1, 0, "2020-09-24", '[1]', '[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Sabah", "Sabah Governor's Birthday", 0, 1, 0, "2020-10-03", '[10]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Melaka", "Melaka Governor's Birthday", 0, 1, 0, "2020-10-09", '[4]', '[1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Jadi Yang diPertua Negeri Sarawak", "Sarawak Governor's Birthday", 0, 1, 0, "2020-10-10", '[11]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Nabi Muhammad S.A.W. (Maulidur Rasul)", "Prophet Muhammad's Birthday", 1, 0, 0, "2020-10-29", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Hari Keputeraan Sultan Perak", "Sultan of Perak's Birthday", 0, 1, 0, "2020-11-06", '[7]', '[1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Kelantan", "Sultan of Kelantan's Birthday", 0, 1, 0, "2020-11-11", '[3]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Kelantan", "Sultan of Kelantan's Birthday", 0, 1, 0, "2020-11-12", '[3]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]'),
    ("Hari Deepavali", "Deepavali", 1, 0, 0, "2020-11-14", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16]', '[11]'),
    ("Cuti Hari Deepavali", "Deepavali Holiday", 1, 0, 1, "2020-11-15", '[3, 13]', '[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]'),
    ("Hari Keputeraan Sultan Selangor", "Sultan of Selangor's Birthday", 0, 1, 0, "2020-12-11", '[12]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16]'),
    ("Christmas Eve", "Christmas Eve", 0, 1, 0, "2020-12-24", '[10]', '[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16]'),
    ("Hari Krismas", "Christmas Day", 1, 0, 0, "2020-12-25", '[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]', '[]'),
    ("Cuti Hari Krismas", "Christmas Day Holiday", 1, 0, 1, "2020-12-27", '[1, 2]', '[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]');
    