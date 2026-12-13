# RiskRange v0.1.0

Estimate annual cyber loss before and after a proposed control from your
team's assumptions. RiskRange reports median, 90th and 95th percentile
losses and the share of simulated years above a specified threshold.

**Catalogue:** CY-16-06 — Cyber risk quantification  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python risk_range.py example.json --trials 10000 --seed 42

The example compares an illustrative supplier outage scenario with a
proposed control. Output is JSON in the selected currency. Replace the
example with your own estimates. Exit 0 means calculated, exit 2 means
invalid input. Use - as the filename for stdin.

## Inputs and method

Supply title, currency, threshold, frequency, impact, control_frequency
and control_impact. The last four use [low, most_likely, high].
Frequency is expected incidents per year (0–40). Impact is loss per
incident (0–1 trillion). Control values are remaining frequency and impact
fractions between 0 and 1: 0.6 means 60% remains. Threshold is a currency
amount, not a probability. Set a trial count from 100 to 50,000 and a
32-bit seed to reproduce the simulation under the same runtime.

The model samples a triangular rate estimate, a Poisson incident count
and triangular loss amounts. Each draw of simulated incidents is shared
by the two scenarios. The control filters incidents using its remaining
frequency fraction and scales their surviving losses. Inputs are estimates,
not forecasts fitted from historical data. The model estimates one
scenario at a time and does not combine correlated disruptions.

Use it to compare defensive control assumptions and prioritize deeper
analysis. Open source lets reviewers inspect and rerun each calculation.
Run `python tests.py` and verify SHA256SUMS. See LICENSE and NOTICE.
