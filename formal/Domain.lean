import FepSketches.policy_tree

namespace SolProofRepair

/-- At a one-call horizon the stable demotion rule takes the first candidate
unless only it is marked by the missing-name diagnostic. -/
def firstCallTree {Candidate : Type} (first fallback : Candidate)
    (missing : Candidate → Bool) : FEP.PolicyTrees.PolicyTree Candidate Bool 1 :=
  (if missing first && !(missing fallback) then fallback else first, fun _ => PUnit.unit)

/-- Marking only the accepted first candidate replaces first-call success
with failure. This describes scheduling and leaves verification fixed. -/
theorem false_diagnostic_can_remove_first_call_success {Candidate : Type}
    (accepted rejected : Candidate) (valid : Candidate → Prop) (missing : Candidate → Bool)
    (accepts : valid accepted) (rejects : ¬ valid rejected)
    (falsePositive : missing accepted = true) (unmarked : missing rejected = false) :
    valid ((firstCallTree accepted rejected (fun _ => false) :
      Candidate × (Bool → PUnit)).1) ∧
    ¬ valid ((firstCallTree accepted rejected missing : Candidate × (Bool → PUnit)).1) := by
  simp [firstCallTree, falsePositive, unmarked, accepts, rejects]

#print axioms false_diagnostic_can_remove_first_call_success

/-- The current checker can use only negative diagnostics from its own scope. -/
def currentMarks (scope : Nat) (messages : List (Nat × Nat)) : List Nat :=
  (messages.filter fun message => message.1 == scope).map Prod.snd

/-- The first stable dispatch with only stale marks agrees with dispatch with
all initial marks masked. The property is independent of the work budget. -/
theorem stale_only_dispatch_eq_masked (scope first fallback : Nat)
    (messages : List (Nat × Nat))
    (stale : ∀ m ∈ messages, m.1 ≠ scope) :
    firstCallTree first fallback (fun name => (currentMarks scope messages).contains name) =
      firstCallTree first fallback (fun _ => false) := by
  have noCurrent : messages.filter (fun message => message.1 == scope) = [] := by
    apply List.filter_eq_nil_iff.mpr
    intro message member
    simpa using stale message member
  simp [currentMarks, noCurrent]

/-- Scope and term identities belong to the audited check, rather than to the
cheaper existence probe that schedules which proof should be checked. -/
structure CheckReceipt where
  scope : Nat
  term : Nat
  verified : Bool
  axioms : List Nat

def acceptsReceipt (scope term : Nat) (receipt : Option CheckReceipt) : Bool :=
  match receipt with
  | none => false
  | some item => item.scope == scope && item.term == term && item.verified && item.axioms.isEmpty

theorem accepted_trace_has_current_audit (scope term : Nat)
    (trace : List (Option CheckReceipt)) :
    trace.any (acceptsReceipt scope term) = true →
      ∃ item, some item ∈ trace ∧ item.scope = scope ∧ item.term = term ∧
        item.verified = true ∧ item.axioms = [] := by
  intro acceptedTrace
  obtain ⟨event, member, accepted⟩ := List.any_eq_true.mp acceptedTrace
  cases event with
  | none => simp [acceptsReceipt] at accepted
  | some item =>
      refine ⟨item, member, ?_⟩
      simpa [acceptsReceipt, Bool.and_eq_true, and_assoc] using accepted

#print axioms stale_only_dispatch_eq_masked
#print axioms accepted_trace_has_current_audit

end SolProofRepair
