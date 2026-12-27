"""Tests for the part of the main loop that decides what a sentence means."""

from main import understand
from voicebuddy.intent import THRESHOLD, train

model = train()


def test_a_bare_duration_answers_the_question():
    assert understand("Yarım saat.", model, duration_asked=True) == ("timer", 1.0)


def test_another_command_after_the_question_still_works():
    name, confidence = understand("Saat kaç?", model, duration_asked=True)
    assert name == "time"
    assert confidence >= THRESHOLD
