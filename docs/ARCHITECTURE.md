# BloodTest architecture

## Layers

1. **Domain (`workflow.blood`)** — pure, capability-free functions and records.
   - `Case { id: str, outcome: str, milliseconds: u64 }`, `Request { cases: Vec<Case> }`, `Response { ...15 fields... }` with `@derive(std.Json)` so decode/encode are generated.
   - `plan(req: Request) -> Response`: validates in one pass, accumulating counts, `failures`, `skipped_ids`, `total_ms` (overflow-checked with `bloodworks.fits`), and the slowest case (first wins ties; empty batches keep `""` / `0`). After the pass it checks `result_valid`, computes `accounted = passed + failed + skipped`, rounds `avg_ms` and `pass_rate_pct` half-up using quotient/remainder so no multiplication can overflow, and returns the response.
   - `process_json(text) -> str fails { std.json.Bad }`: rejects text over 1 MiB with an encoded `bad("input too large")`, then decodes, plans, encodes.
   - Constants `MAX_CASES = 4096`, `MAX_INPUT_BYTES = 1048576`.
   - Error responses are constructed by `bad(message)` with all numeric fields zero, boolean fields false and string/vector fields empty, keeping the original strings (`case limit`, `invalid or duplicate case`, `duration overflow`, `unknown outcome`, `invalid totals`).
   - Outcomes: `passed` / `failed` / `skipped` are canonical; `pass` / `fail` / `skip` remain accepted for backward compatibility with v0.2 inputs.
2. **Engine (`engine.blood`)** — `result_valid(passed, failed, skipped, total) -> bool`: checks `passed + failed <= total`, `passed + failed + skipped <= total` without overflow (`bloodworks.fits`), and equality with `total`. Also holds `bench_kernel`.
3. **CLI (`main.blood`)** — reads stdin up to `1048576` bytes, routes JSON-looking input to `process_json` and legacy space-separated input to `result_valid`. Exit codes: 0 success (including `ok:false` validation results), 1 `std.sys.IoError`, 2 `std.Malformed` / `std.Overflow` / `std.json.Bad`.
4. **Desktop (`desktop/`)** — separate Blood package depending on `ui` (with FFI allowance) and `bloodworks`.
   - `kernel.blood` is an exact namespace-renamed snapshot of the domain prefix (`workflow.blood` + `engine.blood`, everything before each benchmark), verified by the desktop CI workflow.
   - `main.blood`: `Msg { Edit(str), Analyze, LoadSample, Clear }`, `State` with input + status + six summary lines, `analyze_summary(input)` returning a `Summary`, and `draw`/`on` for the `ui.Scene`/`ui.View` API. Status line shows `Ready`, `Analysis complete: N cases`, `Invalid JSON`, `Input exceeds 1 MiB`, `Sample loaded`, or the domain error string.
5. **Evaluation (`evals/`)** — `eval.blood` declares `namespace blood_test` with `EvalCase`, `EvalReport`, `score_bps`, `threshold_ok`, `str_vec_eq`, `responses_equal`, `eval_main`, plus `namespace blood_test.eval_app { pub fn main() }` as the binary entry wrapper (Blood requires entries with `needs` to be `main`). `run.py` builds and asserts `pass_rate_bps >= 9000`.
6. **Fixtures (`tests/`)** — `cases.json` golden inputs/expected outputs exercised through the compiled `app` binary by `integration.py` (exact JSON equality), plus malformed inputs must exit 2.

## Statistics semantics

- `passed` = count(pass/passed); `failed` = count(fail/failed); `skipped` = count(skip/skipped).
- `total_cases` = number of processed cases; `accounted` = passed + failed + skipped; `accounted_ok` = `result_valid(...)` (true on success, false on error responses).
- `avg_ms` = half-up rounded `total_ms / accounted`; `pass_rate_pct` = half-up rounded `passed * 100 / accounted`; both 0 for empty input.
- `slowest_case` / `slowest_ms` = first case with the maximum duration; empty input gives `""` / `0`.
- Overflow-safety: only `total_ms` can overflow; it is checked per case with `bloodworks.fits`. Rounded divisions use quotient/remainder so neither numerator amplification nor remainder doubling can overflow for `accounted <= 4096`.
- All `bad(...)` responses zero every numeric field, set `accounted_ok` false and clear `slowest_case`, `failures` and `skipped_ids`.

## Validation order

Per case: blank/duplicate id -> duration overflow -> slowest tracking -> outcome validation. Request-level checks: case limit (4096) before the loop, accounted-total contract after the loop. Input-level check: 1 MiB limit in `process_json` before JSON decoding.

## Benchmarks

`bench_workflow` exercises JSON decode/encode on a three-case mixed payload; `bench_plan` builds 4096 cases and runs `plan` each step, mixing `avg_ms`, `slowest_ms` and `pass_rate_pct` with `black_box`. `bench_kernel` exercises `result_valid`.

## Dependencies

`bloodworks` core (Git, pinned rev) supplies `bloodworks.fits`. The desktop package additionally uses the sibling `ui` package with `allow_ffi: true` and the `blood_ui_live_relayout_cb` callback allowance.
