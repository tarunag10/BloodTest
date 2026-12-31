# Contributing to BloodTest

Thanks for helping improve BloodTest.

## Setup

- Install Blood `0.0.28` (`anomalyco/blood` release `v0.0.28`) and a C compiler (`clang`).
- Run `blood pkg lock` in the repository root and in `desktop/`, then `blood pkg fetch`.
- Run `blood check`, `blood lint`, `blood test`, and `blood test --engine native` before sending changes.

## Ground rules

- Keep the domain pure and capability-free (`workflow.blood`, `engine.blood`); capabilities belong only in `main.blood` and `evals/eval.blood`.
- Preserve existing error strings and apply ordering (case limit -> per-case validation -> accounted-total contract).
- Use overflow-safe arithmetic (`bloodworks.fits`, quotient/remainder rounding); no floating point.
- After changing `workflow.blood` or `engine.blood`, refresh `desktop/kernel.blood` from their pre-benchmark prefixes (the desktop CI workflow parity-checks it).
- Add or update tests in `workflow_tests.blood`, `desktop/desktop_tests.blood`, `evals/eval_tests.blood`, and `tests/cases.json` as appropriate.
- Keep `blood lint` at zero findings.

## Verification

```bash
blood check
blood lint
blood test
blood test --engine native
blood build blood_test.main -o app
python3 tests/integration.py
blood bench
python3 evals/run.py
(cd desktop && blood pkg lock && blood check && blood test)
```
