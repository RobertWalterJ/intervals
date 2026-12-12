# Runs every batch queue on the laptop, one render at a time: batch 3B first (sit_to_stand was done in the cloud),
# then each new run_b<N><x>.sh that lands on render-pipeline (pulled every 10 minutes). Stops at the first failed move.
# Gives up after 24 hours with no new batch. Log: run_all.log
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
$log = Join-Path $W 'run_all.log'
function Note($s) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm')  $s" | Tee-Object -FilePath $log -Append }
$old = @('run_b2b.sh', 'run_b3a.sh')   # earlier batches, finished in the cloud
$idle = [Diagnostics.Stopwatch]::StartNew()
while ($idle.Elapsed.TotalHours -lt 24) {
    & git -C $ROOT pull -q --rebase --autostash origin render-pipeline 2>&1 | Out-Null
    $next = Get-ChildItem 'run_b[0-9]*.sh' | Where-Object { $_.Name -match '^run_b\d+[a-z]\.sh$' -and $old -notcontains $_.Name } |
            Sort-Object { [int]($_.Name -replace '^run_b(\d+).*', '$1') }, Name |
            Where-Object { -not (Test-Path ("{0}_all.pushed" -f ($_.BaseName -replace '^run_', ''))) } | Select-Object -First 1
    if (-not $next) { Start-Sleep 600; continue }
    Note "start $($next.Name)"
    $skip = if ($next.Name -eq 'run_b3b.sh') { @('sit_to_stand') } else { @() }
    try { & "$W\run_batch.ps1" $next.Name -Skip $skip *>&1 | Tee-Object -FilePath $log -Append }
    catch { Note "STOPPED: $_"; 'stopped' | Set-Content (Join-Path $W 'run_all.STOPPED'); exit 1 }
    Note "finished $($next.Name)"
    $idle.Restart()
}
Note 'no new batch for 24 hours; exiting'
