"""Measure how long the answer takes after you stop talking, stage by stage.

Run from the project folder with one or more recordings of a command:
    python -m scripts.benchmark_latency sample_1.wav sample_2.wav
"python -m voicebuddy.audio" makes such a recording. Nothing is opened or played.
"""

import sys
import time

import edge_tts
import soundfile as sf

from voicebuddy.audio import SILENCE_SECONDS
from voicebuddy.intent import THRESHOLD, load_intents, predict, train
from voicebuddy.skills import SKILLS
from voicebuddy.stt import MODEL_SIZE, load_model, transcribe
from voicebuddy.tts import SPEECH_FILE, VOICE

ROUNDS = 3  # measure every recording this many times, because the times vary
STAGES = ["speech to text", "intent", "skill", "text to speech"]


def run_command(intent, text):
    """Return the answer of the command without opening an app or website."""
    if intent["skill"] == "open":
        return intent["answer"]
    return SKILLS[intent["skill"]](intent, text)


def measure(path, speech_model, intent_model, intents):
    """Run one recording through all stages. Return the seconds of each, or None."""
    samples, sample_rate = sf.read(path, dtype="float32")

    # Write down the clock before the first stage and after every stage.
    clock = [time.perf_counter()]
    text = transcribe(samples, speech_model)
    clock.append(time.perf_counter())
    name, confidence = predict(text, intent_model)
    clock.append(time.perf_counter())
    if confidence < THRESHOLD:
        print(f"{path}: {text} -> not a command, skipped")
        return None
    answer = run_command(intents[name], text)
    clock.append(time.perf_counter())
    # The same request as in speak(), but the sound is not played.
    edge_tts.Communicate(answer, VOICE).save_sync(SPEECH_FILE)
    clock.append(time.perf_counter())

    # The time of a stage is the difference between two neighbours in the list.
    seconds = []
    for start, end in zip(clock, clock[1:]):
        seconds.append(end - start)
    print(f"{path}: {text} -> {answer} ({sum(seconds):.2f} s)")
    return seconds


speech_model = load_model(MODEL_SIZE)
intent_model = train()
intents = load_intents()

# The first run of a model is slower, so do one run that does not count.
measure(sys.argv[1], speech_model, intent_model, intents)
print("(warm-up, not counted)\n")

results = []
for round_number in range(ROUNDS):
    for path in sys.argv[1:]:
        seconds = measure(path, speech_model, intent_model, intents)
        if seconds is not None:
            results.append(seconds)

if len(results) == 0:
    sys.exit("No recording was understood as a command.")

print(f"\nAverage of {len(results)} runs:")
total = SILENCE_SECONDS
print(f"{'waiting for silence':20} {SILENCE_SECONDS:.2f} s")
for number, stage in enumerate(STAGES):
    average = sum(seconds[number] for seconds in results) / len(results)
    total += average
    print(f"{stage:20} {average:.2f} s")
print(f"{'total':20} {total:.2f} s")
