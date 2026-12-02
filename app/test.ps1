# Runs all tests on the built program. -Live also asks real questions (Copilot credits of the signed-in account).
# -NoGui leaves out the window tests (test_ui, test_exe).
param([switch]$Live, [switch]$NoGui)
$app = $PSScriptRoot; $py = Join-Path $app '.venv-test\Scripts\python.exe'
if (-not (Test-Path $py)) {
    python -m venv (Join-Path $app '.venv-test')
    & $py -m pip install -q --disable-pip-version-check pytest playwright pefile
}
$extra = @(); if ($Live) { $extra += '--live' }
$names = @('test_unit', 'test_auth', 'test_codex', 'test_robustness', 'test_server', 'test_library', 'test_docs')
if (-not $NoGui) { $names += 'test_ui', 'test_exe' }        # test_exe unpacks the program that test_package inspects
$files = @($names + 'test_package' | ForEach-Object { Join-Path $app "tests\$_.py" })
& $py -m pytest -q -p no:cacheprovider @files @extra
exit $LASTEXITCODE
