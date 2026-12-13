# Windows version of prev10.sh for batches 3C to 3E: 5 preview frames at 400 px / 8 samples, the 13-frame joint audit (j),
# the floor contact pass (c), jj findings and a 5-frame sheet of the preview layers.
# usage: .\prev.ps1 <move> <11|12|13>     Outputs: log_p<N>_<move>.txt, jj<N>_<move>.txt, sheet<N>_<move>.png
param([Parameter(Mandatory)][string]$Move, [Parameter(Mandatory)][string]$N)
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
$rq = "raw${N}q"; New-Item -ItemType Directory -Force (Join-Path $W $rq) | Out-Null
$T13 = '0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1'
$env:RAW = $rq
$rc = Invoke-Py "log_p${N}_$Move.txt" @('render_v8.py', $Move, '0,0.25,0.5,0.75,1', '400', '8', 'light', 'a')
if ($rc) { "preview render failed ($rc); see log_p${N}_$Move.txt.err"; Get-Content "log_p${N}_$Move.txt.err" -Tail 15; exit 1 }
Invoke-Py "log_j${N}_$Move.txt" @('render_v8.py', $Move, $T13, '400', '8', 'light', 'j') | Out-Null
Invoke-Py "log_c${N}_$Move.txt" @('render_v8.py', $Move, $T13, '400', '8', 'light', 'c') | Out-Null
& $PY jj.py $Move 2>&1 | Set-Content "jj${N}_$Move.txt"
& $PY sheet5.py prev $rq $Move "sheet${N}_$Move.png" | Out-Null
$flags = @(Get-Content "jj${N}_$Move.txt" | Select-Object -Skip 1 | Where-Object { $_.Trim() })
"$Move  jj flags: $($flags.Count)"; $flags
Get-Content "log_p${N}_$Move.txt" | Select-String '^CAL' | ForEach-Object { $_.Line }
