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
    sql = index.generate_state_inserts(state_ids)
    for state in index.STATE_NAMES:
        assert state in sql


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
        **{state: ["/"] for state in index.STATE_NAMES},
    })
    records = index.transform_to_json(df, "2024")
    assert records[0]["federal_holiday"] is True
    assert records[0]["state_holiday"] is True
    assert records[0]["date"] == "2024-12-25"
    assert records[0]["include"] == sorted(index.STATE_NAMES)
    assert records[0]["exclude"] == []
