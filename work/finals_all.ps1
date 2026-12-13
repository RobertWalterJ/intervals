# After the preview queue: re-preview the two reworked moves, then the finals for 3C, 3D and 3E, one render at a time.
# Stops at the first failed move (run_batch throws). When all three are pushed, adds clips/ALL_DONE and pushes it.
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
$log = Join-Path $W 'finals_all.log'
function Note($s) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm')  $s" | Tee-Object -FilePath $log -Append }
while (Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -match 'rq_all' }) { Start-Sleep 15 }      # wait for the preview queue
# done: & "$W\prevq.ps1" -N 12 -Render worlds_greatest *>&1 | Tee-Object -FilePath $log -Append
# done: & "$W\prevq.ps1" -N 11 -Render atg_split_squat *>&1 | Tee-Object -FilePath $log -Append
# done: & "$W\prevq.ps1" -N 13 -Render soleus_stretch doorway_chest supine_hamstring_wall pnf_hamstring sun_salute_a *>&1 | Tee-Object -FilePath $log -Append
foreach ($b in 'run_b3c.sh', 'run_b3d.sh', 'run_b3e.sh') {
    $tag = $b -replace '^run_(b\w+)\.sh$', '$1'
    if (Test-Path "${tag}_all.pushed") { continue }
    Note "start $b"
    try { & "$W\run_batch.ps1" $b *>&1 | Tee-Object -FilePath $log -Append }
    catch { Note "STOPPED: $_"; 'stopped' | Set-Content (Join-Path $W 'finals_all.STOPPED'); exit 1 }
    Note "finished $b"
}
$g = @('-C', $ROOT, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com')
New-Item -ItemType File -Force (Join-Path $ROOT 'clips\ALL_DONE') | Out-Null
& git @g add -f clips/ALL_DONE
& git @g commit -q -m 'All 29 remaining moves rendered and pushed (batches 3C to 3E)' -m 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'
for ($i = 1; $i -le 4; $i++) { & git @g pull -q --rebase --autostash origin render-pipeline; & git @g push -q origin render-pipeline; if ($LASTEXITCODE -eq 0) { break }; Start-Sleep (5 * $i) }
Note 'ALL_DONE pushed'
