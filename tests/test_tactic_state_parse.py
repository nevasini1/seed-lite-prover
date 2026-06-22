#!/usr/bin/env python3
"""Regression tests for seed_lite_prover.tactic_state.parse.

Run: python tests/test_tactic_state_parse.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from seed_lite_prover import tactic_state as ts


def test_multiple_goals_newline_joined() -> None:
    """The REPL's `apply_tactic` joins the `goals` list with single newlines,
    so multi-goal states arrive WITHOUT blank-line separation. parse() must
    still recover each goal."""
    text = (
        "case zero\n"
        "⊢ 0 + 0 = 0\n"
        "case succ\n"
        "n : ℕ\n"
        "ih : n + 0 = n\n"
        "⊢ n + 1 + 0 = n + 1"
    )
    state = ts.parse(text)
    assert state.goal_count == 2, state.goal_count
    assert state.goals[0].case == "zero"
    assert state.goals[0].goal_type == "0 + 0 = 0"
    assert state.goals[1].case == "succ"
    assert state.goals[1].goal_type == "n + 1 + 0 = n + 1"
    assert [h.names for h in state.goals[1].hypotheses] == [["n"], ["ih"]]


def test_multiple_goals_blank_line_separated() -> None:
    """Blank-line separated rendering (the `{cmd}` path) still parses."""
    text = "n : ℕ\n⊢ P n\n\nm : ℕ\n⊢ Q m"
    state = ts.parse(text)
    assert state.goal_count == 2, state.goal_count
    assert state.goals[0].goal_type == "P n"
    assert state.goals[1].goal_type == "Q m"


def test_single_goal() -> None:
    text = "n m : ℕ\nh : n < m\n⊢ n ≤ m"
    state = ts.parse(text)
    assert state.goal_count == 1
    g = state.goals[0]
    assert g.goal_type == "n ≤ m"
    assert g.hypotheses[0].names == ["n", "m"]


def test_no_goals() -> None:
    assert ts.parse("").goal_count == 0
    assert ts.parse("   \n  ").goal_count == 0


def test_symbols_union_across_goals() -> None:
    """Symbols must come from every goal, not just the last one."""
    text = "⊢ Finset.sum f\ncase two\n⊢ Nat.succ k"
    state = ts.parse(text)
    assert state.goal_count == 2
    syms = state.symbols
    assert "Finset.sum" in syms
    assert "Nat.succ" in syms


def test_render_roundtrip_separates_goals() -> None:
    text = "case a\n⊢ x = 1\ncase b\n⊢ y = 2"
    rendered = ts.parse(text).render()
    # Two goals -> blank-line separated chunks in the rendered prompt.
    assert "\n\n" in rendered
    assert "case a" in rendered and "case b" in rendered


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"ok  {fn.__name__}")
    print(f"\n{len(fns)} passed")
