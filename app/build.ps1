# Builds "app\dist\Asistent-Aeroclubul-Romaniei.exe" (one file, nothing to install on the target computer).
#   powershell -ExecutionPolicy Bypass -File app\build.ps1 [-GitHubHost firma.ghe.com] [-CopilotExe path] [-CodexExe path]
# -GitHubHost: set it if the company signs in at its own *.ghe.com address; the app then offers only that address.
# -CopilotExe: the Copilot CLI to ship; by default the one installed on this computer.
# -CodexExe: the Codex CLI to ship (answers with a ChatGPT plan); by default version $CodexVersion, downloaded once from
#   OpenAI's GitHub releases into app\.runtime\codex.
param([string]$GitHubHost = '', [string]$CopilotExe = "$env:LOCALAPPDATA\GitHubCopilotCLI\copilot.exe", [string]$CodexExe = '',
      [string]$CodexVersion = '0.173.0')
$ErrorActionPreference = 'Stop'
$app = $PSScriptRoot; $repo = Split-Path $app
$work = Join-Path $app 'build'; $dist = Join-Path $app 'dist'; $venv = Join-Path $app '.venv'
$py = Join-Path $venv 'Scripts\python.exe'
function Invoke-Step([scriptblock]$Cmd) { & $Cmd; if ($LASTEXITCODE -ne 0) { throw "Failed ($LASTEXITCODE): $Cmd" } }

if ($GitHubHost -and $GitHubHost -notmatch '^[a-z0-9-]+\.ghe\.com$') { throw 'GitHubHost must look like firma.ghe.com' }
if (-not (Test-Path $CopilotExe)) { throw "Copilot CLI not found: $CopilotExe (install it or use -CopilotExe)" }
$sig = Get-AuthenticodeSignature $CopilotExe
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'GitHub|Microsoft') { throw "Unexpected signature on $CopilotExe" }
if (-not $CodexExe) {
    $CodexExe = Join-Path $app '.runtime\codex\codex-x86_64-pc-windows-msvc.exe'
    $have = if (Test-Path $CodexExe) { (& $CodexExe --version) -replace '^\D+', '' } else { '' }
    if ($have -ne $CodexVersion) {
        $dir = Split-Path $CodexExe; New-Item -ItemType Directory -Force $dir | Out-Null
        $zip = Join-Path $dir 'codex.zip'; $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest "https://github.com/openai/codex/releases/download/rust-v$CodexVersion/codex-x86_64-pc-windows-msvc.exe.zip" -OutFile $zip
        Expand-Archive $zip $dir -Force; Remove-Item $zip
    }
}
if (-not (Test-Path $CodexExe)) { throw "Codex CLI not found: $CodexExe" }
foreach ($f in $CodexExe, (Join-Path (Split-Path $CodexExe) 'codex-code-mode-host.exe')) {   # pack.py ships both
    if (-not (Test-Path $f)) { throw "Codex CLI file not found: $f" }
    $sig = Get-AuthenticodeSignature $f
    if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'OpenAI') { throw "Unexpected signature on $f" }
}
if (-not (Test-Path $py)) { Invoke-Step { python -m venv $venv } }
Invoke-Step { & $py -m pip install -q --disable-pip-version-check -r (Join-Path $app 'requirements.txt') }
if (Test-Path $work) { Remove-Item -Recurse -Force $work }
New-Item -ItemType Directory -Force $work, $dist | Out-Null
Invoke-Step { & $py (Join-Path $app 'make_icon.py') (Join-Path $work 'icon.ico') }

Invoke-Step { & $py -m PyInstaller --noconfirm --clean --windowed --name AsistentPPL --icon (Join-Path $work 'icon.ico') `
    --distpath $work --workpath (Join-Path $work 'pyi') --specpath $work --paths $app `
    --hidden-import agent --hidden-import auth --hidden-import codex_account --hidden-import codex_agent --hidden-import codex_runtime --hidden-import journal --hidden-import copilot_runtime --hidden-import knowledge --hidden-import library --collect-submodules copilot --copy-metadata microsoft-copilot-sdk `
    --add-data "$app\web;web" --log-level WARN (Join-Path $app 'main.py') }
$out = Join-Path $work 'AsistentPPL'
# The `python` of the course folder: runs tools/kb.py and nothing else.
Invoke-Step { & $py -m PyInstaller --noconfirm --clean --console --name python --distpath $out --workpath (Join-Path $work 'pyi') `
    --specpath $work --log-level WARN (Join-Path $app 'python_kb.py') }
Invoke-Step { & $py (Join-Path $app 'pack.py') (Join-Path $repo 'cunostinte') $out $CopilotExe $work $CodexExe $GitHubHost }

$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$exe = Join-Path $dist 'Asistent-Aeroclubul-Romaniei.exe'
Invoke-Step { & $csc /nologo /codepage:65001 /target:winexe /platform:x64 "/out:$exe" "/win32icon:$work\icon.ico" /r:System.IO.Compression.dll `
    /r:System.IO.Compression.FileSystem.dll "/resource:$work\payload.zip,payload" "/resource:$work\version.txt,version" `
    (Join-Path $app 'launcher\Launcher.cs') }
Write-Host ("Gata: {0} ({1:N0} MB)" -f $exe, ((Get-Item $exe).Length / 1MB))
