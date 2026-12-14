# ServicePulse v0.1.0

## About
Compare a service identity's routine daily counts with its recent historical range. Operations analysts can distinguish an unusually high or low day from a missing export or insufficient history. The package uses aggregate opaque service IDs, not user surveillance or individual event contents.

## Quick start
Unzip and run `python servicepulse.py example.json` with Python 3.9+. One service runs above its robust band, one is incomplete, and one lacks enough history. Run `python tests.py` for reproducible results.

## Prepare records
Provide as_of, policy (min_days, max_age_days, minimum_delta, deviation_factor), historical rows with principal, metric, count, complete, date, and current rows without date. Export nonnegative daily totals using the same collection definition and calendar. Partial records never become zero. With enough complete previous days, the tool compares the current count to the median plus or minus the larger of minimum_delta and deviation_factor times median absolute deviation. Exactly-on-band values remain inside. Half-integers are emitted as exact fractions. This simple operational baseline does not infer an attack or account intent and has no seasonality adjustment. It never reads systems or performs any external action.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
