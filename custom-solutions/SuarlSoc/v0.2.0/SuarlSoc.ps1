<#
.SYNOPSIS
    NULLIFY SUARL SOC, Track 2 - Windows endpoint evidence and bounded hardening.
.DESCRIPTION
    Original design and source: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
    v0.2.0 engineering revision. Windows PowerShell 5.1.
    Executes the original 50-stage sequence. Audit-only by default.
    -Remediate permits only three built-in local protection changes, subject to
    ShouldProcess and fresh readback. No scheduled task, remote action, arbitrary
    registry writes, scans, downloads, process termination, or security bypass.
    Original policy catalogue is retained for advisory comparison.
#>
#Requires -Version 5.1
[CmdletBinding(SupportsShouldProcess=$true, ConfirmImpact='High')]
param(
    [switch]$Remediate,
    [switch]$SelfTest,
    [string]$OutputRoot = (Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'SuarlSoc-v2\cycles')
)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$Version = '0.2.0'
$ExpectedStages = @(
    'DISCOVER','OBSERVE','INGEST','RESEARCH','CLASSIFY','CORRELATE','HYPOTHESIZE','MODEL','SIMULATE','EXPERIMENT',
    'BENCHMARK','ASSESS','PRIORITIZE','SPECIFY','ARCHITECT','DESIGN','DEVELOP','BUILD','INTEGRATE','INSTRUMENT',
    'TEST','ANALYZE','DIAGNOSE','OPTIMIZE','REMEDIATE','RETEST','VERIFY','VALIDATE','AUDIT','REVIEW',
    'QUALIFY','VERSION','DOCUMENT','PACKAGE','SIGN AND ATTEST','PUBLISH','DISTRIBUTE','DEPLOY','VERIFY DELIVERY','MONITOR',
    'MEASURE','DETECT','DIAGNOSE','RECOVER','LEARN','RETAIN','RECONCILE','IMPROVE','REDISCOVER','REPEAT'
)
$AllowedActions = @('EnableRealtimeProtection','EnablePUAProtection','EnableAllFirewalls')
$Steps = New-Object 'System.Collections.Generic.List[object]'
function Add-Step {
    param([string]$Name,[string]$Status,$Evidence)
    $index = $Steps.Count
    if ($index -ge $ExpectedStages.Count -or $Name -cne $ExpectedStages[$index]) { throw "Unexpected stage at index $index : $Name" }
    if ($Status -notin @('observed','complete','verified','planned','partial','unknown','review','deferred','skipped','failed')) { throw "Invalid stage status" }
    $Steps.Add([pscustomobject]@{number=$index+1;stage=$Name;status=$Status;evidence=$Evidence;utc=[DateTime]::UtcNow.ToString('o')})
}
function Read-Probe {
    param([scriptblock]$Action)
    try { [pscustomobject]@{ok=$true;value=@(& $Action);error_id=$null} }
    catch { [pscustomobject]@{ok=$false;value=@();error_id=$_.FullyQualifiedErrorId} }
}
function Read-Property {
    param($Object,[string]$Name)
    if ($null -ne $Object -and $null -ne $Object.PSObject.Properties[$Name]) { return $Object.PSObject.Properties[$Name].Value }
    return $null
}
function First-Value {
    param($Probe)
    if ($Probe.ok -and @($Probe.value).Count -gt 0) { return $Probe.value[0] }
    return $null
}
function New-Check {
    param([string]$Id,[string]$Category,$Actual,$Expected,[bool]$Available=$true,[bool]$Required=$true)
    $status = if (-not $Available -or $null -eq $Actual) { 'unknown' } elseif ($Actual -eq $Expected) { 'pass' } else { 'fail' }
    [pscustomobject]@{id=$Id;category=$Category;actual=$Actual;expected=$Expected;status=$status;required=$Required}
}
function Count-Probe {
    param($Probe)
    if ($Probe.ok) { return @($Probe.value).Count }
    return $null
}
function Get-Summary {
    param($Checks)
    $required=@($Checks | Where-Object required)
    $pass=@($required | Where-Object status -eq 'pass').Count
    $fail=@($required | Where-Object status -eq 'fail').Count
    $unknown=@($required | Where-Object status -eq 'unknown').Count
    [pscustomobject]@{required=$required.Count;pass=$pass;fail=$fail;unknown=$unknown;compliant=($required.Count -gt 0 -and $fail -eq 0 -and $unknown -eq 0)}
}
function Read-HostSnapshot {
    $os=Read-Probe { Get-CimInstance Win32_OperatingSystem -ErrorAction Stop }
    $cs=Read-Probe { Get-CimInstance Win32_ComputerSystem -ErrorAction Stop }
    $mp=Read-Probe { Get-MpComputerStatus -ErrorAction Stop }
    $pref=Read-Probe { Get-MpPreference -ErrorAction Stop }
    $fw=Read-Probe { Get-NetFirewallProfile -PolicyStore ActiveStore -ErrorAction Stop }
    $hotfix=Read-Probe { Get-HotFix -ErrorAction Stop }
    $listeners=Read-Probe { Get-NetTCPConnection -State Listen -ErrorAction Stop }
    $admins=Read-Probe { Get-LocalGroupMember -SID 'S-1-5-32-544' -ErrorAction Stop }
    $accounts=Read-Probe { Get-LocalUser -ErrorAction Stop }
    $tasks=Read-Probe { Get-ScheduledTask -ErrorAction Stop }
    $dg=Read-Probe { Get-CimInstance -Namespace 'root\Microsoft\Windows\DeviceGuard' -ClassName Win32_DeviceGuard -ErrorAction Stop }
    $smb=Read-Probe { Get-SmbServerConfiguration -ErrorAction Stop }
    $pending=Read-Probe {
        @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending',
          'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired') |
          ForEach-Object { Test-Path -LiteralPath $_ -ErrorAction Stop }
    }
    $enroll=Read-Probe {
        if (Test-Path -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Enrollments' -ErrorAction Stop) {
            Get-ChildItem -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Enrollments' -ErrorAction Stop | ForEach-Object {
                $e=Get-ItemProperty -LiteralPath $_.PSPath -ErrorAction Stop
                if ((Read-Property $e 'ProviderID') -or (Read-Property $e 'EnrollmentState')) { $true }
            }
        }
    }
    $m=First-Value $mp; $p=First-Value $pref; $o=First-Value $os; $c=First-Value $cs
    $guard=First-Value $dg; $smbConfig=First-Value $smb
    $firewalls=@(foreach($name in @('Domain','Private','Public')){
        $found=@($fw.value | Where-Object { $_.Name -eq $name })
        $enabled=$null
        if($fw.ok -and $found.Count -eq 1){
            $raw=Read-Property $found[0] 'Enabled'
            if($null -ne $raw -and [string]$raw -in @('True','False')) { $enabled=([string]$raw -eq 'True') }
        }
        [pscustomobject]@{name=$name;enabled=$enabled}
    })
    $ids=@(Read-Property $p 'AttackSurfaceReductionRules_Ids' | Where-Object { $null -ne $_ })
    $actions=@(Read-Property $p 'AttackSurfaceReductionRules_Actions' | Where-Object { $null -ne $_ })
    $asr=@()
    $asrValid=$pref.ok -and $null -ne $p -and $ids.Count -eq $actions.Count
    if($asrValid){
        for($i=0;$i -lt $ids.Count;$i++){
            $guid=[guid]::Empty
            if(-not [guid]::TryParse([string]$ids[$i],[ref]$guid)){ $asrValid=$false; break }
            $mode=[string]$actions[$i]
            if($mode -notin @('0','1','2','6','Disabled','Enabled','AuditMode','Warn')){ $asrValid=$false; break }
            $asr += [pscustomobject]@{id=$guid.ToString();mode=$mode}
        }
    }
    $sensor=@(foreach($name in @('Sysmon64','Sysmon','WazuhSvc','Velociraptor')){
        $q=Read-Probe { Get-Service -Name $name -ErrorAction Stop }
        $v=First-Value $q
        [pscustomobject]@{name=$name;state=if($v){[string]$v.Status}else{'not-observed'};error_id=$q.error_id}
    })
    $channels=@(foreach($name in @('Security','System','Microsoft-Windows-Windows Defender/Operational','Microsoft-Windows-PowerShell/Operational','Microsoft-Windows-Sysmon/Operational','Microsoft-Windows-CodeIntegrity/Operational')){
        $q=Read-Probe { Get-WinEvent -ListLog $name -ErrorAction Stop }
        $v=First-Value $q
        [pscustomobject]@{name=$name;enabled=(Read-Property $v 'IsEnabled');record_count=(Read-Property $v 'RecordCount');error_id=$q.error_id}
    })
    [pscustomobject]@{
        utc=[DateTime]::UtcNow.ToString('o');os=(Read-Property $o 'Caption');build=(Read-Property $o 'Version')
        domain_joined=(Read-Property $c 'PartOfDomain')
        enrollment_indicators=if($enroll.ok){@($enroll.value).Count}else{$null}
        antivirus=(Read-Property $m 'AntivirusEnabled');realtime=(Read-Property $m 'RealTimeProtectionEnabled')
        tamper_protection=(Read-Property $m 'IsTamperProtected');signature_age=(Read-Property $m 'AntivirusSignatureAge')
        pua=(Read-Property $p 'PUAProtection');asr_valid=$asrValid;asr=$asr;firewalls=$firewalls
        hotfix_count=(Count-Probe $hotfix);listener_count=(Count-Probe $listeners);admin_count=(Count-Probe $admins)
        account_count=(Count-Probe $accounts);task_count=(Count-Probe $tasks)
        reboot_indicator=if($pending.ok){$pending.value -contains $true}else{$null}
        vbs_status=(Read-Property $guard 'VirtualizationBasedSecurityStatus')
        security_services_running=@(Read-Property $guard 'SecurityServicesRunning' | Where-Object {$null -ne $_})
        smb1_server=(Read-Property $smbConfig 'EnableSMB1Protocol');sensors=$sensor;channels=$channels
        probe_errors=@(foreach($q in @($os,$cs,$mp,$pref,$fw,$hotfix,$listeners,$admins,$accounts,$tasks,$dg,$smb,$pending,$enroll)){if(-not $q.ok){$q.error_id}})
    }
}
function Get-Checks {
    param($Snapshot)
    New-Check 'defender.av' 'antivirus' $Snapshot.antivirus $true
    New-Check 'defender.realtime' 'antivirus' $Snapshot.realtime $true
    $pua=$Snapshot.pua
    if($null -ne $pua){$pua=([string]$pua -in @('1','Enabled'))}
    New-Check 'defender.pua' 'antivirus' $pua $true
    foreach($f in $Snapshot.firewalls){New-Check ('firewall.'+$f.name) 'firewall' $f.enabled $true}
    New-Check 'smb1.server' 'network' $Snapshot.smb1_server $false $true $false
    $asrBlock=$null
    if($Snapshot.asr_valid){$asrBlock=(@($Snapshot.asr | Where-Object {$_.mode -in @('1','Enabled')}).Count -gt 0)}
    New-Check 'asr.any_block_rule' 'antivirus' $asrBlock $true $true $false
    foreach($ch in $Snapshot.channels){New-Check ('channel.'+$ch.name) 'telemetry' $ch.enabled $true $true $false}
}
function Get-Plan {
    param($Checks)
    foreach($a in $AllowedActions){
        $ids=switch($a){
            'EnableRealtimeProtection' { @('defender.realtime') }
            'EnablePUAProtection' { @('defender.pua') }
            'EnableAllFirewalls' { @('firewall.Domain','firewall.Private','firewall.Public') }
        }
        $relevant=@($Checks | Where-Object {$_.id -in $ids})
        if($relevant.Count -eq @($ids).Count -and @($relevant | Where-Object status -eq 'unknown').Count -eq 0 -and @($relevant | Where-Object status -eq 'fail').Count -gt 0){
            [pscustomobject]@{action=$a;checks=@($ids);reason='observed mismatch';scope='local built-in protection'}
        }
    }
}
function Read-Catalog {
    param($Catalog)
    foreach($c in @($Catalog.controls)){
        if($c.maturity -ne 'stable' -or $c.path -match '[*?]'){
            [pscustomobject]@{name=$c.name;category=$c.category;expected=$c.value;actual=$null;status='candidate-not-evaluated'}
            continue
        }
        $p=Read-Probe { Get-ItemProperty -LiteralPath $c.path -Name $c.name -ErrorAction Stop }
        $actual=Read-Property (First-Value $p) $c.name
        $status=if($null -eq $actual){'not-observed'}elseif($actual -eq $c.value){'match'}else{'different'}
        [pscustomobject]@{name=$c.name;category=$c.category;expected=$c.value;actual=$actual;status=$status}
    }
}
function Write-NewText {
    param([string]$Path,[string]$Text)
    $temp=$Path+'.'+[guid]::NewGuid().ToString('N')+'.tmp'
    try{
        [IO.File]::WriteAllText($temp,$Text,(New-Object Text.UTF8Encoding($false)))
        [IO.File]::Move($temp,$Path)
    }finally{if([IO.File]::Exists($temp)){[IO.File]::Delete($temp)}}
}
function Write-NewJson {
    param([string]$Path,$Object)
    Write-NewText $Path ($Object | ConvertTo-Json -Depth 16)
}
function New-Receipt {
    param([string]$Directory,[string[]]$Names)
    [pscustomobject]@{algorithm='SHA256';kind='unsigned-checksum-receipt';files=@(foreach($name in $Names){
        [pscustomobject]@{name=$name;sha256=(Get-FileHash -LiteralPath (Join-Path $Directory $name) -Algorithm SHA256).Hash.ToLowerInvariant()}
    })}
}
function Test-Receipt {
    param([string]$Directory,$Receipt,[string[]]$Names)
    if($Receipt.algorithm -ne 'SHA256' -or @($Receipt.files).Count -ne $Names.Count){return $false}
    $seen=@()
    foreach($f in $Receipt.files){
        if($f.name -cnotin $Names -or $f.name -cin $seen -or $f.sha256 -notmatch '^[a-fA-F0-9]{64}$'){return $false}
        $seen+=@($f.name)
        $path=Join-Path $Directory $f.name
        if(-not [IO.File]::Exists($path)){return $false}
        if((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $f.sha256){return $false}
    }
    return $true
}
function Invoke-ModelTests {
    $tests=@(
        [pscustomobject]@{name='false is failure';passed=((New-Check 'x' 'x' $false $true).status -eq 'fail')},
        [pscustomobject]@{name='null is unknown';passed=((New-Check 'x' 'x' $null $true).status -eq 'unknown')},
        [pscustomobject]@{name='true is pass';passed=((New-Check 'x' 'x' $true $true).status -eq 'pass')},
        [pscustomobject]@{name='empty scope never compliant';passed=(-not (Get-Summary @()).compliant)},
        [pscustomobject]@{name='unknown never compliant';passed=(-not (Get-Summary @((New-Check 'x' 'x' $null $true))).compliant)},
        [pscustomobject]@{name='unknown never triggers change';passed=(@(Get-Plan @((New-Check 'defender.realtime' 'antivirus' $null $true))).Count -eq 0)},
        [pscustomobject]@{name='known mismatch yields one action';passed=(@(Get-Plan @((New-Check 'defender.realtime' 'antivirus' $false $true))).Count -eq 1)},
        [pscustomobject]@{name='incomplete firewall scope yields no action';passed=(@(Get-Plan @((New-Check 'firewall.Domain' 'firewall' $false $true))).Count -eq 0)},
        [pscustomobject]@{name='all 50 ordered stage definitions';passed=($ExpectedStages.Count -eq 50 -and $ExpectedStages[22] -eq 'DIAGNOSE' -and $ExpectedStages[42] -eq 'DIAGNOSE' -and $ExpectedStages[49] -eq 'REPEAT')}
    )
    return $tests
}
if($SelfTest){
    $tests=@(Invoke-ModelTests)
    $tests | Format-Table -AutoSize
    if(@($tests | Where-Object {-not $_.passed}).Count -gt 0){throw 'Self-test failure'}
    return
}
if($env:OS -ne 'Windows_NT'){throw 'Windows required for endpoint observation'}
if([string]::IsNullOrWhiteSpace($OutputRoot)){throw 'OutputRoot is required'}
$catalog=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'catalog-reference.json') -Raw -ErrorAction Stop | ConvertFrom-Json
if($catalog.schema -ne 'nullify.suarlsoc.original-policy-reference.v1'){throw 'Unexpected catalogue schema'}
$runId=[DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')+'-'+[guid]::NewGuid().ToString('N')
$root=[IO.Path]::GetFullPath($OutputRoot)
[void][IO.Directory]::CreateDirectory($root)
$prior=$null
foreach($d in @(Get-ChildItem -LiteralPath $root -Directory -ErrorAction Stop | Sort-Object Name -Descending | Select-Object -First 20)){
    $priorPath=Join-Path $d.FullName 'cycle.json'
    $receiptPath=Join-Path $d.FullName 'final-receipt.json'
    try{
        if([IO.File]::Exists($priorPath) -and [IO.File]::Exists($receiptPath) -and (Get-Item -LiteralPath $priorPath).Length -le 2097152 -and (Get-Item -LiteralPath $receiptPath).Length -le 65536){
            $rr=Get-Content -LiteralPath $receiptPath -Raw | ConvertFrom-Json
            if(Test-Receipt $d.FullName $rr @('plan.json','plan-receipt.json','cycle.json','report.md')){
                $prior=Get-Content -LiteralPath $priorPath -Raw | ConvertFrom-Json
                if($prior.schema -eq 'nullify.suarlsoc.cycle.v2'){break};$prior=$null
            }
        }
    }catch{$prior=$null}
}
$before=Read-HostSnapshot
Add-Step 'DISCOVER' 'observed' @{os=$before.os;build=$before.build;inventory_available=($null -ne $before.build)}
Add-Step 'OBSERVE' 'observed' @{sensors=$before.sensors;channels=$before.channels;probe_errors=$before.probe_errors}
$checks=@(Get-Checks $before)
Add-Step 'INGEST' 'complete' @{check_count=$checks.Count;source='live local APIs'}
$advisory=@(Read-Catalog $catalog)
Add-Step 'RESEARCH' 'partial' @{basis='supplied policy reference; vendor policy applicability not independently validated';entries=$advisory.Count}
Add-Step 'CLASSIFY' 'complete' @($checks | Group-Object category | Select-Object Name,Count)
Add-Step 'CORRELATE' 'observed' @{prior_verified_cycle=($null -ne $prior);unknown=@($checks | Where-Object status -eq 'unknown').Count}
$plan=@(Get-Plan $checks)
Add-Step 'HYPOTHESIZE' 'planned' @($plan)
Add-Step 'MODEL' 'complete' @{required=@($checks | Where-Object required).Count;allowed_actions=$AllowedActions}
$fixtures=@(Invoke-ModelTests)
$fixturePass=@($fixtures | Where-Object {-not $_.passed}).Count -eq 0
Add-Step 'SIMULATE' $(if($fixturePass){'verified'}else{'failed'}) $fixtures
Add-Step 'EXPERIMENT' 'complete' @{scope='in-memory fixtures only';live_changes=0}
$baseline=Get-Summary $checks
Add-Step 'BENCHMARK' 'observed' $baseline
Add-Step 'ASSESS' $(if($baseline.compliant){'verified'}else{'review'}) $baseline
Add-Step 'PRIORITIZE' 'complete' @($checks | Where-Object status -ne 'pass' | Select-Object id,status,required)
Add-Step 'SPECIFY' 'complete' @{audit_only=(-not $Remediate);required='Defender AV, realtime, PUA and three effective firewall profiles';unknown_is_not_pass=$true}
Add-Step 'ARCHITECT' 'complete' @{scope='local Windows endpoint';network_targets=0;external_actions=0}
Add-Step 'DESIGN' 'complete' @{controls='explicit allowlist';approval='ShouldProcess';source_catalogue='read-only'}
Add-Step 'DEVELOP' 'skipped' 'No dynamic code generation; fixed versioned implementation.'
Add-Step 'BUILD' 'complete' @{planned_actions=$plan.Count;version=$Version}
Add-Step 'INTEGRATE' 'complete' @{source='native Windows cmdlets';third_party_agents='service observation only'}
Add-Step 'INSTRUMENT' 'observed' @{event_channels=$before.channels.Count;event_payloads_collected=0}
Add-Step 'TEST' $(if($fixturePass){'verified'}else{'failed'}) @{fixtures=$fixtures.Count;passed=@($fixtures | Where-Object passed).Count}
Add-Step 'ANALYZE' 'complete' @{fail=$baseline.fail;unknown=$baseline.unknown;advisory_differences=@($advisory | Where-Object status -eq 'different').Count}
Add-Step 'DIAGNOSE' 'review' 'Observed configuration deviations do not establish compromise or cause.'
Add-Step 'OPTIMIZE' 'complete' 'Avoid repeat writes; plan only fully observed mismatches.'
Add-Step 'REMEDIATE' 'planned' @{apply_stage=38;planned=$plan.Count}
$preDeploy=Read-HostSnapshot
$freshChecks=@(Get-Checks $preDeploy)
$freshPlan=@(Get-Plan $freshChecks)
Add-Step 'RETEST' 'observed' (Get-Summary $freshChecks)
$validPlan=(@($freshPlan | Where-Object {$_.action -notin $AllowedActions}).Count -eq 0)
Add-Step 'VERIFY' $(if($validPlan){'verified'}else{'failed'}) @{allowlisted=$validPlan}
$qualifiedPlan=$fixturePass -and $validPlan
Add-Step 'VALIDATE' $(if($qualifiedPlan){'verified'}else{'failed'}) @{fixture_pass=$fixturePass;plan_valid=$validPlan}
Add-Step 'AUDIT' 'complete' @{registry_writes=0;raw_event_payloads=0;catalogue_entries=$advisory.Count}
Add-Step 'REVIEW' 'review' 'ASR rule coverage, optional sensors, patch applicability and management policies require separate review.'
Add-Step 'QUALIFY' $(if($qualifiedPlan){'verified'}else{'failed'}) @{plan_qualified=$qualifiedPlan;endpoint_compliance=(Get-Summary $freshChecks).compliant}
Add-Step 'VERSION' 'complete' @{version=$Version;run_id=$runId}
$pendingDir=Join-Path $root ($runId+'.pending')
$cycleDir=Join-Path $root $runId
[void][IO.Directory]::CreateDirectory($pendingDir)
Add-Step 'DOCUMENT' 'complete' 'Structured plan and final human-readable report.'
Write-NewJson (Join-Path $pendingDir 'plan.json') ([ordered]@{schema='nullify.suarlsoc.plan.v2';run_id=$runId;version=$Version;before=$before;checks=$checks;fresh_checks=$freshChecks;advisory=$advisory;plan=$freshPlan;plan_qualified=$qualifiedPlan})
Add-Step 'PACKAGE' 'complete' @{file='plan.json';scope='pre-deployment evidence'}
$pr=New-Receipt $pendingDir @('plan.json')
Write-NewJson (Join-Path $pendingDir 'plan-receipt.json') $pr
Add-Step 'SIGN AND ATTEST' 'complete' @{kind='unsigned SHA-256 receipt';digital_signature=$false}
if(-not (Test-Receipt $pendingDir $pr @('plan.json'))){throw 'Predeployment checksum mismatch'}
[IO.Directory]::Move($pendingDir,$cycleDir)
Add-Step 'PUBLISH' 'complete' @{destination='local cycle directory';remote_publication=$false}
$planReceipt=Get-Content -LiteralPath (Join-Path $cycleDir 'plan-receipt.json') -Raw | ConvertFrom-Json
$delivery=Test-Receipt $cycleDir $planReceipt @('plan.json')
Add-Step 'DISTRIBUTE' $(if($delivery){'verified'}else{'failed'}) @{local_readback=$delivery;external_distribution=$false}
$results=@()
$admin=$false
try{$admin=(New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)}catch{}
$managementClear=($null -ne $preDeploy.domain_joined -and -not $preDeploy.domain_joined -and $null -ne $preDeploy.enrollment_indicators -and $preDeploy.enrollment_indicators -eq 0)
foreach($item in $freshPlan){
    $action=$item.action
    $status='deferred';$err=$null
    if($Remediate -and $qualifiedPlan -and $delivery -and $admin -and $managementClear){
        if($PSCmdlet.ShouldProcess('Local Windows protection',$action)){
            try{
                switch($action){
                    'EnableRealtimeProtection' { Set-MpPreference -DisableRealtimeMonitoring $false -ErrorAction Stop }
                    'EnablePUAProtection' { Set-MpPreference -PUAProtection Enabled -ErrorAction Stop }
                    'EnableAllFirewalls' { Set-NetFirewallProfile -Profile Domain,Private,Public -Enabled True -ErrorAction Stop }
                    default { throw 'Action outside allowlist' }
                }
                $status='requested'
            }catch{$status='failed';$err=$_.FullyQualifiedErrorId}
        }
    }
    $results+=@([pscustomobject]@{action=$action;checks=$item.checks;status=$status;error_id=$err})
}
Add-Step 'DEPLOY' $(if(@($results | Where-Object status -eq 'failed').Count){'failed'}elseif(@($results | Where-Object status -eq 'requested').Count){'complete'}else{'deferred'}) @{remediate=[bool]$Remediate;admin=$admin;management_indicators_clear=$managementClear;actions=$results}
$after=Read-HostSnapshot
$finalChecks=@(Get-Checks $after)
foreach($item in $results){
    if($item.status -eq 'requested'){
        $matched=@($finalChecks | Where-Object {$_.id -in $item.checks})
        $item.status=if($matched.Count -eq @($item.checks).Count -and @($matched | Where-Object status -ne 'pass').Count -eq 0){'verified'}else{'unverified'}
    }
}
$planReadback=Test-Receipt $cycleDir $planReceipt @('plan.json')
$actionErrors=@($results | Where-Object {$_.status -in @('failed','unverified')}).Count
Add-Step 'VERIFY DELIVERY' $(if($planReadback -and $actionErrors -eq 0){'verified'}else{'failed'}) @{plan_hashes=$planReadback;actions=$results;unverified_or_failed=$actionErrors}
Add-Step 'MONITOR' 'observed' @{sensors=$after.sensors;channels=$after.channels;scheduler_created=$false}
$final=Get-Summary $finalChecks
Add-Step 'MEASURE' 'observed' @{before=$baseline;after=$final}
$drift=@(foreach($now in $finalChecks){
    if($null -ne $prior -and $prior.PSObject.Properties['final_checks']){
        $old=@($prior.final_checks | Where-Object id -eq $now.id)
        if($old.Count -eq 1 -and $old[0].status -ne $now.status){[pscustomobject]@{id=$now.id;previous=$old[0].status;current=$now.status}}
    }
})
Add-Step 'DETECT' 'observed' @{previous_verified_cycle=($null -ne $prior);transitions=$drift}
Add-Step 'DIAGNOSE' 'review' @{cause='not established';remaining_mismatches=@($finalChecks | Where-Object status -ne 'pass' | Select-Object id,status)}
Add-Step 'RECOVER' $(if($actionErrors){'review'}else{'complete'}) 'No automatic retry or additional writes. Review failed or unverified actions.'
Add-Step 'LEARN' 'complete' @{observed_changes=$drift.Count;verified_actions=@($results | Where-Object status -eq 'verified').Count}
Add-Step 'RETAIN' 'complete' @{retention='unique cycle directories; no overwrite or automatic deletion'}
Add-Step 'RECONCILE' 'complete' @{prior_source='checksum-verified local evidence only';final_status=$final}
Add-Step 'IMPROVE' 'review' @{remaining=@($finalChecks | Where-Object status -ne 'pass' | Select-Object id,status)}
Add-Step 'REDISCOVER' 'planned' 'Fresh native observation required on next invocation.'
Add-Step 'REPEAT' 'deferred' 'Operator initiates another cycle; no automatic privileged task installed.'
if($Steps.Count -ne 50){throw 'Incomplete stage record'}
$record=[ordered]@{
    schema='nullify.suarlsoc.cycle.v2';version=$Version;run_id=$runId;author='Adam Joseph Rivers'
    completed_utc=[DateTime]::UtcNow.ToString('o');mode=if($Remediate){'remediation-requested'}else{'audit'}
    plan_qualified=$qualifiedPlan;endpoint_checks_compliant=$final.compliant
    before=$baseline;after=$final;final_checks=$finalChecks;final_observations=$after
    actions=$results;drift=$drift;stages=@($Steps.ToArray())
}
Write-NewJson (Join-Path $cycleDir 'cycle.json') $record
$lines=@('# NULLIFY SUARL SOC - cycle report','Run: '+$runId,'Version: '+$Version,'Required check scope only; not proof of an uncompromised host.',
    "Pass: $($final.pass) / $($final.required); Fail: $($final.fail); Unknown: $($final.unknown)",
    "Plan qualified: $qualifiedPlan; Required checks compliant: $($final.compliant)",
    '## Final checks')
$lines+=@(foreach($c in $finalChecks){'- '+$c.id+': '+$c.status})
$lines+=@('## Actions')
$lines+=@(foreach($a in $results){'- '+$a.action+': '+$a.status})
$lines+=@('## Complete SUARL stage record')
$lines+=@(foreach($s in $Steps){'- '+$s.number+' '+$s.stage+': '+$s.status})
Write-NewText (Join-Path $cycleDir 'report.md') ($lines -join [Environment]::NewLine)
$names=@('plan.json','plan-receipt.json','cycle.json','report.md')
$receipt=New-Receipt $cycleDir $names
Write-NewJson (Join-Path $cycleDir 'final-receipt.json') $receipt
$verifiedReceipt=Get-Content -LiteralPath (Join-Path $cycleDir 'final-receipt.json') -Raw | ConvertFrom-Json
if(-not (Test-Receipt $cycleDir $verifiedReceipt $names)){throw 'Final evidence readback failed'}
Write-Host "50-stage cycle recorded: $cycleDir"
Write-Host "Required checks: $($final.pass) passed, $($final.fail) failed, $($final.unknown) unknown."
Write-Host "Local evidence checksum readback: verified."
