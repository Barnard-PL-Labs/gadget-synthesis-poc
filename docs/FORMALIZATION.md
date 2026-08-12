# Formalization notes

Why encoding gadget chaining *as a composition over an abstract machine* is the
right move, and how the toy in this repo scales to the research-grade shapes of
the problem. Everything below stays abstract — no real binaries, addresses, or
payloads.

## Clobber-as-postcondition

Each gadget returns a **full post-state**, not a set of "written" registers. So
a side effect like `mov rsi, rax` trashing `rdx` is part of the value the solver
reasons about. Bad orderings are ruled out **structurally** — the composed term
simply evaluates to the wrong `rdx` — rather than by a separate post-hoc
verification pass that checks "did any later gadget clobber something we
needed?" The clobber is a postcondition of the gadget, always in view.

## Well-formedness for free

Writing the chain as a nested composition `g3(g2(g1(s0)))` makes it inherently
**acyclic** and **single-assignment**: every intermediate state is produced
exactly once and consumed by exactly one successor. A flat, location-variable
("component-based") encoding — where each gadget's inputs and outputs are
free integer *locations* wired together by equalities — needs explicit
constraints for acyclicity and no-read-before-definition. Here those hold by
construction; the term shape *is* the well-formedness proof.

## Multi-output is a non-issue

Because the "output" of every gadget is the **entire state**, a gadget that
writes one register and clobbers another needs no special treatment — both
effects are just fields of the returned tuple. This sidesteps the single-output
restriction in classic component-based program synthesis (Jha, Gulwani, Seshia,
Tiwari, *Oracle-Guided Component-Based Program Synthesis*, ICSE 2010), where
multi-output components require extra encoding machinery.

## Robustness = ∃∀ = CEGIS

The `POISON` sentinel is a simplification: it pretends the clobbered value is a
*known* constant. The faithful model replaces each clobber with a **fresh
unknown** — the clobbered register could hold anything. The spec then becomes:

> ∃ chain. ∀ clobber-values. the chain still reaches the target.

That is a genuine **∃∀ (exists-forall) synthesis** problem — synthesize one
chain that works against every adversarial environment. This is exactly the
shape **CEGIS** (counterexample-guided inductive synthesis) is built for: each
counterexample is a concrete environment (a clobber assignment) that broke the
current candidate chain, and the synthesizer refines to defeat it. The
brute-force `holds_for_all` check in `src/synthesize.py` is the naive stand-in
for the inductive-verification half of that loop.

## Toward reactive synthesis

If the environment is **adaptive** — e.g. re-randomization between steps, or
settings where the attacker reads state and then reacts — the problem stops
being one-shot. It becomes a **two-player game** between the chain and the
environment, i.e. **reactive synthesis**. The specification is then naturally
**temporal over the execution trace** (properties that must hold *throughout*
the run) rather than a single final-state check. The final-state constraint used
here is the degenerate, one-move case of that game.

## Related work (formalization lens only)

Cited for framing; this repo implements **none** of their operational machinery.

- **SGC** — SMT-based gadget chaining; unsound with a resample strategy.
- **ARCANIST** — USENIX Security 2025; robust one-shot SMT formulation.
- **Q** — Schwartz, Avgerinos, Brumley, *Q: Exploit Hardening Made Easy*,
  USENIX Security 2011; the pre-SMT "ROP compiler" skeleton.

## Future work: an abstract memory model (not built here)

The natural next formalization step, still fully abstract: give `State` an
`Array Int Int` field and add a `write(addr, val)` gadget. That exposes
write-what-where-style data flow and is where the **∀-over-layout** distinction
starts to bite — reaching a target for *every* memory layout is a stronger
robustness demand than reaching it for every register-clobber value. It stays
abstract (integer-indexed array, no real addresses, no payload). Implement only
if explicitly requested in a later pass.
