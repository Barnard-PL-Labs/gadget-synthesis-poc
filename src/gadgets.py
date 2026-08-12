"""Abstract gadget library. Registers are unbounded integers; gadgets are
illustrative State -> State transformers. No real binary, addresses, or payload.

A state is a 4-tuple ``(rax, rdi, rsi, rdx)``. Each element is either a plain
Python ``int`` (for concrete runs) or a cvc5 ``Term`` (for the forall check).
None of these gadgets perform arithmetic on register values -- they only move
values around or overwrite them with constants -- so plain tuple assignment
works uniformly for both int and Term states.
"""

POISON = 999999999  # stand-in for a clobbered (unknown) value; see FORMALIZATION.md


def g_pop_rdi(imm, s):
    """pop rdi : load an attacker-chosen immediate into rdi."""
    rax, rdi, rsi, rdx = s
    return (rax, imm, rsi, rdx)


def g_pop_rax(imm, s):
    """pop rax : load an attacker-chosen immediate into rax."""
    rax, rdi, rsi, rdx = s
    return (imm, rdi, rsi, rdx)


def g_mov_rsi_rax(s):
    """mov rsi, rax : copy rax into rsi AND clobber rdx (a real side effect)."""
    rax, rdi, rsi, rdx = s
    return (rax, rdi, rax, POISON)


def g_xor_rdx(s):
    """xor rdx, rdx : zero rdx."""
    rax, rdi, rsi, rdx = s
    return (rax, rdi, rsi, 0)


# Registry used by the enumerator. Each entry: (name, immediate_arity, fn).
LIBRARY = [
    ("pop_rdi", 1, g_pop_rdi),
    ("pop_rax", 1, g_pop_rax),
    ("mov_rsi_rax", 0, g_mov_rsi_rax),
    ("xor_rdx", 0, g_xor_rdx),
]

TARGET = {"rdi": 100, "rsi": 200, "rdx": 0}  # abstract goal state
