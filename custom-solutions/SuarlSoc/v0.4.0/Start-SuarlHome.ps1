<#
.SYNOPSIS
    NULLIFY SUARL Home Defense - local continuous endpoint monitoring.
.DESCRIPTION
    Original project architect: Adam Joseph Rivers, Synthicsoft Labs LLC.
    Windows PowerShell 5.1. Runs while Windows is awake and the monitor is running.
    No remote listeners, cloud accounts, packet injection, scans or external actions.
    -OpenDashboard opens the local dashboard. -Once runs one observation cycle.
    -AutoProtect optionally restores three basic Windows protection settings on
    explicitly authorized, locally managed endpoints. No arbitrary rule actions.
    -InstallAtLogon registers a visible, non-elevated task for the current user.
#>
#Requires -Version 5.1
[CmdletBinding()]
param(
    [switch]$Once,
    [switch]$OpenDashboard,
    [switch]$SelfTest,
    [switch]$AutoProtect,
    [switch]$InstallAtLogon,
    [switch]$RemoveLogonTask,
    [ValidateRange(15,300)][int]$IntervalSeconds=30,
    [string]$EvePath='',
    [string]$PortfolioPython='',
    [string]$PortfolioEvidence='',
    [string]$DataRoot=(Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'NULLIFY\SuarlHome')
)
Set-StrictMode -Version 2
$ErrorActionPreference='Stop'
$Version='0.4.0'
$TaskName='NULLIFY-SUARL-Home-Monitor'
$Channels=@(
    @{source='Defender';log='Microsoft-Windows-Windows Defender/Operational';ids=@(1116,1117,5001,5007,1121,1126);provider='Microsoft-Windows-Windows Defender'},
    @{source='Security';log='Security';ids=@(1102,4625,5152,5157);provider='Microsoft-Windows-Security-Auditing'},
    @{source='System';log='System';ids=@(7045);provider='Service Control Manager'}
)
function UtcNow { [DateTimeOffset]::UtcNow }
function Prop($obj,[string]$name){
    if($null -ne $obj -and $null -ne $obj.PSObject.Properties[$name]){return $obj.PSObject.Properties[$name].Value}
    return $null
}
function HashText([string]$s){
    $h=[Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($h.ComputeHash([Text.Encoding]::UTF8.GetBytes($s)))).Replace('-','').ToLowerInvariant() }
    finally {$h.Dispose()}
}
function EventRecord([string]$source,[int]$id,[DateTimeOffset]$when,[string]$record,[string]$detail){
    [pscustomobject]@{source=$source;id=$id;utc=$when.ToUniversalTime().ToString('o');record=$record;detail=$detail;key=(HashText ($source+'|'+$id+'|'+$record+'|'+$when.ToUniversalTime().ToString('o')))}
}
function Read-Rules {
    $doc=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'rules.json') -Raw | ConvertFrom-Json
    if($doc.schema -ne 'nullify.suarlhome.rules.v1' -or @($doc.rules).Count -gt 100){throw 'Unsupported rule catalogue'}
    $known=@('Defender','Security','System','Suricata')
    $ids=@()
    foreach($r in $doc.rules){
        if($r.id -notmatch '^[A-Z0-9-]{1,32}$' -or $r.id -in $ids -or $r.severity -notin @('info','review','high') -or [int]$r.window -lt 1 -or [int]$r.window -gt 900 -or [int]$r.threshold -lt 1 -or [int]$r.threshold -gt 100 -or @($r.match).Count -lt 1 -or @($r.match).Count -gt 4){throw 'Invalid rule'}
        foreach($m in $r.match){
            if($m.source -notin $known -or @($m.ids).Count -lt 1 -or @($m.ids).Count -gt 30){throw 'Invalid rule group'}
            foreach($id in $m.ids){if([int]$id -lt 1 -or [int]$id -gt 65535){throw 'Invalid event id'}}
        }
        $ids+=@($r.id)
    }
    return @($doc.rules)
}
function Find-Alerts($Events,$Rules,[DateTimeOffset]$Now){
    foreach($r in $Rules){
        $since=$Now.AddSeconds(-[int]$r.window)
        $groups=@();$valid=$true
        foreach($m in $r.match){
            $matches=@($Events | Where-Object {
                $_.source -eq $m.source -and [int]$_.id -in @($m.ids) -and [DateTimeOffset]$_.utc -ge $since -and [DateTimeOffset]$_.utc -le $Now
            } | Sort-Object key -Unique)
            if($matches.Count -lt [int]$r.threshold){$valid=$false;break}
            $groups+=@($matches)
        }
        if($valid){
            $evidence=@($groups | Sort-Object utc -Descending | Select-Object -First 30)
            $keys=@($groups | ForEach-Object {$_.key} | Sort-Object -Unique)
            $bucket=[math]::Floor($Now.ToUnixTimeSeconds()/[int]$r.window)
            [pscustomobject]@{key=(HashText ($r.id+'|'+$bucket));rule=$r.id;title=[string]$r.title;severity=$r.severity;utc=$Now.ToString('o');count=$keys.Count;playbook=[string]$r.playbook;evidence=@($evidence | Select-Object source,id,utc,record,key)}
        }
    }
}
function Test-Model {
    $now=[DateTimeOffset]::Parse('2026-01-01T00:10:00Z')
    $r=@(Read-Rules)
    $d=EventRecord 'Defender' 1116 $now.AddSeconds(-10) '1' ''
    $n=EventRecord 'Suricata' 1 $now.AddSeconds(-9) '2' ''
    $old=EventRecord 'Defender' 1116 $now.AddMinutes(-20) '3' ''
    $auth=@(1..5 | ForEach-Object {EventRecord 'Security' 4625 $now.AddSeconds(-$_) ([string]$_) ''})
    $tests=@(
        @{name='empty has no alert';ok=(@(Find-Alerts @() $r $now).Count -eq 0)}
        @{name='defender signal';ok=(@(Find-Alerts @($d) $r $now | Where-Object rule -eq 'DEF-001').Count -eq 1)}
        @{name='expired signal excluded';ok=(@(Find-Alerts @($old) $r $now).Count -eq 0)}
        @{name='cross-source requires both';ok=(@(Find-Alerts @($d) $r $now | Where-Object rule -eq 'XDR-001').Count -eq 0)}
        @{name='cross-source match';ok=(@(Find-Alerts @($d,$n) $r $now | Where-Object rule -eq 'XDR-001').Count -eq 1)}
        @{name='four failures below threshold';ok=(@(Find-Alerts @($auth | Select-Object -First 4) $r $now | Where-Object rule -eq 'AUTH-001').Count -eq 0)}
        @{name='five failures trigger';ok=(@(Find-Alerts $auth $r $now | Where-Object rule -eq 'AUTH-001').Count -eq 1)}
        @{name='duplicate records do not inflate count';ok=(@(Find-Alerts @($auth[0],$auth[0],$auth[0],$auth[0],$auth[0]) $r $now | Where-Object rule -eq 'AUTH-001').Count -eq 0)}
        @{name='dashboard escapes markup';ok=((ConvertTo-SuarlHtmlText '<script>') -eq '&lt;script&gt;')}
    )
    $tests | ForEach-Object {Write-Host ('{0}: {1}' -f $_.name,$_.ok)}
    if(@($tests | Where-Object {-not $_.ok}).Count){throw 'Model self-test failed'}
}
function Read-Channel($cfg,[DateTimeOffset]$since,[DateTimeOffset]$now){
    $status='available';$detail='';$out=@()
    try{
        $meta=Get-WinEvent -ListLog $cfg.log -ErrorAction Stop
        if(-not $meta.IsEnabled){return [pscustomobject]@{source=$cfg.source;status='disabled';detail='Windows log disabled';events=@()}}
        try{
            $rows=@(Get-WinEvent -FilterHashtable @{LogName=$cfg.log;Id=$cfg.ids;StartTime=$since.LocalDateTime;EndTime=$now.LocalDateTime} -MaxEvents 501 -ErrorAction Stop)
        }catch{
            if($_.FullyQualifiedErrorId -like '*NoMatchingEventsFound*'){$rows=@()}
            else{throw}
        }
        if($rows.Count -gt 500){$status='partial';$detail='Event cap exceeded: oldest records in window omitted';$rows=@($rows | Select-Object -First 500)}
        foreach($row in $rows){
            $provider=[string]$row.ProviderName
            $providerValid=($provider -eq $cfg.provider)
            if($cfg.source -eq 'Security' -and $row.Id -eq 1102){$providerValid=($provider -in @('Microsoft-Windows-Eventlog','Microsoft-Windows-Security-Auditing'))}
            if($providerValid -and $null -ne $row.TimeCreated){
                $out+=@(EventRecord $cfg.source $row.Id ([DateTimeOffset]$row.TimeCreated) ([string]$row.RecordId) '')
            }
        }
    }catch{$status='unavailable';$detail=$_.FullyQualifiedErrorId}
    [pscustomobject]@{source=$cfg.source;status=$status;detail=$detail;events=$out}
}
function Read-Eve([string]$Path,[DateTimeOffset]$since,[DateTimeOffset]$now){
    if(-not $Path){return [pscustomobject]@{source='Suricata';status='not-configured';detail='Optional existing EVE JSON alert file';events=@()}}
    $stream=$null;$out=@();$status='available';$detail=''
    try{
        $stream=[IO.File]::Open($Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::ReadWrite)
        $length=$stream.Length;$start=[Math]::Max([long]0,$length-524288)
        [void]$stream.Seek($start,[IO.SeekOrigin]::Begin)
        $buffer=New-Object byte[] ([int]($length-$start))
        $read=0
        while($read -lt $buffer.Length){$n=$stream.Read($buffer,$read,$buffer.Length-$read);if($n -eq 0){break};$read+=$n}
        $raw=[Text.Encoding]::UTF8.GetString($buffer,0,$read)
        $lines=@($raw -split "\r?\n")
        if($start -gt 0){$status='partial';$detail='Bounded 512 KiB tail; older records may be omitted';$lines=@($lines | Select-Object -Skip 1)}
        if($lines.Count -gt 0){$lines=@($lines | Select-Object -First ($lines.Count-1))}
        $bad=0
        foreach($line in $lines){
            if(-not $line -or $line.Length -gt 32768){continue}
            try{
                $v=$line | ConvertFrom-Json -ErrorAction Stop
                if((Prop $v 'event_type') -ne 'alert'){continue}
                $stamp=[DateTimeOffset]::Parse([string](Prop $v 'timestamp'),[Globalization.CultureInfo]::InvariantCulture)
                if($stamp -lt $since -or $stamp -gt $now){continue}
                $a=Prop $v 'alert'
                $sig=0
                if(-not [int]::TryParse([string](Prop $a 'signature_id'),[ref]$sig) -or $sig -lt 1){$bad++;continue}
                $sev=[string](Prop $a 'severity')
                if($sev -notmatch '^[0-9]{1,3}$'){$sev='unknown'}
                $out+=@(EventRecord 'Suricata' 1 $stamp (HashText $line) ('Signature '+$sig+'; sensor severity '+$sev))
            }catch{$bad++}
        }
        if($bad){$status='partial';$detail+='; malformed records: '+$bad}
        if($out.Count -gt 500){$status='partial';$detail+='; alert cap exceeded';$out=@($out | Sort-Object utc -Descending | Select-Object -First 500)}
    }catch{$status='unavailable';$detail=$_.FullyQualifiedErrorId}
    finally{if($null -ne $stream){$stream.Dispose()}}
    [pscustomobject]@{source='Suricata';status=$status;detail=$detail;events=$out}
}
function Probe([scriptblock]$Action){try{& $Action}catch{return $null}}
function Check([string]$id,[string]$label,$value){
    [pscustomobject]@{id=$id;label=$label;status=if($null -eq $value){'unknown'}elseif($value -eq $true){'on'}else{'off'}}
}
function Read-Protection {
    $d=Probe {Get-MpComputerStatus -ErrorAction Stop}
    $p=Probe {Get-MpPreference -ErrorAction Stop}
    $f=@(Probe {Get-NetFirewallProfile -PolicyStore ActiveStore -ErrorAction Stop})
    $v=Prop $p 'PUAProtection';$pua=$null
    if($null -ne $v){$pua=([string]$v -in @('1','Enabled'))}
    $checks=@(
        (Check 'av' 'Antivirus' (Prop $d 'AntivirusEnabled'))
        (Check 'rt' 'Real-time protection' (Prop $d 'RealTimeProtectionEnabled'))
        (Check 'pua' 'Potentially unwanted app protection' $pua)
        (Check 'tamper' 'Tamper protection' (Prop $d 'IsTamperProtected'))
    )
    foreach($name in @('Domain','Private','Public')){
        $q=@($f | Where-Object {$null -ne $_ -and $_.Name -eq $name})
        $enabled=$null
        if($q.Count -eq 1 -and [string](Prop $q[0] 'Enabled') -in @('True','False')){$enabled=([string]$q[0].Enabled -eq 'True')}
        $checks+=@(Check ('fw.'+$name) ($name+' firewall') $enabled)
    }
    $asrIds=@(Prop $p 'AttackSurfaceReductionRules_Ids' | Where-Object {$null -ne $_})
    $asrActions=@(Prop $p 'AttackSurfaceReductionRules_Actions' | Where-Object {$null -ne $_})
    $asr=if($null -ne $p -and $asrIds.Count -eq $asrActions.Count){@($asrActions | Where-Object {[string]$_ -in @('1','Enabled')}).Count}else{$null}
    $connections=Probe { @(Get-NetTCPConnection -ErrorAction Stop | Group-Object State | Select-Object Name,Count) }
    $sensors=@(foreach($name in @('Sysmon','Sysmon64','WazuhSvc','Velociraptor')){
        $s=Probe {Get-Service -Name $name -ErrorAction Stop}
        [pscustomobject]@{name=$name;status=if($null -eq $s){'not-observed'}else{[string]$s.Status}}
    })
    [pscustomobject]@{checks=$checks;signature_age_days=(Prop $d 'AntivirusSignatureAge');asr_block_rules=$asr;connections=@($connections | Where-Object {$null -ne $_});network_inventory_available=($null -ne $connections);sensors=$sensors}
}
function Can-Repair {
    try{
        $principal=New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
        if(-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){return $false}
        $cs=Get-CimInstance Win32_ComputerSystem -ErrorAction Stop
        if($null -eq $cs.PartOfDomain -or $cs.PartOfDomain){return $false}
        $k='HKLM:\SOFTWARE\Microsoft\Enrollments'
        if(Test-Path -LiteralPath $k -ErrorAction Stop){
            foreach($entry in Get-ChildItem -LiteralPath $k -ErrorAction Stop){
                $e=Get-ItemProperty -LiteralPath $entry.PSPath -ErrorAction Stop
                if((Prop $e 'ProviderID') -or (Prop $e 'EnrollmentState')){return $false}
            }
        }
        return $true
    }catch{return $false}
}
function Get-Repairs($checks,[DateTimeOffset]$now,$history){
    $map=@(@{name='EnableRealtimeProtection';ids=@('rt')},@{name='EnablePUAProtection';ids=@('pua')},@{name='EnableAllFirewalls';ids=@('fw.Domain','fw.Private','fw.Public')})
    foreach($m in $map){
        $q=@($checks | Where-Object {$_.id -in $m.ids})
        if($q.Count -ne @($m.ids).Count -or @($q | Where-Object status -eq 'unknown').Count -or -not @($q | Where-Object status -eq 'off').Count){continue}
        $recent=@($history | Where-Object {$_.name -eq $m.name -and [DateTimeOffset]$_.utc -ge $now.AddHours(-1)})
        if($recent.Count){continue}
        [pscustomobject]@{name=$m.name;ids=$m.ids;utc=$now.ToString('o');status='deferred';error_id=''}
    }
}
function Write-Atomic([string]$Path,[string]$Text){
    $tmp=$Path+'.'+[guid]::NewGuid().ToString('N')+'.tmp'
    try{
        [IO.File]::WriteAllText($tmp,$Text,(New-Object Text.UTF8Encoding($false)))
        if([IO.File]::Exists($Path)){
            $backup=$Path+'.bak'
            if([IO.File]::Exists($backup)){[IO.File]::Delete($backup)}
            [IO.File]::Replace($tmp,$Path,$backup)
        }else{[IO.File]::Move($tmp,$Path)}
    }finally{if([IO.File]::Exists($tmp)){[IO.File]::Delete($tmp)}}
}
function Invoke-Portfolio([string]$StatePath,[string]$Root){
    $exe=$PortfolioPython
    if(-not $exe){
        try{
            $p=New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
            if($p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){return 'Not configured: specify a trusted Python 3.10+ executable'}
            $cmd=Get-Command python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1
            $exe=$cmd.Source
            if($exe -match '\\WindowsApps\\'){return 'Not configured: Python runtime unavailable'}
        }catch{return 'Not configured: Python 3.10+ unavailable'}
    }
    $child=$null
    try{
        if(-not [IO.Path]::IsPathRooted($exe) -or $exe.StartsWith('\\') -or -not [IO.File]::Exists($exe)){return 'Unavailable: invalid interpreter path'}
        $paths=@((Join-Path $PSScriptRoot 'portfolio.py'),$StatePath,$Root)
        if($PortfolioEvidence){$paths+=@([IO.Path]::GetFullPath($PortfolioEvidence))}
        foreach($path in $paths){if($path.Contains('"') -or $path.StartsWith('\\') -or $path.EndsWith('\')){return 'Unavailable: unsupported path'}}
        function Quote-Local([string]$s){return '"'+$s+'"'}
        $arguments='-I -B '+(Quote-Local $paths[0])+' --state '+(Quote-Local $paths[1])+' --output-dir '+(Quote-Local $paths[2])
        if($PortfolioEvidence){$arguments+=' --evidence-dir '+(Quote-Local $paths[3])}
        $info=New-Object Diagnostics.ProcessStartInfo
        $info.FileName=$exe
        $info.Arguments=$arguments
        $info.UseShellExecute=$false
        $info.CreateNoWindow=$true
        $child=[Diagnostics.Process]::Start($info)
        if(-not $child.WaitForExit(15000)){try{$child.Kill()}catch{};return 'Unavailable: evidence processing timed out'}
        if($child.ExitCode -ne 0){return 'Unavailable: evidence processing rejected input'}
        $report=Get-Content -LiteralPath (Join-Path $Root 'portfolio.json') -Raw | ConvertFrom-Json
        $current=Get-Content -LiteralPath $StatePath -Raw | ConvertFrom-Json
        if($report.schema -ne 'nullify.suarlhome.portfolio.v1' -or $report.monitor_utc -ne $current.utc){return 'Unavailable: report not bound to this cycle'}
        if(-not [IO.File]::Exists((Join-Path $Root 'portfolio.html'))){return 'Unavailable: report missing'}
        return 'Updated: integrated evidence report bound to current cycle'
    }catch{return 'Unavailable: integration error'}
    finally{if($null -ne $child){$child.Dispose()}}
}

function ConvertTo-SuarlHtmlText($x){if($null -eq $x){return 'Unknown'};return [Net.WebUtility]::HtmlEncode([string]$x)}
function TableRow($cells){return '<tr>'+((@($cells | ForEach-Object {'<td>'+(ConvertTo-SuarlHtmlText $_)+'</td>'})) -join '')+'</tr>'}
function Render-Dashboard($state,$rules,[string]$path){
    $p=$state.protection
    $checks=(@($p.checks | ForEach-Object {TableRow @($_.label,$_.status)}) -join '')
    $health=(@($state.sources | ForEach-Object {TableRow @($_.source,$_.status,$_.detail)}) -join '')
    $alerts=(@($state.alerts | Sort-Object utc -Descending | Select-Object -First 40 | ForEach-Object {
        '<article class="alert '+(ConvertTo-SuarlHtmlText $_.severity)+'"><h3>'+(ConvertTo-SuarlHtmlText $_.title)+'</h3><small>'+(ConvertTo-SuarlHtmlText $_.severity)+' | '+(ConvertTo-SuarlHtmlText $_.utc)+' | '+(ConvertTo-SuarlHtmlText $_.count)+' event(s)</small><p>'+(ConvertTo-SuarlHtmlText $_.playbook)+'</p></article>'
    }) -join '')
    if(-not $alerts){$alerts='<p>No matching alerts in retained evidence. This is not a guarantee of safety.</p>'}
    $events=(@($state.events | Sort-Object utc -Descending | Select-Object -First 300 | ForEach-Object {TableRow @($_.utc,$_.source,$_.id,$_.record,$_.detail)}) -join '')
    $rulesHtml=(@($rules | ForEach-Object {TableRow @($_.id,$_.title,$_.severity,$_.threshold,$_.window,$_.playbook)}) -join '')
    $actions=(@($state.actions | Sort-Object utc -Descending | Select-Object -First 30 | ForEach-Object {TableRow @($_.utc,$_.name,$_.status,$_.error_id)}) -join '')
    $network=(@($p.connections | ForEach-Object {TableRow @($_.Name,$_.Count)}) -join '')
    $agents=(@($p.sensors | ForEach-Object {TableRow @($_.name,$_.status)}) -join '')
    $on=@($p.checks | Where-Object status -eq 'on').Count
    $off=@($p.checks | Where-Object status -eq 'off').Count
    $unknown=@($p.checks | Where-Object status -eq 'unknown').Count
    $hi=@($state.alerts | Where-Object severity -eq 'high').Count
    $headline=if($off){'Protection settings need attention'}elseif($unknown){'Some protection settings could not be verified'}else{'Observed protection settings are enabled'}
    $template=@'
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>NULLIFY Home Defense</title>
<style>:root{color-scheme:dark;--bg:#0b1422;--panel:#152438;--line:#33475d;--muted:#aec0d1;--accent:#64d8d0}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:#edf4fa;font:15px/1.55 system-ui,sans-serif}main{max-width:1180px;margin:auto;padding:24px}header{border-bottom:1px solid var(--line);padding-bottom:18px}h1{font-size:28px;margin:0}h2{font-size:20px;margin:24px 0 10px}h3{font-size:16px;margin:0 0 4px}p{margin:8px 0}small,.muted{color:var(--muted)}nav{display:flex;gap:10px;margin:20px 0}button{background:var(--panel);color:#fff;padding:10px 18px;border:1px solid var(--line);border-radius:8px;cursor:pointer;font:inherit}button[aria-selected=true]{border-color:var(--accent);color:var(--accent)}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}.tile,article,section.panel{background:var(--panel);padding:16px;border:1px solid var(--line);border-radius:10px}.tile b{display:block;font-size:30px}.alert{margin:10px 0;border-left:4px solid #83a5be}.alert.high{border-left-color:#ff9c91}.alert.review{border-left-color:#ffcf85}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:9px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}th{color:var(--accent)}[hidden]{display:none!important}footer{margin-top:30px;color:var(--muted)}@media(max-width:600px){main{padding:12px}}</style></head><body><main>
<header><h1>NULLIFY <span style="color:var(--accent)">Home Defense</span></h1><p>SUARL SOC | Windows home endpoint monitor | Adam Joseph Rivers, Synthicsoft Labs LLC</p><small>Local evidence only. Last completed cycle: {{UTC}} | Version {{VERSION}} | {{MODE}}</small><p id="fresh" role="status">Checking dashboard freshness...</p></header>
<nav aria-label="Dashboard views"><button id="homeBtn" aria-selected="true" aria-controls="home">Home overview</button><button id="advBtn" aria-selected="false" aria-controls="advanced">Advanced SOC</button><button id="refreshBtn">Refresh</button></nav>
<section id="home"><h2>{{HEADLINE}}</h2><div class="grid"><div class="tile"><span>Protection on</span><b>{{ON}}</b></div><div class="tile"><span>Needs attention</span><b>{{OFF}}</b></div><div class="tile"><span>Unknown</span><b>{{UNKNOWN}}</b></div><div class="tile"><span>High-priority alerts retained</span><b>{{HIGH}}</b></div></div>
<h2>What is protecting this computer?</h2><section class="panel"><div class="scroll"><table><thead><tr><th>Protection</th><th>Observed state</th></tr></thead><tbody>{{CHECKS}}</tbody></table></div></section>
<h2>What should I look at?</h2>{{ALERTS}}
<h2>Integrated defensive evidence</h2><section class="panel"><p>{{PORTFOLIO}}</p><p><a style="color:#64d8d0" href="portfolio.html">Open portfolio evidence (check timestamp)</a></p></section><h2>Monitoring coverage</h2><section class="panel"><p>Unavailable logs, disabled auditing and missing optional sensors are coverage gaps, not a clean bill of health.</p><div class="scroll"><table><thead><tr><th>Source</th><th>State</th><th>Explanation</th></tr></thead><tbody>{{HEALTH}}</tbody></table></div></section></section>
<section id="advanced" hidden><h2>Integrated tool evidence</h2><section class="panel"><p>{{PORTFOLIO}}</p><p><a style="color:#64d8d0" href="portfolio.html">Open component findings</a></p></section><h2>Sensor and collection status</h2><section class="panel"><p>Retained events: {{EVENTCOUNT}} | Retained alerts: {{ALERTCOUNT}} | ASR block rules: {{ASR}} | Defender signature age in days: {{SIGAGE}}</p><p>Collection gap: {{GAP}} | Local TCP inventory: {{NETSTATE}}</p><div class="scroll"><table><thead><tr><th>Source</th><th>Status</th><th>Detail</th></tr></thead><tbody>{{HEALTH}}</tbody></table></div></section>
<h2>Detection rules and response playbooks</h2><div class="scroll"><table><thead><tr><th>ID</th><th>Rule</th><th>Priority</th><th>Threshold</th><th>Window (s)</th><th>Playbook</th></tr></thead><tbody>{{RULES}}</tbody></table></div>
<h2>Correlated and individual alerts</h2>{{ALERTS}}
<h2>Normalized event evidence (latest 300)</h2><div class="scroll"><table><thead><tr><th>UTC</th><th>Source</th><th>Event ID</th><th>Record reference</th><th>Detail</th></tr></thead><tbody>{{EVENTS}}</tbody></table></div>
<h2>Defensive action journal</h2><div class="scroll"><table><thead><tr><th>UTC</th><th>Action</th><th>Outcome</th><th>Error identifier</th></tr></thead><tbody>{{ACTIONS}}</tbody></table></div>
<h2>Local connection inventory</h2><div class="scroll"><table><thead><tr><th>TCP state</th><th>Count</th></tr></thead><tbody>{{NETWORK}}</tbody></table></div>
<h2>Optional local agent service observations</h2><div class="scroll"><table><thead><tr><th>Agent</th><th>State</th></tr></thead><tbody>{{AGENTS}}</tbody></table></div></section>
<footer>Monitoring only covers observed sources. Native Defender and Firewall enforce their own protections independently. The optional Suricata adapter reads an existing local sensor log; it does not install a packet sensor. No external data transmission.</footer>
</main><script>const h=document.getElementById('home'),a=document.getElementById('advanced'),hb=document.getElementById('homeBtn'),ab=document.getElementById('advBtn');function show(adv){h.hidden=adv;a.hidden=!adv;hb.setAttribute('aria-selected',String(!adv));ab.setAttribute('aria-selected',String(adv));location.hash=adv?'advanced':'home'}hb.onclick=()=>show(false);ab.onclick=()=>show(true);document.getElementById('refreshBtn').onclick=()=>location.reload();show(location.hash==='#advanced');const stamp=Date.parse('{{UTC}}');function fresh(){const age=Math.max(0,Math.floor((Date.now()-stamp)/1000));document.getElementById('fresh').textContent=Number.isFinite(age)?'Evidence age: '+age+' seconds'+(age>{{STALE}}?' - STALE: check that the monitor is running.':' - recent observation.'):'Freshness unknown'}fresh();setInterval(fresh,1000);setTimeout(()=>location.reload(),30000);</script></body></html>
'@
    $values=@{PORTFOLIO=(ConvertTo-SuarlHtmlText $state.portfolio);UTC=(ConvertTo-SuarlHtmlText $state.utc);VERSION=$Version;MODE=(ConvertTo-SuarlHtmlText $state.mode);HEADLINE=(ConvertTo-SuarlHtmlText $headline);ON=$on;OFF=$off;UNKNOWN=$unknown;HIGH=$hi;CHECKS=$checks;HEALTH=$health;ALERTS=$alerts;EVENTS=$events;RULES=$rulesHtml;ACTIONS=$actions;NETWORK=$network;AGENTS=$agents;EVENTCOUNT=@($state.events).Count;ALERTCOUNT=@($state.alerts).Count;ASR=(ConvertTo-SuarlHtmlText $p.asr_block_rules);SIGAGE=(ConvertTo-SuarlHtmlText $p.signature_age_days);GAP=(ConvertTo-SuarlHtmlText $state.gap);NETSTATE=(ConvertTo-SuarlHtmlText $p.network_inventory_available);STALE=([math]::Max(90,$IntervalSeconds*3))}
    $html=[regex]::Replace($template,'\{\{([A-Z]+)\}\}',[System.Text.RegularExpressions.MatchEvaluator]{param($m) [string]$values[$m.Groups[1].Value]})
    Write-Atomic $path $html
}
if($SelfTest){Test-Model;return}
if($env:OS -ne 'Windows_NT'){throw 'Windows is required'}
if($InstallAtLogon -and $RemoveLogonTask){throw 'Choose one task operation'}
if($InstallAtLogon -or $RemoveLogonTask){
    if($PortfolioPython -or $PortfolioEvidence -or $AutoProtect -or $Once -or $EvePath -or $PSBoundParameters.ContainsKey('DataRoot') -or $PSBoundParameters.ContainsKey('IntervalSeconds')){throw 'Logon task uses default local audit settings; use foreground mode for custom options'}
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent().Name
    $existing=Get-ScheduledTask -TaskName $TaskName -TaskPath '\' -ErrorAction SilentlyContinue
    if($RemoveLogonTask){
        if($existing -and $existing.Principal.UserId -in @($identity,[Security.Principal.WindowsIdentity]::GetCurrent().User.Value) -and @($existing.Actions).Count -eq 1 -and $existing.Actions[0].Arguments -like '*Start-SuarlHome.ps1*'){
            Stop-ScheduledTask -TaskName $TaskName -TaskPath '\' -ErrorAction SilentlyContinue
            Unregister-ScheduledTask -TaskName $TaskName -TaskPath '\' -Confirm:$false -ErrorAction Stop
            Write-Host 'Logon monitor removed. Local evidence retained.'
        }else{Write-Host 'No matching user monitor task removed.'}
        return
    }
    if($existing){throw 'Task name already exists. Review the existing task rather than overwrite it.'}
    $ps=Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe'
    $action=New-ScheduledTaskAction -Execute $ps -Argument ('-NoProfile -File "'+$PSCommandPath+'"')
    $trigger=New-ScheduledTaskTrigger -AtLogOn -User $identity
    $principal=New-ScheduledTaskPrincipal -UserId $identity -LogonType Interactive -RunLevel Limited
    $settings=New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -ErrorAction Stop | Out-Null
    Start-ScheduledTask -TaskName $TaskName -TaskPath '\' -ErrorAction Stop
    Write-Host ('Standard-user logon monitor registered; verify a fresh dashboard at '+(Join-Path $DataRoot 'dashboard.html'))
    return
}
$rules=@(Read-Rules)
$root=[IO.Path]::GetFullPath($DataRoot)
[void][IO.Directory]::CreateDirectory($root)
$lock=$null
try{
    $lock=[IO.File]::Open((Join-Path $root 'monitor.lock'),[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    $statePath=Join-Path $root 'state.json'
    $dash=Join-Path $root 'dashboard.html'
    $events=@();$alerts=@();$actions=@();$last=$null;$opened=$false;$startupGap=''
    if([IO.File]::Exists($statePath)){
        try{
            if((Get-Item -LiteralPath $statePath).Length -gt 8388608){throw 'State too large'}
            $prior=Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
            if($prior.schema -ne 'nullify.suarlhome.state.v1'){throw 'State schema mismatch'}
            $events=@($prior.events | Select-Object -First 3000)
            $alerts=@($prior.alerts | Select-Object -First 300)
            $actions=@($prior.actions | Select-Object -First 100)
            $last=[DateTimeOffset]::Parse($prior.utc)
        }catch{$events=@();$alerts=@();$actions=@();$last=$null;$startupGap='Previous state unreadable; continuity not established'}
    }
    do{
        $now=UtcNow
        $since=$now.AddMinutes(-5)
        $gap=$startupGap
        if($null -ne $last){
            if($last -gt $now){$gap+=' Clock moved backward; overlap reset'}
            elseif($last -lt $now.AddHours(-1)){$since=$now.AddHours(-1);$gap+=' Downtime exceeded one-hour backfill'}
            else{$since=$last.AddSeconds(-5)}
        }
        $sources=@(foreach($c in $Channels){Read-Channel $c $since $now})
        $sources+=@(Read-Eve $EvePath $since $now)
        $incoming=@($sources | ForEach-Object {$_.events})
        $events=@(@($events)+@($incoming) | Where-Object {[DateTimeOffset]$_.utc -ge $now.AddHours(-24) -and [DateTimeOffset]$_.utc -le $now} | Sort-Object key -Unique | Sort-Object utc -Descending | Select-Object -First 3000)
        $matches=@(Find-Alerts $events $rules $now)
        $alerts=@(@($alerts)+@($matches) | Where-Object {[DateTimeOffset]$_.utc -ge $now.AddDays(-7) -and [DateTimeOffset]$_.utc -le $now} | Sort-Object key -Unique | Sort-Object utc -Descending | Select-Object -First 300)
        $protection=Read-Protection
        if($AutoProtect -and (Can-Repair)){
            $repair=@(Get-Repairs $protection.checks $now $actions)
            foreach($a in $repair){
                try{
                    switch($a.name){
                        'EnableRealtimeProtection' {Set-MpPreference -DisableRealtimeMonitoring $false -ErrorAction Stop}
                        'EnablePUAProtection' {Set-MpPreference -PUAProtection Enabled -ErrorAction Stop}
                        'EnableAllFirewalls' {Set-NetFirewallProfile -Profile Domain,Private,Public -Enabled True -ErrorAction Stop}
                    }
                    $a.status='requested'
                }catch{$a.status='failed';$a.error_id=$_.FullyQualifiedErrorId}
                $actions+=@($a)
            }
            if($repair.Count){
                $protection=Read-Protection
                foreach($a in $repair){
                    if($a.status -eq 'requested'){
                        $observed=@($protection.checks | Where-Object {$_.id -in $a.ids})
                        $a.status=if($observed.Count -eq @($a.ids).Count -and -not @($observed | Where-Object status -ne 'on').Count){'verified'}else{'unverified'}
                    }
                }
            }
        }
        $actions=@($actions | Where-Object {[DateTimeOffset]$_.utc -ge $now.AddDays(-7) -and [DateTimeOffset]$_.utc -le $now} | Sort-Object utc -Descending | Select-Object -First 100)
        $state=[pscustomobject]@{schema='nullify.suarlhome.state.v1';utc=$now.ToString('o');version=$Version;mode=if($AutoProtect){'Opt-in repair requested; eligibility checked each cycle'}else{'Audit and alert'};gap=if($gap){$gap}else{'No time-window gap detected; source limits still apply'};portfolio='pending';sources=@($sources | Select-Object source,status,detail);events=$events;alerts=$alerts;actions=$actions;protection=$protection}
        Write-Atomic $statePath ($state | ConvertTo-Json -Depth 12)
        $state.portfolio=Invoke-Portfolio $statePath $root
        Write-Atomic $statePath ($state | ConvertTo-Json -Depth 12)
        Render-Dashboard $state $rules $dash
        if($OpenDashboard -and -not $opened){try{Start-Process -FilePath $dash -ErrorAction Stop;$opened=$true}catch{Write-Warning 'Open dashboard.html manually'}}
        Write-Host ('Cycle '+$now.ToString('o')+' | events '+$events.Count+' | alerts '+$alerts.Count+' | '+$dash)
        $last=$now;$startupGap=''
        if(-not $Once){Start-Sleep -Seconds $IntervalSeconds}
    }while(-not $Once)
}finally{if($null -ne $lock){$lock.Dispose()}}
