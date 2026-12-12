# Times one dead_bug frame on the GPU and on the CPU, at the pilot's settings (1280 px, 32 samples) and the standard (960 px, 16).
# Calibration runs before the first frame and is not counted; the per-frame times come from render_v8.py's own log lines.
#   .\gpu_test.ps1            GPU and CPU
#   .\gpu_test.ps1 -NoCpu     GPU only (the CPU pass can take a few minutes per frame)
param([switch]$NoCpu)
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
$t = '0.500000'
$gpu = $env:CYCLES_DEVICE
if (-not $gpu) { Write-Warning 'No GPU device configured (run setup_windows.ps1). Timing the CPU only.' }

$rows = @()
$runs = @()
if ($gpu) { $runs += ,@($gpu, $gpu) }
if (-not $NoCpu -or -not $gpu) { $runs += ,@('CPU', '') }
foreach ($r in $runs) {
    $label, $dev = $r
    foreach ($s in @(@(1280, 32), @(960, 16))) {
        $size, $spp = $s
        $raw = "rawt_$($label.ToLower())_$size"
        $log = "log_gpu_test_$($label.ToLower())_$size.txt"
        $env:CYCLES_DEVICE = $dev; $env:RAW = $raw; Remove-Item Env:SKIP -ErrorAction SilentlyContinue
        New-Item -ItemType Directory -Force (Join-Path $W $raw) | Out-Null   # render_v8.py does not create RAW
        $sw = [Diagnostics.Stopwatch]::StartNew()
        $rc = Invoke-Py $log @('render_v8.py','dead_bug',$t,"$size","$spp",'light','a')
        if ($rc) { Write-Warning "$label $size failed (exit $rc): see $log.err" }
        $sw.Stop()
        $f = Get-FrameTimes $log
        $rows += [pscustomobject]@{ device = $label; size = $size; samples = $spp; frame_s = ($f | Select-Object -Last 1); whole_run_s = [math]::Round($sw.Elapsed.TotalSeconds, 1) }
    }
}
$env:CYCLES_DEVICE = $gpu
$rows | Format-Table -AutoSize
"Cloud CPU reference (HANDOFF.md): about 60 s per frame at 960/16 under load, about 118 s at 1280/32."
"The first GPU frame can include a one-time kernel load; if 1280 looks slow, run the script again."
"Compare rawt_*\dead_bug-claylight-a500.png between devices by eye: they should match apart from noise."
