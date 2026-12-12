# Windows version of run_d_bug.sh plus the dead_bug half of run_tail.sh, then a side-by-side of the old and new clips.
# Same commands and settings as the bash scripts; only paths and the device differ. Resumable: run it again after any stop.
# (The bash version waited for d_baby.done and ran at nice 19 beside other renders; here it runs alone, so neither applies.
#  run_tail.sh's contact_d.py sheet needs the happy_baby layers from the cloud, so it is not run here.)
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
Test-OnPower
if ($env:CYCLES_DEVICE) { "Device: $env:CYCLES_DEVICE" } else { Write-Warning 'Device: CPU' }
$T = (Get-Content bug_ts.txt -Raw).Trim()
$nT = ($T -split ',').Count
$total = [Diagnostics.Stopwatch]::StartNew()

# 1. App layers, 1280 px / 32 samples, into raw8a (resumes with SKIP=1)
$env:SKIP = '1'; $env:RAW = 'raw8a'
New-Item -ItemType Directory -Force (Join-Path $W 'raw8a'), (Join-Path $W 'raw8q') | Out-Null   # render_v8.py does not create RAW (they existed in the cloud)
while (-not (Test-Path a8_dead_bug.done)) {
    $k = (Get-ChildItem 'log_a8_dead_bug.part*.txt' -ErrorAction SilentlyContinue | Where-Object Name -notmatch 'err').Count
    $rc = Invoke-Py "log_a8_dead_bug.part$k.txt" @('render_v8.py','dead_bug',$T,'1280','32','light','a')
    if ($rc -eq 0) { 'done' | Set-Content a8_dead_bug.done } else { Write-Warning "render exited $rc (see log_a8_dead_bug.part$k.txt.err), retrying"; Start-Sleep 5 }
}
Remove-Item Env:SKIP
$renderSec = $total.Elapsed.TotalSeconds

New-Item -ItemType Directory -Force (Join-Path $ROOT 'app') | Out-Null
# 2. Normal app copy (treat_b2 reads raw8a by default; dead_bug goes through one_cycle)
if (Invoke-Py log_b2d_dead_bug.txt @('treat_b2.py','dead_bug')) { throw 'treat_b2.py failed: see log_b2d_dead_bug.txt' }

# 3. Motion check pass, 400 px / 8 samples
$env:RAW = 'raw8q'
if (Invoke-Py log_c8_dead_bug.txt @('render_v8.py','dead_bug',$T,'400','8','light','c')) { throw 'motion pass failed: see log_c8_dead_bug.txt' }
'done' | Set-Content d_bug.done

# 4. Fade copy into app_fade
$env:REDO = '1'
if (Invoke-Py log_fade_dead_bug.txt @('treat_fade.py','dead_bug')) { throw 'treat_fade.py failed: see log_fade_dead_bug.txt' }
Remove-Item Env:REDO

# 5. Side-by-side: old clip (left) and new (right), 24 fps, 11 s (two loops of the new 5.5 s clip). Review copy only.
$app = Join-Path $ROOT 'app'
$new = Join-Path $app 'dead_bug.mp4'; $old = Join-Path $W '_obsolete\dead_bug_v1.mp4'
$sbs = Join-Path $app 'dead_bug-old-vs-new.mp4'
& ffmpeg -y -loglevel error -stream_loop -1 -i $old -stream_loop -1 -i $new `
    -filter_complex '[0:v]fps=24,setpts=PTS-STARTPTS[a];[1:v]fps=24,setpts=PTS-STARTPTS[b];[a][b]hstack=inputs=2,format=yuv420p[v]' `
    -map '[v]' -t 11 -an -c:v libx264 -crf 20 -movflags +faststart $sbs
$total.Stop()

# 6. Report
$f = @(Get-ChildItem 'log_a8_dead_bug.part*.txt' | Where-Object Name -notmatch 'err' | ForEach-Object { Get-FrameTimes $_.FullName })
$st = ($f | Measure-Object -Average -Minimum -Maximum)
"----"
"Frames rendered this run: $($f.Count) of $nT  (per frame: mean {0:N1} s, min {1:N1}, max {2:N1})" -f $st.Average, $st.Minimum, $st.Maximum
"Render wall time: {0:N1} min; whole job: {1:N1} min" -f ($renderSec / 60), ($total.Elapsed.TotalMinutes)
foreach ($p in @($new, (Join-Path $app 'dead_bug.webp'), (Join-Path $app 'dead_bug-thumb.webp'), (Join-Path (Join-Path $ROOT 'app_fade') 'dead_bug.mp4'), $old, $sbs)) {
    if (Test-Path $p) { "{0}  {1:N1} KB" -f $p, ((Get-Item $p).Length / 1KB) } else { "missing: $p" }
}
"Checks (corner_max_diff within 2, loop_border_max_diff 0):"
Get-Content log_b2d_dead_bug.txt | Select-String 'corner_max_diff|loop_border_max_diff' | ForEach-Object { $_.Line.Substring(0, [math]::Min(600, $_.Line.Length)) }
"Spring stats (spring_dead_bug.json):"
Invoke-PyCode "import json`nd=json.load(open('spring_dead_bug.json'))`nprint('loop',d['period'],'s;',d['n'],'frames at',d['fps'],'fps')`nprint(json.dumps(d['stats'])[:800])"
"Look at b2_dead_bug_peak.png, _start.png, _mid.png before reporting."
