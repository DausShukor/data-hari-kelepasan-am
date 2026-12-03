# Hari Kelepasan Am

## Description
Maklumat berkaitan dengan Hari Kelepasan Am (Persekutuan & Negeri). Sumber maklumat adalah dari [Bahagian Kabinet, Perlembagaan dan Perhubungan Antara Kerajaan](https://www.kabinet.gov.my/bkpp). Data yang dikumpul akan disimpan dalam folder [`data`](data).

## Requirements
- Python 3.9+
- `pdfplumber`
- `pandas`
- `requests`

## Installation
1. Clone the repository:
    ```sh
    git clone https://github.com/DausShukor/data-hari-kelepasan-am.git
    cd data-hari-kelepasan-am
    ```

2. Install the required packages:
    ```sh
    pip install -r requirements.txt
    ```

## Usage
To extract data for a specific year or multiple years, run the following command:

```sh
python index.py --year YEAR
```

Replace `YEAR` with the desired year(s). For multiple years, separate them with commas (e.g., `2024,2025`).

Example:
```sh
python index.py --year 2024
```

Options:
- `--output-dir DIR` — write per-year output under `DIR` instead of `data` (default: `data`).
- `--force-download` — re-download the source PDF even if a local copy already exists.
- `-v, --verbose` — enable debug logging.

## Development
Install dev dependencies and run the test suite:

```sh
pip install -r requirements-dev.txt
pytest
```

## Data Files
1. JSON
- [`data/2027/holiday.json`](data/2027/holiday.json)
- [`data/2026/holiday.json`](data/2026/holiday.json)
- [`data/2025/holiday.json`](data/2025/holiday.json)
- [`data/2024/holiday.json`](data/2024/holiday.json)
- [`data/2023/holiday.json`](data/2023/holiday.json)
- [`data/2022/holiday.json`](data/2022/holiday.json)
- [`data/2021/holiday.json`](data/2021/holiday.json)
- [`data/2020/holiday.json`](data/2020/holiday.json)

2. CSV
- [`data/2027/holiday.csv`](data/2027/holiday.csv)
- [`data/2026/holiday.csv`](data/2026/holiday.csv)
- [`data/2025/holiday.csv`](data/2025/holiday.csv)
- [`data/2024/holiday.csv`](data/2024/holiday.csv)
- [`data/2023/holiday.csv`](data/2023/holiday.csv)
- [`data/2022/holiday.csv`](data/2022/holiday.csv)
- [`data/2021/holiday.csv`](data/2021/holiday.csv)
- [`data/2020/holiday.csv`](data/2020/holiday.csv)

3. SQL
- [`data/2027/holiday.sql`](data/2027/holiday.sql)
- [`data/2026/holiday.sql`](data/2026/holiday.sql)
- [`data/2025/holiday.sql`](data/2025/holiday.sql)
- [`data/2024/holiday.sql`](data/2024/holiday.sql)
- [`data/2023/holiday.sql`](data/2023/holiday.sql)
- [`data/2022/holiday.sql`](data/2022/holiday.sql)
- [`data/2021/holiday.sql`](data/2021/holiday.sql)
- [`data/2020/holiday.sql`](data/2020/holiday.sql)

## Replacement Days (Cuti Ganti)
In addition to the holidays published in the source PDF, this project computes replacement-day
("Cuti \<holiday>") entries under the Holidays Act 1951 (Akta 369) s.3: when a public holiday falls
on a state's weekly holiday trigger day, it is replaced by the next day that isn't itself a weekend
day or an existing holiday for that state. Replacement rows are marked with `is_replacement: true`
in JSON (`Is Replacement` in CSV, `is_replacement` column in SQL).

The trigger day is **not** the same across all three Friday–Saturday-weekend states, despite how
they're often described together. Each state's trigger is set by that State Authority's own
notification (Akta 369 s.3 proviso), not by one federal default:

| State | Trigger day | Source |
|---|---|---|
| Kedah | Friday (Saturday holidays are **not** replaced) | Pejabat SUK Kedah, Ruj. PSU(K)376-1398 Jld.22(53) (2 Dis 2025), ["Jadual Hari Kelepasan Am Negeri Kedah Darul Aman Tahun 2026"](https://mmk.kedah.gov.my/wp-content/uploads/2025/12/JADUAL-HARI-KELEPASAN-AM-NEGERI-KEDAH-DARUL-AMAN-TAHUN-2026.pdf), notes (i)–(ii) |
| Kelantan | Saturday (Friday holidays are **not** replaced) | Kerajaan Negeri Kelantan, Pekeliling Perkhidmatan Bil. 7 Tahun 1996, "Kedudukan Cuti Gantian Bagi Kelepasan Mingguan Dan Kelepasan Am", para 3.2 — provided directly by a contributor as a local PDF; no public URL found on kelantan.gov.my |
| Terengganu | Saturday (Friday holidays are **not** replaced) | No primary circular found; inferred from a real case reported at [logmasuk.my](https://logmasuk.my/cuti-umum/hari-keputeraan-sultan-terengganu/) — Hari Keputeraan Sultan Terengganu fell on Sabtu 26 Apr 2025 and was followed by a reported extra holiday on Ahad 27 Apr 2025 — cross-checked against [fariz.my's 2022 calendar](https://fariz.my/kalendar-2022/), where the same holiday falling on Jumaat 4 Mac 2022 had no reported replacement |
| Johor (2020–2024 only) | Friday (Saturday holidays are **not** replaced) | Johor ran its own Friday–Saturday weekend from 1 Jan 2014 (Sultan Ibrahim's decree) until reverting to Saturday–Sunday on 1 Jan 2025 (Tunku Mahkota Ismail's decree) — see [mkn.gov.my](https://www.mkn.gov.my/web/ms/2024/12/31/2025-johor-cuti-hujung-minggu-sabtu-ahad-antara-perkara-baharu-berkuat-kuasa-esok/) and [SCMP](https://www.scmp.com/news/asia/southeast-asia/article/3281348/malaysias-johor-state-reverts-saturday-sunday-weekend-after-11-years) on the reversion. While on Friday–Saturday, Johor followed the same rule as Kedah — confirmed via reporting on a Nov 2022 Johor cuti-ganti case ("if it falls on Saturday, it is not replaced") and independently by [easybook.com's 2020 calendar](https://www.easybook.com/en-my/info/public-holidays/2020-dates), which explicitly excludes Johor (alongside Kedah) from the 27 Jan 2020 Chinese New Year replacement day |
| All other states | Sunday | [Akta 369 (Akta Hari Kelepasan 1951)](https://jtksm.mohr.gov.my/sites/default/files/2023-06/Akta%20369%20-%20Akta%20Hari%20Kelepasan%201951.pdf), s.2 default definition of "hari kelepasan mingguan" |

Background on the Hari Kelepasan Mingguan (HKM) vs Hari Rehat Mingguan (HRM) distinction that s.3 actually
keys off: [JPA Pekeliling Perkhidmatan — Waktu Bekerja](https://www.usm.my/images/sustainability/2025/Policy/Waktu_Bekerja.pdf).

Because Johor's rule changed mid-history, `JOHOR_FRIDAY_WEEKEND_LAST_YEAR` in `index.py` makes the
trigger day year-dependent for Johor specifically — every other state's trigger day is fixed across
all years in this dataset.

### Sabah and Sarawak
Akta 369 explicitly limits itself to Peninsular Malaysia and Labuan (s.1(2)); Sabah and Sarawak each run
on their own separate law. Both were checked directly rather than assumed:

- **Sabah**: [Holidays Ordinance (Sabah Cap. 56)](https://www.kabinet.gov.my/storage/2024/11/1948_06_17_holidayordinance_sabahcap56.pdf),
  s.3(3) — a Schedule holiday falling on a Sunday is replaced by the following day. s.2(2) defines "the
  day next following" as the next day that isn't itself already a Public Holiday, i.e. the ordinance
  already has its own cascade-past-existing-holidays clause.
- **Sarawak**: [Labour Ordinance (Sarawak Cap. 76)](https://lawnet.sarawak.gov.my/lawnet_file/Ordinance/ORD_F-LABOUR%20LawNet(Watermark)FRO.pdf),
  s.104(1)(b) proviso — a gazetted holiday falling on a rest day is replaced by the working day
  following it.

Both are the same shape as the Peninsular rule (Sunday/rest-day trigger, next available working day),
so this project applies the same default Sunday-trigger logic to Sabah and Sarawak — there is no
statutory basis found for treating them differently.

One thing this project does **not** attempt to model: what happens when two or more holidays stack on
the same Sunday. Neither ordinance's text fully determines the outcome in that case, and real
announcements for such years have come from discretionary state notices rather than a fixed formula —
e.g. for 2026, Hari Wesak and Pesta Kaamatan both fell on Ahad 31 Mei, and Sabah's Labour Department
announced *separate* replacement days (2 Jun for Kaamatan, 3 Jun for Wesak — [themalaysiapress.com](https://themalaysiapress.com/2026/05/21/cuti-kaamatan-dan-wesak-bertindih-pekerja-sabah-layak-cuti-ganti/)),
while Sarawak separately announced a replacement for Hari Gawai on 4 Jun because it coincided with
Hari Keputeraan Agong on 1 Jun ([DayakDaily](https://dayakdaily.com/swak-workers-entitled-to-replacement-public-holidays-in-june-2026-due-to-festive-overlap/)).
This project's formula-based approach (both replacements landing on 2 Jun, computed independently per
holiday) is a defensible reading of the statutory text, but does not match that specific administrative
announcement. Years with multiple Sabah/Sarawak holidays colliding on one Sunday are worth manually
cross-checking against that year's state Labour Department notice rather than trusting the computed
date outright.

This logic lives in `compute_replacement_holidays()` / `STATE_TRIGGER_WEEKDAY_OVERRIDES` in
[`index.py`](index.py); see the comment there for the full citations.

## Contributing
Contributions are welcome! Please fork the repository and create a pull request with your changes. Ensure that your code adheres to the project's coding standards.

## License
This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.