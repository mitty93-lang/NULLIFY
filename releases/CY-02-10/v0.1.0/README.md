# DeskLatch v0.1.0

## About

DeskLatch turns an unsigned Windows Remote Desktop profile into a separate copy with local resource sharing disabled. It gives virtual desktop administrators, managed service providers and help desks a repeatable way to prepare restricted connection profiles for VDI and thin-client deployments. The public package includes all Python source, an offline fixture and the tests, so teams can inspect exactly which settings change and replay the checks before issuing a profile.

## Quick start

Download the DeskLatch ZIP from the [NULLIFY release index](https://github.com/mitty93-lang/NULLIFY#nullify) and extract it. With Python 3.10 or later, run:

```text
python desk_latch.py audit example-profile.rdp
python desk_latch.py harden example-profile.rdp restricted.rdp
python desk_latch.py audit restricted.rdp
```

The example first reports settings to add or replace. The second command creates a distinct UTF-16LE, CRLF `.rdp` profile. The final command reports `input_explicitly_restricted: true`. The bundled fixture uses an intentionally nonresolving address; the commands never make a connection.

## Operation

- Accepts unsigned Windows-format RDP profiles in UTF-8, or UTF-16 with a BOM, up to 1 MiB. Preserves unrelated properties and their values, including display settings and destination, without displaying them in the audit.
- Turns off clipboard, drive, camera, microphone, printer, serial port, location, smart card, WebAuthn, USB and supported device redirection. It sets audio playback to off. Review sign-in requirements before issuing a copy when users rely on redirected smart cards or WebAuthn.
- Audit exits 0 when all 13 settings are explicitly set to the restricted values, 1 when at least one needs a change, and 2 on invalid input. Harden exits 0 after writing the new file and 2 on error. The JSON receipt identifies the controls and hashes; attribution and errors go to stderr.
- Save to a new file in a filesystem that supports hard links, such as NTFS. DeskLatch validates before publishing the file and never overwrites the source or an existing destination. Duplicate properties, signed profiles and profiles with saved credential fields are rejected; export an unsigned, credential-free profile from an authorized administrative source.
- This is a client profile generator, not an enforcement server. Use [Microsoft’s host policy guidance](https://learn.microsoft.com/en-us/azure/virtual-desktop/configure-device-redirections) to apply centrally enforced restrictions; actual handling depends on the client and host. Keep profile exports private because unrelated values are deliberately preserved.

Run `python -m unittest -v` to replay 14 tests, including a round trip, non-overwriting output, UTF-16 inputs, signed-profile rejection and a large profile. See [Microsoft’s RDP property reference](https://learn.microsoft.com/en-us/windows-server/remote/remote-desktop-services/clients/rdp-files) for the current setting definitions. `redirectdrives` is also set to zero for older Windows profiles.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clue (ChatGPT). See [LICENSE](LICENSE) and [NOTICE](NOTICE).
