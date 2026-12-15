# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
[CmdletBinding(DefaultParameterSetName='Replay')]
param(
 [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_.:-]{1,80}$')][string]$Asset,
 [Parameter(Mandatory,ParameterSetName='Replay')][string]$Replay
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
[Console]::Error.WriteLine('Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY')
function UtcMinute { [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm'Z'", [Globalization.CultureInfo]::InvariantCulture) }
function BooleanOrNull($Value) {
 if ($null -eq $Value) { return $null }
 if ($Value -is [bool]) { return $Value }
 if ([string]$Value -ceq 'True') { return $true }
 if ([string]$Value -ceq 'False') { return $false }
 if ([string]$Value -ceq 'NotConfigured') { return $null }
 throw 'Unrecognized boolean value.'
}
function SelectDefender($Status,$Preferences) {
 [ordered]@{AMServiceEnabled=BooleanOrNull $Status.AMServiceEnabled;AntivirusEnabled=BooleanOrNull $Status.AntivirusEnabled;RealTimeProtectionEnabled=BooleanOrNull $Status.RealTimeProtectionEnabled;DisableRealtimeMonitoring=BooleanOrNull $Preferences.DisableRealtimeMonitoring}
}
function SelectFirewall($Rows) {
 foreach ($row in $Rows) {
  $name=[string]$row.Name; $action=[string]$row.DefaultInboundAction
  if ($name -cnotin @('Domain','Private','Public')) {throw 'Unknown firewall profile.'}
  if ($action -cnotin @('Allow','Block','NotConfigured')) {throw 'Unknown firewall default.'}
  [ordered]@{Name=$name;Enabled=BooleanOrNull $row.Enabled;DefaultInboundAction=$action;PolicyStore='ActiveStore'}
 }
}
 # Replay preserves declared capture metadata and never regenerates dates or promotes policy provenance.
 $file=Get-Item -LiteralPath $Replay
 if ($file.PSIsContainer -or $file.Length -gt 1048576) {throw 'Invalid replay file.'}
 $inputRecord=Get-Content -LiteralPath $Replay -Raw | ConvertFrom-Json
 if ($inputRecord.schema -cne 'endpoint.windows-replay/v1' -or $inputRecord.host -cne $Asset) {throw 'Replay schema or host mismatch.'}
 $capture=$inputRecord.capture;$recorded=$inputRecord.recorded
 if ($capture -cnotmatch '^[A-Za-z0-9_.:-]{1,80}$' -or $recorded -cnotmatch '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z$') {throw 'Invalid replay metadata.'}
 $defender=$null;$firewall=$null
 if ($null -ne $inputRecord.defender) {
  $defender=[ordered]@{host=$Asset;capture=$capture;recorded=$inputRecord.defender.recorded;data=(SelectDefender $inputRecord.defender.status $inputRecord.defender.preferences)}
 }
 if ($null -ne $inputRecord.firewall) {
  if ($inputRecord.firewall.policy_store -cne 'ActiveStore') {throw 'Replay must declare effective ActiveStore evidence.'}
  $firewall=[ordered]@{host=$Asset;capture=$capture;recorded=$inputRecord.firewall.recorded;data=@(SelectFirewall $inputRecord.firewall.profiles)}
 }
[ordered]@{schema='endpoint.capture/v1';host=$Asset;capture=$capture;recorded=$recorded;defender=$defender;firewall=$firewall} | ConvertTo-Json -Depth 8 -Compress
