# Windows runner for the batch queue scripts (run_b3b.sh and later). Same commands and settings as the bash script;
# only paths and the device differ. Reads the raw folders and the move list from the .sh file.
# Per move: app layers (resumable), motion check (c), joint audit (j), treat_b2, treat_fade, then the checks:
# jj.py must print no flags, corner_max_diff at most 2 (3 for knee moves), loop_border_max_diff 0, frames_checked above 0.
# A passing move's mp4, webp and thumb go to clips/<batch>/ and are pushed to render-pipeline. A failing move stops the run.
# usage: .\run_batch.ps1 run_b3b.sh [-Skip sit_to_stand]
param([Parameter(Mandatory)][string]$Script, [string[]]$Skip = @())
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
$sh = Get-Content $Script -Raw
$tag = [IO.Path]::GetFileNameWithoutExtension($Script) -replace '^run_', ''      # b3b
$batch = 'batch' + $tag.Substring(1)                                              # batch3b
if ($sh -notmatch 'mkdir -p (\S+) (\S+)') { throw "no raw folders in $Script" }
$rawA = $Matches[1]; $rawQ = $Matches[2]
if ($sh -notmatch 'MOVES="([a-z0-9_ ]+)"') { throw "no move list in $Script" }
$moves = $Matches[1].Trim() -split '\s+' | Where-Object { $Skip -notcontains $_ }
$T13 = '0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1'
New-Item -ItemType Directory -Force (Join-Path $W $rawA), (Join-Path $W $rawQ) | Out-Null
"[$batch] $rawA / $rawQ, moves: $($moves -join ' '), device: $env:CYCLES_DEVICE"

foreach ($m in $moves) {
    if (Test-Path "${tag}_$m.pushed") { continue }
    $sw = [Diagnostics.Stopwatch]::StartNew()
    Remove-Item Env:REDO, Env:RAWA -ErrorAction SilentlyContinue
    $env:SKIP = '1'; $env:RAW = $rawA
    $TA = $T13
    if (Test-Path "ts_$m.txt") { $TA = (Get-Content "ts_$m.txt" -Raw).Trim() }      # cycle moves: one frame per loop step (written below for 3C/3D)
    $try = 0
    while (-not (Test-Path "${tag}r_$m.done")) {
        $rc = Invoke-Py "log_${tag}_$m.txt" @('render_v8.py', $m, $TA, '960', '16', 'light', 'a')
        if ($rc -eq 0) { 'done' | Set-Content "${tag}r_$m.done" } elseif (++$try -ge 3) { throw "$m render failed 3 times: see log_${tag}_$m.txt.err" } else { Start-Sleep 5 }
    }
    Remove-Item Env:SKIP
    $env:RAW = $rawQ
    if (Invoke-Py "log_${tag}c_$m.txt" @('render_v8.py', $m, $T13, '400', '8', 'light', 'c')) { throw "$m motion pass failed" }
    if (Invoke-Py "log_j_$m.txt" @('render_v8.py', $m, '0,0.25,0.5,0.75,1', '400', '8', 'light', 'j')) { throw "$m joint pass failed" }
    $env:RAWA = $rawA
    if (Invoke-Py "log_${tag}t_$m.txt" @('treat_b2.py', $m)) { throw "$m treat_b2 failed: see log_${tag}t_$m.txt.err" }
    $env:REDO = '1'
    if (Invoke-Py "log_${tag}f_$m.txt" @('treat_fade.py', $m)) { throw "$m treat_fade failed: see log_${tag}f_$m.txt.err" }
    Remove-Item Env:REDO, Env:RAWA
    'done' | Set-Content "${tag}_$m.done"

    # checks
    $jj = @(& $PY jj.py $m | Select-Object -Skip 1 | Where-Object { $_.Trim() })
    $chk = Invoke-PyCode @"
import json
d=json.load(open('b2_$m.json'))
def f(o,k):
    if isinstance(o,dict):
        for a,b in o.items():
            if a==k: yield b
            else: yield from f(b,k)
c=list(f(d,'corner_max_diff')); l=list(f(d,'loop_border_max_diff')); n=list(f(d,'frames_checked'))
wall='$m' in ('wall_slide','lat_wall','supine_hamstring_wall','doorway_chest','couch_stretch','soleus_stretch','pnf_hamstring','short_foot')   # the wall (or, for short_foot, the close-up legs) reaches the frame edge (AUTHORING.md step 7)
knee='$m' in ('seated_tibialis','heel_squat','atg_split_squat','nordic_curl','patrick_step','heel_walk','toe_walk','backward_walk','sissy_squat','deep_lunge_hold','couch_stretch')   # knee lime #A6F20D decodes 3 off on this encoder even on an empty frame (Robert approved 3 for knee)
ok=bool(c) and bool(l) and bool(n) and (wall or (max(c)<=(3 if knee else 2) and max(l)==0)) and min(n)>0
print(('PASS' if ok else 'FAIL'),'corner',c,'border',l,'checked',n)
"@
    "{0}  {1:N1} min  {2}  jj flags: {3}" -f $m, $sw.Elapsed.TotalMinutes, $chk, $jj.Count
    if ($jj.Count -or "$chk" -notmatch '^PASS') { $jj | Set-Content "${tag}_$m.FAILED"; throw "$m failed its checks: $chk; jj: $($jj -join ' | ')" }

    # publish
    $dst = Join-Path $ROOT "clips\$batch"; New-Item -ItemType Directory -Force $dst | Out-Null
    foreach ($e in 'mp4', 'webp') { Copy-Item (Join-Path $ROOT "app\$m.$e") $dst }
    Copy-Item (Join-Path $ROOT "app\$m-thumb.webp") $dst
    $fd = Join-Path $dst 'fade'; $sd = Join-Path $dst 'sheets'; New-Item -ItemType Directory -Force $fd, $sd | Out-Null
    foreach ($f in "$m.mp4", "$m.webp", "$m-thumb.webp") { Copy-Item (Join-Path $ROOT "app_fade\$f") $fd }
    & $PY sheet5.py clip (Join-Path $ROOT "app_fade\$m.mp4") (Join-Path $sd "$m.png") | Out-Null
    foreach ($f in (Join-Path $dst "$m.mp4"), (Join-Path $fd "$m.mp4")) {
        $tags = (& ffprobe -v error -show_entries stream=color_range,color_space,color_transfer,color_primaries -of csv=p=0 $f) -join ''
        if ($tags -ne 'pc,bt709,bt709,bt709') { throw "$m colour tags wrong in ${f}: $tags" }
    }
    $g = @('-C', $ROOT, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com')
    & git @g add -f "clips/$batch/$m.mp4" "clips/$batch/$m.webp" "clips/$batch/$m-thumb.webp" "clips/$batch/fade/$m.mp4" "clips/$batch/fade/$m.webp" "clips/$batch/fade/$m-thumb.webp" "clips/$batch/sheets/$m.png"
    & git @g commit -q -m "$batch final: $m (Windows GPU render, 960/16)" -m 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
    for ($i = 0; $i -lt 5; $i++) {
        & git @g pull -q --rebase --autostash origin render-pipeline
        & git @g push -q origin HEAD:render-pipeline
        if ($LASTEXITCODE -eq 0) { break }; Start-Sleep 20
    }
    if ($LASTEXITCODE) { throw "push failed for $m" }
    'done' | Set-Content "${tag}_$m.pushed"
}
'done' | Set-Content "${tag}_all.pushed"
"[$batch] all moves pushed"
