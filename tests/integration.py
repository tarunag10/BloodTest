"""Black-box integration fixtures: app is implemented in Blood; Python checks process output."""
import json
import pathlib
import subprocess

root = pathlib.Path(__file__).resolve().parents[1]
app = root / 'app'
for case in json.loads((root / 'tests/cases.json').read_text()):
    result = subprocess.run([str(app)], input=json.dumps(case['input'], ensure_ascii=False), text=True, capture_output=True, timeout=10, check=True)
    assert json.loads(result.stdout) == case['expected'], (case, result.stdout, result.stderr)
for malformed in ('{', '{"not_valid":', 'x y z w'):
    result = subprocess.run([str(app)], input=malformed, text=True, capture_output=True, timeout=10)
    assert result.returncode == 2, (malformed, result.returncode, result.stdout, result.stderr)
print('integration: structured success, domain rejection, malformed-input cases passed')
