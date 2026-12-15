"""One request, and one typed approval, where a change owes two approvals.

ADR-100. A change with one of the labels that bring guardrail `G5` owes the
`G5` sign-off and the ship approval. `compass quick-fix finish` asks for both
at the same moment, for the same state of the change. These tests show that:

- it writes one request that names both, and one typed `/compass:approve`
  writes both records, or neither;
- a change that owes one of the two gets a request for that one;
- a ship approval alone still never gives the sign-off;
- with one request pending, Compass names the command with no number.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "cli"))

from approval_support import (OWNER, SLUG, closed_dir, event, manifest_of,  # noqa: E402
                              pending_dir, project, read_request, run, save_manifest,
                              task_dir)

SHIP_CHECK = "ship-approval-present"
G5_CHECK = "human-approval-present"


def _owing(tmp_path, signoff=True):
    """The template project, with its issue owing the ship approval and, with
    `signoff`, the `G5` sign-off."""
    root = project(tmp_path)
    body = manifest_of(root)
    owed = [e for e in body.get("evidence_required") or []
            if e not in ("ship-approval", "human-approval")]
    body["evidence_required"] = owed + ["ship-approval"] + (
        ["human-approval"] if signoff else [])
    save_manifest(root, body)
    return root


def _ask(root):
    from compass_pkg import lean
    return lean.request_owed_approvals(str(task_dir(root)))


def _pending(root):
    return [read_request(p) for p in sorted(pending_dir(root).glob("*.yml"))]


def _closed(root):
    return [read_request(p) for p in sorted(closed_dir(root).glob("*.yml"))]


def _show(root):
    from compass_pkg import approval_requests
    return approval_requests.stop_message(str(root / ".compass"), {"COMPASS_ISSUE": SLUG})


def _hook(root, args="", command="compass:approve"):
    from compass_pkg import prompt_approval
    return prompt_approval.handle(event(root, command=command, args=args), {},
                                  plugin_root=str(ROOT))


def _statuses(root):
    _code, out, _err = run(root, "check", "--json", "--issue", SLUG)
    return {c["name"]: c["status"] for c in json.loads(out)["checks"]}


def _records(root):
    from compass_pkg import approval_records
    evidence = [e for e in manifest_of(root).get("evidence") or []
                if e.get("type") == "human-approval"]
    return ([e for e in evidence if approval_records.gives_g5(e)],
            [e for e in evidence if e.get("ship") == SLUG])


def _terminal(root, *form):
    return run(root, "evidence", "approve", *form, "--approver", OWNER, "--role", "owner",
               "--scope", "the change", terminal=True)


# --- TRC-001 ------------------------------------------------------------------------------

def test_a_change_that_owes_both_approvals_gets_one_request(tmp_path):
    from compass_pkg import approval_records, approval_requests
    root = _owing(tmp_path)
    waiting = _ask(root)
    [request] = _pending(root)
    assert waiting == [(request["number"], "the ship approval and the `G5` sign-off")]
    assert (request["form"], request[approval_requests.SIGNOFF]) == ("ship", "G5")
    subject = approval_requests.subject_text(request)
    assert "the ship approval" in subject and "guardrail 5 sign-off" in subject
    assert request["labels"] == manifest_of(root)["assessment"]["labels"]
    assert approval_records.CHANGE_KEY in request
    # A second call for the same state of the change asks for nothing new.
    assert _ask(root) == waiting and len(_pending(root)) == 1


# --- TRC-002 ------------------------------------------------------------------------------

def test_one_typed_approval_writes_both_records(tmp_path):
    from compass_pkg import approval_records
    root = _owing(tmp_path)
    _ask(root)
    shown = _show(root)
    assert "the ship approval and the guardrail 5 sign-off" in shown, shown
    done = _hook(root)
    assert not done.block, done.message
    [g5], [ship] = _records(root)
    for record in (g5, ship):
        assert (record["via"], record["approver"]) == ("prompt", OWNER)
        assert record["prompt_id"]
        assert record["decision"] == "approved"
    assert g5[approval_records.CHANGE_KEY] == ship[approval_records.CHANGE_KEY]
    [closed] = _closed(root)
    assert closed["outcome"] == "approved"
    assert sorted(closed["evidence"]) == sorted([g5["id"], ship["id"]])
    assert g5["id"] in done.message and ship["id"] in done.message
    statuses = _statuses(root)
    assert (statuses[G5_CHECK], statuses[SHIP_CHECK]) == ("pass", "pass")


# --- TRC-003 ------------------------------------------------------------------------------

def test_a_rejection_writes_neither_record(tmp_path):
    root = _owing(tmp_path)
    _ask(root)
    _show(root)
    done = _hook(root, "the audit entry is missing", command="compass:reject")
    assert not done.block, done.message
    assert _records(root) == ([], [])
    [closed] = _closed(root)
    assert (closed["outcome"], closed["reason"]) == ("rejected", "the audit entry is missing")
    assert _pending(root) == []


# --- TRC-004 ------------------------------------------------------------------------------

def test_both_records_are_written_or_neither(tmp_path):
    """The ship approval is refused, because one stands already. The sign-off
    is not written either, and the request stays pending."""
    root = _owing(tmp_path)
    _ask(root)
    _show(root)
    assert _terminal(root, "--ship")[0] == 0
    before = manifest_of(root)["evidence"]
    done = _hook(root)
    assert done.block
    assert "already approved at ship" in done.message, done.message
    assert manifest_of(root)["evidence"] == before
    assert _records(root)[0] == []
    assert len(_pending(root)) == 1 and _closed(root) == []


# --- TRC-005 ------------------------------------------------------------------------------

def test_an_approval_of_a_change_that_has_moved_on_is_refused(tmp_path):
    from compass_pkg import approval_records
    root = _owing(tmp_path)
    _ask(root)
    _show(root)
    [request] = _pending(root)
    path = pending_dir(root) / f"{request['number']}.yml"
    import yaml
    request[approval_records.CHANGE_KEY] = "0" * 64
    path.write_text(yaml.safe_dump(request), encoding="utf-8")
    done = _hook(root)
    assert done.block
    assert "changed after it was shown" in done.message, done.message
    assert _records(root) == ([], [])


# --- TRC-006 ------------------------------------------------------------------------------

def test_a_change_that_owes_only_the_ship_approval_is_asked_for_that(tmp_path):
    from compass_pkg import approval_requests
    root = _owing(tmp_path, signoff=False)
    assert [what for _n, what in _ask(root)] == ["the ship approval"]
    [request] = _pending(root)
    assert request["form"] == "ship" and approval_requests.SIGNOFF not in request
    _show(root)
    assert not _hook(root).block
    g5, ship = _records(root)
    assert g5 == [] and len(ship) == 1


def test_a_standing_sign_off_leaves_a_request_for_the_ship_approval(tmp_path):
    from compass_pkg import approval_requests
    root = _owing(tmp_path)
    assert _terminal(root, "--guardrail", "G5")[0] == 0
    assert [what for _n, what in _ask(root)] == ["the ship approval"]
    [request] = _pending(root)
    assert request["form"] == "ship" and approval_requests.SIGNOFF not in request


def test_a_standing_ship_approval_leaves_a_request_for_the_sign_off(tmp_path):
    root = _owing(tmp_path)
    assert _terminal(root, "--ship")[0] == 0
    assert [what for _n, what in _ask(root)] == ["the `G5` sign-off"]
    [request] = _pending(root)
    assert (request["form"], request["value"]) == ("guardrail", "G5")


def test_a_request_for_both_gives_way_once_one_approval_stands(tmp_path):
    """The person gave the ship approval in a terminal while the request for
    both was pending. The next call asks for the sign-off only, and the
    request for both closes as replaced."""
    root = _owing(tmp_path)
    [(both, _what)] = _ask(root)
    assert _terminal(root, "--ship")[0] == 0
    [(number, what)] = _ask(root)
    assert what == "the `G5` sign-off" and number != both
    assert [r["number"] for r in _pending(root)] == [number]
    [closed] = _closed(root)
    assert (closed["number"], closed["outcome"]) == (both, "replaced")


# --- TRC-007 ------------------------------------------------------------------------------

def test_a_ship_approval_alone_still_never_gives_the_sign_off(tmp_path):
    root = _owing(tmp_path)
    _ask(root)
    assert _terminal(root, "--ship")[0] == 0
    g5, ship = _records(root)
    assert g5 == [] and len(ship) == 1
    statuses = _statuses(root)
    assert (statuses[SHIP_CHECK], statuses[G5_CHECK]) == ("pass", "fail")


# --- TRC-008 ------------------------------------------------------------------------------

def test_one_pending_request_is_named_with_no_number(tmp_path):
    from compass_pkg import approval_requests
    root = _owing(tmp_path)
    waiting = _ask(root)
    assert approval_requests.asks(str(task_dir(root)), waiting) \
        == "/compass:approve (the ship approval and the `G5` sign-off)"
    shown = _show(root)
    assert shown.splitlines()[-1] == "  Type /compass:approve or /compass:reject <reason>."


def test_the_request_verb_names_one_pending_request_with_no_number(tmp_path):
    root = _owing(tmp_path, signoff=False)
    code, out, err = run(root, "evidence", "request", "--ship", "--issue", SLUG)
    assert code == 0, out + err
    told = " ".join(out.split())
    assert "type /compass:approve or /compass:reject <reason>, and stop" in told, out


def test_two_pending_requests_keep_their_numbers(tmp_path):
    from compass_pkg import approval_requests
    root = _owing(tmp_path, signoff=False)
    folder = str(task_dir(root))
    first = approval_requests.write(folder, "ship", None, "")
    second = approval_requests.write(folder, "guardrail", "G5", "the migration")
    waiting = [(first["number"], "the ship approval"), (second["number"], "the `G5` sign-off")]
    assert approval_requests.asks(folder, waiting) == (
        f"/compass:approve {first['number']} (the ship approval) and "
        f"/compass:approve {second['number']} (the `G5` sign-off)")
    shown = _show(root)
    assert f"Type /compass:approve {first['number']} or /compass:reject " \
           f"{first['number']} <reason>." in shown, shown
    assert approval_requests.asks(folder, waiting[:1]) \
        == f"/compass:approve {first['number']} (the ship approval)"


# --- TRC-009 ------------------------------------------------------------------------------

def test_the_request_for_both_names_both_terminal_commands(tmp_path):
    from compass_pkg import approval_requests
    root = _owing(tmp_path)
    _ask(root)
    [request] = _pending(root)
    first, second = approval_requests.terminal_commands(request)
    assert "evidence approve" in first and "--guardrail G5" in first
    assert "evidence approve" in second and "--ship" in second
    assert "--guardrail" not in second
