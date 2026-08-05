"""Extract Malaysian public holiday tables from Jabatan Kabinet PDFs into CSV/JSON/SQL."""

import argparse
import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd
import pdfplumber
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger("hari_kelepasan_am")

STATE_NAMES = [
    "Wilayah Persekutuan Kuala Lumpur", "Wilayah Persekutuan Labuan", "Wilayah Persekutuan Putrajaya",
    "Johor", "Kedah", "Kelantan", "Melaka", "Negeri Sembilan", "Pahang", "Perak", "Perlis",
    "Pulau Pinang", "Sabah", "Sarawak", "Selangor", "Terengganu",
]

STATE_NAMES_EN = [
    "Federal Territory of Kuala Lumpur", "Federal Territory of Labuan", "Federal Territory of Putrajaya",
    "Johor", "Kedah", "Kelantan", "Melaka", "Negeri Sembilan", "Pahang", "Perak", "Perlis",
    "Penang", "Sabah", "Sarawak", "Selangor", "Terengganu",
]

TABLE_HEADERS = ["Bil.", "Hari Kelepasan Am", "Status", "Tarikh", "Hari"] + STATE_NAMES

# Mapping of Malay month names to English month names for date parsing
MALAY_MONTHS = {
    "Januari": "January", "Februari": "February", "Mac": "March", "April": "April",
    "Mei": "May", "Jun": "June", "Julai": "July", "Ogos": "August",
    "September": "September", "Oktober": "October", "November": "November", "Disember": "December",
}

# Predefined dictionary for translations
TRANSLATIONS = {
    "Tahun Baru": "New Year",
    "Tahun Baharu": "New Year",
    "Hari Keputeraan Yang diPertuan Besar Negeri Sembilan": "YDPB Negeri Sembilan's Birthday",
    "Israk dan Mikraj": "Israk and Mikraj",
    "Tahun Baru Cina": "Chinese New Year",
    "Tahun Baharu Cina": "Chinese New Year",
    "Hari Wilayah Persekutuan": "Federal Territory Day",
    "Hari Thaipusam": "Thaipusam",
    "Hari Pengisytiharan Tarikh Kemerdekaan": "Independence Declaration Day",
    "Awal Ramadan": "Awal Ramadan",
    "Hari Ulang Tahun Pertabalan Sultan Terengganu": "Installation of Sultan Terengganu",
    "Hari Nuzul AlQuran": "Nuzul Al-Quran",
    "Hari Keputeraan Sultan Johor": "Sultan of Johor's Birthday",
    "Hari Raya Puasa": "Hari Raya Aidilfitri",
    "Good Friday": "Good Friday",
    "Hari Keputeraan Sultan Terengganu": "Sultan of Terengganu's Birthday",
    "Hari Pekerja": "Labour Day",
    "Hari Wesak": "Wesak Day",
    "Hari Ulang Tahun Keputeraan Raja Perlis": "Raja Perlis' Birthday",
    "Pesta Kaamatan (Pesta Menuai)": "Harvest Festival",
    "Perayaan Hari Gawai Dayak": "Hari Gawai",
    "Hari Keputeraan Seri Paduka Baginda Yang diPertuan Agong": "Agong's Birthday",
    "Hari Keputeraan Rasmi Seri Paduka Baginda Yang diPertuan Agong": "Agong's Birthday",
    "Hari Arafah": "Arafat Day",
    "Hari Raya Qurban": "Hari Raya Haji",
    "Hari Keputeraan Sultan Kedah": "Sultan of Kedah's Birthday",
    "Awal Muharram (Maal Hijrah)": "Awal Muharram",
    "Hari Ulang Tahun Perisytiharan Tapak Warisan Dunia": "Georgetown World Heritage City Day",
    "Hari Jadi Yang diPertua Negeri Pulau Pinang": "Penang Governor's Birthday",
    "Hari Kemerdekaan Sarawak": "Sarawak Day",
    "Hari Keputeraan Sultan Pahang": "Sultan of Pahang's Birthday",
    "Hari Hol Almarhum Sultan Ahmad Shah ALMusta'in Billah Ibni Almarhum Sultan Abu Bakar": "Hari Hol Pahang",
    "Hari Hol Almarhum Sultan Iskandar": "Hari Hol Johor",
    "Hari Perisytiharan Melaka Sebagai Bandaraya Bersejarah": "Melaka Historical City Day",
    "Hari Jadi Yang diPertua Negeri Melaka": "Melaka Governor's Birthday",
    "Hari Kebangsaan": "Merdeka Day",
    "Hari Keputeraan Nabi Muhammad S.A.W. (Maulidur Rasul)": "Prophet Muhammad's Birthday",
    "Hari Malaysia": "Malaysia Day",
    "Hari Keputeraan Sultan Kelantan": "Sultan of Kelantan's Birthday",
    "Hari Jadi Yang diPertua Negeri Sabah": "Sabah Governor's Birthday",
    "Hari Jadi Yang diPertua Negeri Sarawak": "Sarawak Governor's Birthday",
    "Hari Deepavali": "Deepavali",
    "Hari Keputeraan Sultan Perak": "Sultan of Perak's Birthday",
    "Hari Keputeraan Sultan Selangor": "Sultan of Selangor's Birthday",
    "Hari Krismas": "Christmas Day",
    "Christmas Eve": "Christmas Eve",
}

STARS_LETTER_ASSIGN = {
    'Perlis': 'P', 'Kedah': 'H', 'Pulau Pinang': 'B', 'Perak': 'K', 'Selangor': 'A',
    'Negeri Sembilan': 'N', 'Melaka': 'M', 'Johor': 'J', 'Pahang': 'C', 'Terengganu': 'T',
    'Kelantan': 'D', 'Sabah': 'S', 'Sarawak': 'W',
}

REQUEST_TIMEOUT = 30


def _build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.mount("http://", HTTPAdapter(max_retries=retry))
    return session


def resolve_pdf_url(year: int) -> str:
    if year == 2026:
        return "https://www.kabinet.gov.my/storage/2025/08/HKA-2026.pdf"
    if 2023 <= year <= 2025:
        return f"https://www.kabinet.gov.my/storage/2024/11/hka_{year}.pdf"
    return f"https://www.kabinet.gov.my/bkpp/pdf/hari_kelepasan_am/hka_{year}.pdf"


def download_pdf(year: str, force: bool = False) -> Path:
    year_int = int(year)
    pdf_path = Path(f"hka_{year}.pdf")

    if pdf_path.exists() and not force:
        logger.info("Using cached PDF for year %s: %s", year, pdf_path)
        return pdf_path

    url = resolve_pdf_url(year_int)
    session = _build_session()
    response = session.get(url, allow_redirects=True, timeout=REQUEST_TIMEOUT)

    if response.status_code == 200 and response.url == url:
        pdf_path.write_bytes(response.content)
        logger.info("Downloaded PDF for year %s: %s", year, pdf_path)
        return pdf_path
    if response.url != url:
        raise FileNotFoundError(f"Requested PDF for year {year} not found. Redirected to {response.url}.")
    raise RuntimeError(f"Failed to download PDF for year {year}. Status code: {response.status_code}")


def split_newlines_into_rows(df: pd.DataFrame) -> pd.DataFrame:
    new_rows = []
    for _, row in df.iterrows():
        row_splits = [str(cell).split("\n") if isinstance(cell, str) and "\n" in cell else [cell] for cell in row]
        max_length = max(len(splits) for splits in row_splits)
        expanded_rows = zip(*[splits + [None] * (max_length - len(splits)) for splits in row_splits])
        new_rows.extend(expanded_rows)

    new_df = pd.DataFrame(new_rows, columns=df.columns)

    # Merge text in "Hari Kelepasan Am" if the row only has a value for that column or if "Tarikh" is missing
    i = 1
    while i < len(new_df):
        if pd.notnull(new_df.at[i, "Hari Kelepasan Am"]) and (new_df.iloc[i, 1:].isnull().all() or pd.isnull(new_df.at[i, "Tarikh"])):
            new_df.at[i - 1, "Hari Kelepasan Am"] += " " + new_df.at[i, "Hari Kelepasan Am"]
            new_df.drop(i, inplace=True)
            new_df.reset_index(drop=True, inplace=True)
        else:
            i += 1

    return new_df


def merge_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    def combine_status(status_series):
        statuses = status_series.dropna().unique()
        return "(P)/(N)" if "(P)" in statuses and "(N)" in statuses else "/".join(sorted(statuses))

    grouped = df.groupby(["Hari Kelepasan Am", "Tarikh"], as_index=False)
    return grouped.agg({
        "Status": combine_status,
        **{col: "first" for col in df.columns if col not in ["Hari Kelepasan Am", "Tarikh", "Status"]},
    })


def extract_table_with_checkmarks(page, page_number: int, headers: list) -> pd.DataFrame:
    treat_newlines_as_rows = page_number in (1, 2, 3)
    table = page.extract_table()
    if not table:
        return pd.DataFrame(columns=headers)

    df = pd.DataFrame(table[1:], columns=headers[:len(table[0])])
    df = df.reindex(columns=headers, fill_value=None)

    df.replace({r'[^\x00-\x7F]+': '/'}, regex=True, inplace=True)
    df.replace({r'-': ''}, regex=True, inplace=True)
    df.replace({r' \*': ''}, regex=True, inplace=True)
    if treat_newlines_as_rows:
        df = split_newlines_into_rows(df)
    else:
        df.replace({r'\n': ' '}, regex=True, inplace=True)
    df.dropna(how='all', subset=headers[:4], inplace=True)  # Remove rows with empty first 4 cells

    if page_number in (1, 2, 3):
        df = df.astype(object)
        shifted = df.iloc[:, 2:].shift(periods=0, axis=1)
        df.iloc[:, 3:] = shifted.iloc[:, :-1]
        df["Status"] = "(P)" if page_number == 1 else "(N)"

    return df


def parse_tarikh_to_iso(tarikh: Optional[str], year: str) -> Optional[str]:
    if pd.isnull(tarikh):
        return None
    try:
        day, month = tarikh.split()
        month_en = MALAY_MONTHS[month]
        return datetime.strptime(f"{day} {month_en} {year}", "%d %B %Y").strftime("%Y-%m-%d")
    except Exception:
        logger.exception("Failed to parse Tarikh %r for year %s", tarikh, year)
        return None


def transform_to_json(df: pd.DataFrame, year: str) -> list:
    records = []
    for _, row in df.iterrows():
        date = parse_tarikh_to_iso(row["Tarikh"], year)
        status = row["Status"]
        record = {
            "name": row["Hari Kelepasan Am"],
            "federal_holiday": "P" in status,
            "state_holiday": "N" in status,
            "date": date,
            "include": sorted([state for state in STATE_NAMES if row[state] == "/"]),
            "exclude": sorted([state for state in STATE_NAMES if row[state] != "/"]),
        }
        records.append(record)
    return records


def order_by_tarikh_status_name(df: pd.DataFrame, year: str) -> pd.DataFrame:
    def parse_tarikh(tarikh):
        if pd.isnull(tarikh):
            return None
        try:
            day, malay_month = tarikh.split()
            english_month = MALAY_MONTHS[malay_month]
            return datetime.strptime(f"{day} {english_month} {year}", "%d %B %Y")
        except Exception:
            logger.exception("Failed to parse Tarikh %r for year %s", tarikh, year)
            return None

    df = df.copy()
    df["Parsed_Tarikh"] = df["Tarikh"].apply(parse_tarikh)
    df["Status_PRIORITY"] = df["Status"].apply(lambda x: 0 if "P" in x else 1)
    df = df.sort_values(by=["Parsed_Tarikh", "Status_PRIORITY", "Hari Kelepasan Am"])
    return df.drop(columns=["Parsed_Tarikh", "Status_PRIORITY"])


def reorder_columns_to_original(df: pd.DataFrame, headers: list) -> pd.DataFrame:
    return df[[col for col in headers if col in df.columns]]


def renumber_bil(df: pd.DataFrame) -> pd.DataFrame:
    if "Bil." in df.columns:
        df = df.copy()
        df["Bil."] = range(1, len(df) + 1)
    return df


def create_table_statement() -> str:
    return """
    CREATE TABLE IF NOT EXISTS `tbl_holidays` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `name_ms` VARCHAR(255) NOT NULL,
        `name_en` VARCHAR(255) NOT NULL,
        `federal_holiday` TINYINT(1) NOT NULL,
        `state_holiday` TINYINT(1) NOT NULL,
        `date` DATE,
        `include_states` JSON,
        `exclude_states` JSON,
        UNIQUE KEY `unique_date_name` (`date`, `name_ms`)
    );
    """


def create_states_table_statement() -> str:
    return """
    CREATE TABLE IF NOT EXISTS `tbl_states` (
        `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        `name_ms` VARCHAR(191) NOT NULL,
        `name_en` VARCHAR(191) NOT NULL,
        `stars_letter_assign` VARCHAR(191) DEFAULT NULL,
        `is_friday_holiday` TINYINT(1) DEFAULT 0
    );
    """


def generate_state_inserts(state_ids: dict) -> str:
    sorted_state_names = sorted(zip(STATE_NAMES, STATE_NAMES_EN))
    values = []
    for state_name_ms, state_name_en in sorted_state_names:
        stars_letter = STARS_LETTER_ASSIGN.get(state_name_ms)
        stars_letter_sql = f'"{stars_letter}"' if stars_letter else "NULL"
        is_friday_holiday = 1 if state_name_ms in ("Terengganu", "Kelantan", "Kedah") else 0
        values.append(
            f'({state_ids[state_name_ms]}, "{state_name_ms}", "{state_name_en}", {stars_letter_sql}, {is_friday_holiday})'
        )
    joined_values = ', '.join(values)
    return f"""
    INSERT IGNORE INTO `tbl_states` (`id`, `name_ms`, `name_en`, `stars_letter_assign`, `is_friday_holiday`)
    VALUES {joined_values};
    """


def generate_state_ids() -> dict:
    sorted_states = sorted(STATE_NAMES)
    return {state: idx + 1 for idx, state in enumerate(sorted_states)}


def translate_to_english(malay_name: str) -> str:
    sorted_keys = sorted(TRANSLATIONS.keys(), key=len, reverse=True)
    malay_name_lower = malay_name.lower()
    for key in sorted_keys:
        key_lower = key.lower()
        if malay_name_lower == key_lower:
            return TRANSLATIONS[key]
        if malay_name_lower.startswith(key_lower):
            translation = TRANSLATIONS[key]
            remainder = malay_name[len(key):].strip()
            if remainder:
                translation += " Holiday"
            return translation
    return malay_name


def generate_mysql_inserts(df: pd.DataFrame, year: str, state_ids: dict) -> str:
    values = []
    for _, row in df.iterrows():
        date = parse_tarikh_to_iso(row["Tarikh"], year)
        status = row["Status"]
        federal_holiday = 1 if "P" in status else 0
        state_holiday = 1 if "N" in status else 0

        include_states = sorted(state_ids[state] for state in STATE_NAMES if row[state] == "/")
        exclude_states = sorted(state_ids[state] for state in STATE_NAMES if row[state] != "/")

        malay_name = row["Hari Kelepasan Am"]
        english_name = translate_to_english(malay_name)

        include_states_json = json.dumps(include_states)
        exclude_states_json = json.dumps(exclude_states)

        values.append(
            f'("{malay_name}", "{english_name}", {federal_holiday}, {state_holiday}, '
            f'"{date}", \'{include_states_json}\', \'{exclude_states_json}\')'
        )

    joined_values = ',\n    '.join(values)
    return f"""
    INSERT IGNORE INTO `tbl_holidays` (`name_ms`, `name_en`, `federal_holiday`, `state_holiday`, `date`, `include_states`, `exclude_states`)
    VALUES
    {joined_values};
    """


def extract_and_save_tables(pdf_path: Path, year: str, output_dir: Path) -> None:
    with pdfplumber.open(pdf_path) as pdf:
        logger.info("Processing %s (%d pages)...", pdf_path, len(pdf.pages))

        if len(pdf.pages) <= 3:
            page_range = range(0, len(pdf.pages))
        else:
            page_range = range(3, len(pdf.pages))

        all_table = [
            extract_table_with_checkmarks(pdf.pages[i], i + 1, TABLE_HEADERS)
            for i in page_range
        ]

    if not all_table:
        logger.warning("No tables found in %s", pdf_path)
        return

    all_df = pd.concat(all_table, ignore_index=True)
    all_df = merge_duplicates(all_df)
    all_df = order_by_tarikh_status_name(all_df, year)
    all_df = reorder_columns_to_original(all_df, TABLE_HEADERS)
    all_df = renumber_bil(all_df)

    year_dir = output_dir / year
    year_dir.mkdir(parents=True, exist_ok=True)

    csv_path = year_dir / "holiday.csv"
    all_df.to_csv(csv_path, index=False)
    logger.info("CSV saved to %s", csv_path)

    json_data = transform_to_json(all_df, year)
    json_path = year_dir / "holiday.json"
    json_path.write_text(json.dumps(json_data, ensure_ascii=False, indent=4), encoding="utf-8")
    logger.info("JSON saved to %s", json_path)

    state_ids = generate_state_ids()
    state_inserts = generate_state_inserts(state_ids)
    mysql_inserts = generate_mysql_inserts(all_df, year, state_ids)
    create_table_sql = create_table_statement()
    create_states_table_sql = create_states_table_statement()
    sql_path = year_dir / "holiday.sql"
    sql_path.write_text(
        create_states_table_sql + "\n" + state_inserts + "\n" + create_table_sql + "\n" + mysql_inserts,
        encoding="utf-8",
    )
    logger.info("MySQL inserts saved to %s", sql_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract tables from a PDF for a given year or multiple years.")
    parser.add_argument(
        "--year",
        type=str,
        required=True,
        help="Year(s) of the PDF to process. For multiple years, separate with commas (e.g., 2024,2025).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data"),
        help="Directory to write per-year holiday.csv/json/sql files into (default: data).",
    )
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Re-download the PDF even if a local copy already exists.",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable debug logging.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )
    if not args.verbose:
        logging.getLogger("pdfminer").setLevel(logging.WARNING)
        logging.getLogger("pdfplumber").setLevel(logging.WARNING)
    else:
        logging.getLogger("pdfminer").setLevel(logging.INFO)

    years = [year.strip() for year in args.year.split(",")]
    for year in years:
        if not re.fullmatch(r"\d{4}", year):
            logger.error("Skipping invalid year %r: expected a 4-digit year.", year)
            continue
        logger.info("Processing year: %s", year)
        try:
            pdf_path = download_pdf(year, force=args.force_download)
            extract_and_save_tables(pdf_path, year, args.output_dir)
            logger.info("Tables extracted and saved for year %s.", year)
        except Exception:
            logger.exception("An error occurred while processing year %s", year)


if __name__ == "__main__":
    main()
