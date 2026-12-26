"""Measure Task 1 against hand-labelled complaints. Does not write to the database."""
import csv
import time

from task1.agent import classify


def evaluate(rows: list[dict], predict=classify, pause: float = 3.5) -> dict:
    category = priority = 0
    misses = []
    for row in rows:
        result = predict(row["complaint"])
        category += result.category == row["category"]
        priority += result.priority == row["priority"]
        if (result.category, result.priority) != (row["category"], row["priority"]):
            misses.append(f"{row['complaint']}\n    expected {row['category']}/{row['priority']},"
                          f" got {result.category}/{result.priority}")
        time.sleep(pause)  # trial keys allow 20 requests a minute
    return {"total": len(rows), "category": category, "priority": priority, "misses": misses}


if __name__ == "__main__":
    with open("samples/eval_complaints.csv", newline="", encoding="utf-8") as f:
        report = evaluate(list(csv.DictReader(f)))
    print(f"Category correct: {report['category']}/{report['total']}")
    print(f"Priority correct: {report['priority']}/{report['total']}")
    for miss in report["misses"]:
        print("-", miss)
