# Human-gated step: Run the pre-flight checks and confirm services in us-east-1

Story: F02-S01
Classification: human-gated-step

## Description
F02-S01 confirms that the Mitsui organization is ready for the POC and that the eight services the design needs exist in us-east-1 (SOW D2). The story changes the parent planning repository only (`repo: planning`). No CDK or npm rule applies (project-context.md context-5).

Most of the preparation exists already (see Relevant Files). What remains is the human gates, plus a final consistency check by the agent:

1. Soma saves the live `sts get-caller-identity` output for `CapNexusDeploymentRole` (criterion 1). `caller-identity.txt` already contains output saved 2026-12-04.
2. Mitsui (Noah Jackson or Matt Schiefelbein) confirms the Appendix B answers in writing (criterion 2). `appendix-b.md` lists all 13 answers, but several were gathered by Soma through read-only CLI calls from `166390307071`, not sent by Mitsui. The management-account items (Config recorder in the management account, question 5; STS, question 8) need Mitsui's written confirmation.
3. Soma reviews each service gap and records the design response in the RAID log (criterion 3): R-02 (Athena identity-aware workgroups) and R-03 (Claude model access). R-04 is closed.

The agent does not call AWS, does not write answers on Mitsui's behalf, and does not fill in approver, date or decision fields.

## User Story
As Soma (solution architect)
I want the pre-flight evidence complete, checked and traceable to Mitsui's written answers
So that a design gap shows up in Week 1 and not in Week 3.

## Who Performs What
| Part | Owner | Output |
|---|---|---|
| Preparation | agent | Checker `check-appendix-b.sh` and its test (exist), a confirmation-request text for Mitsui, a checklist of what is still open |
| Human step: caller identity | Soma (solution architect) | Saved `get-caller-identity` output (account ID and role name only) |
| Human step: written answers | Noah Jackson or Matt Schiefelbein (Mitsui) | Written confirmation of the Appendix B answers, especially management-account items |
| Human step: gap review | Soma | Design response per gap in `user-stories/raid-log.md` |
| Evidence and record | agent prepares, Soma completes | `user-stories/evidence/F02/preflight/`, RAID log, story status log |

## Prerequisites and Deadlines
- Story due date 2026-11-17 (already passed). Current date 2026-12-04. Report the slip in the story status log; do not change `due`.
- DEP-06 (type A+D, service availability and Claude model access) is the blocking dependency. Placeholders `aws_home_region` and `aws_allowed_regions` stay as in `user-stories/config/parameters.md`.
- CapNexus has no role in management account `463768556578`. Anything that needs it comes from Mitsui in writing (RAID I-11, D-14, D-15).
- Session credentials, keys and external IDs never go into evidence. The session name (a personal email address) and UserId stay redacted.
- Freezes (context-4) start 2026-12-14 and do not affect this story.

## Relevant Files
All confirmed to exist.
- `user-stories/features/F02-landing-zone-as-code/stories/F02-S01-preflight-and-service-availability.md`: the story, acceptance criteria and status log.
- `specs/checker-scripts/F02-S01-preflight-and-service-availability.md`: earlier plan for the checker.
- `user-stories/scripts/check-appendix-b.sh`: checker, exits 0 only when all 13 questions have a non-placeholder answer.
- `user-stories/scripts/tests/check-appendix-b.test.sh`: its tests.
- `user-stories/evidence/F02/preflight/appendix-b.md`: 13 questions with answers (last updated 2026-12-04).
- `user-stories/evidence/F02/preflight/caller-identity.txt`: caller identity evidence, redacted.
- `user-stories/evidence/F02/preflight/service-availability.md`: eight services, two `limited` (rows 7 and 8), account checks of 2026-11-30 and 2026-12-02.
- `user-stories/evidence/F02/preflight/aws-account-check.txt`, `scp-recheck-2026-12-02.txt`, `rcp-check-2026-12-02.txt`: read-only CLI output cited by the answers.
- `user-stories/raid-log.md`: R-02, R-03, R-04, I-11, D-14, D-15.
- `user-stories/dependencies/README.md`: DEP-06.
- `knowledge/Mitsui-WDA-POC-Client-Dependencies-and-Sharing-Strategy.md`: Appendix B questions, risk 17.
- `scripts/validate.sh`: planning mode runs every `check-*.sh` and test script. Frozen, not edited.

### New Files
- `user-stories/evidence/F02/preflight/mitsui-written-confirmation.md`: template (below) that records who at Mitsui confirmed which question, when, and via which message. Fields for sender, date and message reference are left blank for the person.

## Step by Step Tasks
IMPORTANT: Execute the agent tasks in order, top to bottom. Human tasks are listed for sequence only; the agent does not perform them.

### Re-verify the existing evidence (owner: agent)
- Read `appendix-b.md`, `caller-identity.txt`, `service-availability.md` and the story. List which of the three gates are still open and which evidence lines state a source and date.
- Do not edit the answers. If an answer contradicts a cited source file, report it under Notes.

### Prepare the Mitsui confirmation request (owner: agent)
- Create `mitsui-written-confirmation.md` with a table: question number, answer as recorded, answered by (Soma CLI or Mitsui), Mitsui confirmer, date, message reference. Pre-fill only the first three columns from `appendix-b.md`. Leave the last three blank.
- Add a short request text for Soma to send, listing the questions that need management-account access (5, and any others where the source is "not verified by CLI").

### Confirm the Appendix B answers in writing (owner: Noah Jackson or Matt Schiefelbein)
- Reply in writing to the questions in the request. Soma transfers the confirmer name, date and message reference into the template.

### Save the live caller identity (owner: Soma)
- Run `aws sts get-caller-identity` after assuming `CapNexusDeploymentRole`, and save account ID and role name only in `caller-identity.txt`. An entry dated 2026-12-04 is present; Soma confirms it counts as the gate output or replaces it.

### Review the gaps and record design responses (owner: Soma)
- Review service-availability rows 7 and 8. Confirm or edit the design response in RAID R-02 (F06-S06 spike, then F06-S07, DEP-27) and R-03 (model choice and a proven call in F02-S08).
- Set the RAID status to the value Soma decides.

### Record the outcome (owner: agent prepares, Soma completes)
- Prepare a status log line for the story with blanks for the date and which gates closed. Soma sets the story `status` and adds the line.

### Run the validation commands (owner: agent)
- Run the commands under Validation Commands from the repository root and report any failure.

## Evidence to Capture
| Item | Format | Location | Notes |
|---|---|---|---|
| Caller identity | text, account ID and role name only | `user-stories/evidence/F02/preflight/caller-identity.txt` | UserId and session name redacted |
| Appendix B answers | Markdown table, 13 rows | `user-stories/evidence/F02/preflight/appendix-b.md` | Each answer cites its source and date |
| Mitsui written confirmation | Markdown table | `user-stories/evidence/F02/preflight/mitsui-written-confirmation.md` | Confirmer, date, message reference. No mail content with secrets |
| Service availability | Markdown table, 8 rows | `user-stories/evidence/F02/preflight/service-availability.md` | Result and source link per row |
| Design responses | RAID rows | `user-stories/raid-log.md` | R-02, R-03 |

No secret values in any file.

## Testing Strategy
Machine-checkable: Appendix B completeness (`check-appendix-b.sh`), the checker's own tests, RAID log format (`check-raid-log.sh`) and dependency register format (`check-dependency-register.sh`). Not machine-checkable: that Mitsui's written confirmation is genuine, that the caller identity was freshly produced, and that the design responses are sound. These stay with the named people. No new tests are planned, because the new file is a template with no logic.

## Acceptance Criteria
1. When `check-appendix-b.sh` runs on `appendix-b.md`, the checker shall exit 0 with all 13 questions answered. [agent-verifiable]
2. When `check-appendix-b.sh` tests run, they shall pass for valid and invalid fixtures. [agent-verifiable]
3. The file `service-availability.md` shall list eight services, each with a result of `available`, `limited` or `missing` and a source link. [agent-verifiable]
4. The RAID log shall pass `check-raid-log.sh` and contain R-02 and R-03 with an owner, a design response and a status. [agent-verifiable]
5. When Soma saves the caller identity, `caller-identity.txt` shall contain account `166390307071` and role name `CapNexusDeploymentRole` and no keys or tokens. [human-verified]
6. When Mitsui answers the Appendix B questions, `mitsui-written-confirmation.md` shall contain the confirmer's name (Noah Jackson or Matt Schiefelbein), the date and a message reference for each question that needs management-account access. [human-verified]
7. When Soma reviews each service gap, the RAID log shall contain Soma's design response for it with the date. [human-verified]
8. If a gate remains open, then the story status log shall state which gate is open and who owns it. [human-verified]

## Validation Commands
The npm commands do not apply to a planning story (context-5). Run from the repository root:
- `bash user-stories/scripts/check-appendix-b.sh user-stories/evidence/F02/preflight/appendix-b.md` (criterion 1)
- `bash user-stories/scripts/tests/check-appendix-b.test.sh` (criterion 2)
- `grep -c '^| [1-8] |' user-stories/evidence/F02/preflight/service-availability.md` (criterion 3: the first table has rows 1 to 8)
- `bash user-stories/scripts/check-raid-log.sh` (criterion 4)
- `bash user-stories/scripts/check-dependency-register.sh`
- `bash scripts/validate.sh` (planning mode, runs all checkers and tests)

## Notes
- Assumption: the 2026-12-04 `appendix-b.md` answers that cite CLI output from `166390307071` are Soma's findings, not Mitsui's written answers. The story gate requires a written answer from Noah Jackson or Matt Schiefelbein. Question for Soma: does Mitsui's SCP and account confirmation already on record satisfy this, or is a new message needed?
- Question 5 (Config recorder in the management account) is not verifiable by CapNexus and rests on a statement by Soma. It needs Mitsui's written confirmation.
- `service-availability.md` rows 1 to 6 are `available` by documentation; the account-level calls on 2026-12-02 are allowed after the SCP change. Row 8 account-level proof is deferred to F02-S08.
- The story `status` is `in-progress`. Soma decides when to set it to done, after which `run_story.py record` applies if a submodule is involved. It is not, for this planning story.
