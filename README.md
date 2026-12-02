# teachermodel

A system for deciding who is ready to teach a technical session, on what evidence, and how instructors keep improving.
The standard is written as readable files, a deterministic engine enforces it, and people make every decision.

I built a system to run instructor clearance in my own work, then rebuilt it here on generated data so anyone can
inspect it. I have run instructor clearance this way since 2025, with 14 instructors; the system that now runs it is
in a separate private repository that shares no data with this one. Nothing real has run on this rebuild, by design.
Every screenshot below comes from this repository's code, run over 26 simulated weeks with 15 generated instructors.

![The clearance matrix: one row per instructor, one column per unit and delivery mode](docs/images/clearance-matrix.png)

## A walk through the system

Each stop shows what a person sees, then the files that make it work.

### 1. Who may teach what

The clearance matrix answers the question a programme asks first. Each cell is a decision, for one instructor, one unit
and one delivery mode, with its expiry and the two people who made it (above).

To be cleared, an instructor needs at least two observations by two different calibrated observers, one of them a full
observation of a lead delivery, and a passed dry run for that unit and mode. No domain may average below 2, and the
overall mean must reach 3. A clearance lasts 12 months.

**Read:** [`standards/rules.yaml`](standards/rules.yaml) holds these values, and `clearance_check` in
[`src/teachermodel/rules.py`](src/teachermodel/rules.py) applies them.

### 2. How teaching is scored

Observers score five domains against behavioural anchors: technical depth, prior-knowledge diagnosis, conceptual
questioning, live-lab facilitation, and remote and inclusive delivery. They score blind: neither observer sees the
other's scores until both have submitted.

![An observation form with the rubric's anchors](docs/images/observation-form.png)

**Read:** [`standards/rubric.yaml`](standards/rubric.yaml) for the anchors,
[`standards/framework.yaml`](standards/framework.yaml) for the domains, and
[`standards/dry-run-protocol.md`](standards/dry-run-protocol.md) for the rehearsal every session passes.

### 3. Two clearers decide

The evidence comes to two clearers separately, and neither sees the other's decision. If they differ, the head of
training resolves it. Each sign-off pins the hash of the evidence it approved, so a decision can always be traced to
what the person saw.

![A clearer's decision page, with the evidence behind it](docs/images/clearer-decision.png)

**Read:** [`standards/workflows/clearance.yaml`](standards/workflows/clearance.yaml), and `teachermodel history` rebuilds
any clearance's full story from the event log.

### 4. Keeping the judges honest

Observers qualify by scoring a recording against reference scores, within one point on 90% of items and exact on 60%,
and they renew every six months. Each quarter, 10% of live observations are scored again from the recording.

![A calibration exercise, scored on the same rubric](docs/images/calibration.png)

**Read:** [`standards/workflows/calibration.yaml`](standards/workflows/calibration.yaml) and
[`standards/workflows/audit.yaml`](standards/workflows/audit.yaml).

### 5. Results lead to coaching

Lab results arrive as aggregates per delivery, so no learner is identified. Two deliveries in a row scoring 10 points or
more below the cohort baseline raise a quality trigger. A delivery with fewer than 15 learners assessed is not counted. A
trigger intensifies coaching from quarterly to monthly. It never benches anyone by itself.

![The quality review: an instructor's deliveries against baseline, with the triggers raised](docs/images/quality-review.png)

**Read:** [`standards/coaching-protocol.md`](standards/coaching-protocol.md),
[`standards/workflows/quality.yaml`](standards/workflows/quality.yaml) and
[decision 0005](docs/decisions/0005-performance-management-separation.md), which keeps scores inside the training
function: managers see clearance status, never scores.

### 6. Instructors see their own record

Every instructor can read their whole record and reply to any decision on it, or appeal.

![An instructor's record: clearances and observations](docs/images/instructor-record.png)

**Read:** [decision 0021](docs/decisions/0021-instructor-replies-and-appeals.md) and
[`standards/workflows/rights.yaml`](standards/workflows/rights.yaml).

## Follow one rule from end to end

Take the two observers a clearance needs. It is the shortest way to see how the repository fits together:

1. **The finding:** [the evidence summary](docs/evidence/2026-10-23-ttt-evidence-summary.md) reports that a second
   observer adds more reliability than a second lesson with the same observer (Ho & Kane 2013).
2. **The policy:** [decision 0002](docs/decisions/0002-strong-evidence-only.md) lets only findings rated strong change a
   rule. This finding was adopted as strong, then re-graded moderate on 3 November 2026, and the evidence summary records
   that the observation, calibration and audit rules do not yet meet decision 0002.
3. **The value:** `min_distinct_observers: 2` in [`standards/rules.yaml`](standards/rules.yaml).
4. **The enforcement:** `clearance_check` in [`src/teachermodel/rules.py`](src/teachermodel/rules.py), a pure function
   with no model in the path.
5. **The proof:** `test_one_observer_twice_is_not_enough` in [`tests/test_rules.py`](tests/test_rules.py). The test
   names state the policy.

## Where things are

| Folder | What it holds | Start with |
| --- | --- | --- |
| [`docs/specs/`](docs/specs/) | The specification: purpose, roles, workflows and acceptance criteria | [Spec v0.2](docs/specs/2026-10-23-instructor-development-spec-v0.2.md) |
| [`standards/`](standards/) | The standard as editable files. Where these and the spec differ, these win | [`rules.yaml`](standards/rules.yaml), [`rubric.yaml`](standards/rubric.yaml) |
| [`standards/workflows/`](standards/workflows/) | One file per workflow: onboarding, observation, dry run, clearance, calibration, audit, coaching, quality, bench | [`clearance.yaml`](standards/workflows/clearance.yaml) |
| [`src/teachermodel/`](src/teachermodel/) | The rules engine, command line, sign-off pages and views | [`rules.py`](src/teachermodel/rules.py) |
| [`contracts/`](contracts/) | JSON Schemas for every event and import | [`staffing-check.schema.json`](contracts/staffing-check.schema.json) |
| [`tests/`](tests/) | 2,539 tests | [`test_rules.py`](tests/test_rules.py) |
| [`docs/decisions/`](docs/decisions/) | 34 decision records, each with its context and reasons | [0002](docs/decisions/0002-strong-evidence-only.md), [0005](docs/decisions/0005-performance-management-separation.md) |
| [`docs/evidence/`](docs/evidence/) | The research behind the rules, graded | [Evidence summary](docs/evidence/2026-10-23-ttt-evidence-summary.md) |
| [`docs/train-the-trainer/`](docs/train-the-trainer/) | Five 90-minute sessions with run sheets and learner guides, each ending in recorded evidence | [Course design](docs/train-the-trainer/DESIGN.md) |
| [`docs/plans/`](docs/plans/) | How it was built, phase by phase | [Phase plan](docs/plans/phase-plan.md) |

## Run it

On Windows, with Python 3.10 or later:

```powershell
py -m venv .venv; .venv\Scripts\activate
py -m pip install -e . pytest
teachermodel validate
py -m pytest tests/test_rules.py
```

The last line runs the rules alone. The full suite, `py -m pytest`, took about 19 minutes on one process when last timed.

To build the demo store and rebuild every screenshot above (about 25 minutes the first time):

```powershell
py -m pip install -e ".[browser]"; py -m playwright install chromium
py scripts/capture_screenshots.py
```

`teachermodel --help` lists every command, including the staffing check a programme calls before it books an instructor
(exit 0 ok, 3 warn, 2 block).

## Data rules

Personal data (names, evidence notes, recording links) never enters git. It lives in a private store outside any working
tree, set by `TEACHERMODEL_PRIVATE_DIR` ([decision 0006](docs/decisions/0006-private-store-location-and-backup.md)). The
event log carries references only, and pages and views show instructor ids, never names.

The plan and several decisions list what a live deployment would still need, such as IT setup and legal review. They
describe that deployment, not work under way here.

## How it was built

Built with Claude Code. I set the design and made the decisions, which the decision records name; the tests check the
result. Models may help people prepare and find evidence, but they never score, clear or decide.

## Licence

[Apache 2.0](LICENSE).
