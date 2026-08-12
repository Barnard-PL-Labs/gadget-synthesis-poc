# gadget-synthesis-poc

A minimal, well-explained proof-of-concept that **gadget chaining is a
program-synthesis problem**. Selecting gadgets, ordering them, and avoiding
clobbers are not ad-hoc heuristics — they are *constraints* discharged by a
solver. We encode exactly that over a deliberately abstract machine, in SyGuS
and in a small Python/cvc5 harness.

This is a **formalization / teaching artifact, not an exploitation tool.** There
is no real binary, no instruction decoding, no addresses, no payload bytes. The
whole point is that all the operational machinery is absent; the intellectual
content is the synthesis encoding.

## Install and run

The `cvc5` wheel ships Python bindings but **no CLI binary**, so the runnable
path uses the Python API. `sygus/chain.sl` is the human-readable reference and
runs under a standalone `cvc5` binary if you have one, but nothing here depends
on that.

```bash
python3 -m venv .venv && . .venv/bin/activate   # use Python 3.11–3.13; cvc5 1.3.4 has no 3.14 wheel yet
pip install -r requirements.txt

python -m src.verify       # why ordering matters
python -m src.synthesize   # search finds a valid chain
pytest                     # both, as tests
```

`python -m src.verify` prints:

```
GOOD order holds for all initial states: True
BAD  order holds for all initial states: False
```

`python -m src.synthesize` prints:

```
Synthesized chain (execution order): pop_rdi 100; pop_rax 200; mov_rsi_rax; xor_rdx
```

## The abstract model — and what it deliberately omits

The machine is four "registers" — `rax`, `rdi`, `rsi`, `rdx` — modeled as
**unbounded integers**. A gadget is a hand-written `State -> State` function.
The library (`src/gadgets.py`) is the single source of truth:

- `pop_rdi imm` / `pop_rax imm` — load an attacker-chosen immediate.
- `mov_rsi_rax` — copy `rax` into `rsi` **and clobber `rdx`** (a real side effect).
- `xor_rdx` — zero `rdx`.

**Out of scope, on purpose — none of this exists in the repo:**

- No parsing of real binaries; no gadget discovery (no ROPgadget/angr/Ropper/objdump).
- No real instruction semantics, no process/memory model, no addresses, no ASLR, no bad-byte handling.
- No payload / byte-string emission of any kind.
- Registers stay abstract integers; gadgets stay hand-written illustrative transformers.

If extending this seems to require any of the above, that is a signal to stop
and leave a `TODO` for future work — the minimalism is the feature.

## Walk-through of `sygus/chain.sl`

The reference SyGuS encoding has three parts that map one-to-one onto the
chaining problem:

- **Gadget definitions = semantics with side effects.** Each `define-fun`
  returns a *full* post-state `(mk rax rdi rsi rdx)`. `g_mov_rsi_rax` writes
  `rsi` and simultaneously overwrites `rdx` — the clobber is right there in the
  returned state, visible to the solver.
- **The `synth-fun` grammar = scheduling + immediate selection.** The
  nonterminal `C` may be `s0` or any gadget applied to another `C`; the
  nonterminal `I` is a free `Int` constant. So "which gadgets, in what order,
  with which immediates" *is* the search space the grammar defines.
- **The constraints = a pre/post spec.** `declare-var s` universally quantifies
  the initial state; the three equalities demand `rdi=100, rsi=200, rdx=0` in
  the final state for *any* `s`.

## The punchline

The intended chain is:

```
pop_rdi 100;  pop_rax 200;  mov_rsi_rax;  xor_rdx
```

i.e. `g_xor_rdx(g_mov_rsi_rax(g_pop_rax(200, g_pop_rdi(100, s))))`.

The *tempting* reordering — zero `rdx` first, then do the `mov` — fails, because
`mov_rsi_rax` re-clobbers `rdx` after it was zeroed:

```
pop_rdi 100;  pop_rax 200;  xor_rdx;  mov_rsi_rax   ->  rdx = POISON, not 0
```

`src/verify.py` proves the good ordering meets the spec for **every** initial
state and the bad one fails for every initial state — not by running one
example, but by asking cvc5 whether the negated spec is unsatisfiable.

See [`docs/FORMALIZATION.md`](docs/FORMALIZATION.md) for how this scales to
robust (∃∀ / CEGIS) and reactive synthesis.
