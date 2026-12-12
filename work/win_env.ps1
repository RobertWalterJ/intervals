# Shared settings for the Windows helpers. Dot-source it: . .\win_env.ps1
# Only paths and the render device are set here; no pose, colour, camera, mask or encode setting.
$ErrorActionPreference = 'Continue'   # native tools write warnings to stderr; failures are checked by exit code
$W    = $PSScriptRoot                       # work\
$ROOT = Split-Path $W -Parent               # the clone ("Intervals Renders")
$PY   = Join-Path $ROOT 'venv\Scripts\python.exe'

$env:FONT_DIR          = Join-Path $W 'fonts'          # DejaVu fonts for the contact sheets (setup_windows.ps1 fetches them)
$env:INTERVALS_LIBRARY = Join-Path $W 'library.json'   # move id -> category, taken from main's index.html by setup_windows.ps1
$env:MPFB_TARGETS      = (Join-Path $W 'mpfb_targets') + '\'   # MPFB2 target files (render_v2.py reads buttocks\buttocks-volume-incr.target.gz)
$env:PYTHONUTF8        = '1'

# GPU: OPTIX for RTX cards, CUDA for older NVIDIA cards. setup_windows.ps1 writes the choice to work\cycles_device.txt.
# Set $env:CYCLES_DEVICE yourself first to override; set it to '' to force the CPU.
if ($null -eq $env:CYCLES_DEVICE) {
    $f = Join-Path $W 'cycles_device.txt'
    if (Test-Path $f) { $env:CYCLES_DEVICE = (Get-Content $f -Raw).Trim() }
}

function Test-OnPower {
    $b = Get-CimInstance Win32_Battery -ErrorAction SilentlyContinue
    if ($b -and $b.BatteryStatus -ne 2) { Write-Warning 'The laptop is on battery. Plug it in before a long render.' }
}

# Per-frame seconds from a render_v8.py log ("rendered <move> <setting> <frame> <seconds>")
function Get-FrameTimes([string]$log) {
    Get-Content $log | Where-Object { $_ -match '^rendered ' } | ForEach-Object { [double]($_ -split ' ')[-1] }
}

# Run the venv python with stdout to $Log and stderr to "$Log.err" (works the same in Windows PowerShell 5.1 and PowerShell 7).
# Arguments must not contain spaces. Returns the exit code.
function Invoke-Py([string]$Log, [string[]]$PyArgs) {
    $p = Start-Process -FilePath $PY -ArgumentList $PyArgs -WorkingDirectory $W -NoNewWindow -Wait -PassThru `
         -RedirectStandardOutput (Join-Path $W $Log) -RedirectStandardError (Join-Path $W "$Log.err")
    return $p.ExitCode
}
# Run a snippet of Python (written to a temp file, so no quoting problems) and return its output.
function Invoke-PyCode([string]$Code) {
    $f = Join-Path $env:TEMP ("intervals_" + [guid]::NewGuid().ToString('N') + '.py')
    [IO.File]::WriteAllText($f, $Code)
    Push-Location $W; try { & $PY $f } finally { Pop-Location; Remove-Item $f -ErrorAction SilentlyContinue }
}
