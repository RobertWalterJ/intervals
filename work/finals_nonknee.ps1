# Finals for the 18 non-knee moves of 3C to 3E, one render at a time. The 11 knee moves are held: on this laptop's
# ffmpeg the knee background (#A6F20D) decodes 3 off at the bottom corners even on an empty frame (check limit 2).
. "$PSScriptRoot\win_env.ps1"
Set-Location $W
$log = Join-Path $W 'finals_all.log'
function Note($s) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm')  $s" | Tee-Object -FilePath $log -Append }
$knee = @('seated_tibialis','heel_squat','atg_split_squat','nordic_curl','patrick_step','heel_walk','toe_walk','backward_walk','sissy_squat','deep_lunge_hold','couch_stretch')
foreach ($b in 'run_b3c.sh', 'run_b3d.sh', 'run_b3e.sh') {
    $tag = $b -replace '^run_(b\w+)\.sh$', '$1'
    if (Test-Path "${tag}_nonknee.pushed") { continue }
    Note "start $b (knee moves held)"
    try { & "$W\run_batch.ps1" $b -Skip $knee *>&1 | Tee-Object -FilePath $log -Append }
    catch { Note "STOPPED: $_"; 'stopped' | Set-Content (Join-Path $W 'finals_all.STOPPED'); exit 1 }
    if (Test-Path "${tag}_all.pushed") { Move-Item -Force "${tag}_all.pushed" "${tag}_nonknee.pushed" }   # not all: knee moves still to do
    Note "finished $b (non-knee)"
}
Note 'non-knee finals done; knee moves held'
