# SynthicCellGuard virtual Windows/ADB contract tests
# Test doubles do not emulate actual OEM firmware.
$ErrorActionPreference='Stop'
$scriptFile=Join-Path $PSScriptRoot '..\SynthicCellGuard.ps1'
$base=Join-Path $env:TEMP ('cellguard-test-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $base | Out-Null
$oldLocal=$env:LOCALAPPDATA
$mock=Join-Path $base 'fake-adb.exe'
Add-Type -OutputAssembly $mock -OutputType ConsoleApplication -TypeDefinition @'
using System;
using System.IO;
public static class FakeAdb {
  public static int Main(string[] a) {
    string cmd=String.Join(" ",a);
    if(cmd=="version"){Console.WriteLine("Android Debug Bridge fixture");return 0;}
    if(!cmd.StartsWith("-d ")){Console.Error.WriteLine("Unexpected transport");return 9;}
    if(cmd=="-d get-state"){
      if(Environment.GetEnvironmentVariable("CG_DEVICE")!="device"){Console.WriteLine("no authorized device");return 1;}
      Console.WriteLine("device");return 0;
    }
    string file=Environment.GetEnvironmentVariable("CG_STATE");
    if(cmd=="-d shell settings get global adb_wifi_enabled"){Console.WriteLine(File.ReadAllText(file));return 0;}
    if(cmd=="-d shell settings put global adb_wifi_enabled 0"){
      if(Environment.GetEnvironmentVariable("CG_WRITE")=="deny"){Console.WriteLine("permission denied");return 1;}
      if(Environment.GetEnvironmentVariable("CG_WRITE")!="ignore")File.WriteAllText(file,"0");
      return 0;
    }
    if(cmd=="-d shell getprop ro.product.manufacturer"){Console.WriteLine(Environment.GetEnvironmentVariable("CG_MAKER"));return 0;}
    if(cmd=="-d shell getprop ro.build.version.release"){Console.WriteLine(Environment.GetEnvironmentVariable("CG_VERSION"));return 0;}
    if(cmd=="-d shell getenforce"){Console.WriteLine("Enforcing");return 0;}
    if(cmd.StartsWith("-d shell getprop ")){Console.WriteLine("fixture-value");return 0;}
    if(cmd.StartsWith("-d shell settings get ") || cmd=="-d shell dpm list-owners" || cmd=="-d shell pm list packages -3"){Console.WriteLine("null");return 0;}
    Console.Error.WriteLine("Unexpected command: "+cmd);return 9;
  }
}
'@
function Assert($condition,[string]$message){if(!$condition){throw $message}}
$rows=New-Object 'System.Collections.Generic.List[object]'
try {
 foreach($maker in @('Google','Samsung','Motorola','Xiaomi','OnePlus','Oppo','Vivo','Nokia')){
  foreach($ver in @('12','13','14','15','16','17')){
   foreach($case in @('apply','audit','already-off','denied','ignored','unavailable','no-device')){
    $dir=Join-Path $base ([Guid]::NewGuid().ToString('N'))
    $env:LOCALAPPDATA=$dir
    $bin=Join-Path $dir 'Synthicsoft\SynthicCellGuard\platform-tools'
    New-Item -ItemType Directory -Path $bin -Force | Out-Null
    Copy-Item $mock (Join-Path $bin 'adb.exe')
    $env:CG_STATE=Join-Path $dir 'wireless.txt'
    $env:CG_MAKER=$maker; $env:CG_VERSION=$ver
    $env:CG_DEVICE='device'; $env:CG_WRITE='normal'
    $initial='1'; $expected='0'; $code=0
    $argv=@('-NoProfile','-File',$scriptFile)
    switch($case){
      'audit' {$argv+= '-AuditOnly';$expected='1'}
      'already-off' {$initial='0'}
      'denied' {$env:CG_WRITE='deny';$expected='1';$code=2}
      'ignored' {$env:CG_WRITE='ignore';$expected='1';$code=2}
      'unavailable' {$initial='null';$expected='null'}
      'no-device' {$env:CG_DEVICE='missing';$argv+= '-AuditOnly';$expected='1';$code=1}
    }
    [IO.File]::WriteAllText($env:CG_STATE,$initial)
    $child=Join-Path $PSHOME 'powershell.exe'
    & $child @argv | Out-Null
    $actual=$LASTEXITCODE
    Assert ($actual -eq $code) "$maker Android $ver $case exit=$actual expected=$code"
    Assert (([IO.File]::ReadAllText($env:CG_STATE)) -eq $expected) "$maker Android $ver $case state"
    $reports=@(Get-ChildItem (Join-Path $dir 'Synthicsoft\SynthicCellGuard') -Recurse -Filter report.json)
    Assert ($reports.Count -eq 1) "Expected one report"
    $content=Get-Content -Raw $reports[0].FullName | ConvertFrom-Json
    if($case -ne 'no-device'){
      Assert (@($content|Where-Object {$_.Control -eq 'ro.product.manufacturer' -and $_.Detail -eq $maker}).Count -eq 1) 'Manufacturer mismatch'
      Assert (@($content|Where-Object {$_.Control -eq 'ro.build.version.release' -and $_.Detail -eq $ver}).Count -eq 1) 'Version mismatch'
    }
    $rows.Add([pscustomobject]@{Maker=$maker;Android=$ver;Case=$case;Result='PASS'})
   }
  }
 }
 $rows|Export-Csv (Join-Path $PSScriptRoot 'virtual-results.csv') -NoTypeInformation
 Write-Host "PASS: $($rows.Count) simulated Windows/ADB scenarios"
} finally {
 $env:LOCALAPPDATA=$oldLocal
 Remove-Item -LiteralPath $base -Recurse -Force
}
