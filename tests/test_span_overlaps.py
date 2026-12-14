"""Regression cases for Dutch detections before either rendering policy."""

from itertools import permutations

import pytest
from meddeid_core.rendering import apply_spans
from meddeid_core.rendering.spans import validate_spans
from meddeid_core.taxonomy import split_label

from meddeid_language_nl.postprocess import post_process_spans

KEEP_DATES = {
    "keep_original": ["Date", "Organization"],
    "date_replacement": True,
    "age_replacement": True,
    "date_offset_override": 0,
}


def detection(text, label, fragment):
    begin = text.index(fragment)
    category, subtype = split_label(label)
    return {
        "begin": begin,
        "end": begin + len(fragment),
        "text": fragment,
        "label": label,
        "category": category,
        "subtype": subtype,
        "score": 0.9,
    }


def test_caregiver_fragments_collapse_within_one_entry_only():
    text = "Aanwezigen\nprof. dr. A. Testarts A.; dr. B. Voorbeeld B.; dr. C. Demo"
    raw = [
        detection(text, "Name:Caregiver", part)
        for part in (
            "prof. dr. A. Testarts A.",
            "Testarts A.",
            "dr. B. Voorbeeld",
            "Voorbeeld B.",
            "dr. C. Demo",
        )
    ]
    spans = post_process_spans(raw[::-1], text)
    assert [s["text"] for s in spans] == text.split("\n")[1].split("; ")
    assert spans[0] == raw[0]
    assert apply_spans(text, spans, **KEEP_DATES) == (
        "Aanwezigen\n[Name:Caregiver]; [Name:Caregiver]; [Name:Caregiver]"
    )


@pytest.mark.parametrize("gap", ["\n", "\r\n  ", " "])
@pytest.mark.parametrize("boundary", ["year", "id_prefix"])
def test_numeric_date_and_identifier_have_distinct_boundaries(gap, boundary):
    text = f"Biopsie 17/04/2025{gap}25B1234"
    if boundary == "year":
        # The date regex expands the short year over the start of the ID.
        date, identifier = "17/04/20", f"25{gap}25B1234"
    else:
        # The recognizer attached the first digits of the ID to the date.
        date, identifier = f"17/04/2025{gap}25", "B1234"
    raw = [detection(text, "Date", date), detection(text, "ID:Patient", identifier)]
    spans = post_process_spans(raw, text)
    assert [(s["label"], s["text"]) for s in spans] == [
        ("Date", "17/04/2025"),
        ("ID:Patient", "25B1234"),
    ]
    assert apply_spans(text, spans) == f"Biopsie [Date]{gap}[ID:Patient]"
    assert (
        apply_spans(text, spans, **KEEP_DATES) == f"Biopsie 17/04/2025{gap}[ID:Patient]"
    )


@pytest.mark.parametrize("suffix", ["B1234", "1234"])
@pytest.mark.parametrize("gap", ["\n", "\r\n  ", " "])
def test_restore_prefix_when_only_the_id_suffix_was_detected(suffix, gap):
    text = f"Biopsie 17/04/2025{gap}25B1234"
    raw = [detection(text, "Date", "17/04/2025"), detection(text, "ID:Patient", suffix)]
    spans = post_process_spans(raw, text)
    assert [s["text"] for s in spans] == ["17/04/2025", "25B1234"]
    assert apply_spans(text, spans) == f"Biopsie [Date]{gap}[ID:Patient]"
    assert apply_spans(text, spans, **KEEP_DATES) == (
        f"Biopsie 17/04/2025{gap}[ID:Patient]"
    )


@pytest.mark.parametrize("between", ["met code ", "25 ", "25: ", "dossier"])
def test_do_not_extend_an_id_across_words_or_labels(between):
    text = f"17/04/2025 {between}1234"
    raw = [detection(text, "Date", "17/04/2025"), detection(text, "ID:Patient", "1234")]
    spans = post_process_spans(raw, text)
    assert apply_spans(text, spans, **KEEP_DATES) == f"17/04/2025 {between}[ID:Patient]"


@pytest.mark.parametrize("value", ["31/02/2025\n25B1234", "17/04/2025B1234"])
def test_ambiguous_boundary_does_not_expose_any_part_of_an_id(value):
    raw = [
        detection(value, "Date", value[:8]),
        detection(value, "ID:Patient", value[8:]),
    ]
    assert (
        apply_spans(value, post_process_spans(raw, value), **KEEP_DATES)
        == "[ID:Patient]"
    )


@pytest.mark.parametrize("detected", [False, True])
def test_known_identifier_cannot_be_shortened_to_retain_a_date(detected):
    text = "17/04/2025\n25B1234"
    raw = [detection(text, "Date", "17/04/2025")]
    if detected:
        raw.append(detection(text, "ID:Patient", "25\n25B1234"))
    metadata = {"known_values": [{"value": "25\n25B1234", "label": "ID:Patient"}]}
    spans = post_process_spans(raw, text, metadata)
    assert apply_spans(text, spans, **KEEP_DATES) == "[ID:Patient]"


def test_known_id_at_the_exact_offsets_of_a_date_stays_masked():
    text = "17/04/2025"
    raw = [detection(text, "Date", text)]
    metadata = {"known_values": [{"value": text, "label": "ID:Patient"}]}
    spans = post_process_spans(raw, text, metadata)
    assert spans[0]["origin"] == "known_value"
    assert apply_spans(text, spans, **KEEP_DATES) == "[ID:Patient]"


def test_overlap_chain_is_order_independent_and_preserves_coverage():
    text = "Één ABCDEFGHIJKLMN"
    raw = [
        detection(text, "Organization:Healthcare", "ABCDE"),
        detection(text, "Name:Patient", "DEFGH"),
        detection(text, "ID:Patient", "GHIJK"),
        detection(text, "ID:Patient", "LMN"),
    ]
    for ordered in permutations(raw):
        spans = post_process_spans(list(ordered), text)
        validate_spans(text, spans, require_surface=True)
        assert [s["text"] for s in spans] == ["ABCDEFGHIJK", "LMN"]
        assert apply_spans(text, spans, **KEEP_DATES) == "Één [ID:Patient][ID:Patient]"


def test_date_relabelled_as_birthdate_keeps_consistent_metadata():
    text = "°17/04/1982"
    spans = post_process_spans([detection(text, "Date", text[1:])], text)
    assert apply_spans(text, spans, keep_original=["Date"]) == "°[Age_Birthdate]"
