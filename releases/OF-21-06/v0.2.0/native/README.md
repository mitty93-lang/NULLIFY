# NULLIFY CourseWeave v0.1.0

CourseWeave turns training and assessment exports into a course plan for each employee role. Workforce leads can assign missing courses, spot obsolete courses and renew expired training without rechecking every record by hand. Teams can audit the rules or adapt them to their own learning management exports. This software is distributed under the included NULLIFY Attribution License.

## Quick start

Extract the release ZIP. Use Python 3.10+ on Windows, macOS or Linux:

```sh
python course_weave.py example-curriculum.json example-roster.csv example-transcript.csv --as-of 2026-12-13
```

The JSON lists training actions by pseudonymous person ID and totals by role. In the example, `learner-1` needs the current evidence course version; `learner-2` needs to reassess the privacy course. The example result is included as `example-result.json`. Run `python -m unittest -v` to repeat the tests.

## Use your own exports

- Curriculum JSON: two objects, `roles` and `courses`. Each role maps to required course IDs. Each course supplies `version`, a list of `skills`, minimum `passing_score` (0–100), `valid_days` and training `minutes`. See the example for exact shapes.
- Roster CSV: `person_id,role_id`. Repeat a person with different roles to merge their curriculum. Use identifiers instead of full names.
- Transcript CSV: `person_id,course_id,version,completed_on,score`. Dates use YYYY-MM-DD. Only attendance/completion records on or before the as-of date count. Duplicated evidence is read once and rows outside the current roster or course set are reported as ignored.
- A current-version passing result stays valid until the validity interval ends, even after a later failed retest. Reports distinguish assignment, obsolete version, failing assessment and expired training. A course counts once per person, even if two roles require it. Role summaries count each role's requirements.
- Nothing is written to an LMS. Redirect stdout to save the JSON in your own authorized workspace. Exit code 2 means an input was rejected; no partial report is emitted.

**Catalogue:** OF-21-06 Role-based professional training.  
**Project creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.  
**Development assistance:** Clueweld.
