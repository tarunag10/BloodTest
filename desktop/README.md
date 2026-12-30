# BloodTest native desktop prototype

Test result dashboard. This app invokes the existing Blood kernel, with a CI-verified exact source snapshot (excluding benchmarks) rather than introducing broad capability grants. Edit the supplied request, click the action, inspect results, and clear. This is not a complete desktop product: no live GPU/session testing or installer is claimed. The application action benchmark measures only the in-memory processing and summary path, not rendering latency.

```sh
cd desktop
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build test_desktop.main -o desktop-app
blood bench
./desktop-app
```

Native UI host dependencies: https://github.com/anomalyco/blood/tree/v0.0.26/pkg/ui.
