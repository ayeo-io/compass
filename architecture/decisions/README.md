# Architecture Decision Records - Compass Framework

This directory contains Compass's own Architecture Decision Records (ADRs).
These are the founding decisions that define how the framework itself works and
why. Every framework-touching issue should read these before proposing changes
to the pipeline, routing, guardrails, strategies, or role model.

## Why ADRs matter here

Compass is a framework that recommends ADRs for adopting projects. These ADRs
are Compass using ADRs for its own decisions: the framework's own structural
decisions are recorded here as first-class artifacts, not buried in git history
or living only in conversation.

The architect agent reads these ADRs when consulting on a framework-touching
issue. When it cites "ADR-001" or "ADR-003", it is citing a decision
recorded in this directory.

## Numbering convention

ADRs are numbered sequentially: `ADR-001`, `ADR-002`, `ADR-003`, …

Rules:
- Numbers are **never reused**. If an ADR is superseded, the old number and
  file remain (with `status: superseded`). The new ADR gets the next available
  number.
- Numbers are **per-tree**. Compass's `architecture/decisions/` numbering
  starts at ADR-001. An adopting project's `architecture/decisions/` also
  starts at ADR-001 - these are different trees, different sequences.
- **Supersession** is via the `superseded_by` field, not by renumbering. If
  ADR-003 is replaced by a new decision, ADR-003 gains `superseded_by: ADR-007`
  and ADR-007 gains `supersedes: ADR-003`. The chain is navigable in both
  directions.
- The `compass adr new <slug>` subcommand assigns the next sequential number
  and registers the file here. In a multiagent orchestration with concurrent
  worktrees, two subtasks may produce the same number - the orchestrator
  resolves the conflict at integration by renumbering one side.

## Index

| ID | Title | Status | Principles covered |
|---|---|---|---|
| [ADR-001](ADR-001-judgement-and-mechanism-are-separated.md) | Judgement and mechanism are separated | accepted | Inv-1 (readings are sole judgement field), Inv-7 (mechanism is deterministic) |
| [ADR-002](ADR-002-framework-grows-by-adding-artifacts-not-rules.md) | The framework grows by adding artifacts and lenses, not by adding guardrails or routing dimensions | superseded by ADR-033 | Inv-2 (five guardrails), Inv-3 (adaptive routing untouched) |
| [ADR-003](ADR-003-flow-advises-but-never-gates.md) | Flow advises but never gates | accepted | Inv-4 (Flow advises, never gates) |
| [ADR-004](ADR-004-one-spec-many-lenses.md) | One spec, many lenses; the lens annotates, never forks | accepted | Inv-5 (one spec, many lenses) |
| [ADR-005](ADR-005-state-lives-on-disk.md) | State lives on disk; conversation reconstructs from artifacts | accepted | Inv-6 (persistence over conversation) |
| [ADR-006](ADR-006-backward-compat-is-non-negotiable.md) | Backward compat is non-negotiable | accepted | Inv-8 (backward compat for projects without new surfaces) |
| [ADR-007](ADR-007-conditional-gate-promotion-via-floors.md) | Gates may be conditionally promoted from advisory to blocking via routing-policy floors; advisory gates write evidence but do not block Land | accepted | RP-REQUIRE-001/002, verify.analyze (advisory-by-default lifecycle) |
| [ADR-008](ADR-008-cross-task-derived-artifacts.md) | Cross-task derived artifacts are generated from landed task scenarios at Land time; the derivation is reconstructible, idempotent, and never a source-of-truth | accepted | Inv-5, Inv-6, Inv-8 (living spec, derived at Land, silent overwrite contract) |
| [ADR-009](ADR-009-fitness-functions-are-project-guardrails.md) | Architectural fitness functions are project guardrails, not framework guardrails | accepted | Inv-2 (five guardrails), Inv-8 (backward compat; nothing-to-check pass on zero declarations), ADR-007 reuse (verify.architecture floor promotion) |
| [ADR-010](ADR-010-governance-layers-rather-than-copies.md) | Project governance should layer over framework defaults rather than copy them | accepted | Inv-8 (backward compat - a file with no `extends:` must keep working); supersedes nothing, complements the drift-detection work |
| [ADR-011](ADR-011-enforced-file-types-are-project-configurable.md) | Which file types need a red should be project-configurable, not a fixed list | accepted | Inv-8 (backward compat - a project that configures nothing keeps today's behaviour); same floor-plus-opt-in shape as ADR-010 |
| [ADR-012](ADR-012-the-v2-vocabulary-freeze.md) | The v2 vocabulary is frozen - industry words only, enforced by the build; post-freeze changes need a decision record | accepted | governance/terminology.yml + tests/test_terminology.py (the ratchet); ADR-006 (break paid once behind a major version) |
| [ADR-013](ADR-013-vendored-third-party-code.md) | Compass may redistribute third-party code inside the plugin, and a bundled copy takes precedence over any system copy | accepted | Inv-8 (backward compat - TRC-F4/TRC-F5 hold no behaviour change); ADR-002 (no new guardrail or routing dimension added) |
| [ADR-014](ADR-014-retired-names-are-removed-at-the-major-version.md) | Retired names are removed at the major version rather than carried as redirects | superseded by ADR-019, ADR-020 | Inv-8 (backward compat - the break is paid once, behind a major version, per ADR-006); enables ADR-015 |
| [ADR-015](ADR-015-the-vocabulary-scan-covers-code-positions.md) | The vocabulary scan covers code positions, not only prose | superseded by ADR-018 | ADR-012 (the v2 vocabulary freeze - the scan is its enforcement); depends on ADR-014 |
| [ADR-016](ADR-016-id-codes-are-part-of-the-frozen-vocabulary.md) | Id prefixes are part of the frozen vocabulary, and routing rule ids say routing policy rather than guardrail | accepted | ADR-012 (extends the freeze from terms to codes); ADR-006 (the read side stays tolerant) |
| [ADR-017](ADR-017-an-identifier-is-a-key-not-jargon.md) | An identifier is a key, not jargon - attach its meaning, never delete the id | accepted | ADR-012 (amends a frozen `banned:` entry); ADR-016 (states the rule for using the prefixes it defines) |
| [ADR-018](ADR-018-the-scan-reads-every-position-by-default.md) | The vocabulary scan reads every position by default; an exclusion must be declared and reasoned | accepted | supersedes ADR-015; ADR-012 (the freeze this enforces); ADR-014 (removing retired names made it possible) |
| [ADR-019](ADR-019-retired-names-carry-redirects-once-there-are-adopters.md) | Retired names carry redirects once there are adopters | superseded by ADR-024 | supersedes ADR-014's redirect rule; ADR-006 (backward compat within a major version); ADR-015 (a retired name must not be a live teaching surface) |
| [ADR-020](ADR-020-the-archive-is-migrated-not-frozen.md) | The archive is migrated, not frozen | accepted | supersedes ADR-014's "archive as written" clause; ADR-006 (read-side compatibility) |
| [ADR-021](ADR-021-a-release-narrative-guard-retires-with-its-release.md) | A release narrative guard retires with its release | accepted | governance/strategies.md S10 (a guard is accepted on a demonstrated failure) |
| [ADR-022](ADR-022-the-issue-record-is-a-manifest.md) | The issue record is a manifest | accepted | amends ADR-012 (the freeze); ADR-006 (backward compat); ADR-020 (the archive is migrated on read) |
| [ADR-023](ADR-023-the-vocabulary-is-measured-against-anthropics-docs.md) | Where a term has a counterpart in Anthropic's platform docs, Compass uses their word with their meaning; otherwise plain English with no competing meaning | accepted | amends ADR-012 (the freeze, which had no reference text); ADR-015 (a retired name in printed output survives a green scan); ADR-019 (redirect stubs); ADR-020 (archive migrated on read); ADR-022 (a decision record keeps the words it was decided in) |
| [ADR-024](ADR-024-what-compass-owes-an-unobserved-adopter.md) | What Compass owes an unobserved adopter: a migration path, not a redirect - retired names are removed at the major version and redirects are not carried on an inferred adopter population | accepted | supersedes ADR-019 (which inferred a non-empty population from publication); ADR-006 (the principle, untouched - the break is paid at a major version); ADR-020 (the read-side rename tables stay because the archive needs them); Inv-8 (the no-op promise is carried forward and separated from migration compatibility) |
| [ADR-025](ADR-025-the-printed-plan-and-the-recorded-run-are-the-multiagent-interface.md) | The printed plan and the recorded run are the multiagent interface: Compass provisions, prints and records, the host launches the agents, and `multiagent-run-recorded` reads the record | accepted | answers `swarm-dispatch-is-a-protocol-not-a-script`; builds on the subtask record of `orchestrator-loop-hardening` |
| [ADR-026](ADR-026-ship-commit-lands-and-derives-the-living-spec.md) | `ship-commit` lands every issue and derives the living spec; `integrate.sh` only merges and runs the combined regression | accepted | amends ADR-008's first rule (where the derivation runs); needed by ADR-025's staged waves |
| [ADR-027](ADR-027-settled-decisions-are-a-ledger.md) | Settled product decisions are a ledger of immutable entries in `governance/decisions/`, recorded by the person who made them and checked against a base ref | accepted | answers `decisions-ledger`; additive under ADR-006 |
| [ADR-028](ADR-028-cli-ships-as-a-directory.md) | The Compass CLI ships as a directory, not as a single-file archive; Python 3.10 or later stays a requirement, said at install and session start | accepted | answers `python-dependency-said-early` |
| [ADR-029](ADR-029-project-lessons-are-advice-data.md) | Project lessons are advice kept as data, injected under their own 150-word cap and never read by a check | accepted | answers `project-lessons`; additive under ADR-006 |
| [ADR-030](ADR-030-compass-run-starts-host-sessions.md) | compass run is the one verb that starts a host session | accepted | answers `headless-runner`; a bounded exception to ADR-025 |
| [ADR-031](ADR-031-delivery-record-in-a-second-repository.md) | The delivery record is kept in a second, private repository, synced at every landing | accepted | answers `delivery-record` |
| [ADR-032](ADR-032-rival-names-in-an-off-github-key.md) | Rival product names are held in an off-GitHub key and kept out by hashed matching | proposed | answers `rival-names-never-committed`; keeps ADR-031's record clean |
| [ADR-033](ADR-033-projects-add-checks-gates-and-dimension-values-as-data.md) | Projects add checks, gates and assessment-dimension values as data; the five guardrails and the shipped core stay framework-owned and locked | accepted | supersedes ADR-002; Inv-2 and Inv-3 reworded; ADR-009 (project checks already exist); accepts ADR-010 |
| [ADR-034](ADR-034-derive-only-the-branchs-landed-issues.md) | Derive the living spec from the landed issues on the branch | accepted | narrows ADR-008 rule 2; amends ADR-026 |
| [ADR-035](ADR-035-delivery-approaches-stages-and-modes-are-configuration.md) | Delivery approaches, stages and modes are configuration data | accepted | extends ADR-010 and ADR-033 |
| [ADR-036](ADR-036-an-issue-runs-against-a-stored-generation.md) | An issue runs against a stored generation of its configuration | accepted | mechanism 1 of ADR-033 |
| [ADR-037](ADR-037-configuration-changes-are-classified-by-effect.md) | A configuration change is classified by its effect over the assessment grid | accepted | mechanism 3 of ADR-033 |
| [ADR-038](ADR-038-check-implementations-carry-versions.md) | Check implementations carry versions, and a major change refuses rather than reinterprets | accepted | mechanism 2 of ADR-033 |
| [ADR-039](ADR-039-waivers-locks-and-unlocks.md) | Waivers, locks and unlocks: who may depart from the shipped default | accepted | mechanism 4 of ADR-033; narrows ADR-033's lock list |
| [ADR-040](ADR-040-stable-ids-live-in-one-module.md) | Stable ids live in one registered constants module | accepted | with ADR-035 |
| [ADR-041](ADR-041-the-configuration-vocabulary.md) | The configuration vocabulary, amending ADR-012 | accepted | amends ADR-012 |
| [ADR-042](ADR-042-shipped-defaults-live-in-a-preset-directory.md) | Shipped defaults live in a preset directory | accepted | with ADR-010 and ADR-033 |
| [ADR-043](ADR-043-a-project-has-one-configuration-file.md) | A project has one configuration file, compass.yml | accepted | with ADR-042 |
| [ADR-044](ADR-044-vocabulary-and-cli-naming.md) | Vocabulary and CLI naming: one meaning per word, noun-verb verbs, aliases only for released verbs until 7.0.0 | accepted | amends ADR-012 and ADR-024; with ADR-006 and ADR-014 |
| [ADR-045](ADR-045-the-issue-lifecycle-is-derived-from-records.md) | The issue lifecycle is derived from records: stored `backlog` or `done`, the rest derived, manifest schema 3.0 | accepted | with ADR-005 and ADR-044 |
| [ADR-046](ADR-046-the-delivery-board-is-one-data-set-with-one-renderer-per-output.md) | The delivery board is one data set with one renderer per output; `--json` is additive within a major version | accepted | with ADR-044 and ADR-045 |
| [ADR-047](ADR-047-generated-views-are-written-to-one-stable-file-per-checkout-in-the-system-temp-folder.md) | Generated views are written to one stable file per checkout in the system temp folder | accepted | with ADR-036 |
| [ADR-048](ADR-048-reading-issue-state-across-worktrees.md) | Reading issue state across worktrees, skipping what is done here | accepted | with ADR-005 and ADR-046 |
| [ADR-049](ADR-049-bulk-manifest-reads-use-a-parse-cache-keyed-on-content.md) | Manifests read in bulk use a parse cache keyed on content, used by `compass flow` only | accepted | within ADR-013; with ADR-003 and ADR-005 |
| [ADR-050](ADR-050-artifact-status-is-written-by-stage-exits-and-by-a-persons-approval.md) | Artifact status is written by stage exits and by a person's approval | accepted | amends ADR-012; with ADR-006, ADR-022, ADR-026, ADR-039, ADR-044 and ADR-045 |
| [ADR-051](ADR-051-rendered-blocks-are-derived-in-place-and-checked.md) | Rendered blocks are derived in place and checked | accepted | amends ADR-012 and ADR-044; with ADR-008, ADR-036, ADR-046 and ADR-047 |
| [ADR-052](ADR-052-the-parse-cache-serves-the-render-as-well-as-flow.md) | The parse cache serves the render as well as flow | accepted | widens ADR-049; with ADR-003 and ADR-051 |
| [ADR-053](ADR-053-the-artifact-catalogue-describes-each-document.md) | The artifact catalogue describes each document | proposed | extends ADR-035; changes ADR-050 decision 1 (`stage` is required); with ADR-036 and ADR-037 |
| [ADR-054](ADR-054-an-artifact-kind-can-repeat-keyed-by-round.md) | An artifact kind can repeat, keyed by round | proposed | extends ADR-022; with ADR-040 and ADR-050 |
| [ADR-055](ADR-055-every-approach-records-its-delivery-approach-with-justifications.md) | Every approach records its delivery approach, with a justification for each assessed value | proposed | extends ADR-001 and ADR-022; with ADR-036, ADR-037 and ADR-053 |
| [ADR-056](ADR-056-the-migrate-maps-documents-by-a-table-and-registers-before-it-moves.md) | The migrate maps documents by a table, renames reviews by a round rule, and registers a document before it moves it | proposed | extends ADR-006 and ADR-020; with ADR-022, ADR-051 and ADR-054 |
| [ADR-057](ADR-057-derived-views-go-to-github-one-way-behind-a-refusal-check.md) | Derived views go to GitHub one way, behind a refusal check | accepted | with ADR-005, ADR-006, ADR-044 and ADR-051 |
| [ADR-058](ADR-058-the-readiness-floor-caps-autonomous-work.md) | The readiness floor caps autonomous work | accepted | uses ADR-006's major-version provision; with ADR-003 and ADR-036 |
| [ADR-059](ADR-059-readiness-signals-are-a-versioned-catalogue.md) | Readiness signals are a versioned catalogue | accepted | extends ADR-033, ADR-035 and ADR-038; with ADR-037 and ADR-039 |
| [ADR-060](ADR-060-readiness-is-a-per-checkout-record-the-manifest-summarises.md) | Readiness is a per-checkout record that the manifest summarises | accepted | with ADR-005 and ADR-036 |
| [ADR-061](ADR-061-measuring-a-repository-runs-project-commands-under-the-trust-order.md) | Measuring a repository runs project commands under the trust order | proposed | with ADR-009 and ADR-025 |
| [ADR-062](ADR-062-a-dependency-is-a-manifest-field-and-the-block-is-derived.md) | A dependency between issues is a manifest field, and the block it causes is derived | accepted | extends ADR-045 and ADR-052 decisions 2 and 3; narrows ADR-003's follow-on note; with ADR-006, ADR-046 and ADR-048 |
| [ADR-063](ADR-063-checkpoint-outcomes-and-session-usage-are-stored-and-the-autonomy-and-cost-figures-are-derived.md) | Checkpoint outcomes and session usage are stored, and the autonomy and cost figures are derived | accepted | extends ADR-045 and ADR-051; follows ADR-050's `artifact-approval` precedent; with ADR-006, ADR-026, ADR-031, ADR-036 and ADR-048 |
| [ADR-064](ADR-064-the-document-set-gains-named-sections-and-section-checks-never-judge-an-earlier-catalogue.md) | The document set gains named sections, and the section checks never judge an earlier catalogue | accepted | extends ADR-051 and ADR-053; settles ADR-055 decision 9; with ADR-006, ADR-033, ADR-036, ADR-038 and ADR-050 |
| [ADR-065](ADR-065-regular-issues-owe-an-intent-and-shipping-issues-record-a-release-line.md) | Regular issues owe a lightweight intent, and every shipping issue records a release line its landing needs | accepted | extends ADR-026, ADR-035 and ADR-053; follows ADR-063's landing-refusal precedent; with ADR-034, ADR-036, ADR-039, ADR-044 and ADR-051 |
| [ADR-066](ADR-066-an-approval-names-its-subject-and-guardrail-5-counts-only-an-approval-given-for-it.md) | An approval names its subject, and guardrail 5 counts only an approval given for it | accepted | extends ADR-038 and ADR-063; with ADR-006 and ADR-039 |
| [ADR-067](ADR-067-word-limits-are-catalogue-obligations-and-a-low-level-design-is-one-document-per-work-unit.md) | Word limits are catalogue obligations, the design-size check never judges an earlier catalogue, and a low-level design is one registered document per work unit | accepted | extends ADR-053 and ADR-054; follows ADR-064; with ADR-006, ADR-033, ADR-036, ADR-038, ADR-044 and ADR-050 |
| [ADR-068](ADR-068-a-person-approves-inside-claude-code-through-an-event-the-model-cannot-raise.md) | A person approves inside Claude Code through an event the model cannot raise, and the agent only requests | accepted | amends ADR-050 decision 2; with ADR-006 and ADR-066 |
| [ADR-069](ADR-069-a-person-can-delegate-approvals-to-a-named-agent-for-a-stated-time-and-scope.md) | A person can delegate approvals to a named agent for a stated time and scope | accepted | amends ADR-068 decision 1; amended by ADR-077 (decisions 1, 2, 3 and 5); with ADR-038 and ADR-066 |
| [ADR-070](ADR-070-role-is-not-an-assessment-dimension-and-documents-on-disk-bring-the-claims-gate-and-the-intent-block.md) | Role is not an assessment dimension, and the documents on disk bring the claims gate and the intent block | proposed | narrows ADR-004 and ADR-007; with ADR-001, ADR-006, ADR-036 and ADR-037 |
| [ADR-071](ADR-071-a-one-unit-breakdown-is-recorded-from-the-distribution-maps-units-line.md) | A one-unit breakdown is recorded from the distribution map's units line | proposed | amends ADR-025; with ADR-006, ADR-038 and ADR-050 |
| [ADR-072](ADR-072-a-project-scoped-design-decision-needs-a-record-and-regular-and-hotfix-owe-a-review-and-a-bug-report.md) | A project-scoped design decision needs a decision record before it lands, and the regular and hotfix approaches owe a review and a bug report | proposed | with ADR-036 and ADR-037 |
| [ADR-073](ADR-073-a-list-parameter-tightens-by-superset-and-narrowing-it-is-a-waiver.md) | A list parameter tightens by superset; narrowing it is a waiver | accepted | amends ADR-037 and ADR-064 for `trigger_paths` and `trigger_contents` of `contracts-declared` only; with ADR-039 |
| [ADR-074](ADR-074-the-tree-being-edited-names-the-issue-that-judges-an-edit.md) | The tree being edited names the issue that judges an edit | accepted | extends ADR-005 and ADR-063; amended by ADR-078 (decisions 1 and 8); with ADR-006 and ADR-048 |
| [ADR-075](ADR-075-a-readiness-commands-process-group-stops-with-sigterm-then-sigkill-after-two-seconds.md) | A readiness command's process group stops with SIGTERM, then SIGKILL after two seconds | accepted | amends ADR-061 decision 5; with ADR-009 and ADR-025 |
| [ADR-076](ADR-076-execution-profile-manifests.md) | Execution profiles are committed in a top-level profiles folder, with two new terms | proposed | extends ADR-012 rule 4; with ADR-072 |
| [ADR-077](ADR-077-delegations-cover-the-typing-session-until-revoked.md) | Delegations cover the typing session until revoked | accepted | amends ADR-069 decisions 1, 2, 3 and 5; with ADR-068 and ADR-038 |
| [ADR-078](ADR-078-a-bash-call-is-judged-by-the-worktree-its-working-folder-is-in.md) | A Bash call is judged by the worktree its working folder is in | accepted | amends ADR-074 decisions 1 and 8; with ADR-005 and ADR-063 |
| [ADR-079](ADR-079-the-s17-block-is-stored-once-and-replaced-only-by-a-re-assess.md) | The acceptance strategy block is stored once and replaced only by a re-assess | accepted | |
| [ADR-080](ADR-080-red-and-green-records-name-their-loop-and-an-absent-loop-reads-as-inner.md) | Red and green records name their loop, and an absent loop reads as inner | accepted | with ADR-079 and ADR-064 |
| [ADR-081](ADR-081-a-stage-1-red-before-implement-writes-no-marker.md) | A stage 1 red before implement writes no marker | accepted | with ADR-050 and ADR-080 |
| [ADR-082](ADR-082-an-outer-loop-record-has-its-own-file.md) | An outer-loop record has its own file | accepted | with ADR-080 and ADR-081 |
| [ADR-083](ADR-083-the-stage-2-and-3-reviews-are-checkpoints-listed-only-where-the-strategy-applies.md) | The stage 2 and 3 reviews are checkpoints, listed only where the strategy applies | accepted | extends ADR-063; with ADR-079 |
| [ADR-084](ADR-084-each-loop-keeps-its-own-run-count.md) | Each loop keeps its own run count | accepted | with ADR-080 and ADR-082 |
| [ADR-085](ADR-085-an-outer-loop-green-names-its-candidate-and-client.md) | An outer-loop green names its candidate and client | accepted | with ADR-080 and ADR-084 |
| [ADR-086](ADR-086-isolation-and-layering-records-are-written-only-by-their-commands.md) | Isolation and layering records are written only by their commands | accepted | with ADR-064, ADR-082 and ADR-085 |
| [ADR-087](ADR-087-a-runner-that-is-not-pytest-writes-its-junit-report-where-compass-names-it.md) | A runner that is not pytest writes its JUnit report where Compass names it | accepted | with ADR-081 and ADR-086 |
| [ADR-088](ADR-088-each-scenario-needs-a-red-before-its-first-green.md) | Each scenario needs a red before its first green | accepted | with ADR-038, ADR-081 and ADR-082 |
| [ADR-089](ADR-089-red-and-green-records-hold-sha256-digests-of-their-files.md) | Red and green records hold SHA-256 digests of their files | accepted | with ADR-038, ADR-086 and ADR-088 |
| [ADR-090](ADR-090-compass-runs-in-one-session-with-no-stage-agents.md) | Compass runs in one session with no stage agents | accepted | with ADR-030, ADR-071, ADR-076 and ADR-078 |
| [ADR-091](ADR-091-compass-needs-only-the-acceptance-criteria.md) | Compass needs only the acceptance criteria | accepted | with ADR-026, ADR-050, ADR-051, ADR-064, ADR-067 and ADR-090 |
| [ADR-092](ADR-092-compass-runs-one-path-of-four-stages.md) | Compass runs one path of four stages and assess selects the evidence | accepted | with ADR-062, ADR-063, ADR-079, ADR-083, ADR-088, ADR-090 and ADR-091 |
| [ADR-093](ADR-093-compass-keeps-only-what-a-reviewer-of-one-change-needs.md) | Compass keeps only what a reviewer of one change needs | accepted | with ADR-047, ADR-090, ADR-091 and ADR-092 |
| [ADR-094](ADR-094-compass-runs-one-fixed-check-set.md) | Compass runs one fixed check set | accepted | supersedes in part ADR-010 (layers), ADR-033 (the classifier and locks), ADR-035 (`extends:`, floors and locks), ADR-037 (the classifier), ADR-039 (locks and entry waivers), ADR-042 (the preset directory), ADR-043 (git parent pins) and ADR-073; with ADR-036, ADR-038, ADR-090, ADR-091, ADR-092 and ADR-093 |
| [ADR-095](ADR-095-compass-reads-the-ship-approval-from-the-merged-pull-request.md) | Compass reads the ship approval from the merged pull request | accepted | with ADR-066, ADR-069, ADR-077, ADR-089, ADR-092 and ADR-094 |
| [ADR-096](ADR-096-the-issue-record-ships-with-the-code.md) | The issue record ships with the code | accepted | with ADR-089, ADR-094 and ADR-095 |
| [ADR-097](ADR-097-resident-text-stays-under-600-words-and-each-refusal-names-its-fix.md) | Resident text stays under 600 words and each refusal names its fix | accepted | with ADR-091, ADR-093 and ADR-094 |
| [ADR-098](ADR-098-compass-migrate-moves-an-8x-project-and-the-legacy-readers-end.md) | Compass migrate moves an 8.x project and the legacy readers end | accepted | with ADR-088, ADR-092, ADR-094, ADR-096 and ADR-097 |
| [ADR-099](ADR-099-compass-keeps-the-record-itself-and-a-change-takes-two-commands.md) | Compass keeps the record itself and a change takes two commands | accepted | with ADR-092, ADR-094, ADR-095 and ADR-096 |
| [ADR-100](ADR-100-one-request-and-one-typed-approval-where-a-change-owes-two-approvals.md) | One request and one typed approval where a change owes two approvals | accepted | with ADR-068, ADR-095 and ADR-099 |

## Principle → ADR mapping

Compass holds eight architectural invariants. The table below is where they are
defined; everything else in `architecture/` cites them by id. Six ADRs cover
them:

| Invariant | Principle statement | ADR |
|---|---|---|
| Inv-1 | Assess is mandatory; the manifest's `assessment:` is the only judgement field | ADR-001 |
| Inv-2 | Five framework guardrails (G1-G5), locked; a project check or gate is not a guardrail and gets no G number | ADR-033 |
| Inv-3 | The shipped delivery approaches and assessment dimensions change only by a framework decision; a project's additions are data, and loosening the default needs an approved waiver | ADR-033 |
| Inv-4 | Flow (cross-task signals) advises; it never gates or mutates | ADR-003 |
| Inv-5 | One spec (`acceptance-criteria.md`), many roles; roles annotate, never fork | ADR-004 |
| Inv-6 | Every mechanism output is a named file on disk (persistence over conversation) | ADR-005 |
| Inv-7 | The mechanism is deterministic; given the same inputs, the same outputs | ADR-001 |
| Inv-8 | Backward compat: every new mechanism no-ops on projects that haven't adopted it | ADR-006 |

## Authoring a new ADR

Use `compass adr new <slug>` or copy `templates/architecture/decisions/ADR-template.md`.
Required frontmatter fields: `id`, `title`, `status`, `date`, `supersedes`,
`superseded_by`. Required sections: Context, Decision, Alternatives considered,
Consequences, References.

A decision without alternatives is an assertion, not a record. Every ADR must
enumerate at least one alternative that was genuinely considered and rejected.
