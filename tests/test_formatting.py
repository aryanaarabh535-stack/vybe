from bot.utils.formatting import format_records, smcaps


def test_smcaps():
    assert smcaps("name") == "ɴᴀᴍᴇ"


def test_empty_records():
    text = format_records([], "+919876543210")
    assert "0" in text
    assert "+919876543210" in text


def test_records_escaped():
    records = [
        {
            "name": "<script>",
            "address": "A&B",
            "phone": "+919876543210",
            "father": "X",
            "circle": "Y",
            "aadhaar": "1234",
            "alt_phone": "N/A",
            "source": "test",
        }
    ]
    text = format_records(records, "+919876543210")
    assert "&lt;script&gt;" in text
    assert "A&amp;B" in text
    assert "1" in text
