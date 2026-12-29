# SynthicCellGuard v0.1.1-rc1 | Synthicsoft Labs LLC
# Adam Joseph Rivers, CEO & Founder
# Windows PowerShell 5.1; owner-authorized Android over USB.
# Default applies the wireless ADB setting only. -AuditOnly leaves device settings unchanged.
[CmdletBinding()]
param([switch]$AuditOnly)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'Synthicsoft\SynthicCellGuard'
$run = Join-Path $root ((Get-Date -Format yyyyMMdd-HHmmss) + '-' + [Guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $run -Force | Out-Null
$report = New-Object 'System.Collections.Generic.List[object]'
function Add-Record($Control,$Status,$Detail) {
    $report.Add([pscustomobject]@{Time=(Get-Date).ToString('o');Control=$Control;Status=$Status;Detail=$Detail})
}
function Invoke-Usb([string[]]$Command) {
    $value = (& $script:adb -d @Command 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw $value }
    return $value
}
$exitCode = 0
try {
    $adb = Join-Path $root 'platform-tools\adb.exe'
    if (!(Test-Path -LiteralPath $adb)) {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $zip = Join-Path $run 'platform-tools.zip'
        Invoke-WebRequest -UseBasicParsing -TimeoutSec 120 -Uri 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile $zip
        $stage = Join-Path $run 'stage'
        Expand-Archive -LiteralPath $zip -DestinationPath $stage
        $candidate = Join-Path $stage 'platform-tools\adb.exe'
        if (!(Test-Path -LiteralPath $candidate)) { throw 'ADB archive has no executable' }
        $destination = Join-Path $root 'platform-tools'
        if (Test-Path -LiteralPath $destination) { throw 'Existing incomplete platform-tools directory; preserved without overwrite' }
        Move-Item -LiteralPath (Join-Path $stage 'platform-tools') -Destination $destination
        Add-Record 'Platform tools' 'Downloaded' ((Get-FileHash $zip -Algorithm SHA256).Hash)
    }
    $version = (& $adb version 2>&1 | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw 'ADB executable check failed' }
    Add-Record 'ADB' 'OK' $version
    Get-CimInstance Win32_PnPEntity -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match 'Android|ADB|Samsung' } |
        Select-Object Name,Status,ConfigManagerErrorCode |
        Export-Csv (Join-Path $run 'usb-drivers.csv') -NoTypeInformation
    try { $usb = Invoke-Usb @('get-state') } catch { $usb = 'not-ready' }
    if ($usb -ne 'device') {
        $principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
        if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) -and !$AuditOnly) {
            & pnputil.exe /scan-devices | Out-File (Join-Path $run 'pnp-scan.txt')
            Start-Sleep -Seconds 3
        }
        try { $usb = Invoke-Usb @('get-state') } catch { $usb = 'not-ready' }
    }
    if ($usb -ne 'device') {
        Add-Record 'OEM USB driver' 'Required if missing' 'https://developer.android.com/studio/run/oem-usb'
        Add-Record 'Samsung USB driver' 'Official source' 'https://developer.samsung.com/android-usb-driver'
        throw 'Exactly one authorized USB transport required.'
    }
    Add-Record 'USB' 'OK' 'One authorized USB transport'
    foreach ($p in @('ro.product.manufacturer','ro.product.model','ro.build.version.release','ro.build.version.security_patch','ro.vendor.build.security_patch','gsm.version.baseband','ro.boot.verifiedbootstate','ro.boot.flash.locked','ro.boot.vbmeta.device_state','ro.debuggable')) {
        try {
            $v = Invoke-Usb @('shell','getprop',$p)
            if ($v) { Add-Record $p 'Observed' $v }
            else { Add-Record $p 'Unavailable' 'Not exposed by firmware' }
        } catch { Add-Record $p 'Unavailable' $_.Exception.Message }
    }
    $checks = @(
        @{Name='SELinux';Args=@('shell','getenforce')},
        @{Name='Third-party packages';Args=@('shell','pm','list','packages','-3')},
        @{Name='Device policy owners';Args=@('shell','dpm','list-owners')},
        @{Name='Accessibility services';Args=@('shell','settings','get','secure','enabled_accessibility_services')},
        @{Name='Notification listeners';Args=@('shell','settings','get','secure','enabled_notification_listeners')},
        @{Name='Private DNS';Args=@('shell','settings','get','global','private_dns_mode')},
        @{Name='Always-on VPN';Args=@('shell','settings','get','secure','always_on_vpn_app')},
        @{Name='Global proxy';Args=@('shell','settings','get','global','http_proxy')}
    )
    foreach ($c in $checks) {
        try { Add-Record $c.Name 'Observed' (Invoke-Usb $c.Args) }
        catch { Add-Record $c.Name 'Unavailable' $_.Exception.Message }
    }
    try {
        $before = Invoke-Usb @('shell','settings','get','global','adb_wifi_enabled')
        if ($before -eq '1' -and !$AuditOnly) {
            Invoke-Usb @('shell','settings','put','global','adb_wifi_enabled','0') | Out-Null
            $after = Invoke-Usb @('shell','settings','get','global','adb_wifi_enabled')
            if ($after -eq '0') { Add-Record 'Wireless ADB' 'Setting readback verified' '1 -> 0; USB retained' }
            else { Add-Record 'Wireless ADB' 'Not verified' $after; $exitCode = 2 }
        } elseif ($before -eq '0') {
            Add-Record 'Wireless ADB' 'Already disabled' 'Setting readback reports 0'
        } elseif ($before -eq '1') {
            Add-Record 'Wireless ADB' 'Audit finding' 'Enabled'
        } else { Add-Record 'Wireless ADB' 'Unavailable' $before }
    } catch { Add-Record 'Wireless ADB' 'Not verified' $_.Exception.Message; $exitCode = 2 }
    Add-Record 'Baseband / 5Ghoul' 'OEM-dependent' 'Compare modem/build with OEM security bulletin; signed firmware updates required.'
    Add-Record 'Network and management policy' 'Platform-dependent' 'Use supported security configuration; preserve legitimate management.'
    Add-Record 'App protection' 'Platform-dependent' 'Play Protect, signed updates, privilege review.'
    Add-Record 'Final USB state' 'Observed' (Invoke-Usb @('get-state'))
} catch {
    Add-Record 'Execution' 'Incomplete' $_.Exception.Message
    $exitCode = 1
} finally {
    $report | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $run 'report.json') -Encoding UTF8
    $report | Export-Csv (Join-Path $run 'report.csv') -NoTypeInformation
    $report | Format-Table Control,Status,Detail -Wrap
    Write-Host "Reports: $run"
}
exit $exitCode
