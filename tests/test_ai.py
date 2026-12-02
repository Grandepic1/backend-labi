from app.services.ai import _quote_verified, _validate

TRANSCRIPT = (
    "Pas hari minggu, ibu dan anaknya pergi ke pasar untuk beli dua apel "
    "harganya dua ribu, eh lima ribu. Terus pas mau pulang hujan jadinya "
    "berteduh, lalu sampai di rumah jam sore."
)


def test_quote_verified_accepts_exact_substring() -> None:
    assert _quote_verified(TRANSCRIPT, "pergi ke pasar") is True


def test_quote_verified_ignores_punctuation_and_capitalisation() -> None:
    assert _quote_verified(TRANSCRIPT, "Pas hari minggu.") is True


def test_quote_verified_tolerates_indonesian_possessive_suffix() -> None:
    # The model quotes "harga" while Whisper produced "harganya".
    assert _quote_verified(TRANSCRIPT, "harga dua ribu, eh lima ribu") is True


def test_quote_verified_rejects_fabricated_quote() -> None:
    assert _quote_verified(TRANSCRIPT, "ibu membeli tiga jeruk") is False
    assert _quote_verified(TRANSCRIPT, "harga enam ribu") is False
    # Plausible-looking but not actually in the transcript.
    assert _quote_verified(TRANSCRIPT, "ibu pergi ke warung beli sayur") is False


def test_quote_verified_rejects_empty_or_oversized_quote() -> None:
    assert _quote_verified(TRANSCRIPT, None) is False
    assert _quote_verified(TRANSCRIPT, "x" * 121) is False


def test_validate_downgrades_unverified_met_to_unclear() -> None:
    payload = {
        "items": [
            {
                "code": "IU1",
                "status": "met",
                "evidence_quote": "kalimat yang tidak ada di transkrip",
                "rationale": "bukti palsu",
            }
        ]
    }
    [item] = _validate(payload, ["IU1"], TRANSCRIPT)
    assert item["status"] == "unclear"
    assert "tidak terverifikasi" in (item["rationale"] or "")


def test_validate_clears_quote_for_not_met() -> None:
    payload = {
        "items": [
            {
                "code": "IU1",
                "status": "not_met",
                "evidence_quote": "pergi ke pasar",
                "rationale": "tidak menyebut hari",
            }
        ]
    }
    [item] = _validate(payload, ["IU1"], TRANSCRIPT)
    assert item["evidence_quote"] is None
