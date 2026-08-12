"""SMT check that ordering matters.

The GOOD ordering satisfies the target spec for *every* initial state; the BAD
ordering (zeroing rdx before the mov that re-clobbers it) fails universally.
Validity is decided by asking the solver whether the negated spec is unsat.
"""

import cvc5
from cvc5 import Kind

from .gadgets import g_pop_rdi, g_pop_rax, g_mov_rsi_rax, g_xor_rdx


def _solver():
    s = cvc5.Solver()
    s.setLogic("QF_LIA")
    return s


def _lift(s, val):
    """Ints -> cvc5 terms, so gadget outputs are uniformly typed Terms."""
    return s.mkInteger(val) if isinstance(val, int) else val


def holds_for_all(build_chain):
    """build_chain: (solver, s0_tuple) -> final_state_tuple.

    Returns True iff the resulting rdi/rsi/rdx match the target for EVERY s0.
    A gadget may return a plain int for a clobbered/zeroed field, so lift the
    final register values before building the spec to keep cvc5 terms well-typed.
    """
    s = _solver()
    Int = s.getIntegerSort()
    s0 = tuple(s.mkConst(Int, f"g{i}") for i in range(4))  # arbitrary garbage state
    rax, rdi, rsi, rdx = build_chain(s, s0)
    rdi, rsi, rdx = _lift(s, rdi), _lift(s, rsi), _lift(s, rdx)
    spec = s.mkTerm(
        Kind.AND,
        s.mkTerm(Kind.EQUAL, rdi, s.mkInteger(100)),
        s.mkTerm(Kind.EQUAL, rsi, s.mkInteger(200)),
        s.mkTerm(Kind.EQUAL, rdx, s.mkInteger(0)),
    )
    s.assertFormula(s.mkTerm(Kind.NOT, spec))  # valid  <=>  negation unsat
    return s.checkSat().isUnsat()


def good(s, s0):
    """pop_rdi 100; pop_rax 200; mov_rsi_rax; xor_rdx  (xor comes last)."""
    s0 = tuple(_lift(s, v) for v in s0)
    return g_xor_rdx(
        g_mov_rsi_rax(g_pop_rax(s.mkInteger(200), g_pop_rdi(s.mkInteger(100), s0)))
    )


def bad(s, s0):
    """pop_rdi 100; pop_rax 200; xor_rdx; mov_rsi_rax  (mov re-clobbers rdx)."""
    s0 = tuple(_lift(s, v) for v in s0)
    return g_mov_rsi_rax(
        g_xor_rdx(g_pop_rax(s.mkInteger(200), g_pop_rdi(s.mkInteger(100), s0)))
    )


if __name__ == "__main__":
    print("GOOD order holds for all initial states:", holds_for_all(good))
    print("BAD  order holds for all initial states:", holds_for_all(bad))
