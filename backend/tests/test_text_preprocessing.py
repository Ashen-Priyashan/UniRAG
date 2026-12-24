from app.services.document_service import DocumentService


service = DocumentService()


def test_clean_multiple_spaces():
    text = "Machine     Learning    is    interesting."

    result = service.clean_text(text)

    assert result == "Machine Learning is interesting."


def test_clean_multiple_blank_lines():
    text = "Introduction\n\n\n\nMachine Learning"

    result = service.clean_text(text)

    assert result == "Introduction\n\nMachine Learning"


def test_normalize_line_endings():
    text = "Introduction\r\nMachine Learning\rDeep Learning"

    result = service.clean_text(text)

    assert result == "Introduction\nMachine Learning\nDeep Learning"


def test_remove_control_characters():
    text = "Machine\x00 Learning\x07"

    result = service.clean_text(text)

    assert result == "Machine Learning"


def test_preserve_symbols_and_punctuation():
    text = "AI = 100% & ML + DL (2026)"

    result = service.clean_text(text)

    assert result == "AI = 100% & ML + DL (2026)"


def test_empty_text():
    result = service.clean_text("")

    assert result == ""


def test_preserve_meaningful_line_breaks():
    text = "Introduction\nMachine Learning\n\nDeep Learning"

    result = service.clean_text(text)

    assert result == "Introduction\nMachine Learning\n\nDeep Learning"