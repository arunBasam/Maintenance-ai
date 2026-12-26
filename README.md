# Maintenance AI: Triage Agent (Task 1) and RAG Assistant (Task 4)

## Setup (Python 3.10+)
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Windows: copy .env.example .env
```
Add a free trial key from dashboard.cohere.com/api-keys to `.env`. The first RAG run downloads the embedding model.

## Run (from the project root)
```bash
python -m task1.agent "Pump 2 is vibrating badly"
python -m task4.rag "Why is my pump rattling?"
python run_samples.py          # writes outputs into samples/
python -m unittest discover -s tests
```

## Task 1 example
```bash
python -m task1.agent "Motor on conveyor 3 is sparking and tripping the breaker"
```
```json
{
  "id": 1,
  "complaint": "Motor on conveyor 3 is sparking and tripping the breaker",
  "category": "Electrical",
  "priority": "High",
  "reason": "Sparking motor and tripped breaker indicate a critical electrical fault.",
  "created_at": "2026-12-26T03:27:54+00:00"
}
```

```bash
python -m task1.agent --list High   # stored complaints; omit High to see all
python evaluate.py                  # accuracy on 30 hand-labelled complaints
```

### Evaluation (`command-a-03-2025`)
**Priority: 30/30 correct. Category: 29/30 correct.**

Includes 10 complaints added after the last prompt change (priority 10/10, category 9/10).
The one miss is a borderline case: a faded junction box label classed as Unknown.
The first 20 were used to refine the prompt, and all complaints are hand-written.

## How it works
**Task 1:** complaint -> LLM (JSON mode) -> Pydantic validation (one retry, then manual-review fallback)
-> safety keyword override -> SQLite (`maintenance.db`).

**Task 4:** markdown documents -> one chunk per section -> MiniLM embeddings -> ChromaDB (cosine)
-> top 3 -> distance cut-off -> LLM answers from those chunks and cites them. All retrieved chunks are printed.

## Sample inputs and outputs
Inputs are in `samples/`. Task 1 results from a real run with `command-a-03-2025` are in `samples/task1_output.json`.