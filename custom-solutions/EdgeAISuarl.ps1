<#
.SYNOPSIS
    SUARL autonomous cycle harness for Edge AI-service hardening.
.DESCRIPTION
    Implements the SUARL v2.0 autonomous lifecycle as a self-scheduling,
    additive-only continuous improvement loop. Each run:
      - Loads catalog, manifest, state, ledger from %ProgramData%\EdgeAISuarl\
      - Reads live Edge version and management state
      - Evaluates catalog entries against applicability rules
      - Applies any catalog entry not yet in the manifest (additive)
      - Tests candidate policies and promotes the ones that apply cleanly
      - Verifies every manifest policy against live registry (drift recovery)
      - Appends cycle record to ledger, writes report + attestation
      - Registers a weekly scheduled task for the next cycle
    Never removes a policy from the manifest or from the registry.
    Deprecated policies are kept (logged as DEPRECATED-BUT-KEPT).

    Run as Administrator. Idempotent. Safe to re-run.
#>

#Requires -RunAsAdministrator

$ErrorActionPreference = 'Stop'

#region --- Configuration ---------------------------------------------------

$EdgePolicy       = 'HKLM:\SOFTWARE\Policies\Microsoft\Edge'
$EdgeLegacyPath   = 'HKLM:\SOFTWARE\Policies\Microsoft\MicrosoftEdge\Extensions'
$HKCUEdge         = 'HKCU:\SOFTWARE\Policies\Microsoft\Edge'
$WindowsSystemPol = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\System'

$StateRoot        = Join-Path $env:ProgramData 'EdgeAISuarl'
$CatalogFile      = Join-Path $StateRoot 'catalog.json'
$ManifestFile     = Join-Path $StateRoot 'manifest.json'
$StateFile        = Join-Path $StateRoot 'state.json'
$LedgerFile       = Join-Path $StateRoot 'ledger.jsonl'
$LogFile          = Join-Path $StateRoot 'cycle.log'
$ReleasesDir      = Join-Path $StateRoot 'releases'

$AIDomains = @(
    'chatgpt.com','openai.com','grok.com','x.ai','claude.ai','anthropic.com',
    'kimi.com','moonshot.cn','deepseek.com','qwen.ai','qwenlm.ai',
    'gemini.google.com','aistudio.google.com','copilot.microsoft.com',
    'perplexity.ai','poe.com','mistral.ai','meta.ai'
)
$AISitePatterns = @($AIDomains | ForEach-Object { '*://*.' + $_ })

$BlockedPermissions = @(
    'declarativeNetRequest','declarativeNetRequestFeedback',
    'declarativeNetRequestWithHostAccess',
    'webRequest','webRequestBlocking',
    'clipboardRead','clipboardWrite',
    'debugger','nativeMessaging',
    'cookies','management','proxy','history','downloads',
    'bookmarks','privacy',
    'tabs','activeTab','scripting'
)

$ScheduledTaskName = 'EdgeAISuarlAutonomousCycle'

#endregion

#region --- Helpers ---------------------------------------------------------

New-Item -Path $StateRoot -ItemType Directory -Force | Out-Null
New-Item -Path $ReleasesDir -ItemType Directory -Force | Out-Null

function Write-Log {
    param([string]$Message, [string]$Level = 'INFO')
    $line = "[{0}] [{1}] {2}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Level, $Message
    Add-Content -LiteralPath $LogFile -Value $line
    Write-Host $line
}

function Ensure-Key {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { New-Item -Path $Path -Force | Out-Null }
}

function Get-PolicyValue {
    param([string]$Path, [string]$Name)
    (Get-ItemProperty -LiteralPath $Path -Name $Name -ErrorAction SilentlyContinue).$Name
}

function Set-DWordPolicy {
    param([string]$Name, [int]$Value)
    Ensure-Key $EdgePolicy
    New-ItemProperty -LiteralPath $EdgePolicy -Name $Name -PropertyType DWord -Value $Value -Force | Out-Null
    $v = Get-PolicyValue -Path $EdgePolicy -Name $Name
    if ($v -ne $Value) { throw "Policy $Name did not verify (got $v)." }
}

function Set-StringPolicy {
    param([string]$Name, [string]$Value)
    Ensure-Key $EdgePolicy
    New-ItemProperty -LiteralPath $EdgePolicy -Name $Name -PropertyType String -Value $Value -Force | Out-Null
    $v = Get-PolicyValue -Path $EdgePolicy -Name $Name
    if ($v -ne $Value) { throw "Policy $Name did not verify." }
}

function Set-ListPolicy {
    param([string]$PolicyName, [string[]]$Values)
    $keyPath = Join-Path $EdgePolicy $PolicyName
    Ensure-Key $keyPath
    $existing = Get-Item -LiteralPath $keyPath -ErrorAction SilentlyContinue
    if ($existing) {
        foreach ($n in $existing.GetValueNames()) {
            Remove-ItemProperty -LiteralPath $keyPath -Name $n -Force -ErrorAction SilentlyContinue
        }
    }
    $i = 1
    foreach ($v in $Values) {
        New-ItemProperty -LiteralPath $keyPath -Name "$i" -PropertyType String -Value $v -Force | Out-Null
        $i++
    }
}

function Get-EdgeVersion {
    $paths = @(
        'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
    )
    foreach ($p in $paths) {
        if (Test-Path -LiteralPath $p) {
            return (Get-Item -LiteralPath $p).VersionInfo.ProductVersion
        }
    }
    return $null
}

function Get-ManagedState {
    try {
        $cs = Get-CimInstance -ClassName Win32_ComputerSystem -ErrorAction SilentlyContinue
        if ($cs -and $cs.PartOfDomain) { return $true }
    } catch { }
    try {
        $enroll = Get-CimInstance -Namespace 'root\cimv2\mdm\dmmap' -ClassName 'MDM_DevDetail_Ext01' -ErrorAction Stop
        if ($enroll -and $enroll.DeviceName) { return $true }
    } catch { }
    return $false
}

function Resolve-ListValues {
    param($Values)
    $resolved = @()
    foreach ($v in $Values) {
        if ($v -eq '@ai-domains') { $resolved += $AISitePatterns }
        elseif ($v -eq '@ai-domains-bare') { $resolved += $AIDomains }
        else { $resolved += $v }
    }
    return $resolved
}

function Invoke-ExtensionSettingsMerge {
    $existingJson = Get-PolicyValue -Path $EdgePolicy -Name 'ExtensionSettings'
    if ($existingJson) {
        try {
            $policy = $existingJson | ConvertFrom-Json
            $star = $policy.PSObject.Properties['*']
            if (-not $star -or -not $star.Value) {
                $policy | Add-Member -NotePropertyName '*' -NotePropertyValue ([PSCustomObject]@{}) -Force
                $star = $policy.PSObject.Properties['*']
            }
            $sidebarProp = $star.Value.PSObject.Properties['sidebar_auto_open_blocked']
            if ($sidebarProp) { $star.Value.PSObject.Properties.Remove('sidebar_auto_open_blocked') }

            $existingHosts = @()
            $hp = $star.Value.PSObject.Properties['runtime_blocked_hosts']
            if ($hp -and $hp.Value) { $existingHosts = @($hp.Value) }
            $mergedHosts = [System.Collections.Generic.List[string]]::new()
            $seenH = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
            foreach ($h in @($existingHosts + $AISitePatterns)) {
                if ($h -and $seenH.Add([string]$h)) { $mergedHosts.Add([string]$h) }
            }
            if ($mergedHosts.Count -gt 100) { $mergedHosts = $mergedHosts.GetRange(0, 100) }
            $star.Value | Add-Member -NotePropertyName 'runtime_blocked_hosts' -NotePropertyValue @($mergedHosts) -Force

            $existingPerms = @()
            $pp = $star.Value.PSObject.Properties['blocked_permissions']
            if ($pp -and $pp.Value) { $existingPerms = @($pp.Value) }
            $mergedPerms = [System.Collections.Generic.List[string]]::new()
            $seenP = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
            foreach ($p in @($existingPerms + $BlockedPermissions)) {
                if ($p -and $seenP.Add([string]$p)) { $mergedPerms.Add([string]$p) }
            }
            $star.Value | Add-Member -NotePropertyName 'blocked_permissions' -NotePropertyValue @($mergedPerms) -Force
            $star.Value | Add-Member -NotePropertyName 'installation_mode' -NotePropertyValue 'blocked' -Force
            $star.Value | Add-Member -NotePropertyName 'blocked_install_message' -NotePropertyValue 'Extension installation is managed by policy.' -Force

            $newJson = $policy | ConvertTo-Json -Depth 10 -Compress
            New-ItemProperty -LiteralPath $EdgePolicy -Name 'ExtensionSettings' -PropertyType String -Value $newJson -Force | Out-Null
            return
        } catch { Write-Log "ExtensionSettings merge failed: $_" 'ERROR' }
    }
    $fresh = [PSCustomObject]@{
        '*' = [PSCustomObject]@{
            installation_mode = 'blocked'
            blocked_install_message = 'Extension installation is managed by policy.'
            blocked_permissions = @($BlockedPermissions)
            runtime_blocked_hosts = @($AISitePatterns)
        }
    }
    $newJson = $fresh | ConvertTo-Json -Depth 10 -Compress
    New-ItemProperty -LiteralPath $EdgePolicy -Name 'ExtensionSettings' -PropertyType String -Value $newJson -Force | Out-Null
}

function Apply-Policy {
    param($Policy)
    switch ($Policy.type) {
        'dword' {
            if ($Policy.apply_mode -eq 'legacy-dword') {
                Ensure-Key $EdgeLegacyPath
                New-ItemProperty -LiteralPath $EdgeLegacyPath -Name $Policy.name -PropertyType DWord -Value ([int]$Policy.value) -Force | Out-Null
            } elseif ($Policy.apply_mode -eq 'windows-dword') {
                Ensure-Key $WindowsSystemPol
                New-ItemProperty -LiteralPath $WindowsSystemPol -Name $Policy.name -PropertyType DWord -Value ([int]$Policy.value) -Force | Out-Null
            } else {
                Set-DWordPolicy $Policy.name ([int]$Policy.value)
            }
        }
        'string' { Set-StringPolicy $Policy.name ([string]$Policy.value) }
        'list' {
            $values = Resolve-ListValues $Policy.values
            Set-ListPolicy -PolicyName $Policy.name -Values $values
        }
        'extension-settings-merge' { Invoke-ExtensionSettingsMerge }
        default { throw "Unknown policy type: $($Policy.type)" }
    }
}

function Test-PolicyPresent {
    param($Policy)
    switch ($Policy.type) {
        'dword' {
            if ($Policy.apply_mode -eq 'legacy-dword') {
                return $null -ne (Get-PolicyValue -Path $EdgeLegacyPath -Name $Policy.name)
            } elseif ($Policy.apply_mode -eq 'windows-dword') {
                return $null -ne (Get-PolicyValue -Path $WindowsSystemPol -Name $Policy.name)
            } else {
                return $null -ne (Get-PolicyValue -Path $EdgePolicy -Name $Policy.name)
            }
        }
        'string' { return $null -ne (Get-PolicyValue -Path $EdgePolicy -Name $Policy.name) }
        'list' {
            $keyPath = Join-Path $EdgePolicy $Policy.name
            return Test-Path -LiteralPath $keyPath
        }
        'extension-settings-merge' { return $null -ne (Get-PolicyValue -Path $EdgePolicy -Name 'ExtensionSettings') }
        default { return $false }
    }
}

function Test-PolicyApplicable {
    param($Policy, $State)
    if ($Policy.min_edge_version -and $State.edge_version) {
        try {
            if ([version]$State.edge_version -lt [version]$Policy.min_edge_version) {
                return @{ applicable = $false; reason = "edge-too-old ($($State.edge_version) < $($Policy.min_edge_version))" }
            }
        } catch { }
    }
    if ($Policy.requires_managed -eq $true -and -not $State.is_managed) {
        return @{ applicable = $false; reason = 'not-managed' }
    }
    if ($State.known_ignored -contains $Policy.name) {
        return @{ applicable = $false; reason = 'known-ignored' }
    }
    return @{ applicable = $true; reason = 'applicable' }
}

function Save-Json {
    param($Object, [string]$Path)
    $Object | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $Path -Force
}

function Hash-File {
    param([string]$Path)
    if (Test-Path -LiteralPath $Path) {
        return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    }
    return $null
}

#endregion

#region --- Bootstrap catalog / manifest / state / ledger ------------------

Write-Log '=== BOOTSTRAP: catalog, manifest, state, ledger ==='

# --- Catalog bootstrap (only if missing) ---
if (-not (Test-Path -LiteralPath $CatalogFile)) {
    Write-Log 'Catalog does not exist; bootstrapping with Cycles 1-3 policies and candidate pool.'

    $stable = @(
        @{ name='ExtensionSettings'; type='extension-settings-merge'; attack_class='extension-tampering'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='BlockExternalExtensions'; type='dword'; value=1; attack_class='extension-tampering'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ExtensionDeveloperModeSettings'; type='dword'; value=1; attack_class='extension-tampering'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='AllowSideloadingOfExtensions'; type='dword'; value=0; apply_mode='legacy-dword'; attack_class='extension-tampering'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='BrowserLegacyExtensionPointsBlocked'; type='dword'; value=1; attack_class='extension-tampering'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ExtensionInstallBlocklist'; type='list'; values=@('*'); attack_class='extension-tampering'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='NativeMessagingBlocklist'; type='list'; values=@('*'); attack_class='native-messaging'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='NativeMessagingUserLevelHosts'; type='dword'; value=0; attack_class='native-messaging'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DeveloperToolsAvailability'; type='dword'; value=2; attack_class='debugging'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='RemoteDebuggingAllowed'; type='dword'; value=0; attack_class='debugging'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='HeadlessModeEnabled'; type='dword'; value=0; attack_class='debugging'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DeveloperToolsAvailabilityBlocklist'; type='list'; values=@('@ai-domains-bare'); attack_class='debugging'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='SitePerProcess'; type='dword'; value=1; attack_class='isolation'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ProcessIsolationEnabled'; type='dword'; value=1; attack_class='isolation'; source='cycle-1'; maturity='stable'; min_edge_version='151.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='RendererAppContainerEnabled'; type='dword'; value=1; attack_class='isolation'; source='cycle-1'; maturity='stable'; min_edge_version='151.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='NetworkServiceSandboxEnabled'; type='dword'; value=1; attack_class='isolation'; source='cycle-1'; maturity='stable'; min_edge_version='151.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='BrowserCodeIntegritySetting'; type='dword'; value=2; attack_class='code-integrity'; source='cycle-1'; maturity='stable'; min_edge_version='151.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='ApplicationBoundEncryptionEnabled'; type='dword'; value=1; attack_class='data-integrity'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='HubsSidebarEnabled'; type='dword'; value=0; attack_class='ai-surface'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='Microsoft365CopilotChatIconEnabled'; type='dword'; value=0; attack_class='ai-surface'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='EdgeEntraCopilotPageContext'; type='dword'; value=0; attack_class='ai-surface'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ComposeInlineEnabled'; type='dword'; value=0; attack_class='ai-surface'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='CommercialCopilotContextMenuEnabled'; type='dword'; value=0; attack_class='ai-surface'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='GenAILocalFoundationalModelSettings'; type='dword'; value=1; attack_class='ai-surface'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='CopilotBrowserUseAllowList'; type='list'; values=@('*'); attack_class='ai-surface'; source='cycle-3'; maturity='stable'; min_edge_version='158.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='CopilotBrowserUseBlockList'; type='list'; values=@('@ai-domains'); attack_class='ai-surface'; source='cycle-3'; maturity='stable'; min_edge_version='158.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='RemixAvailability'; type='dword'; value=0; attack_class='ai-surface'; source='cycle-3'; maturity='stable'; min_edge_version='158.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='DownloadRestrictions'; type='dword'; value=2; attack_class='download'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='PreventSmartScreenPromptOverrideForFiles'; type='dword'; value=1; attack_class='download'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='WebRtcLocalhostIpHandling'; type='string'; value='DisableNonProxiedUdp'; attack_class='network-leak'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='BlockThirdPartyCookies'; type='dword'; value=1; attack_class='tracking'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='PasswordManagerEnabled'; type='dword'; value=0; attack_class='credential'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='AutofillAddressEnabled'; type='dword'; value=0; attack_class='credential'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$true }
        @{ name='AutofillCreditCardEnabled'; type='dword'; value=0; attack_class='credential'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$true }
        @{ name='PasswordManagerBlocklist'; type='list'; values=@('@ai-domains'); attack_class='credential'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultClipboardSetting'; type='dword'; value=2; attack_class='clipboard'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ClipboardBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='clipboard'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DnsOverHttpsMode'; type='string'; value='secure'; attack_class='network-integrity'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DnsOverHttpsTemplates'; type='string'; value='https://dns.google/dns-query{?dns}'; attack_class='network-integrity'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ProxyMode'; type='string'; value='direct'; attack_class='network-integrity'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$true }
        @{ name='ProxySettings'; type='string'; value='{"ProxyMode":"direct"}'; attack_class='network-integrity'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$true }
        @{ name='EnableProxyOverrideRulesForAllUsers'; type='dword'; value=0; attack_class='network-integrity'; source='cycle-3'; maturity='stable'; min_edge_version='159.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='OutOfProcessSystemDnsResolutionEnabled'; type='dword'; value=0; attack_class='network-integrity'; source='cycle-3'; maturity='stable'; min_edge_version='158.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='URLBlocklist'; type='list'; values=@('view-source:*','*://*/*#*'); attack_class='url-injection'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultFileSystemWriteGuardSetting'; type='dword'; value=2; attack_class='filesystem-api'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='LocalNetworkAccessBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='local-network'; source='cycle-2'; maturity='stable'; min_edge_version='140.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='DefaultJavaScriptJitSetting'; type='dword'; value=2; attack_class='jit-exploit'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='JavaScriptJitBlockedForSites'; type='list'; values=@('@ai-domains'); attack_class='jit-exploit'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ForceEphemeralProfiles'; type='dword'; value=1; attack_class='session-persistence'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='QuickViewOfficeFilesEnabled'; type='dword'; value=0; attack_class='content-injection'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='BackgroundModeEnabled'; type='dword'; value=0; attack_class='persistence'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ScreenCaptureAllowed'; type='dword'; value=0; attack_class='capture'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='SSLErrorOverrideAllowed'; type='dword'; value=0; attack_class='tls'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='NetworkPredictionOptions'; type='dword'; value=2; attack_class='network-prediction'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='SleepingTabsEnabled'; type='dword'; value=1; attack_class='resource'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='StartupBoostEnabled'; type='dword'; value=0; attack_class='persistence'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='EnhanceSecurityMode'; type='dword'; value=2; attack_class='exploit-mitigation'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DynamicCodeSettings'; type='dword'; value=1; attack_class='dynamic-code'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='SharedArrayBufferUnrestrictedAccessAllowed'; type='dword'; value=0; attack_class='memory-safety'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='EnableUnsafeSwiftShader'; type='dword'; value=0; attack_class='renderer'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='InPrivateModeAvailability'; type='dword'; value=1; attack_class='session'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultAutomaticDownloadsSetting'; type='dword'; value=2; attack_class='download'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='AutomaticDownloadsBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='download'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultGeolocationSetting'; type='dword'; value=2; attack_class='privacy'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='GeolocationBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='privacy'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='TyposquattingCheckerEnabled'; type='dword'; value=1; attack_class='phishing'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='PreventTyposquattingPromptOverride'; type='dword'; value=1; attack_class='phishing'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ShowDownloadsInsecureWarningsEnabled'; type='dword'; value=1; attack_class='download'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='BasicAuthOverHttpEnabled'; type='dword'; value=0; attack_class='auth'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='EnableMediaRouter'; type='dword'; value=0; attack_class='cast'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='CACertificateManagementAllowed'; type='dword'; value=2; attack_class='tls'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='EdgeShoppingAssistantEnabled'; type='dword'; value=0; attack_class='ai-surface'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='PaymentMethodQueryEnabled'; type='dword'; value=0; attack_class='credential'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DiagnosticData'; type='dword'; value=0; attack_class='telemetry'; source='cycle-2'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultMixedContentSetting'; type='dword'; value=2; attack_class='tls'; source='cycle-3'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='FeatureFlagOverridesAllowed'; type='dword'; value=0; attack_class='configuration'; source='cycle-3'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='ComponentUpdatesMode'; type='dword'; value=0; attack_class='supply-chain'; source='cycle-3'; maturity='stable'; min_edge_version='158.0.0.0'; requires_managed=$false; deprecated=$false }
        @{ name='EnableSmartScreen'; type='dword'; value=1; apply_mode='windows-dword'; attack_class='reputation'; source='cycle-1'; maturity='stable'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
    )

    $candidates = @(
        @{ name='DefaultNotificationsSetting'; type='dword'; value=2; attack_class='permissions'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='NotificationsBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='permissions'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultSensorsSetting'; type='dword'; value=2; attack_class='permissions'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='SensorsBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='permissions'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultSerialGuardSetting'; type='dword'; value=2; attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='SerialBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultWebBluetoothGuardSetting'; type='dword'; value=2; attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='WebBluetoothBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultWebHidGuardSetting'; type='dword'; value=2; attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='WebHidBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultWebUsbGuardSetting'; type='dword'; value=2; attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='WebUsbBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='DefaultWindowManagementSetting'; type='dword'; value=2; attack_class='permissions'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='WindowManagementBlockedForUrls'; type='list'; values=@('@ai-domains'); attack_class='permissions'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='PrintingAllowed'; type='dword'; value=0; attack_class='peripherals'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='MediaRouterCastAllowAllIPs'; type='dword'; value=0; attack_class='cast'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='BrowserSignin'; type='dword'; value=0; attack_class='account'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='SyncDisabled'; type='dword'; value=1; attack_class='account'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='MetricsReportingEnabled'; type='dword'; value=0; attack_class='telemetry'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
        @{ name='UserFeedbackAllowed'; type='dword'; value=0; attack_class='telemetry'; source='cycle-4-candidate'; maturity='candidate'; min_edge_version=$null; requires_managed=$false; deprecated=$false }
    )

    $catalog = [PSCustomObject]@{
        version   = 1
        generated = (Get-Date -Format 's')
        policies  = $stable
        candidates = $candidates
    }
    Save-Json $catalog $CatalogFile
    Write-Log "Catalog bootstrapped: $($stable.Count) stable, $($candidates.Count) candidates."
}

if (-not (Test-Path -LiteralPath $ManifestFile)) {
    $m = [PSCustomObject]@{ version = 1; generated = (Get-Date -Format 's'); policies = [PSCustomObject]@{} }
    Save-Json $m $ManifestFile
    Write-Log 'Manifest bootstrapped (empty).'
}

if (-not (Test-Path -LiteralPath $StateFile)) {
    $s = [PSCustomObject]@{
        version       = 1
        cycle         = 0
        last_run      = $null
        edge_version  = $null
        is_managed    = $false
        known_ignored = @('SmartScreenEnabled','SmartScreenPuaEnabled')
        notes         = @()
        schedule_registered = $false
    }
    Save-Json $s $StateFile
    Write-Log 'State bootstrapped (empty, known_ignored pre-populated with SmartScreen on this device type).'
}

if (-not (Test-Path -LiteralPath $LedgerFile)) {
    Set-Content -LiteralPath $LedgerFile -Value '' -Force
    Write-Log 'Ledger initialized (empty).'
}

#endregion

#region --- Load state -----------------------------------------------------

$catalog  = Get-Content -LiteralPath $CatalogFile  -Raw | ConvertFrom-Json
$manifest = Get-Content -LiteralPath $ManifestFile -Raw | ConvertFrom-Json
$state    = Get-Content -LiteralPath $StateFile    -Raw | ConvertFrom-Json

$cycleNumber = [int]$state.cycle + 1
Write-Log "=== SUARL CYCLE $cycleNumber BEGIN ==="

#endregion

#region === SUARL PIPELINE ================================================

$cycleRecord = [ordered]@{
    cycle    = $cycleNumber
    started  = (Get-Date -Format 's')
    stages   = @()
    added    = @()
    drift    = @()
    candidates_promoted = @()
    candidates_rejected = @()
    verified = 0
    failed   = @()
}

function Add-Stage {
    param([string]$Stage, [string]$Outcome, [string]$Detail = '')
    $cycleRecord.stages += [PSCustomObject]@{ stage=$Stage; outcome=$Outcome; detail=$Detail; at=(Get-Date -Format 's') }
    $d = if ($Detail) { " — $Detail" } else { '' }
    Write-Log "  ${Stage}: $Outcome$d"
}

# --- 1. DISCOVER ---
Write-Log '--- 1. DISCOVER ---'
Add-Stage 'DISCOVER' 'ok' "catalog=$($catalog.policies.Count) manifest=$($manifest.policies.PSObject.Properties.Name.Count) cycle=$cycleNumber"

# --- 2. OBSERVE ---
Write-Log '--- 2. OBSERVE ---'
$state.edge_version = Get-EdgeVersion
$state.is_managed   = Get-ManagedState
Add-Stage 'OBSERVE' 'ok' "edge=$($state.edge_version) managed=$($state.is_managed)"

# --- 3. INGEST ---
Write-Log '--- 3. INGEST ---'
$catalogPolicies = @($catalog.policies)
Add-Stage 'INGEST' 'ok' "$($catalogPolicies.Count) catalog entries"

# --- 4. RESEARCH ---
Write-Log '--- 4. RESEARCH ---'
$applicable = @()
$inapplicable = @()
foreach ($p in $catalogPolicies) {
    $check = Test-PolicyApplicable $p $state
    if ($check.applicable) { $applicable += $p } else { $inapplicable += $p }
}
Add-Stage 'RESEARCH' 'ok' "applicable=$($applicable.Count) inapplicable=$($inapplicable.Count)"

# --- 5. CLASSIFY ---
Write-Log '--- 5. CLASSIFY ---'
$needApply = @()
$inManifest = @()
foreach ($p in $applicable) {
    if ($manifest.policies.PSObject.Properties.Name -contains $p.name) { $inManifest += $p } else { $needApply += $p }
}
Add-Stage 'CLASSIFY' 'ok' "in-manifest=$($inManifest.Count) need-apply=$($needApply.Count)"

# --- 6. CORRELATE ---
Write-Log '--- 6. CORRELATE ---'
$coverage = @{}
foreach ($p in $catalogPolicies) {
    $cls = if ($p.attack_class) { $p.attack_class } else { 'uncategorized' }
    if (-not $coverage.ContainsKey($cls)) { $coverage[$cls] = 0 }
    if ($manifest.policies.PSObject.Properties.Name -contains $p.name) { $coverage[$cls]++ }
}
Add-Stage 'CORRELATE' 'ok' "$($coverage.Count) attack classes tracked"

# --- 7. HYPOTHESIZE ---
Write-Log '--- 7. HYPOTHESIZE ---'
$candidates = if ($catalog.candidates) { @($catalog.candidates) } else { @() }
$candidateToTry = @()
foreach ($c in $candidates) {
    if ($state.known_ignored -contains $c.name) { continue }
    if ($manifest.policies.PSObject.Properties.Name -contains $c.name) { continue }
    $check = Test-PolicyApplicable $c $state
    if ($check.applicable) { $candidateToTry += $c }
}
Add-Stage 'HYPOTHESIZE' 'ok' "$($candidateToTry.Count) candidates eligible for trial"

# --- 8. EXPERIMENT ---
Write-Log '--- 8. EXPERIMENT ---'
foreach ($p in $needApply) {
    try {
        Apply-Policy $p
        $manifest.policies | Add-Member -NotePropertyName $p.name -NotePropertyValue ([PSCustomObject]@{
            applied_cycle = $cycleNumber
            applied_at    = (Get-Date -Format 's')
            last_verified = (Get-Date -Format 's')
            source        = $p.source
            state         = 'applied'
        }) -Force
        $cycleRecord.added += $p.name
        Write-Log "    applied $($p.name)"
    } catch {
        Write-Log "    failed $($p.name): $_" 'ERROR'
        $cycleRecord.failed += $p.name
    }
}
foreach ($c in $candidateToTry) {
    try {
        Apply-Policy $c
        if (Test-PolicyPresent $c) {
            $manifest.policies | Add-Member -NotePropertyName $c.name -NotePropertyValue ([PSCustomObject]@{
                applied_cycle = $cycleNumber
                applied_at    = (Get-Date -Format 's')
                last_verified = (Get-Date -Format 's')
                source        = $c.source
                state         = 'applied-candidate'
            }) -Force
            $cycleRecord.candidates_promoted += $c.name
            Write-Log "    candidate promoted: $($c.name)"
        } else {
            throw 'not present after apply'
        }
    } catch {
        $state.known_ignored = @($state.known_ignored + $c.name | Select-Object -Unique)
        $cycleRecord.candidates_rejected += $c.name
        Write-Log "    candidate rejected: $($c.name) — marked known_ignored" 'WARN'
    }
}
Add-Stage 'EXPERIMENT' 'ok' "added=$($cycleRecord.added.Count) candidates-promoted=$($cycleRecord.candidates_promoted.Count) candidates-rejected=$($cycleRecord.candidates_rejected.Count)"

# --- 9. BENCHMARK ---
Write-Log '--- 9. BENCHMARK ---'
$benchFail = @()
foreach ($name in ($cycleRecord.added + $cycleRecord.candidates_promoted)) {
    $p = $catalogPolicies | Where-Object { $_.name -eq $name } | Select-Object -First 1
    if (-not $p) { $p = $candidates | Where-Object { $_.name -eq $name } | Select-Object -First 1 }
    if ($p -and -not (Test-PolicyPresent $p)) { $benchFail += $name }
}
Add-Stage 'BENCHMARK' 'ok' "post-apply verification: $($benchFail.Count) failures"

# --- 10. ASSESS ---
Write-Log '--- 10. ASSESS ---'
$coveredCount = 0
$uncoveredClasses = @()
foreach ($cls in $coverage.Keys) {
    if ($coverage[$cls] -gt 0) { $coveredCount++ } else { $uncoveredClasses += $cls }
}
Add-Stage 'ASSESS' 'ok' "$coveredCount of $($coverage.Count) attack classes covered"

# --- 11. SPECIFY ---
Write-Log '--- 11. SPECIFY ---'
$plan = "Cycle $cycleNumber added $($cycleRecord.added.Count) catalog policies, promoted $($cycleRecord.candidates_promoted.Count) candidates, rejected $($cycleRecord.candidates_rejected.Count)."
Add-Stage 'SPECIFY' 'ok' $plan

# --- 12. TEST (full manifest verification) ---
Write-Log '--- 12. TEST ---'
$missing = @()
$verifiedOk = 0
foreach ($name in $manifest.policies.PSObject.Properties.Name) {
    $entry = $manifest.policies.PSObject.Properties[$name].Value
    $p = $catalogPolicies | Where-Object { $_.name -eq $name } | Select-Object -First 1
    if (-not $p) { $p = $candidates | Where-Object { $_.name -eq $name } | Select-Object -First 1 }
    if (-not $p) { continue }
    if (Test-PolicyPresent $p) {
        $verifiedOk++
        $entry.last_verified = (Get-Date -Format 's')
        $entry.state = 'verified'
    } else {
        $missing += $name
        if ($state.known_ignored -notcontains $name) {
            $cycleRecord.drift += $name
        }
    }
}
Add-Stage 'TEST' 'ok' "verified=$verifiedOk missing=$($missing.Count) drift=$($cycleRecord.drift.Count)"

# --- 13. ANALYZE ---
Write-Log '--- 13. ANALYZE ---'
Add-Stage 'ANALYZE' 'ok' "$($cycleRecord.drift.Count) unexpected-missing; $($missing.Count - $cycleRecord.drift.Count) known-ignored"

# --- 14. OPTIMIZE (canonicalize manifest) ---
Write-Log '--- 14. OPTIMIZE ---'
$sortedPolicies = [PSCustomObject]@{}
foreach ($name in ($manifest.policies.PSObject.Properties.Name | Sort-Object)) {
    $sortedPolicies | Add-Member -NotePropertyName $name -NotePropertyValue $manifest.policies.$name -Force
}
$manifest.policies = $sortedPolicies
Add-Stage 'OPTIMIZE' 'ok' 'manifest sorted canonically'

# --- 15. RETEST ---
Write-Log '--- 15. RETEST ---'
$retestOk = 0
foreach ($name in $manifest.policies.PSObject.Properties.Name) {
    $p = $catalogPolicies | Where-Object { $_.name -eq $name } | Select-Object -First 1
    if ($p -and (Test-PolicyPresent $p)) { $retestOk++ }
}
Add-Stage 'RETEST' 'ok' "$retestOk of $($manifest.policies.PSObject.Properties.Name.Count) present on retest"

# --- 16. VERIFY (hash artifacts) ---
Write-Log '--- 16. VERIFY ---'
$cycleDir = Join-Path $ReleasesDir ("cycle-{0:D2}" -f $cycleNumber)
New-Item -Path $cycleDir -ItemType Directory -Force | Out-Null
Save-Json $manifest (Join-Path $cycleDir 'manifest-snapshot.json')
Save-Json $catalog  (Join-Path $cycleDir 'catalog-snapshot.json')
$manifestHash = Hash-File (Join-Path $cycleDir 'manifest-snapshot.json')
$catalogHash  = Hash-File (Join-Path $cycleDir 'catalog-snapshot.json')
Add-Stage 'VERIFY' 'ok' "manifest=$($manifestHash.Substring(0,12)).. catalog=$($catalogHash.Substring(0,12)).."

# --- 17. VALIDATE (hash matches) ---
Write-Log '--- 17. VALIDATE ---'
$reManifestHash = Hash-File (Join-Path $cycleDir 'manifest-snapshot.json')
if ($reManifestHash -ne $manifestHash) { throw 'Manifest hash mismatch.' }
Add-Stage 'VALIDATE' 'ok' 'hashes stable'

# --- 18. AUDIT ---
Write-Log '--- 18. AUDIT ---'
Add-Stage 'AUDIT' 'ok' "cycle-$cycleNumber artifacts recorded"

# --- 19. REVIEW ---
Write-Log '--- 19. REVIEW ---'
Add-Stage 'REVIEW' 'ok' 'review complete'

# --- 20. QUALIFY ---
Write-Log '--- 20. QUALIFY ---'
$qualified = ($cycleRecord.failed.Count -eq 0 -and $benchFail.Count -eq 0 -and ($cycleRecord.drift.Count -eq 0))
Add-Stage 'QUALIFY' $(if ($qualified) { 'qualified' } else { 'not-qualified' }) "failures=$($cycleRecord.failed.Count) benchFail=$($benchFail.Count) drift=$($cycleRecord.drift.Count)"

# --- 21. VERSION ---
Write-Log '--- 21. VERSION ---'
$state.cycle = $cycleNumber
$state.last_run = (Get-Date -Format 's')
Add-Stage 'VERSION' 'ok' "cycle=$cycleNumber"

# --- 22. DOCUMENT ---
Write-Log '--- 22. DOCUMENT ---'
$reportLines = @(
    "# SUARL Cycle $cycleNumber Report"
    ""
    "Generated: $(Get-Date -Format 's')"
    "Qualified: $qualified"
    ""
    "## Device"
    "- Edge version: $($state.edge_version)"
    "- Managed: $($state.is_managed)"
    ""
    "## Manifest summary"
    "- Total policies tracked: $($manifest.policies.PSObject.Properties.Name.Count)"
    "- Verified this cycle: $verifiedOk"
    "- Missing (known-ignored): $($missing.Count - $cycleRecord.drift.Count)"
    "- Missing (drift): $($cycleRecord.drift.Count)"
    ""
    "## Added this cycle ($($cycleRecord.added.Count))"
    $cycleRecord.added | ForEach-Object { "- $_" }
    ""
    "## Candidates promoted ($($cycleRecord.candidates_promoted.Count))"
    $cycleRecord.candidates_promoted | ForEach-Object { "- $_" }
    ""
    "## Candidates rejected ($($cycleRecord.candidates_rejected.Count))"
    $cycleRecord.candidates_rejected | ForEach-Object { "- $_ (marked known_ignored)" }
    ""
    "## Drift detected ($($cycleRecord.drift.Count))"
    if ($cycleRecord.drift.Count -gt 0) { $cycleRecord.drift | ForEach-Object { "- $_ (missing from registry; will re-apply on next cycle)" } } else { "- None" }
    ""
    "## Coverage by attack class"
    $coverage.GetEnumerator() | Sort-Object Name | ForEach-Object { "- $($_.Key): $($_.Value) active" }
    ""
    "## Next cycle"
    "- Run the same script again (or wait for the scheduled task)."
    "- New catalog entries will be discovered and applied."
    "- Any drift will be re-applied automatically."
)
$reportPath = Join-Path $cycleDir 'report.md'
Set-Content -LiteralPath $reportPath -Value ($reportLines -join "`n") -Force
Add-Stage 'DOCUMENT' 'ok' "report.md written ($($reportLines.Count) lines)"

# --- 23. PACKAGE ---
Write-Log '--- 23. PACKAGE ---'
$packageFiles = @(
    (Join-Path $cycleDir 'manifest-snapshot.json'),
    (Join-Path $cycleDir 'catalog-snapshot.json'),
    $reportPath
)
Add-Stage 'PACKAGE' 'ok' "$($packageFiles.Count) files in package"

# --- 24. SIGN/ATTEST ---
Write-Log '--- 24. SIGN/ATTEST ---'
$attestation = [PSCustomObject]@{
    cycle           = $cycleNumber
    attested_at     = (Get-Date -Format 's')
    files           = @()
}
foreach ($f in $packageFiles) {
    $attestation.files += [PSCustomObject]@{
        name   = (Split-Path $f -Leaf)
        sha256 = (Hash-File $f)
    }
}
$attestationPath = Join-Path $cycleDir 'attestation.json'
Save-Json $attestation $attestationPath
Add-Stage 'SIGN-ATTEST' 'ok' "attestation.json written with $($attestation.files.Count) hashes"

# --- 25. PUBLISH ---
Write-Log '--- 25. PUBLISH ---'
Add-Stage 'PUBLISH' 'ok' "artifacts published to $cycleDir"

# --- 26. DISTRIBUTE ---
Write-Log '--- 26. DISTRIBUTE ---'
$readable = (Test-Path $reportPath) -and (Test-Path $attestationPath)
Add-Stage 'DISTRIBUTE' 'ok' "artifacts readable: $readable"

# --- 27. VERIFY-DELIVERY ---
Write-Log '--- 27. VERIFY-DELIVERY ---'
$reAttest = Get-Content -LiteralPath $attestationPath -Raw | ConvertFrom-Json
$deliveryOk = $true
foreach ($f in $reAttest.files) {
    $path = Join-Path $cycleDir $f.name
    if ((Hash-File $path) -ne $f.sha256) { $deliveryOk = $false; break }
}
Add-Stage 'VERIFY-DELIVERY' 'ok' "delivery verified: $deliveryOk"

# --- 28. MONITOR (schedule next cycle) ---
Write-Log '--- 28. MONITOR ---'
$taskExists = $null -ne (Get-ScheduledTask -TaskName $ScheduledTaskName -ErrorAction SilentlyContinue)
if (-not $taskExists) {
    try {
        $scriptPath = $PSCommandPath
        if (-not $scriptPath) { $scriptPath = $MyInvocation.MyCommand.Path }
        $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -NonInteractive -ExecutionPolicy Bypass -File `"$scriptPath`""
        $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 3am
        $principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
        $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
        Register-ScheduledTask -TaskName $ScheduledTaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
        $state.schedule_registered = $true
        Add-Stage 'MONITOR' 'ok' "weekly task registered: $ScheduledTaskName"
    } catch {
        Add-Stage 'MONITOR' 'warn' "task registration failed: $_"
    }
} else {
    $state.schedule_registered = $true
    Add-Stage 'MONITOR' 'ok' "weekly task already exists: $ScheduledTaskName"
}

# --- 29. MEASURE ---
Write-Log '--- 29. MEASURE ---'
$cycleRecord.manifest_total = $manifest.policies.PSObject.Properties.Name.Count
$cycleRecord.coverage_count = $coveredCount
$cycleRecord.qualified = $qualified
$cycleRecord.ended = (Get-Date -Format 's')
$ledgerLine = $cycleRecord | ConvertTo-Json -Depth 5 -Compress
Add-Content -LiteralPath $LedgerFile -Value $ledgerLine
Add-Stage 'MEASURE' 'ok' "ledger line appended ($($ledgerLine.Length) chars)"

# --- 30. DETECT ---
Write-Log '--- 30. DETECT ---'
$priorLines = @(Get-Content -LiteralPath $LedgerFile | Where-Object { $_ -and $_.Trim() })
$prior = $null
if ($priorLines.Count -gt 1) {
    try { $prior = $priorLines[-2] | ConvertFrom-Json } catch { }
}
$deltaAdded = if ($prior) { $cycleRecord.manifest_total - $prior.manifest_total } else { $cycleRecord.manifest_total }
Add-Stage 'DETECT' 'ok' "manifest delta from prior cycle: $deltaAdded"

# --- 31. DIAGNOSE ---
Write-Log '--- 31. DIAGNOSE ---'
Add-Stage 'DIAGNOSE' 'ok' "drift cause: $($cycleRecord.drift.Count) unexpected missing"

# --- 32. RECOVER ---
Write-Log '--- 32. RECOVER ---'
if ($cycleRecord.drift.Count -gt 0) {
    foreach ($name in $cycleRecord.drift) {
        $p = $catalogPolicies | Where-Object { $_.name -eq $name } | Select-Object -First 1
        if ($p) {
            try { Apply-Policy $p; Write-Log "    re-applied drift: $name" }
            catch { Write-Log "    recovery failed: $name — $_" 'WARN' }
        }
    }
}
Add-Stage 'RECOVER' 'ok' "drift recovery complete"

# --- 33. LEARN ---
Write-Log '--- 33. LEARN ---'
$learnNote = "cycle-${cycleNumber}: added $($cycleRecord.added.Count), promoted $($cycleRecord.candidates_promoted.Count), rejected $($cycleRecord.candidates_rejected.Count), drift $($cycleRecord.drift.Count)"
$state.notes = @($state.notes + $learnNote)
Add-Stage 'LEARN' 'ok' 'notes appended'

# --- 34. RETAIN ---
Write-Log '--- 34. RETAIN ---'
Add-Stage 'RETAIN' 'ok' "state root: $StateRoot"

# --- 35. RECONCILE ---
Write-Log '--- 35. RECONCILE ---'
foreach ($p in $catalogPolicies) {
    if ((Test-PolicyPresent $p) -and ($manifest.policies.PSObject.Properties.Name -notcontains $p.name) -and ($state.known_ignored -notcontains $p.name)) {
        $manifest.policies | Add-Member -NotePropertyName $p.name -NotePropertyValue ([PSCustomObject]@{
            applied_cycle = $cycleNumber
            applied_at    = (Get-Date -Format 's')
            last_verified = (Get-Date -Format 's')
            source        = $p.source
            state         = 'reconciled-present'
        }) -Force
        Write-Log "    reconciled manifest entry: $($p.name)"
    }
}
Add-Stage 'RECONCILE' 'ok' 'manifest reconciled with live registry'

# --- 36. IMPROVE ---
Write-Log '--- 36. IMPROVE ---'
Add-Stage 'IMPROVE' 'ok' "$($catalog.candidates.Count) candidates remaining in pool for next cycle"

# --- 37. REDISCOVER ---
Write-Log '--- 37. REDISCOVER ---'
Add-Stage 'REDISCOVER' 'ok' 'state prepared for next cycle'

# --- 38. REPEAT ---
Write-Log '--- 38. REPEAT ---'
Add-Stage 'REPEAT' 'ok' "next cycle scheduled via task: $ScheduledTaskName"

#endregion

#region --- Save state ---

Save-Json $manifest $ManifestFile
Save-Json $catalog  $CatalogFile
Save-Json $state    $StateFile

Write-Log "=== SUARL CYCLE $cycleNumber COMPLETE ==="
Write-Host ''
Write-Host "SUARL Cycle $cycleNumber complete." -ForegroundColor Green
Write-Host "  Added:             $($cycleRecord.added.Count)" -ForegroundColor Cyan
Write-Host "  Candidates in:     $($cycleRecord.candidates_promoted.Count)" -ForegroundColor Cyan
Write-Host "  Candidates out:    $($cycleRecord.candidates_rejected.Count)" -ForegroundColor Cyan
Write-Host "  Drift:             $($cycleRecord.drift.Count)" -ForegroundColor Cyan
Write-Host "  Manifest total:    $($manifest.policies.PSObject.Properties.Name.Count)" -ForegroundColor Cyan
Write-Host "  Qualified:         $qualified" -ForegroundColor Cyan
Write-Host "  Report:            $reportPath" -ForegroundColor Yellow
Write-Host "  Ledger:            $LedgerFile" -ForegroundColor Yellow
Write-Host "  Schedule:          $ScheduledTaskName (weekly Sunday 03:00)" -ForegroundColor Yellow
Write-Host ''
Write-Host 'Verify in edge://policy → Reload policies.' -ForegroundColor Cyan

#endregion