# Changelog

## v1.0.0 (2026-12-31)

- Toolchain pinned to Blood `0.0.28` (root + desktop packages, CI workflows and SHA-256).
- Domain completion: added `total_cases`, `accounted`, `accounted_ok`, `avg_ms`, `pass_rate_pct`, `slowest_case`, `slowest_ms` and `skipped_ids`; preserved existing `passed`/`failed`/`skipped`/`total_ms`/`failures` fields and error strings.
- Validation: accepts canonical `passed`/`failed`/`skipped` outcomes (plus legacy `pass`/`fail`/`skip` aliases), rejects unknown outcomes, blank or duplicate ids, duration overflow via `bloodworks.fits`, the 4096-case cap and inputs over 1 MiB.
- Tests: expanded workflow unit tests to 17 covering all-pass/all-fail/all-skip, empty input, blank id, overflow, 4096/4097 limits, slowest case, determinism, pass-rate and average rounding; desktop tests expanded to 7 covering initial, edit, analyze, malformed, domain error, clear and load sample.
- Desktop app: header, description, editable JSON field, Analyze / Load sample / Clear buttons, summary panel with total, passed, failed, skipped, pass rate, slowest case and status; `desktop/kernel.blood` mirrors the domain and is parity-checked in CI.
- Evals: added `evals/` harness with 16 held-out cases, field-by-field scorer, basis-point threshold (>= 9000) and unit tests.
- Benchmarks: kept `bench_workflow` and added `bench_plan` (4096-case planning).
- Docs: complete README, `docs/ARCHITECTURE.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, MIT `LICENSE`, and `examples/valid.json` / `examples/invalid.json`.
- Integration fixtures: expanded `tests/cases.json` to 10 cases with exact JSON equality.
