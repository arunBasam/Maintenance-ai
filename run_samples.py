"""Run every sample input against the real model and save the outputs."""
import contextlib
import json
from pathlib import Path

from task1.agent import process
from task4.rag import answer, build_index, show

samples = Path("samples")
results = [process(line) for line in (samples / "complaints.txt").read_text().splitlines() if line.strip()]
(samples / "task1_output.json").write_text(json.dumps(results, indent=2))

index = build_index()
with open(samples / "task4_output.txt", "w") as out, contextlib.redirect_stdout(out):
    for line in (samples / "questions.txt").read_text().splitlines():
        if line.strip():
            print(f"\n=== {line} ===")
            show(answer(index, line))
print("Saved samples/task1_output.json and samples/task4_output.txt")
