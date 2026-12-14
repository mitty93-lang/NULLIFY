# RightsTrim v0.1.0

## About
Generate a reviewable file-sharing cleanup proposal from an explicit share export and its approval list. A file owner can see where to shorten access, strip extra rights, remove an unapproved direct share, or review a parent permission. The source and tests are public.

## Quick start
Unzip and run `python rightstrim.py example.json` with Python 3.9+. The sample narrows one share, flags one inherited right for review, proposes removing one direct share and recognizes one expired share. Run `python tests.py` to verify.

## Prepare the records
Supply as_of, allowed and sharing in UTF-8 JSON. Approval rows use file, principal, rights and expires. Share rows also contain record, source (direct or inherited), and inherits_from (parent opaque ID for inherited, null for direct); share expiry may be null. Recognized rights are view, download, edit and reshare, represented as explicit sets. Proposed rights are always an intersection and proposed dates never extend access. The tool outputs review proposals only. It does not change sharing, open files, infer group membership or enforce access.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
