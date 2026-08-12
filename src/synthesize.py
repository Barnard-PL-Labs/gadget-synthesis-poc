"""Bounded enumerative synthesis over the abstract gadget library.

Once the encoding is right, search is almost trivial: enumerate gadget
sequences up to depth D, and accept the first whose composition meets the target
spec for *every* initial state (reusing verify.holds_for_all). Immediates for
pop gadgets are drawn from the target values -- the abstract stand-in for
"attacker-chosen stack data" -- to keep the search space finite.

TODO(future work): sygus/chain.sl is the declarative formulation a real SyGuS
solver would discharge directly; a CEGIS loop would replace this brute-force
forall check with counterexample-guided refinement instead of enumerating.
"""

from itertools import product

from .gadgets import LIBRARY
from .verify import holds_for_all, _lift

IMMEDIATES = (0, 100, 200)  # abstract stand-in for attacker-chosen stack data


def _make_build(steps):
    """steps: list of (name, fn, imm-or-None) -> a build_chain closure."""
    def build(s, s0):
        state = tuple(_lift(s, v) for v in s0)
        for _name, fn, imm in steps:
            state = fn(s.mkInteger(imm), state) if imm is not None else fn(state)
        return state
    return build


def _candidates(depth):
    for length in range(1, depth + 1):
        for combo in product(LIBRARY, repeat=length):
            choices = [IMMEDIATES if arity else (None,) for _n, arity, _fn in combo]
            for imms in product(*choices):
                yield [(n, fn, i) for (n, _a, fn), i in zip(combo, imms)]


def synthesize(depth=5):
    for steps in _candidates(depth):
        if holds_for_all(_make_build(steps)):
            return steps
    return None


if __name__ == "__main__":
    steps = synthesize()
    if steps is None:
        print("No chain found.")
    else:
        order = "; ".join(
            f"{n} {i}" if i is not None else n for n, _fn, i in steps
        )
        print("Synthesized chain (execution order):", order)
