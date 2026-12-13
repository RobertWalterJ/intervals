# Preview queue. -Render: 5 preview frames per move at 400 px / 8 samples, one Cycles render at a time, then the sheet.
# -Joints: the 13-frame joint audit (j tag, no rendering, CPU only) and jj findings; safe to run beside the render queue.
# usage: .\prevq.ps1 -N 11 -Render move1 move2 ...     .\prevq.ps1 -N 11 -Joints move1 move2 ...
param([Parameter(Mandatory)][string]$N, [switch]$Render, [switch]$Joints, [Parameter(ValueFromRemainingArguments)][string[]]$Moves)
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
$rq = "raw${N}q"; New-Item -ItemType Directory -Force (Join-Path $W $rq) | Out-Null
$T13 = '0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1'
$env:RAW = $rq
foreach ($m in $Moves) {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    if ($Render) {
        $rc = Invoke-Py "log_p${N}_$m.txt" @('render_v8.py', $m, '0,0.25,0.5,0.75,1', '400', '8', 'light', 'a')
        & $PY sheet5.py prev $rq $m "sheet${N}_$m.png" | Out-Null
        "{0} render rc={1} {2:N1} min" -f $m, $rc, $sw.Elapsed.TotalMinutes
    }
    if ($Joints) {
        $rc = Invoke-Py "log_j${N}_$m.txt" @('render_v8.py', $m, $T13, '400', '8', 'light', 'j')
        $out = @(& $PY jj.py $m 2>&1 | ForEach-Object { "$_" })
        try { $out | Out-File -Encoding utf8 "jj${N}_$m.txt" } catch { }      # the count below comes from jj's own output, not the file
        $f = @($out | Select-Object -Skip 1 | Where-Object { $_.Trim() })
        "{0} joints rc={1} flags={2} {3:N1} min" -f $m, $rc, $f.Count, $sw.Elapsed.TotalMinutes
    }
}
