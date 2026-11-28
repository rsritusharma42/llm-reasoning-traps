# llm-reasoning-traps

25 short problems built to catch the reasoning shortcuts language models are prone to: answers
that look right at a glance, riddles a model has seen in a slightly different form, false
premises, and format rules that are easy to forget.

Every problem comes with a reference answer, the typical wrong answer and why it happens,
a worked explanation, and machine-checkable grading rules. That makes the set usable for
evaluation runs and for training reviewers.

> The "failure mode" for each problem describes the typical wrong answer a careless solver gives.
> It is not a claim about how any particular model performs. To measure that, run the set
> with [mini-eval-harness](https://github.com/rsritusharma42/mini-eval-harness).

---

## What's inside

| Category | Problems | What it tests |
|---|---:|---|
| arithmetic | 7 | Two-equation word problems, averages of rates, percentage changes, off-by-one counting |
| probability | 2 | Conditional probability, drawing without replacement |
| counting | 1 | Counting letters, which word tokenization makes hard for models |
| dates | 3 | Day-of-week arithmetic, leap years |
| logic | 3 | Invalid inference, riddles altered so the memorized answer is wrong, pronoun resolution |
| code-tracing | 4 | Python behaviour that differs from intuition (sort keys, aliasing, rounding, floats) |
| false-premise | 1 | A question built on something that never happened |
| instruction-following | 4 | Exact-output rules, letter bans, line counts, word limits |

Two design choices run through the set:

- **Altered classics.** Several problems change a well-known riddle so the memorized answer
  becomes wrong, for example two kilograms of cotton against one kilogram of steel. This
  separates reasoning from recall.
- **One correct answer.** Each answer is a number, a word or a short exact string, so it can
  be graded automatically with no judge model.

## Format

`data/problems.jsonl` holds one JSON object per line:

```json
{
  "id": "rt-003",
  "category": "arithmetic",
  "prompt": "A shirt's price is increased by 20%, and then the new price is decreased by 20%. By what percentage is the final price lower than the original price?",
  "answer": "4",
  "final_answer": true,
  "checks": [{"type": "numeric"}],
  "failure_mode": "Assumes the two changes cancel out and answers 0.",
  "explanation": "1.20 x 0.80 = 0.96, so the final price is 4% lower than the original."
}
```

- `final_answer: true` means the model is asked to end with `Final answer: <answer>`, and that
  line is graded. For instruction-following items it is `false`, and the whole reply is
  graded against format rules instead.
- `accept` lists other spellings that count as correct.
- The check types are documented in the
  [mini-eval-harness README](https://github.com/rsritusharma42/mini-eval-harness#problem-format).

## Running it

```bash
# Validate the file (structure, unique ids, known check types)
python scripts/validate.py data/problems.jsonl

# Run it against a model with mini-eval-harness
git clone https://github.com/rsritusharma42/mini-eval-harness
cd mini-eval-harness
python -m evalharness run --data ../llm-reasoning-traps/data/problems.jsonl --backend reference   # 25/25: the set is consistent
python -m evalharness run --data ../llm-reasoning-traps/data/problems.jsonl --backend ollama --model llama3.2
```

## How the problems were checked

- Every reference answer was worked by hand, and the working is in `explanation`.
- The whole set scores 25/25 when the harness answers with the reference answers, so every
  reference answer passes its own grading rules.
- Format items include a reference reply that obeys the rule, e.g. an ocean sentence with no letter "e".

## Contributing

New traps are welcome. A good problem has exactly one defensible answer, a wrong answer that
a careless solver would really give, and a check that grades it without a judge model.
Run `scripts/validate.py` before opening a pull request.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You can use and adapt it,
including commercially, as long as you credit the source. See [LICENSE](LICENSE).
