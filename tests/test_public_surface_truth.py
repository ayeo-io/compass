"""The surface a newcomer reads first says what is true.

Issue: public-docs-tell-the-truth. Scenarios `TRC-A1` to `TRC-A6`, `TRC-D2`,
`TRC-E1`, `TRC-F1`, `TRC-F2`.

An outside engineering review of 3.2.0 opened the README and found `issk`,
opened the safety contract and found it titled for version 1.0, and opened the
portability guide and found filenames that do not exist. Each of these checks
is one of those defects turned into something that fails.
"""

import ast
import re
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]

#: Live prose surfaces. Decision records are excluded on purpose: they record
#: what was decided at the time, and rewriting one would falsify the account.
PROSE_ROOTS = ("approaches", "skills", "agents", "commands", "templates",
               "docs", "governance", "architecture")
EXEMPT = ("architecture/decisions/", "templates/architecture/decisions/",
          "governance/decisions/", "docs/compass/",
          "docs/proposals/", "docs/analysis/")


def _tracked(root: Path) -> set[str]:
    """The paths git tracks under `root`. The scans read what git
    distributes: an untracked planning file on one machine is not a
    document anyone else reads."""
    import subprocess
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root,
                         capture_output=True, text=True, check=True).stdout
    return {p for p in out.split("\0") if p}


def _prose_files(root: Path = REPO_ROOT) -> list[Path]:
    files = [p for r in PROSE_ROOTS for p in (root / r).rglob("*.md")]
    files += [root / n for n in ("README.md", "CLAUDE.md", "AGENTS.md")]
    tracked = _tracked(root)
    return [p for p in files
            if p.is_file() and p.relative_to(root).as_posix() in tracked
            and not str(p.relative_to(root)).startswith(EXEMPT)]


# --- `TRC-A1` -----------------------------------------------------------------

def test_a1_no_file_says_issk():
    """`TRC-A1` - a rename search-and-replaced "issue" into "issk".

    It reached the README twice, the five-minute guide, and the architecture
    context file. It is the first word a newcomer reads about the framework's
    central object.
    """
    hits = [f"{p.relative_to(REPO_ROOT)}:{n}"
            for p in _prose_files()
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
            if "issk" in line]
    assert not hits, "the word 'issk' survives in:\n  " + "\n  ".join(hits)


# --- `TRC-A2` -----------------------------------------------------------------

def test_a2_contract_title_carries_no_version():
    """`TRC-A2` - a title carrying a version has to move at every major.

    The version moves into the body, where a check can compare it to VERSION.
    """
    title = (REPO_ROOT / "docs" / "safety-contract.md").read_text(
        encoding="utf-8").splitlines()[0]
    assert not re.search(r"\b\d+\.\d+", title), (
        f"the safety contract's title still carries a version: {title!r}. A "
        f"title that must move at every major is a scheduled defect")


def test_a2b_contract_states_the_version_it_applies_from():
    body = (REPO_ROOT / "docs" / "safety-contract.md").read_text(encoding="utf-8")
    m = re.search(r"applies from (?:Compass |version )?[`]?(\d+)\.(\d+)\.(\d+)",
                  body, re.I)
    assert m, ("the contract does not state the version it applies from. The "
               "title no longer carries one, so the body must")
    stated = tuple(int(x) for x in m.groups())
    current = tuple(int(x) for x in
                    (REPO_ROOT / "VERSION").read_text().strip().split("."))
    assert stated <= current, (
        f"the contract claims to apply from {stated}, which is later than "
        f"VERSION {current} - it is describing a release that does not exist")


# --- `TRC-A3` -----------------------------------------------------------------

def test_a3_guide_does_not_deny_the_marketplace():
    """`TRC-A3` - the guide denied a channel the project publishes on."""
    body = " ".join((REPO_ROOT / "docs" / "security.md").read_text(
        encoding="utf-8").replace("`", "").split())
    assert "no Compass plugin marketplace" not in body, (
        "docs/security.md still says there is no Compass plugin marketplace. "
        "The README's primary install path is the marketplace and the manifest "
        "ships in this repository")
    assert "marketplace" in body.lower(), (
        "the supply-chain caution the denial was carrying has gone with it - "
        "the guide should still tell a reader to treat a marketplace install "
        "with the same care")


# --- `TRC-A4` -----------------------------------------------------------------

def test_a4_named_files_resolve():
    """`TRC-A4` - docs/portability.md listed approach files that do not exist.

    Scoped to filenames a document presents as shipping with the framework:
    a backticked or bare path ending in .md under a known framework directory.
    """
    # The lookbehind is what keeps this about OUR files. A path with a segment
    # in front of it - `R1/skills/...`, or the tail of a URL -
    # names another project's file, and asserting it exists here would be
    # wrong. Without it, a document that compares Compass to another framework
    # cannot cite that framework's files at all. Scoping by a prose caveat
    # instead was considered and rejected: a caveat is the thing a reader
    # skims past, and the guard cannot read it.
    named = re.compile(r"(?<![\w/.-])((?:approaches|governance|templates|skills"
                       r"|agents|commands|docs)/[\w./-]+\.md)\b")
    # An upgrade guide is history: it names a template as it shipped then, and
    # 9.0.0 deleted fourteen of them (ADR-091), then the five role templates and
    # the roles guide with the role entry points, the board and label pages
    # with the board and the label sync, and the readiness page with the
    # readiness measure (ADR-093).
    removed = {f"templates/{name}.md" for name in (
        "delivery-approach", "verification-note", "technical-design", "low-level-design",
        "distribution-map", "verification-report", "intent", "requirements-review",
        "threat-model", "rollback-plan", "bug-report", "review", "spike-conclusion",
        "incident", "positioning", "launch-readiness", "ui-contract",
        "product-owner-review", "architecture-notes")} | {
        "docs/roles-guide.md", "docs/board.md", "docs/github-labels.md",
        "docs/github-labels-walkthrough.md", "docs/readiness.md"}
    missing = []
    for p in _prose_files():
        history = p.relative_to(REPO_ROOT).as_posix().startswith("docs/upgrade-")
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for path in named.findall(line):
                if history and path in removed:
                    continue
                if not (REPO_ROOT / path).exists():
                    missing.append(f"{p.relative_to(REPO_ROOT)}:{n}: {path}")
    assert not missing, (
        "documents name files that do not exist:\n  " + "\n  ".join(missing))


# --- `TRC-A5` -----------------------------------------------------------------

def test_a5_architecture_context_uses_current_stage_names():
    """`TRC-A5` - the context file describes the system as it is now.

    `architecture/decisions/` is exempt as history. `system-context.md` is not
    a decision record; it says what is true today, in current stage names
    only.
    """
    body = (REPO_ROOT / "architecture" / "system-context.md").read_text(encoding="utf-8")
    for retired in ("Frame", "Specify", "Clarify", "Distribute", "Land"):
        assert not re.search(rf"\bwritten by {retired}\b", body), (
            f"architecture/system-context.md still says the manifest is written "
            f"by {retired}, a stage that no longer exists")


# --- `TRC-A6` -----------------------------------------------------------------

RETIRED_STAGES = ("Frame", "Specify", "Clarify", "Distribute", "Land")


def _printed_strings() -> list[tuple[Path, int, str]]:
    """Every string literal in the CLI that is not a docstring.

    Parsed rather than grepped. Comments and docstrings are position-exempt
    (PX-1) because the parser discards them - there is no path from a comment
    to a user, and a comment explaining an old name is the record. A string
    literal is the opposite: it is what the user reads.
    """
    out = []
    files = list((REPO_ROOT / "cli" / "compass_pkg").glob("*.py"))
    files.append(REPO_ROOT / "cli" / "compass")
    for p in files:
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
        except SyntaxError:                      # pragma: no cover
            continue
        docstrings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef,
                                 ast.AsyncFunctionDef, ast.ClassDef)):
                if ast.get_docstring(node, clean=False):
                    docstrings.add(id(node.body[0].value))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                    and id(node) not in docstrings):
                out.append((p, node.lineno, node.value))
    return out


def test_a6_printed_strings_name_no_retired_stage():
    """`TRC-A6` - a message must not tell a user to run a stage that is gone.

    Worse than the documentation drift. A reader can put a document down; a
    user meeting "has Frame run?" is being told to run a stage that does not
    exist, while already stuck.
    """
    strings = _printed_strings()
    assert len(strings) > 200, (
        f"only {len(strings)} string literals parsed out of the CLI - the "
        f"parse has broken and this check would pass without inspecting "
        f"anything")

    hits = []
    for p, lineno, value in strings:
        for stage in RETIRED_STAGES:
            if re.search(rf"\b{stage}\b", value):
                hits.append(f"{p.relative_to(REPO_ROOT)}:{lineno}: "
                            f"{stage!r} in {value.strip()[:60]!r}")
    assert not hits, (
        f"{len(hits)} retired stage name(s) in strings the CLI prints:\n  "
        + "\n  ".join(hits))


# --- `TRC-E1` -----------------------------------------------------------------

def test_e1_failure_message_claim_is_checked_or_narrowed():
    """`TRC-E1` - guarantee 7 claimed something about EVERY failure message.

    Nothing checks it, and nothing can: judging whether prose explains a cause
    is not mechanisable. So it is narrowed to what is true, and says which
    messages it covers.
    """
    body = " ".join((REPO_ROOT / "docs" / "safety-contract.md").read_text(
        encoding="utf-8").replace("`", "").replace("*", "").split())
    assert "every failure message tells you" not in body.lower(), (
        "the contract still claims every failure message explains itself. "
        "Nothing checks that, and no check could")
    assert re.search(r"(structured failure|failure message)", body, re.I), (
        "the narrowed guarantee no longer says anything about failure "
        "messages - narrowing past what is true is its own defect")


# --- `TRC-F1` -----------------------------------------------------------------

def test_f1_decay_rule_states_its_ask():
    """`TRC-F1` - the mechanical half. The judgement half needs a reader.

    This half can pass alone, on purpose: the reader's answer is recorded as
    evidence when it arrives, and anything it finds becomes its own issue
    rather than blocking a release.
    """
    body = (REPO_ROOT / "governance" / "strategies.md").read_text(encoding="utf-8")
    # The rule has no heading and does not use the word "decay", so it is
    # found by its opening sentence.
    anchor = "**Correct a retired name in a comment you were touching anyway.**"
    assert anchor in body, (
        "the rule about retired names in comments is not where this check "
        "expects it. If it moved or was reworded, this check has stopped "
        "reading the thing it was written for")
    # The anchor sentence IS the imperative, so it stays in the section.
    # Bounded by the next bullet as well as the next bold paragraph: the rule
    # is a list item now, and stopping only at a blank-line-then-bold ran on
    # through the rest of the strategy and into the following heading, so the
    # bare-code check below was reporting on codes the rule never mentions.
    rest = body.split(anchor, 1)[1]
    for boundary in ("\n\n**", "\n- **", "\n\n*", "\n### "):
        rest = rest.split(boundary, 1)[0]
    assert rest.strip(), (
        "the rule's body is empty after the section boundary was applied, so "
        "everything below would inspect only the anchor sentence this check "
        "selected - which cannot fail. The rule was reformatted and the "
        "boundary list no longer fits it")
    section = anchor + rest
    flat = " ".join(section.replace("`", "").replace("*", "").split())

    # The rule has two halves and they need different checks.
    #
    # The ACTION is the anchor itself - "Correct a retired name in a comment
    # you were touching anyway" - and the assertion above already pins that
    # sentence verbatim. Searching the section for an action verb therefore
    # matched text this check had selected: the body could be replaced with
    # anything and it still passed, which was checked by blanking it.
    #
    # The BOUND is the body, and nothing guarded it. Without "no sweep, no
    # obligation to go looking" the rule reads as an instruction to hunt down
    # every retired name in the repository, which is the opposite of what it
    # asks and a great deal more work.
    body_only = " ".join(rest.replace("`", "").replace("*", "").split())
    assert re.search(r"no sweep|no obligation|way past|touching anyway",
                     body_only, re.I), (
        f"the decay rule no longer bounds what it asks for. Its body reads "
        f"{body_only[:120]!r}. Without the limit, 'correct a retired name' "
        f"reads as an instruction to sweep the repository for every one of "
        f"them")
    bare = re.findall(r"\b([GS]\d+)\b(?!\s*[-\u2013\u2014:(])", flat)
    assert not bare, (
        f"the decay rule uses short codes without expanding them: {bare}. A "
        f"reader outside the conversation cannot resolve them")


# --- `TRC-F2` -----------------------------------------------------------------

def test_f2_launch_article_carries_no_working_notes():
    """`TRC-F2` - the mechanical half of "does it read as publication copy"."""
    article = REPO_ROOT / "docs" / "launch-article.md"
    assert article.is_file(), "docs/launch-article.md is missing"
    body = article.read_text(encoding="utf-8")
    tells = [t for t in ("TODO", "TBD", "FIXME", "XXX", "draft note",
                         "[ ]", "placeholder") if t in body]
    assert not tells, (
        f"the article carries working-notes markers: {tells}. It is published "
        f"copy, not a scratchpad")


# --- `TRC-D2` -----------------------------------------------------------------

def test_d2_repairs_change_only_retired_names():
    """`TRC-D2` - the sweep changed wording, not structure.

    Fourteen of the repaired files are under agents/ and skills/ - instructions
    to an agent, not prose - so a careless rename changes behaviour rather than
    reading.

    What is checked is a structural fingerprint of the pre-repair text,
    committed alongside it: heading levels and order, fenced code blocks,
    table rows, list items. A repair that drops a step, merges a table row
    or edits a code example fails this; one that renames a stage does not.

    What is checked instead is the structural property the map was a proxy for,
    fingerprinted from the pre-repair text and committed: heading levels and
    order, fenced code blocks, table rows, list items. All 59 were identical
    across the repair. A repair that drops a step, merges a table row or edits
    a code example fails this; one that renames a stage does not.

    Twenty-two more moved with the same issue, and none of their fingerprints
    changed: the shipped examples' documents were relocated from
    `.compass/work/<slug>/` to `docs/compass/<created>-<slug>/` by
    `compass migrate`. Only the key moved. A relocation that also edited a
    document would still show here, because the fingerprint travelled with it.

    A third entry moved for a different reason: `approaches/quick-fix.md`
    gained one `##` section, "Running it", naming the single-command entry
    point `/compass:quick-fix`. Seven headings to eight, everything else
    identical. Re-baselined here in the same change that added the section, so
    the snapshot stays a record of a sanctioned state.

    Two entries were re-baselined at 4.0.0, deliberately and in one change:
    `governance/strategies.md` (list_items 32 -> 88, one heading level added)
    and `governance/guardrails.md` (10 -> 22), when both were cut from prose
    to directives and their incidents moved to `strategies-rationale.md`. The
    fingerprint is a snapshot of a sanctioned state, not of the original text,
    so a sanctioned restructure moves it - visibly, in the same commit.

    Nine were re-baselined by `prose-breaks-the-writing-style`. The list is
    counted from the fixture, not merged from the batches' own notes: each
    batch recorded only the entries it saw, and the merged set is larger than
    either recorded.

    - `agents/orchestrator.md` (list_items 12 -> 15) and `agents/planner.md`
      (22 -> 24), where a long paragraph became a vertical list - the
      writing-style rule this issue exists to apply.
    - `docs/quickstart.md` (11 -> 15) and `docs/routing-deep-dive.md`
      (12 -> 20), the same rule over two longer documents.
    - `approaches/hotfix.md` (12 -> 11) and `governance/routing-policy.md`
      (18 -> 17), each losing a bullet that was really a continuation line of
      the one above it, once the idiom or sentence break that put it on its
      own dashed line went.
    - `governance/guardrails.md` (heading_levels ten entries -> nine,
      table_rows 3 -> 0), losing its placeholder amendment-log heading and
      table - git is the log, so a rendered `{{DATE}}`/`{{NAME}}` table
      taught nothing.
    - `governance/strategies.md` (88 -> 89), gaining one: a run-on bullet
      that named two purposes inline became a parent bullet with two nested
      ones, which is the same "one point in one sentence, a vertical list for
      a set of items" rule the rest of the rewrite applied.
    - the shipped `initiative-new-subsystem` example's own distribution map
      (list_items 11 -> 10), losing a bullet that stated a
      `.compass/config.yml` `max_worktrees` value the file does not
      declare - a stated fact the audit found the source contradicted, not
      a wording swap.

    One was re-baselined five times, by five issues:
    `docs/safety-contract.md` (list_items 19 -> 21 -> 23 -> 25 -> 28).
    `red-record-identity-cutoff` made the two conditions under which an
    unstamped red record still counts a vertical list, `hook-failure-matrix`
    did the same for the two gaps in checking a shell write inside a
    worktree, and `evidence-binding` for the two ways a record's tree is
    judged. `finish-and-ship-commit-edges` added a "`quick-fix finish`
    judges what to commit by when a file changed" section, one `###`
    heading, listing the three cases `finish` does not guard.
    `python-dependency-said-early` added a "Compass needs Python 3.10 or
    later" section, one `###` heading and a six-row table of what each
    hook and the CLI do without it.
    `approve-inside-claude-code` added nine list items: the four guards
    on approval state, and the five limits of the typed approval path.

    Two were re-baselined by `orchestrator-loop-hardening`, which adopted the
    multiagent loop's rules: `agents/orchestrator.md` gained a
    "Briefing a reviewer" section and two numbered steps, and
    the `worktree-multiagent` skill gained the brief-file, budget,
    batching and no-subagent rules as list items.

    One was re-baselined by `dispatch-protocol`: `templates/distribution-map.md`
    (table_rows 13 -> 17), which gained a four-row example table, in a
    comment, showing the optional `Wave` column.

    One more was re-baselined by `status-line`: `docs/quickstart.md` gained
    a "See the issue's state in the status line" section, one `##` heading
    and two code blocks: an example line and the settings to add.

    One more was re-baselined by `progress-rail`: `docs/quickstart.md` gained
    a "See the route in your terminal" section, one `##` heading, one code
    block showing the rail and two list items naming `NO_COLOR` and
    `COMPASS_COLOR`.

    One more was re-baselined by `loop-ceilings`: `agents/orchestrator.md`
    gained a "When to stop" section, one `##` heading and four list items
    naming the conditions that stop a multiagent run.

    One more was re-baselined by `unmapped-small-change-advisory`:
    `approaches/quick-fix.md` (list_items 9 -> 8), losing the familiarity
    condition from its list of quick-fix conditions, because unmapped
    familiarity no longer blocks a quick fix.

    One more was re-baselined by `autonomy-setting`:
    `governance/routing-policy.md` gained a "Checkpoints" section, one `##`
    heading, a seven-row table of which hand-offs wait for each autonomy
    value and route, and 5 list items.

    One more was re-baselined by `well-architected-strategy`:
    `governance/strategies.md` gained the well-architected alignment
    strategy, one `###` heading and 4 list items.

    One more was re-baselined by `named-patterns-strategy`:
    `governance/strategies.md` gained the named-patterns strategy, one
    `###` heading and 4 list items.

    Two more were re-baselined by `check-registry`: `docs/safety-contract.md`
    gained one `###` heading stating the within-major limit of the check
    registry (ADR-038), and `governance/guardrails.md` (list_items 22 -> 27)
    gained the list describing the registry, versions, the corpus and the
    lock rule.

    One more was re-baselined by `default-preset-data`:
    `governance/routing-policy.md` (list_items 22 -> 28) gained one `##`
    section, "The default preset", listing how the legacy files convert into
    the preset's catalogues.

    One more was re-baselined by `generated-legacy-views`:
    `governance/routing-policy.md` (list_items 28 -> 33) gained five bullets
    in "The default preset", the commands and tests that keep the two legacy
    files generated from it.

    One more was re-baselined by `obligations`: `governance/routing-policy.md`
    (list_items 33 -> 43) gained one `##` section, "What a configuration owes an assessment", with
    three lists (the evaluator's four additions, the two replays and the rank
    replay).

    One more was re-baselined by `classifier`: `governance/routing-policy.md`
    (list_items 43 -> 53, fences 2 -> 4) gained one `##` section, "How two
    configurations are compared", with a list of the grid's rules, the JSON
    document and its fields.

    Two more were re-baselined by `classifier-speed`: `governance/guardrails.md`
    (list_items 43 -> 46) gained the footprint scan's three bullets, and
    `governance/routing-policy.md` (list_items 53 -> 56, table_rows 7 -> 12)
    gained the speed targets, the measures taken and the scan.

    One more was re-baselined by `check-severity-from-generation`:
    `governance/guardrails.md` (list_items 46 -> 47) gained the bullet that
    describes an advisory failure.

    One more was re-baselined by `impl-refusal`: `governance/guardrails.md`
    (list_items 47 -> 48) gained a bullet saying `compass check` refuses a
    check whose implementation major differs from the one the generation
    recorded.

    One more was re-baselined by `issue-layer-at-its-point`:
    `governance/guardrails.md` (list_items 48 -> 49) gained the bullet saying an
    issue's `config:` is enforced at the issue's own assessment.

    One more was re-baselined by `github-label-sync`:
    `architecture/system-context.md` (table_rows 12 -> 13) gained the row in
    its external dependencies table for `gh` and GitHub.

    Two more were re-baselined by `artifact-status-written-by-stages`:
    `docs/quickstart.md` (list_items 17 -> 19, one more `##` heading) gained
    the section on decisions an agent took for the person, and
    `governance/guardrails.md` (list_items 49 -> 50) gained the bullet
    describing the check `artifacts-approved`.

    Two more were re-baselined by `documents-carry-judgement`:
    `templates/acceptance-criteria.md` (table_rows 10 -> 4) lost the hand-kept
    coverage ledger, which is now an empty `coverage` block, and
    `templates/requirements-review.md` (list_items 24 -> 17) lost the seven
    Definition of Ready boxes, which are now an empty `dor` block that
    `compass issue render` fills from the plan entry list.

    Three more were re-baselined by `artifact-catalogue-fields`:
    `templates/distribution-map.md` (list_items 10 -> 7) and
    `templates/requirements-review.md` (17 -> 14) lost the boxes of their
    `## Gate` checklists, which are now a `breakdown-exit` block and the
    existing `dor` block. The `worktree-multiagent` skill (list_items
    29 -> 32, one more `##` heading) gained the section that holds the
    wording of the removed distribution-map boxes.
    Two more were re-baselined by `project-readiness-caps-autonomy`:
    `docs/safety-contract.md` (list_items 28 -> 31) gained one `###` heading,
    "The readiness floor reads a record a person can edit", with three
    bullets, and `governance/routing-policy.md` (list_items 56 -> 61) gained
    the bullet on the readiness floor and its four refusal conditions.

    One more was re-baselined by `dependencies-between-issues`:
    `docs/safety-contract.md` (list_items 28 -> 32, one more `###` heading)
    gained the section on the pre-tool hook's dependency refusal, listing the
    four limits of its read. With both sections, `docs/safety-contract.md`
    has list_items 35 and two more `###` headings than before them.

    One more was re-baselined by `autonomy-ratio-and-cost`:
    `docs/safety-contract.md` (list_items 35 -> 42, one more `###` heading)
    gained the section on the pre-tool hook's session record, listing how it
    resolves the issue, what it costs and how it fails safe.

    One more was re-baselined by `document-set-sections`:
    `governance/guardrails.md` (list_items 50 -> 61) gained the bullet on the
    two section checks, `nfr-rows-resolved` and `contracts-declared`, with the
    sub-bullets for each check, the trigger paths, the four declining
    conditions and the spike rule.

    One more was re-baselined by `intent-and-release-line`:
    `architecture/relations.md` (table_rows 29 -> 30) gained the row for
    `compass release notes`, a reader of `.compass/work/` and git that writes
    nothing.

    Three more were re-baselined by `spec-author-has-no-shell`:
    `agents/spec-author.md` (list_items 21 -> 27, one more `##` heading)
    gained the section listing the six compass steps it runs itself, and
    `agents/product-owner.md` and `agents/product-marketer.md` (one more `##`
    heading each) gained the section saying they have no shell.

    Two more were re-baselined by `remove-role-from-assessment` (ADR-070):
    `approaches/rubric.md` (table_rows 25 -> 22) replaced its five-row table
    of roles with a table of the two documents that now bring a gate or a
    block, and `governance/routing-policy.md` (list_items 61 -> 59) lost the
    role rule and role default items.

    One more was re-baselined by `word-ceilings-and-lld`:
    `governance/guardrails.md` (list_items 61 -> 66) gained the bullet on the
    check `design-within-word-ceiling`, with sub-bullets for the word rule,
    the design's own count, the declining conditions and the spike rule.

    One more was re-baselined by `hook-expands-variables`:
    `docs/safety-contract.md` (list_items 51 -> 53) gained the two conditions
    under which the pre-tool hook expands a variable in a Bash write target.

    One more was re-baselined by `hook-span-and-exemptions`:
    `docs/safety-contract.md` (list_items 53 -> 59) gained the list of
    Bash write shapes the pre-tool hook does not detect.

    Two more were re-baselined by `approval-guard-hardening`, then
    `g5-irreversible-labels`: `docs/safety-contract.md` (list_items 59 -> 63)
    gained the bullet on one record per typed command and the list of Bash
    spellings the approval guard does not refuse, then (63 -> 62) lists the
    four labels that bring the guardrail 5 sign-off and drops the
    critical-risk bullet; and `skills/adaptive-routing/SKILL.md`
    (list_items 20 -> 21) gained the bullet saying critical risk alone does
    not bring the sign-off.

    One more was re-baselined by `manifest-writes-atomic-and-locked`:
    `docs/safety-contract.md` (list_items 62 -> 70) gained the eight rules by
    which every command saves an issue's manifest: the atomic replace, the
    read without a lock, the merge, the conflict, the merge of records by
    `id`, the merge of other lists, which mappings are merged, and the two
    writers that write the file themselves.

    One more was re-baselined by `model-tier-from-assessment`:
    `governance/routing-policy.md` gained a "Model tiers" section, one `##`
    heading, a six-row table of the default tier of each seat, and the
    list items naming the three floors and how the tiers are recorded,
    resolved and changed.

    One more was re-baselined by `owner-reassess-overrides-label-floor`:
    `governance/routing-policy.md` (list_items 70 -> 71) gained the bullet on
    `waived_stages`, the issue's waived stage modes that hold on a
    floor-raised approach.

    One more was re-baselined by two changes:
    `docs/safety-contract.md` (list_items 70 -> 82). The change
    `worktree-issue-from-edited-path` added the bullet on which issue judges
    an Edit or Write in a worktree. The change
    `approval-guard-ifs-as-and-delegation-globs` added the bullets on the
    refused and accepted globs and on the limits that remain: unreadable
    words, brace expansion, a tool option with its own glob, a glob rooted
    elsewhere and a glob the prefilter does not see.

    Two more were re-baselined by `hooks-comment-only-edits-and-prose`:
    `docs/safety-contract.md` (list_items 85 -> 97, table_rows 17 -> 35, one
    more `###` heading) gained the section on an Edit that changes only
    comments, with its language table, its fail-closed list, its budget
    constants and its table of measured worst cases, and
    `architecture/relations.md` (table_rows 31 -> 32) gained the row for the
    hook's comment-only check. The security review of the same issue added
    to the section the stated limits of the check, five bullets, and two more
    bullets to its fail-closed list (list_items 97 -> 104).

    A file already counted above was re-baselined again by
    `hooks-stop-refusing-harmless-work`:
    `docs/safety-contract.md` (list_items 104 -> 121) gained the bullets of
    the approval guard's section: what the guard is, how it reads a Bash
    command as words, what it judges in a simple command and the limits that
    remain.

    One more was re-baselined by `delegation-everywhere`:
    `docs/safety-contract.md` list_items 121 -> 127, the delegation section
    rewritten as a list of the defaults, the common store and the call ticket;
    then 127 -> 129 in the same issue, when its review before ship added
    the ticket's deletion points and the limits that come from the person's
    operating system user as two list items of their own.

    One more was re-baselined by `bash-follows-worktree-cwd`:
    `docs/safety-contract.md` list_items 129 -> 133, the worktree paragraph
    gaining the rules for a Bash call whose working folder is in a worktree
    (four items) beside the two limits that remain.

    One more was re-baselined by `install-docs-show-the-one-line-form`:
    `docs/quickstart.md` (fences 34 -> 36) gained a code block for the shell
    install line and a second block for the two in-session commands. The
    `# In Claude Code:` comment line, which this check counts as a heading,
    is gone (one heading level removed).

    One more was re-baselined by `directory-validator-fixes`:
    `architecture/relations.md` (table_rows 32 -> 34) gained a row for the
    pre-tool hook's parts in `hooks/lib/` and a row for the `hooks/py/lib_*.py`
    programs the shared shell libraries run.

    One more was re-baselined by `land-commit-from-merged-pr`:
    `governance/guardrails.md` (list_items 66 -> 67) gained the bullet on the
    advisory row `land-commit-on-default-branch`.

    One more was re-baselined by `acceptance-strategy-core`:
    `governance/strategies.md` (list_items 97 -> 104) gained the four-layer
    acceptance strategy, one `###` heading and 7 list items, and
    `governance/guardrails.md` (list_items 67 -> 73) gained the strategy's
    advisory check, one list item and its 5 sub-items.

    One more was re-baselined by `loop-marking`: `governance/strategies.md`
    (list_items 104 -> 105) gained the strategy's loop bullet, and
    `governance/guardrails.md` (list_items 73 -> 78) gained the outer-loop
    check, one list item and its 4 sub-items.

    Two files already counted above were re-baselined again by
    `stage-review-checkpoints` (ADR-083):
    `docs/quickstart.md` (one heading, list_items 19 -> 22) gained the stage 2
    and 3 reviews of `compass next`, and `governance/routing-policy.md`
    (list_items 71 -> 73) gained two checkpoint bullets.

    One more was re-baselined by `support-code-readiness`:
    `governance/strategies.md` (list_items 105 -> 106) gained the support-code
    bullet, and `governance/guardrails.md` (list_items 78 -> 84) gained the
    support-code check, one list item and its 5 sub-items.
    One more was re-baselined by `attempts-required`: `governance/guardrails.md`
    (list_items 84 -> 88) gained the `attempts` check, one list item and its 3
    sub-items.

    One more was re-baselined by `candidate-and-client`: `governance/guardrails.md`
    (list_items 88 -> 89) gained the outer-loop check's sub-item on where a
    green with no candidate or client is refused.

    One more was re-baselined by `isolation-and-layering`: `governance/strategies.md`
    (list_items 106 -> 107) gained the isolation and layering bullet, and
    `governance/guardrails.md` (list_items 89 -> 98) gained the isolation check
    and the layering check, two list items and their 7 sub-items.

    One more was re-baselined by ayeo-io/compass-delivery#347:
    `governance/guardrails.md` (list_items 98 -> 99) gained the `G1` bullet on
    the red for each scenario.

    ayeo-io/compass-delivery#352 removed two and re-baselined two (ADR-090):
    `agents/orchestrator.md` and `skills/worktree-multiagent/SKILL.md` were
    deleted with the multiagent breakdown, so their entries left the fixture;
    `governance/routing-policy.md` (list_items 73 -> 62, table_rows 20 -> 12,
    one more `##` heading) lost the model-tier section's table and bullets and
    gained a short loop-ceilings section; and `templates/distribution-map.md`
    (list_items 7 -> 6) lost the worktree-root line.

    The same issue then removed the four other agent files the fixture held,
    `agents/planner.md`, `agents/product-marketer.md`, `agents/product-owner.md`
    and `agents/spec-author.md`, with the rest of `agents/` (ADR-090).

    One more was re-baselined by ayeo-io/compass-delivery#353 (ADR-091):
    `governance/guardrails.md` (list_items 99 -> 91) lost the bullets on the
    checks `artifacts-approved`, `contracts-declared` and
    `design-within-word-ceiling`, which 9.0.0 removed, and kept those of
    `nfr-rows-resolved` with its fixed-path rule. The same issue deleted
    `templates/distribution-map.md` and `templates/requirements-review.md`
    with twelve other templates, so their entries left the fixture. It
    re-baselined three more: `approaches/quick-fix.md` (list_items 8 -> 7) and
    `approaches/rubric.md` (list_items 5 -> 3, table_rows 22 -> 18) lost the
    rule that an `intent.md` or `positioning.md` on disk adds gates, and
    `templates/acceptance-criteria.md` (one `##` heading fewer) lost its
    Coverage ledger, which the removed render wrote.

    Three files already counted above were re-baselined again by
    ayeo-io/compass-delivery#351, which replaces the approaches and eight
    stages with one four-stage path (ADR-092):
    `docs/quickstart.md` (one more `##` heading, fences 36 -> 38, table_rows
    0 -> 21) gained "What `compass next` prints", with an example line, the
    table of how a legacy stage is shown and the table of the `next:`
    command; `docs/safety-contract.md` (one more `###` heading, list_items
    133 -> 136) gained the section on the pre-tool hook's scenario check on
    a path issue; and `governance/routing-policy.md` (one more `##` heading,
    table_rows 12 -> 25) gained "The evidence rows", with the table of the
    rows and the table of the rules that add to them. The path writer then
    added three table rows to `docs/quickstart.md` (21 -> 24, the `next:`
    rows of a path issue) and "The path writer" to
    `governance/routing-policy.md` (one more `##` heading, list_items
    62 -> 67, table_rows 25 -> 34). Turning the path writer on added four
    bullets to `governance/routing-policy.md` (list_items 67 -> 71): what
    the command shows without `--write`, the evidence row `--verbose` names,
    and the two `compass next` lines on `layering` and on the files to stage.
    Shipping the path in the default preset left the four 8.x shapes out of
    the `default_shapes` example in `governance/routing-policy.md`
    (list_items 71 -> 67) and added the table of the shipped default's two
    checkpoint rows (table_rows 34 -> 38). Removing the dead 8.x code added
    one bullet to "The path writer" in `governance/routing-policy.md`
    (list_items 67 -> 68): a path issue's output has no candidate approach,
    no blocked stage and no subtask ceiling.

    The same issue deleted `approaches/quick-fix.md`, `approaches/regular.md`,
    `approaches/full.md` and `approaches/hotfix.md`, so their entries left the
    fixture, and re-baselined two files it rewrote for the path:
    `approaches/spike.md` (one `##` heading fewer, table_rows 17 -> 9) has
    one table of its three stages in place of the per-stage weights and the
    de-scope ledger, and `skills/adaptive-routing/SKILL.md` (list_items
    21 -> 17) lost the de-scope ledger's bullets, because the path has no
    stage to skip. The fixture holds 47 files now, and the count is checked
    exactly, so a truncated fixture still fails.

    The narrative docs step of the same issue rewrote three more for the path:
    `docs/quickstart.md` (three `###` headings fewer, fences 38 -> 32,
    list_items 22 -> 25) walks one path issue through assess, specify, build
    and ship in place of the per-stage commands, and shows a real rail;
    `docs/routing-deep-dive.md` (three `###` headings fewer, fences 0 -> 14,
    list_items 20 -> 47, table_rows 36 -> 37) shows the real `approach
    evaluate --verbose` output of each case and the evidence row it matches,
    in place of the per-stage weights of each approach; and
    `governance/strategies.md` (list_items 107 -> 108) gained the `S17`
    bullet on the stage reviews at the `build` and `ship` checkpoints.

    ADR-093 deleted the feature, hotfix and initiative examples
    (`examples/feature-api-change/`, `examples/hotfix-regression/` and
    `examples/initiative-new-subsystem/`), so their 17 entries left the
    fixture, among them the distribution map named above. It re-baselined
    `examples/README.md` (three `###` headings fewer), which lost the section
    on each deleted example. The fixture holds 30 files now.

    ayeo-io/compass-delivery#354 removed the role entry points (ADR-093). It
    deleted `templates/positioning.md`, `templates/launch-readiness.md`,
    `templates/ui-contract.md` and `skills/intent-interview/role-translation.md`,
    so their entries left the fixture, which holds 43 files now. It
    re-baselined `docs/quickstart.md` (seven headings fewer, fences 32 -> 26,
    list_items 25 -> 22): the product owner's and the product marketer's
    walkthroughs, built on `/compass:intent` and `/compass:position`, became
    one short section on a brief and a public claim. It also re-baselined
    `architecture/ownership.md` (one `###` heading fewer, list_items 15 -> 12),
    which lost the "Role Pipeline" section that named `commands/consult.md`.

    The same issue removed `compass retro` and `compass rework-scan` (ADR-093),
    which re-baselined three files: `architecture/ownership.md` (two `###`
    headings fewer) lost the two rules on what those commands must not do,
    `architecture/relations.md` (list_items 4 -> 3, table_rows 34 -> 33) lost
    the row and the rule that named them, and
    `skills/flow-management/SKILL.md` (one `##` heading fewer, list_items
    19 -> 18) lost its "Calibration" section. Removing the pre-tool hook's
    session record re-baselined `docs/safety-contract.md` (one `###` heading
    fewer, list_items 136 -> 128), which lost the section on that record.
    Removing the readiness measure (ADR-093) re-baselined two more:
    `docs/safety-contract.md` (one `###` heading fewer, list_items 128 -> 125)
    lost the section on the readiness floor's record, and
    `governance/routing-policy.md` (list_items 68 -> 64) lost the floor's
    list of refusals. The narrative docs step of the same issue
    re-baselined `architecture/system-context.md` (one `###` heading
    fewer), which lost its "Role Pipeline" section on the four role entry
    points.

    One more was re-baselined by #357, step 2 (the fixed check set):
    `governance/guardrails.md` (one `##` heading more, list_items 91 -> 95)
    gained the section "The fixed check set", on `governance/check-set.yml`
    and its reader.

    One more was re-baselined by #357, step 3 (the tighten-only settings):
    `governance/routing-policy.md` (list_items 64 -> 66) gained the
    bullets on the two policy keys the settings add.

    One more was re-baselined by #357, step 4 (waivers):
    `governance/guardrails.md` (list_items 95 -> 96) gained the bullet "A
    waived check", on the WAIVED row of `compass check`.

    Two were re-baselined by #357, step 8, which deleted the configuration
    layers, the classifier, the locks and the live preset (ADR-094):
    `governance/guardrails.md` (list_items 96 -> 79), whose section on locks
    and conformance became a short "No locks" section, and
    `governance/routing-policy.md` (list_items 66 -> 50, table_rows 38 -> 33,
    fences 4 -> 2, one `##` heading fewer), which lost the generator steps of
    the two views and the section on how the classifier compared two
    configurations.

    One more was re-baselined by #355, step 2 (the ship approval):
    `governance/guardrails.md` (list_items 79 -> 83) gained the bullet on the
    check `ship-approval-present` and its three sub-bullets. #355 step 5
    re-baselined `docs/safety-contract.md` (list_items 125 -> 130): the rule
    that the hook refuses an agent's approving review of a pull request, and
    its limits. #355 step 8 re-baselined `docs/quickstart.md` (table_rows
    24 -> 25): the `next:` table gained the row of a landed issue that owes
    the ship approval.

    #356 step 2 (the request link) re-baselined two more:
    `governance/guardrails.md` (list_items 83 -> 88) gained the bullet on the
    check `request-recorded` and its four sub-bullets, and `docs/quickstart.md`
    (table_rows 25 -> 26) gained the `next:` row that asks for the request.

    #356 step 8 (the rebuild of a missing generation) re-baselined
    `governance/guardrails.md` (list_items 88 -> 89): it gained the bullet on
    `held`, which finds a check set by its `<id>@<version>` and sha256.

    #356 step 6 (the record committed with the code, ADR-096) re-baselined
    `docs/safety-contract.md` (list_items 130 -> 133): the three limits of a
    committed landing (a hand edit of the trail's prose, a hook that rewrites
    a record file, a shallow clone). #356 step 7 re-baselined
    `docs/quickstart.md` (table_rows 26 -> 27): the `next:` table gained the
    row that names `compass record commit` after the merge.

    #356 step 9 (the words) re-baselined `docs/quickstart.md` (fences
    26 -> 28): the `sha256sum -c -` command a reviewer runs over `trail.md`
    is a fenced block, because a path named inline must exist in the tree.

    #359 step 5 (the deleted-check refusal, commit 11a3cf96) re-baselined
    `governance/guardrails.md` (one `##` heading more, list_items 89 -> 92):
    it gained the section "A deleted check", with the three settings and
    waivers that make `compass check` refuse.

    The fix that writes manifests with no YAML anchors (024f2497) added one
    bullet to `docs/safety-contract.md` (list_items 133 -> 134).

    #359 step 6 (copied governance and the generated views, ADR-098)
    re-baselined `architecture/relations.md` (table_rows 33 -> 32: the row for
    the deleted views went) and `governance/routing-policy.md` (list_items
    50 -> 49: the bullet that said never to edit the deleted views went).

    #359 (the deletion of `acceptance_strategy.pinned_below`, ADR-098 open
    question 6) re-baselined `governance/guardrails.md` (list_items 92 -> 91):
    the bullet on an issue in a project pinned at major 6 or 7 went.

    ADR-099 (a change takes two commands) re-baselined five more, when the
    docs and the taught text were cut to the two-command path:
    `docs/quickstart.md` (list_items 22 -> 26, table_rows 27 -> 18),
    `docs/routing-deep-dive.md` (list_items 47 -> 34),
    `docs/safety-contract.md` (one more heading), `governance/routing-policy.md`
    (list_items 49 -> 47) and `skills/evidence-gates/traceability.md`
    (list_items 19 -> 17).

    The plain-English rewrite of the docs re-baselined `docs/quickstart.md`
    (one more `###` heading, fences 28 -> 22, list_items 26 -> 67): its
    paragraphs became lists, three blocks of output that
    `docs/five-minutes.md` shows went, the one-line `/compass:init` block
    moved into its sentence, and the `PATH` line became a block. The two
    tables kept every row.

    One more was re-baselined when the docs were rewritten in plain, short
    English: `docs/safety-contract.md` (list_items 134 -> 235, table_rows
    35 -> 26, nine `####` headings added under guarantee 5). Its paragraphs
    became lists and tables, and the rules by which the hook reads a call
    moved to `docs/hook-reference.md`; every `##` and `###` heading stayed.

    The move of the `compass next`, rail and status line reference to
    `docs/cli.md` re-baselined `docs/quickstart.md` (four `##` headings
    fewer, fences 22 -> 14, list_items 67 -> 43, table_rows 18 -> 0): both
    tables and every row now live in `docs/cli.md`.

    The plain-English rewrite of the settings and routing pages re-baselined
    `docs/routing-deep-dive.md` (fences 14 -> 8, list_items 34 -> 51, the
    per-case `###` headings gone): three repeated transcripts and the prose
    around them were cut.

    One more was re-baselined by `one-approval-per-stop`:
    `docs/safety-contract.md` (list_items 235 -> 237), gaining two bullets
    under "How a person approves": the one request for both approvals, and
    the command with no number (ADR-100).

    A NEW structural change to any of the 26 still fails.
    """
    import json
    snap = json.loads(
        (REPO_ROOT / "tests" / "fixtures" / "repaired-file-structure.json")
        .read_text(encoding="utf-8"))
    assert len(snap) == 26, (
        f"{len(snap)} files in the structure fixture, not 26 - it has been "
        f"truncated, or an entry was added or removed without this count")

    drift = []
    for rel, expected in sorted(snap.items()):
        p = REPO_ROOT / rel
        if not p.is_file():
            drift.append(f"{rel}: gone")
            continue
        lines = p.read_text(encoding="utf-8").splitlines()
        actual = {
            "heading_levels": [len(m.group(1)) for l in lines
                               if (m := re.match(r"^(#+)\s", l))],
            "fences": sum(1 for l in lines if l.lstrip().startswith("```")),
            "table_rows": sum(1 for l in lines if l.lstrip().startswith("|")),
            "list_items": sum(1 for l in lines
                              if re.match(r"^\s*(?:[-*]|\d+\.)\s", l)),
        }
        for key in expected:
            if actual[key] != expected[key]:
                drift.append(f"{rel}: {key} changed")
    assert not drift, (
        "the vocabulary repair changed document structure, not just wording:\n  "
        + "\n  ".join(drift))


# --- shipped prose cites only what a reader has ------------------------------

def test_shipped_prose_names_no_path_that_is_not_distributed():
    """A citation into a gitignored tree resolves for the maintainer and for
    nobody else.

    `test_a4_named_files_resolve` above checks a named file exists ON THIS
    MACHINE. That passes for a path under `docs/compass/<dated-slug>/`, which
    is an issue's own record and deliberately not committed - so the citation
    reads as good locally and is dead for every reader, and only continuous
    integration says so.

    Checked with `git check-ignore`, because the question is what git
    distributes, not what happens to be on disk.
    """
    import subprocess

    named = re.compile(r"(?<![\w/.-])((?:approaches|governance|templates|skills"
                       r"|agents|commands|docs)/[\w./-]+\.md)\b")
    cited = {}
    for p in _prose_files():
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for path in named.findall(line):
                cited.setdefault(path, []).append(
                    f"{p.relative_to(REPO_ROOT)}:{n}")
    assert cited, "no citations found at all - this check is inspecting nothing"

    r = subprocess.run(["git", "check-ignore", "--stdin"],
                       input="\n".join(sorted(cited)), cwd=str(REPO_ROOT),
                       capture_output=True, text=True)
    ignored = [p for p in r.stdout.splitlines() if p.strip()]
    offenders = [f"{p} (cited by {', '.join(cited[p])})"
                 for p in ignored if p in cited]
    assert not offenders, (
        "shipped prose cites files git does not distribute, so they resolve "
        "for whoever wrote them and for nobody else:\n  "
        + "\n  ".join(offenders))
