"""pytest wrapper over verify + synthesize."""

from src.verify import holds_for_all, good, bad
from src.synthesize import synthesize, _make_build


def test_good_holds_and_bad_fails():
    assert holds_for_all(good) is True
    assert holds_for_all(bad) is False


def test_synthesized_chain_satisfies_spec():
    steps = synthesize()
    assert steps is not None
    # The synthesized chain must itself satisfy the spec for every initial state.
    assert holds_for_all(_make_build(steps)) is True
