# SynthicCellGuard v0.1.1-rc1

Synthicsoft Labs LLC | Adam Joseph Rivers, CEO & Founder

An independent, USB-connected Android defensive utility for Windows PowerShell 5.1. Additive project; existing NULLIFY software is unchanged.

## Run

Connect the Android device by USB, enable USB debugging and authorize the Windows computer. Run from a Windows PowerShell 5.1 console:

```powershell
powershell.exe -NoProfile -File .\SynthicCellGuard.ps1
```

Use `-AuditOnly` for a read-only device audit. The default applies the wireless ADB setting only. Reports are local under %LOCALAPPDATA%\Synthicsoft\SynthicCellGuard. Review before sharing; package and policy names may be sensitive.

## Coverage
- Official Android platform-tools retrieval, archive SHA256 receipt, Windows PnP inventory and rescan.
- USB authorization and single-device selection.
- OS and vendor patch levels, baseband, verified boot, lock status, SELinux, package and permission surface inventory.
- Wireless ADB setting remediation and readback.
- Explicit reporting for OEM modem patches, driver installation, and OS management controls.

This utility does not silently install device-specific drivers or firmware, remove applications or device owners, disable cellular service, bypass management, or claim complete protection. Setting readback does not prove the underlying service is inaccessible. Existing malware cannot be diagnosed from a settings inventory alone.

## Qualification
Release candidate. Static source review and safety-invariant checks only. Windows PowerShell 5.1 runtime, physical Android USB and modem-specific validation pending. No attack simulation or third-party network interaction.

## References
- https://developer.android.com/tools/releases/platform-tools
- https://developer.android.com/studio/run/oem-usb
- https://developer.samsung.com/android-usb-driver
- https://source.android.com/docs/security/bulletin
