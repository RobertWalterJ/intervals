# One-time setup on a Windows machine with an NVIDIA GPU. Run from anywhere:
#   powershell -ExecutionPolicy Bypass -File "work\setup_windows.ps1"
# Safe to run again; each step skips what is already done.
. "$PSScriptRoot\win_env.ps1"

Write-Host '== Python 3.11 and the venv'
if (-not (Test-Path $PY)) {
    $py311 = $null
    try { $py311 = (& py -3.11 -c 'import sys;print(sys.executable)' 2>$null) } catch {}
    if (-not $py311) {
        throw 'Python 3.11 not found. Install it (winget install Python.Python.3.11, or the python.org installer), then run this again.'
    }
    & py -3.11 -m venv (Join-Path $ROOT 'venv')
}
& $PY -m pip install --upgrade pip
& $PY -m pip install -r (Join-Path $ROOT 'requirements.txt')
if ($LASTEXITCODE) { throw 'pip install failed.' }
Invoke-PyCode 'import sys,bpy;print(sys.version.split()[0], "bpy", bpy.app.version_string)'
if ($LASTEXITCODE) { throw 'bpy did not import: check the pip output above.' }

Write-Host '== ffmpeg'
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue) -or -not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
    throw 'ffmpeg and ffprobe must be on PATH. Install with: winget install Gyan.FFmpeg  (then open a new PowerShell window).'
}
(& ffmpeg -version | Select-Object -First 1)

Write-Host '== NVIDIA GPU'
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    & nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
} else {
    Write-Warning 'nvidia-smi not found: the NVIDIA driver may be missing. Renders will use the CPU.'
}
$probe = @'
import bpy
p=bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX','CUDA'):
    try:
        p.compute_device_type=t; p.get_devices()
        ds=[d.name for d in p.devices if d.type==t]
        if ds: print(t,'|'.join(ds))
    except Exception as e: pass
'@
$found = Invoke-PyCode $probe
$found
$dev = ''
if ($found -match '^OPTIX') { $dev = 'OPTIX' } elseif ($found -match '^CUDA') { $dev = 'CUDA' }
Set-Content -Path (Join-Path $W 'cycles_device.txt') -Value $dev -NoNewline
if ($dev) { Write-Host "Cycles device: $dev (saved to work\cycles_device.txt)" } else { Write-Warning 'No OPTIX or CUDA device seen by Cycles; renders will use the CPU.' }

Write-Host '== Fonts for the contact sheets'
if (-not (Test-Path (Join-Path $env:FONT_DIR 'DejaVuSans-Bold.ttf'))) {
    $zip = Join-Path $env:TEMP 'dejavu-2.37.zip'; $x = Join-Path $env:TEMP 'dejavu-2.37'
    Invoke-WebRequest 'https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip' -OutFile $zip
    Expand-Archive $zip -DestinationPath $x -Force
    New-Item -ItemType Directory -Force $env:FONT_DIR | Out-Null
    Copy-Item (Join-Path $x 'dejavu-fonts-ttf-2.37\ttf\DejaVuSans.ttf'), (Join-Path $x 'dejavu-fonts-ttf-2.37\ttf\DejaVuSans-Bold.ttf') $env:FONT_DIR
}

Write-Host '== MPFB2 shape file (render_v2.py reads it from $env:MPFB_TARGETS; MakeHuman CC0 data)'
$mt = Join-Path $env:MPFB_TARGETS 'buttocks\buttocks-volume-incr.target.gz'
if (-not (Test-Path $mt)) {
    New-Item -ItemType Directory -Force (Split-Path $mt -Parent) | Out-Null
    Invoke-WebRequest 'https://raw.githubusercontent.com/makehumancommunity/mpfb2/master/src/mpfb/data/targets/buttocks/buttocks-volume-incr.target.gz' -OutFile $mt
}

Write-Host '== Move library and the current app clips (from main, read only)'
& git -C $ROOT fetch --depth 1 origin main
$tmpHtml = Join-Path $env:TEMP 'intervals-index.html'
cmd /c "git -C `"$ROOT`" show FETCH_HEAD:index.html > `"$tmpHtml`""
$rows = Get-Content $tmpHtml -Encoding UTF8 | Where-Object { $_ -match '^\s*\{"id":"[a-z0-9_]+","name":' } |
        ForEach-Object { $_.Trim().TrimEnd(',') }
$json = '[' + ($rows -join ",`n") + ']'
$n = ($json | ConvertFrom-Json).Count
[IO.File]::WriteAllText($env:INTERVALS_LIBRARY, $json, (New-Object Text.UTF8Encoding $false))
Write-Host "library.json: $n moves"
New-Item -ItemType Directory -Force (Join-Path $W '_obsolete') | Out-Null
$old = Join-Path $W '_obsolete\dead_bug_v1.mp4'
# v1 is the pre-spring clip from main at 258837e (1.6.2, 36,610 bytes); main's tip has carried the spring version since cce1d04 (1.7.5)
$v1 = '258837e0fd2c2a9411ef1b9c1740f22371385722'
if (-not (Test-Path $old)) { & git -C $ROOT fetch --depth 1 origin $v1; cmd /c "git -C `"$ROOT`" show ${v1}:moves/dead_bug.mp4 > `"$old`"" }
Write-Host ("old dead_bug clip: {0:N0} bytes" -f (Get-Item $old).Length)

Test-OnPower
Write-Host 'Setup done. Next: .\gpu_test.ps1, then .\run_d_bug.ps1'
