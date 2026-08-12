(set-logic ALL)

;; Abstract machine state: four "registers" as unbounded integers
(declare-datatype State
  ((mk (rax Int) (rdi Int) (rsi Int) (rdx Int))))

;; Gadget semantics as total State -> State functions.
;; pop gadgets load an attacker-chosen immediate (to be synthesized).
(define-fun g_pop_rdi ((imm Int) (s State)) State
  (mk (rax s) imm (rsi s) (rdx s)))
(define-fun g_pop_rax ((imm Int) (s State)) State
  (mk imm (rdi s) (rsi s) (rdx s)))

;; mov rsi, rax : sets rsi from rax AND clobbers rdx (a real side effect).
;; Toy clobber = poison sentinel; the faithful version is a fresh unknown (see FORMALIZATION.md).
(define-fun g_mov_rsi_rax ((s State)) State
  (mk (rax s) (rdi s) (rax s) 999999999))

;; xor rdx, rdx : zero rdx.
(define-fun g_xor_rdx ((s State)) State
  (mk (rax s) (rdi s) (rsi s) 0))

;; The chain to synthesize: a composition over the gadget library.
(synth-fun chain ((s0 State)) State
  ((C State) (I Int))
  ((C State (s0
             (g_pop_rdi I C)
             (g_pop_rax I C)
             (g_mov_rsi_rax C)
             (g_xor_rdx C)))
   (I Int ((Constant Int)))))

;; Spec: from ANY initial state, reach rdi=100, rsi=200, rdx=0.
(declare-var s State)
(constraint (= (rdi (chain s)) 100))
(constraint (= (rsi (chain s)) 200))
(constraint (= (rdx (chain s)) 0))
(check-synth)
