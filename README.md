# BloodTest

Status: **complete v1.0.0**. Native Blood JSON CLI and desktop app that validate and summarize supplied test-result records (case id, terminal outcome and elapsed milliseconds). It performs **no test execution** and uses no network access.

Part of [BloodWorks](https://github.com/tarunag10/BloodWorks). Toolchain: Blood `0.0.28`.

## What it does

Given a JSON object with a `cases` array of `{ "id": <non-blank unique str>, "outcome": <outcome>, "milliseconds": <u64> }`, BloodTest validates each case and reports:

- `passed`, `failed`, `skipped`: outcome counters
- `total_cases`: number of supplied cases
- `accounted`: `passed + failed + skipped`
- `accounted_ok`: whether the accounted outcomes equal the total without overflow (true on success)
- `total_ms`: sum of durations (overflow-safe, checked with `bloodworks.fits`)
- `avg_ms`: rounded average duration per accounted case (guarded, 0 when empty)
- `pass_rate_pct`: rounded percentage `passed * 100 / accounted` (guarded, 0 when empty)
- `slowest_case`, `slowest_ms`: id and duration of the slowest case (`""` / `0` when empty; first wins ties)
- `failures`: ids of failed cases in input order
- `skipped_ids`: ids of skipped cases in input order

Accepted outcomes: `passed` / `failed` / `skipped` (legacy aliases `pass` / `fail` / `skip` are also accepted). On validation failure the response is `{ "ok": false, "error": "<reason>", ...fields zero/false/empty }`. Error strings: `"case limit"`, `"invalid or duplicate case"`, `"duration overflow"`, `"unknown outcome"`, `"invalid totals"`, `"input too large"`.

## JSON contract

Input (stdin for the CLI):

```json
{"cases":[{"id":"a","outcome":"pass","milliseconds":10},{"id":"b","outcome":"fail","milliseconds":20},{"id":"c","outcome":"skip","milliseconds":0}]}
```

Output (stdout):

```json
{"ok":true,"error":"","passed":1,"failed":1,"skipped":1,"total_cases":3,"accounted":3,"accounted_ok":true,"total_ms":30,"avg_ms":10,"pass_rate_pct":33,"slowest_case":"b","slowest_ms":20,"failures":["b"],"skipped_ids":["c"]}
```

Example files: `examples/valid.json` and `examples/invalid.json`.

CLI exit codes: `0` valid input processed (including `ok: false` validation responses), `1` I/O failure, `2` malformed JSON or non-UTF-8 input. The legacy space-separated command `1 2 3 6` (passed failed skipped total) still prints `accept` / `reject`.

## Limits

- `cases` length: at most **4096**; a longer list returns `"case limit"`.
- Input text: at most **1 MiB** (1,048,576 bytes); larger input returns `"input too large"`.
- `id`: non-blank and unique across the request; otherwise `"invalid or duplicate case"`.
- `outcome`: one of the accepted outcome strings; otherwise `"unknown outcome"`.
- `milliseconds`: non-negative `u64`; the running total must not overflow `u64`, otherwise `"duration overflow"`.

## Quickstart

```bash
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build blood_test.main -o app
python3 tests/integration.py
blood bench
python3 evals/run.py
```

Run the CLI directly:

```bash
./app < examples/valid.json
```

## Desktop app

`desktop/` is a native Blood UI mirror of the domain kernel (`desktop/kernel.blood` is a namespace-renamed snapshot of the workflow and engine logic, parity-checked in CI). It provides a header, description, editable JSON field, **Analyze**, **Load sample** and **Clear** buttons, and a summary panel with lines for total cases, passed, failed, skipped, pass rate, slowest case and a status line.

```bash
cd desktop
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build test_desktop.main -o desktop-app
blood bench
```

## Architecture

- `workflow.blood`: `Case`, `Request`, `Response`, `plan`, `process_json`, benchmarks (`bench_workflow`, `bench_plan`).
- `engine.blood`: `result_valid` overflow-safe accounted-total contract and `bench_kernel`.
- `main.blood`: stdin -> stdout JSON CLI with exit-code mapping.
- `workflow_tests.blood`: unit tests for outcomes, limits, overflow, rounding, slowest case, determinism.
- `desktop/`: UI app (`main.blood`), mirrored kernel (`kernel.blood`), UI tests (`desktop_tests.blood`).
- `evals/`: held-out evaluation harness (`eval.blood`, `eval_tests.blood`, `cases.json`, `run.py`, `README.md`).
- `tests/`: golden integration fixtures (`cases.json`, `integration.py`).
- `docs/ARCHITECTURE.md`: deeper design notes.

## Evaluation method

`evals/cases.json` holds held-out golden cases (16, including error paths, canonical aliases, rounding, overflow, and 4096/4097 capacity cases). `evals/eval.blood` decodes each case, runs `process_json`, compares the decoded `Response` field-by-field, computes `pass_rate_bps` in basis points (rounded) and prints `{total, passed, failed, pass_rate_bps, failed_ids}`. The runner `python3 evals/run.py` builds the eval binary with `blood build blood_test.eval_app.main -o evals/eval_app` (Blood only allows a binary entry with capabilities to be named `main`; `eval_main` stays the public scorer entry and `eval_app.main` wraps it) and asserts `pass_rate_bps >= 9000`. See `evals/README.md`.

## Limitations

- Pure metadata validation and summarization only: no test discovery, execution, process isolation or sandboxing.
- Integer-only statistics: `avg_ms` and `pass_rate_pct` are rounded half-up; no floating point.
- Duration inputs must fit in `u64` milliseconds.
- The desktop app is a local prototype for headless-tested layout/interaction, not a production GUI, and its action benchmark measures only in-memory processing, not rendering latency.

## Blood fleet

Part of the [BloodWorks](https://github.com/tarunag10/BloodWorks) Blood fleet — hub README, [catalog](https://github.com/tarunag10/BloodWorks/blob/main/catalog.json) and the generated [verification ledger](https://github.com/tarunag10/BloodWorks/blob/main/docs/FLEET_VERIFICATION.md).

<details>
<summary>All 30 Blood repositories</summary>

- [BloodWorks](https://github.com/tarunag10/BloodWorks) — hub: catalog, ledger, shared packages
- [Blood-AI-Switchboard](https://github.com/tarunag10/Blood-AI-Switchboard)
- [BloodAPI](https://github.com/tarunag10/BloodAPI)
- [BloodAgentOS](https://github.com/tarunag10/BloodAgentOS)
- [BloodBenchmark](https://github.com/tarunag10/BloodBenchmark)
- [BloodBrowser](https://github.com/tarunag10/BloodBrowser)
- [BloodBuild](https://github.com/tarunag10/BloodBuild)
- [BloodCache](https://github.com/tarunag10/BloodCache)
- [BloodCode](https://github.com/tarunag10/BloodCode)
- [BloodContextForge](https://github.com/tarunag10/BloodContextForge)
- [BloodContract](https://github.com/tarunag10/BloodContract)
- [BloodDB](https://github.com/tarunag10/BloodDB)
- [BloodDeploy](https://github.com/tarunag10/BloodDeploy)
- [BloodDocument](https://github.com/tarunag10/BloodDocument)
- [BloodDrive](https://github.com/tarunag10/BloodDrive)
- [BloodEvidence](https://github.com/tarunag10/BloodEvidence)
- [BloodFlow](https://github.com/tarunag10/BloodFlow)
- [BloodGit](https://github.com/tarunag10/BloodGit)
- [BloodInference](https://github.com/tarunag10/BloodInference)
- [BloodLegalLint](https://github.com/tarunag10/BloodLegalLint)
- [BloodObserve](https://github.com/tarunag10/BloodObserve)
- [BloodQueue](https://github.com/tarunag10/BloodQueue)
- [BloodReason](https://github.com/tarunag10/BloodReason)
- [BloodRegulatory](https://github.com/tarunag10/BloodRegulatory)
- [BloodResearch](https://github.com/tarunag10/BloodResearch)
- [BloodStudio](https://github.com/tarunag10/BloodStudio)
- [BloodTerminal](https://github.com/tarunag10/BloodTerminal)
- [BloodTest](https://github.com/tarunag10/BloodTest)
- [BloodTransaction](https://github.com/tarunag10/BloodTransaction)
- [BloodVector](https://github.com/tarunag10/BloodVector)

</details>

## License

MIT, see `LICENSE`.
