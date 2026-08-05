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
- [`data/2026/holiday.json`](data/2026/holiday.json)
- [`data/2025/holiday.json`](data/2025/holiday.json)
- [`data/2024/holiday.json`](data/2024/holiday.json)
- [`data/2023/holiday.json`](data/2023/holiday.json)
- [`data/2022/holiday.json`](data/2022/holiday.json)
- [`data/2021/holiday.json`](data/2021/holiday.json)
- [`data/2020/holiday.json`](data/2020/holiday.json)

2. CSV
- [`data/2026/holiday.csv`](data/2026/holiday.csv)
- [`data/2025/holiday.csv`](data/2025/holiday.csv)
- [`data/2024/holiday.csv`](data/2024/holiday.csv)
- [`data/2023/holiday.csv`](data/2023/holiday.csv)
- [`data/2022/holiday.csv`](data/2022/holiday.csv)
- [`data/2021/holiday.csv`](data/2021/holiday.csv)
- [`data/2020/holiday.csv`](data/2020/holiday.csv)

3. SQL
- [`data/2026/holiday.sql`](data/2026/holiday.sql)
- [`data/2025/holiday.sql`](data/2025/holiday.sql)
- [`data/2024/holiday.sql`](data/2024/holiday.sql)
- [`data/2023/holiday.sql`](data/2023/holiday.sql)
- [`data/2022/holiday.sql`](data/2022/holiday.sql)
- [`data/2021/holiday.sql`](data/2021/holiday.sql)
- [`data/2020/holiday.sql`](data/2020/holiday.sql)

## Contributing
Contributions are welcome! Please fork the repository and create a pull request with your changes. Ensure that your code adheres to the project's coding standards.

## License
This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.