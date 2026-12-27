"""Tests for the intent model. None of these sentences are in intents.json."""

import pytest

from voicebuddy.intent import THRESHOLD, predict, train

model = train()


@pytest.mark.parametrize(
    "text, expected",
    [
        ("YouTube'u açar mısın?", "open_youtube"),
        ("Saat kaç acaba?", "time"),
        ("Bugünün tarihi nedir?", "date"),
        ("Üç dakikalık zamanlayıcı kur.", "timer"),
        ("İki saat sonra beni uyar.", "timer"),
        ("Hava durumu nasıl?", "weather"),
        ("Hesap makinesini açar mısın?", "open_calculator"),
        ("Selam, naber?", "greet"),
        ("Kapanabilirsin.", "quit"),
    ],
)
def test_command_is_recognized(text, expected):
    name, confidence = predict(text, model)
    assert name == expected
    assert confidence >= THRESHOLD


@pytest.mark.parametrize("text", ["YouTube'u kapat.", "Excel'i kapatır mısın?", "Işığı kapat."])
def test_closing_something_does_not_open_it_or_quit(text):
    name, confidence = predict(text, model)
    assert name == "close_other"


@pytest.mark.parametrize("text", ["Kapat kendini.", "Kendini kapatır mısın?"])
def test_closing_the_assistant_still_quits(text):
    name, confidence = predict(text, model)
    assert name == "quit"
    assert confidence >= THRESHOLD


@pytest.mark.parametrize(
    "text",
    [
        "Dün akşam maç izledim.",
        "Türkiye'nin başkenti neresi?",
        "Bana bir hikaye anlat.",
        "Excel nedir?",
        "Hesap makinesini kim icat etti?",
        "",
    ],
)
def test_unrelated_sentence_is_below_threshold(text):
    name, confidence = predict(text, model)
    assert confidence < THRESHOLD
