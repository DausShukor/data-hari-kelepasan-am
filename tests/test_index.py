import pandas as pd
import pytest

import index


def test_translate_to_english_exact_match():
    assert index.translate_to_english("Hari Krismas") == "Christmas Day"


def test_translate_to_english_with_suffix_appends_holiday():
    assert index.translate_to_english("Tahun Baru 2020") == "New Year Holiday"


def test_translate_to_english_unknown_name_passthrough():
    assert index.translate_to_english("Some Unmapped Holiday") == "Some Unmapped Holiday"


def test_translate_to_english_prefers_longest_match():
    # "Hari Raya Puasa" and a hypothetical shorter prefix should not shadow the full phrase.
    assert index.translate_to_english("Hari Raya Puasa") == "Hari Raya Aidilfitri"


@pytest.mark.parametrize(
    "tarikh,year,expected",
    [
        ("1 Januari", "2024", "2024-01-01"),
        ("25 Disember", "2024", "2024-12-25"),
        (None, "2024", None),
        ("31 TidakWujud", "2024", None),  # unknown month -> None, not a crash
    ],
)
def test_parse_tarikh_to_iso(tarikh, year, expected):
    assert index.parse_tarikh_to_iso(tarikh, year) == expected


def test_resolve_pdf_url_2027_special_case():
    assert index.resolve_pdf_url(2027) == "https://www.kabinet.gov.my/storage/2026/08/HKA_2027.pdf"


def test_resolve_pdf_url_2026_special_case():
    assert index.resolve_pdf_url(2026) == "https://www.kabinet.gov.my/storage/2025/08/HKA-2026.pdf"


def test_resolve_pdf_url_2023_to_2025_range():
    assert index.resolve_pdf_url(2024) == "https://www.kabinet.gov.my/storage/2024/11/hka_2024.pdf"


def test_resolve_pdf_url_falls_back_to_old_pattern():
    assert index.resolve_pdf_url(2019) == "https://www.kabinet.gov.my/bkpp/pdf/hari_kelepasan_am/hka_2019.pdf"


def test_download_pdf_uses_cache_without_network(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cached = tmp_path / "hka_2099.pdf"
    cached.write_bytes(b"%PDF-fake")

    def fail_if_called(*args, **kwargs):
        raise AssertionError("should not hit the network when a cached PDF exists")

    monkeypatch.setattr(index, "_build_session", fail_if_called)

    result = index.download_pdf("2099", force=False)
    assert result.resolve() == cached.resolve()


def test_generate_state_ids_covers_all_states_and_is_stable():
    state_ids = index.generate_state_ids()
    assert set(state_ids) == set(index.STATE_NAMES)
    assert sorted(state_ids.values()) == list(range(1, len(index.STATE_NAMES) + 1))


def test_generate_state_inserts_contains_all_states():
    state_ids = index.generate_state_ids()
    sql = index.generate_state_inserts(state_ids, "2025")
    for state in index.STATE_NAMES:
        assert state in sql


def test_generate_state_inserts_marks_johor_friday_holiday_before_2025_only():
    state_ids = index.generate_state_ids()
    sql_2024 = index.generate_state_inserts(state_ids, "2024")
    sql_2025 = index.generate_state_inserts(state_ids, "2025")
    johor_id = state_ids["Johor"]
    assert f'({johor_id}, "Johor", "Johor", "J", 1)' in sql_2024
    assert f'({johor_id}, "Johor", "Johor", "J", 0)' in sql_2025


def test_renumber_bil_reassigns_sequential_numbers():
    df = pd.DataFrame({"Bil.": [9, 9, 9], "Hari Kelepasan Am": ["A", "B", "C"]})
    result = index.renumber_bil(df)
    assert list(result["Bil."]) == [1, 2, 3]


def test_reorder_columns_to_original_drops_extra_and_orders():
    df = pd.DataFrame({"Tarikh": [1], "Hari Kelepasan Am": ["A"], "Extra": [True]})
    result = index.reorder_columns_to_original(df, ["Hari Kelepasan Am", "Tarikh"])
    assert list(result.columns) == ["Hari Kelepasan Am", "Tarikh"]


def test_merge_duplicates_combines_federal_and_state_status():
    df = pd.DataFrame({
        "Hari Kelepasan Am": ["Hari Raya Puasa", "Hari Raya Puasa"],
        "Tarikh": ["10 April", "10 April"],
        "Status": ["(P)", "(N)"],
        "Hari": ["Rabu", "Rabu"],
    })
    result = index.merge_duplicates(df)
    assert len(result) == 1
    assert result.iloc[0]["Status"] == "(P)/(N)"


def test_order_by_tarikh_status_name_sorts_federal_before_state_on_same_date():
    df = pd.DataFrame({
        "Hari Kelepasan Am": ["State Holiday", "Federal Holiday"],
        "Tarikh": ["1 Januari", "1 Januari"],
        "Status": ["(N)", "(P)"],
    })
    result = index.order_by_tarikh_status_name(df, "2024")
    assert list(result["Hari Kelepasan Am"]) == ["Federal Holiday", "State Holiday"]


def test_split_newlines_into_rows_expands_multiline_cells():
    df = pd.DataFrame({
        "Hari Kelepasan Am": ["A\nB"],
        "Tarikh": ["1 Januari\n2 Januari"],
    })
    result = index.split_newlines_into_rows(df)
    assert len(result) == 2
    assert list(result["Hari Kelepasan Am"]) == ["A", "B"]
    assert list(result["Tarikh"]) == ["1 Januari", "2 Januari"]


def test_transform_to_json_marks_federal_and_state_flags():
    df = pd.DataFrame({
        "Hari Kelepasan Am": ["Hari Krismas"],
        "Tarikh": ["25 Disember"],
        "Status": ["(P)/(N)"],
        "Is Replacement": [False],
        **{state: ["/"] for state in index.STATE_NAMES},
    })
    records = index.transform_to_json(df, "2024")
    assert records[0]["federal_holiday"] is True
    assert records[0]["state_holiday"] is True
    assert records[0]["is_replacement"] is False
    assert records[0]["date"] == "2024-12-25"
    assert records[0]["include"] == sorted(index.STATE_NAMES)
    assert records[0]["exclude"] == []


def _make_holiday_row(headers, name, status, tarikh, hari, states):
    row = {header: None for header in headers}
    row["Hari Kelepasan Am"] = name
    row["Status"] = status
    row["Tarikh"] = tarikh
    row["Hari"] = hari
    row["Is Replacement"] = False
    for state in states:
        row[state] = "/"
    return row


@pytest.mark.parametrize(
    "name,expected_root",
    [
        ("Hari Raya Puasa (Hari Kedua)", "Hari Raya Puasa"),
        ("Hari Raya Puasa (Hari Ketiga)", "Hari Raya Puasa"),
        ("Tahun Baharu Cina (Hari Kedua)", "Tahun Baharu Cina"),
        ("Hari Krismas", "Hari Krismas"),
    ],
)
def test_strip_to_root_name(name, expected_root):
    assert index.strip_to_root_name(name) == expected_root


def test_state_trigger_weekday_for_kedah_is_friday():
    assert index.state_trigger_weekday("Kedah", 2025) == index.FRIDAY


def test_state_trigger_weekday_for_kelantan_and_terengganu_is_saturday():
    assert index.state_trigger_weekday("Kelantan", 2025) == index.SATURDAY
    assert index.state_trigger_weekday("Terengganu", 2025) == index.SATURDAY


def test_state_weekend_weekdays_for_friday_holiday_states():
    for state in index.FRIDAY_HOLIDAY_STATES:
        assert index.state_weekend_weekdays(state, 2025) == {index.FRIDAY, index.SATURDAY}


def test_state_trigger_weekday_for_johor_is_friday_before_2025_only():
    assert index.state_trigger_weekday("Johor", 2024) == index.FRIDAY
    assert index.state_trigger_weekday("Johor", 2025) == index.SUNDAY


def test_state_weekend_weekdays_for_johor_before_2025_only():
    assert index.state_weekend_weekdays("Johor", 2024) == {index.FRIDAY, index.SATURDAY}
    assert index.state_weekend_weekdays("Johor", 2025) == {index.SATURDAY, index.SUNDAY}


def test_state_trigger_weekday_and_weekend_for_standard_states():
    for state in set(index.STATE_NAMES) - index.FRIDAY_HOLIDAY_STATES:
        assert index.state_trigger_weekday(state, 2025) == index.SUNDAY
        assert index.state_weekend_weekdays(state, 2025) == {index.SATURDAY, index.SUNDAY}


def test_compute_replacement_holidays_sunday_moves_to_monday_excluding_friday_states():
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Kebangsaan", "(P)", "31 Ogos", "Ahad", index.STATE_NAMES)
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2025", headers)

    assert len(result) == 1
    assert result.iloc[0]["Hari Kelepasan Am"] == "Cuti Hari Kebangsaan"
    assert result.iloc[0]["Tarikh"] == "1 September"
    assert result.iloc[0]["Hari"] == "Isnin"
    assert bool(result.iloc[0]["Is Replacement"]) is True
    included = [state for state in index.STATE_NAMES if result.iloc[0][state] == "/"]
    assert set(included) == set(index.STATE_NAMES) - index.FRIDAY_HOLIDAY_STATES


def test_compute_replacement_holidays_kedah_friday_triggers_replacement():
    # Kedah's own SUK circular (Ruj. PSU(K)376-1398 Jld.22(53), 2 Dis 2025) note (i): a holiday
    # on Jumaat is replaced by the next day.
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Ujian", "(N)", "3 Oktober", "Jumaat", ["Kedah"])
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2025", headers)

    assert len(result) == 1
    assert result.iloc[0]["Tarikh"] == "5 Oktober"
    assert result.iloc[0]["Hari"] == "Ahad"
    assert result.iloc[0]["Kedah"] == "/"


def test_compute_replacement_holidays_kedah_saturday_has_no_replacement():
    # Same circular, note (ii): a holiday on Sabtu is NOT replaced.
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Ujian", "(N)", "4 Oktober", "Sabtu", ["Kedah"])
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2025", headers)
    assert result.empty


def test_compute_replacement_holidays_johor_friday_triggers_replacement_before_2025():
    # Johor used a Friday-Saturday weekend from 1 Jan 2014 until reverting on 1 Jan 2025, and
    # followed Kedah's rule while it did: Jumaat triggers a replacement, Sabtu does not.
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Ujian", "(N)", "4 Oktober", "Jumaat", ["Johor"])
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2024", headers)

    assert len(result) == 1
    assert result.iloc[0]["Tarikh"] == "6 Oktober"
    assert result.iloc[0]["Johor"] == "/"


def test_compute_replacement_holidays_johor_reverts_to_sunday_trigger_from_2025():
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    friday_df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Ujian", "(N)", "3 Oktober", "Jumaat", ["Johor"])
    ]).reindex(columns=headers, fill_value=None)
    assert index.compute_replacement_holidays(friday_df, "2025", headers).empty

    sunday_df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Ujian", "(N)", "5 Oktober", "Ahad", ["Johor"])
    ]).reindex(columns=headers, fill_value=None)
    result = index.compute_replacement_holidays(sunday_df, "2025", headers)
    assert len(result) == 1
    assert result.iloc[0]["Tarikh"] == "6 Oktober"
    assert result.iloc[0]["Johor"] == "/"


def test_compute_replacement_holidays_kelantan_terengganu_saturday_triggers_replacement():
    # Kelantan Pekeliling Perkhidmatan Bil. 7 Tahun 1996 para 3.2: a holiday on Sabtu is replaced
    # by the next day; Terengganu follows the same rule (see docstring in index.py for evidence).
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Ujian", "(N)", "4 Oktober", "Sabtu", ["Kelantan", "Terengganu"])
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2025", headers)

    assert len(result) == 1
    assert result.iloc[0]["Tarikh"] == "5 Oktober"
    assert result.iloc[0]["Hari"] == "Ahad"
    assert result.iloc[0]["Kelantan"] == "/"
    assert result.iloc[0]["Terengganu"] == "/"


def test_compute_replacement_holidays_kelantan_terengganu_friday_has_no_replacement():
    # Same 1996 circular para 3.2: a holiday on Jumaat (first weekly-holiday day) has no cuti ganti.
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Ujian", "(N)", "3 Oktober", "Jumaat", ["Kelantan", "Terengganu"])
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2025", headers)
    assert result.empty


def test_compute_replacement_holidays_skips_date_already_a_holiday_for_state():
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Gawai", "(N)", "1 Jun", "Ahad", ["Sarawak"]),
        _make_holiday_row(headers, "Hari Gawai (Hari Kedua)", "(N)", "2 Jun", "Isnin", ["Sarawak"]),
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2025", headers)

    assert len(result) == 1
    assert result.iloc[0]["Tarikh"] == "3 Jun"


def test_compute_replacement_holidays_two_same_day_holidays_share_one_replacement_day():
    # Hari Thaipusam and Hari Wilayah Persekutuan both fall on Ahad 1 Feb 2026 for WP Kuala Lumpur.
    # Both replacements must land on 2 Februari - neither should cascade past the other's replacement.
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(
            headers, "Hari Thaipusam", "(N)", "1 Februari", "Ahad", ["Wilayah Persekutuan Kuala Lumpur"]
        ),
        _make_holiday_row(
            headers, "Hari Wilayah Persekutuan", "(N)", "1 Februari", "Ahad", ["Wilayah Persekutuan Kuala Lumpur"]
        ),
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2026", headers)

    assert len(result) == 2
    assert set(result["Tarikh"]) == {"2 Februari"}
    assert set(result["Hari Kelepasan Am"]) == {"Cuti Hari Thaipusam", "Cuti Hari Wilayah Persekutuan"}


def test_compute_replacement_holidays_no_trigger_returns_empty():
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Hari Pekerja", "(P)", "1 Mei", "Khamis", index.STATE_NAMES)
    ]).reindex(columns=headers, fill_value=None)

    result = index.compute_replacement_holidays(df, "2025", headers)
    assert result.empty


def test_generate_mysql_inserts_uses_root_name_translation_for_replacement_rows():
    state_ids = index.generate_state_ids()
    headers = index.TABLE_HEADERS + ["Is Replacement"]
    df = pd.DataFrame([
        _make_holiday_row(headers, "Cuti Hari Raya Puasa", "(P)", "2 April", "Rabu", ["Johor"])
    ]).reindex(columns=headers, fill_value=None)
    df["Is Replacement"] = True

    sql = index.generate_mysql_inserts(df, "2025", state_ids)

    assert '"Cuti Hari Raya Puasa", "Hari Raya Aidilfitri Holiday"' in sql
    assert ", 1, " in sql


def test_table_from_layout_reads_2027_pdf_without_tick_characters():
    pdfplumber = pytest.importorskip("pdfplumber")
    with pdfplumber.open("hka_2027.pdf") as pdf:
        rows = index.table_from_layout(pdf.pages[3])[1:] + index.table_from_layout(pdf.pages[4])[1:]
    by_bil = {row[0]: row for row in rows}
    # States apply unless the cell has a "-": Tahun Baharu is off in Johor, Kedah, Kelantan, Perlis and Terengganu.
    new_year = by_bil["1"]
    assert new_year[1:4] == ["Tahun Baharu", "(N)", "1 Januari"]
    assert [s for s, v in zip(index.STATE_NAMES, new_year[5:]) if not v] == ["Johor", "Kedah", "Kelantan", "Perlis", "Terengganu"]
    # A long name spilling over the Status and Tarikh cells stays in its own cell.
    hol = by_bil["27"]
    assert hol[1].endswith("ibni Almarhum Sultan Abu Bakar")
    assert hol[2:4] == ["(N)", "22 Mei"]
