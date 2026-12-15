# CoverageClock v0.1.0

See exactly when your incident-response retainer lacks a tested activation team. CoverageClock joins contracted weekly coverage, the planned staffing roster and each team's latest saved drill receipt. Coverage is credited only where a team is scheduled and its latest drill passed within the declared timeframe.

Run `python coverage_clock.py example.json` with Python 3.10+. The fixture is an example. Supply your own `as_of` date, `max_age_days`, `promises` rows (lane, weekday, start, end), `staffing` rows (same fields plus team), and `drills` rows (team, date, result, receipt). Monday is 0; UTC minute offsets run from 0 to 1440. Intervals are half-open; split overnight windows into two lines. Keep exactly one latest drill per team and use opaque identifiers. This checks the declared roster, not whether somebody actually answers or works a shift.

Exit 0 fully verified plan, 1 coverage gaps, 2 malformed inputs. JSON gaps give exact uncovered UTC intervals and minutes by lane/day. No notification or incident dispatch occurs.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
