# QuietVault v0.1.0

## About

QuietVault creates an encrypted copy of a small personal folder, verifies that it can be opened, and restores it to a new folder. It is useful for recovery documents and other files you want to keep offline. Filenames and file hashes are inside the encrypted archive. The tool leaves the original folder in place and uses the standard age passphrase format through the separately installed pyrage library.

**CY-23-07: Private backup and personal recovery**  
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Quick start

Use Python 3.10+ and a private terminal. Download and extract the release ZIP, then run:

```sh
python -m pip install -r requirements.txt
python quietvault.py backup ./recovery-documents ./recovery.age
python quietvault.py verify ./recovery.age
python quietvault.py restore ./recovery.age ./recovery-restored
```

The commands prompt for your passphrase without echoing it. Choose a strong, randomly generated passphrase and keep it separately: the encrypted copy cannot be recovered without it. Verify a backup after creation, and restore into a new directory for a practice recovery before relying on it.

## Supported storage

- QuietVault saves regular files and empty directories. It rejects links, special files and path names incompatible with the backup's portable rules.
- Use a stable source directory while taking the backup. A backup holds up to 32 MiB and 2,048 files and directories. Keep the output outside the source folder. The tool never overwrites a file or a restore destination.
- The encrypted archive is authenticated before extraction. The internal manifest binds each file to a size and SHA-256. Unsafe paths and archive inconsistencies are rejected. Restore does not preserve ownership, executable bits or original permissions. The JSON receipt gives file counts, total bytes and ciphertext SHA-256 without listing personal filenames.
- Use a trusted local source and output parent directory. Supported age input uses a single passphrase stanza and a bounded scrypt work factor from 14 through 20. At the highest accepted work factor, derivation needs roughly 1 GiB of memory. Encryption is randomized; two valid backups of the same folder have different ciphertext. Exporting and restoring the CLI release itself remains reproducible.
- For local automation, put the passphrase in a private file and supply `--passphrase-file PATH`; require simple owner-only file permissions on POSIX. Never include this file inside the source folder.
- A shared backup hash verifies those ciphertext bytes only; it does not identify the person who created it. Verify via a trusted channel when sharing archival media.

Run `python -m unittest -v` for real encrypted backup and recovery tests. See the [pyrage package](https://pypi.org/project/pyrage/1.4.0/) and [age format](https://github.com/FiloSottile/age/blob/main/doc/age.1). Original code uses the accompanying attribution-required license.
