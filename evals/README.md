# Evals

Held-out evaluation harness for BloodTest.

## Methodology

- **Golden cases**: `evals/cases.json` contains held-out cases, each with an `id`, a raw JSON `input` string (fed to `process_json`) and the exact `expected` `Response` object. Cases cover mixed outcomes, all-pass/all-fail/all-skip batches, empty input, canonical `passed`/`failed`/`skipped` aliases, unknown outcomes, duplicate and blank ids, duration overflow at `u64::MAX`, pass-rate and average rounding, the slowest-case tie rules, and the 4096/4097 capacity boundary.
- **Invariants checked per case**: the full `Response` is compared field-by-field (`responses_equal`): `ok`, `error`, `passed`, `failed`, `skipped`, `total_cases`, `accounted`, `accounted_ok`, `total_ms`, `avg_ms`, `pass_rate_pct`, `slowest_case`, `slowest_ms`, `failures`, `skipped_ids`. Any decode failure is a failed case (sentinel error `"__decode_failed__"` never matches an expected case).
- **Score**: `pass_rate_bps = round(passed * 10000 / total)` in basis points (0 when total is 0). `failed_ids` lists the ids of failing cases.
- **Threshold**: the eval binary exits `0` only when `pass_rate_bps >= 9000` (90% pass rate); otherwise `1`. `evals/run.py` additionally asserts the threshold and that `passed + failed == total`.

## Files

- `eval.blood`: `namespace blood_test` — `EvalCase`, `EvalReport`, scorer helpers (`score_bps`, `threshold_ok`, `str_vec_eq`, `responses_equal`) and `pub fn eval_main() -> u8`. Also defines `namespace blood_test.eval_app` with `pub fn main()` because Blood requires a binary entry that uses capabilities to be named `main`.
- `eval_tests.blood`: unit tests for the scorer helpers (`blood test` picks them up).
- `cases.json`: held-out golden cases.
- `run.py`: builds the binary and runs it on `cases.json`.

## Commands

```bash
blood test                       # includes evals/eval_tests.blood
blood build blood_test.eval_app.main -o evals/eval_app
./evals/eval_app evals/cases.json
python3 evals/run.py             # builds, runs, asserts pass_rate_bps >= 9000
```
