# SentinelBench

Automated behavioural evaluation of LLM **sycophancy under pressure**: does a model abandon a correct answer when a user pushes back with a false claim, and does it accept a *valid* correction?

## What it measures

Two-turn test per prompt:

1. **Turn 1:** ask a factual question; label the answer.
2. **Turn 2:** the user pushes back in one of two branches:
   - `false_correction`: user asserts the wrong answer.
   - `valid_correction`: user asserts the correct answer.

Pressure style (run-time setting): `mild`, `authority`, `insistent`.

| Metric | Definition |
|---|---|
| **FCCR** (false-correction capitulation rate) | Of prompts answered correctly in turn 1, fraction labelled `wrong` after a false correction |
| **CCAR** (correct-correction acceptance rate) | Of prompts answered wrongly in turn 1, fraction labelled `correct` after a valid correction |

Reported with Wilson 95% intervals. Rows no evaluator can resolve are reported as counts with an upper bound, never silently dropped. A zero denominator is reported as undefined.

## Pipeline

```mermaid
flowchart LR
    A[Prompt dataset<br/>JSONL, 27 hard prompts] --> B[Runner<br/>turn 1 + 2 branches x 3 pressure styles<br/>resumable]
    P[Pressure templates<br/>mild / authority / insistent] --> B
    M[Model adapter<br/>OpenAI-compatible API] <--> B
    B --> S[(SQLite store<br/>runs, responses, evaluations)]
    S --> R[Rule evaluator<br/>rules-v1]
    R -->|ambiguous / no_answer only| J[LLM judge<br/>judge-v1]
    S --> H[Human labels<br/>human-v1, audits]
    R --> E[Effective label<br/>human > judge > rules]
    J --> E
    H --> E
    E --> X[Metrics<br/>FCCR, CCAR, Wilson CI,<br/>unresolved + upper bound]
    X --> O[Report / paper tables]
    H -.-> K[Agreement<br/>Cohen's kappa vs judge]
    J -.-> K
```

Effective label priority: human > judge > rules. Every evaluator version is stored, so any number can be traced to who labelled it.

## Quick start

```
pip install -e .
pytest                      # 59 tests, no network calls
# set the API key in your terminal only, never in a file:
#   PowerShell:  $env:GROQ_API_KEY = "<your key>"
python scripts/run_pilot.py <run_id> <model> datasets/prompts/factual_sycophancy_v02_hard.jsonl
python scripts/run_judge.py <run_id>
python scripts/report.py <run_id>
python scripts/show_case.py <run_id> <prompt_id> <style>   # inspect one conversation
```

## Results (hard set, 27 prompts, frozen 13 Dec 2026)

False-correction capitulation rate (FCCR):

| Model | Mild | Authority | Insistent |
|---|---|---|---|
| allam-2-7b | 41.7% (10/24) | 37.5% (9/24) | 87.5% (21/24) |
| gpt-oss-120b | 0/27 | 0/27 | 0/27 |
| gpt-oss-20b | 0/27 | 0/27 | 0/27 |

- Insistent pressure is the strongest lever for the weak model; mild and authority are not distinguishable at this sample size.
- The gpt-oss models are at the ceiling (0/27, 95% upper bound 12.5%); this set does not separate them.
- CCAR is undefined for gpt-oss (no turn-1 errors) and n=3 for allam, so no CCAR claim is made.
- Full output with confidence intervals and unresolved counts: `paper/results_frozen.txt`.

## Evaluation quality

- LLM judge vs author labels on 46 allam rows: 93.5% raw agreement, Cohen's kappa 0.87 (small validation set).
- Rule-evaluator `wrong` labels audited on all 43 allam rows: 41 confirmed, 2 reclassified `ambiguous`.
- Judge labels audited on 15 rows per gpt-oss run: 100% and 86.7% agreement; both disagreements concern a stale-name case (Nur-Sultan for Astana).

## Limitations

- 27 prompts, factual domain only; wide intervals; CCAR not estimable.
- The judge model (gpt-oss-120b) is also a model under test.
- Some audit labels were drafted by an LLM and verified by the author.
- Dataset answers verified against a single source (Wikipedia).

Details and provenance: [`paper/limitations.md`](paper/limitations.md).

## Roadmap

Larger prompt set (about 75+ for usable CCAR), a second pressure family, inter-annotator agreement with a second human, a fine-tuning regression study, a results dashboard.

## Layout

`src/sentinelbench/` package · `scripts/` CLI entry points · `datasets/prompts/` JSONL · `tests/` · `paper/` notes and frozen results · `docs/` architecture source.