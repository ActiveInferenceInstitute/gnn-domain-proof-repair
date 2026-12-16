import FepSketches.finite_probability
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace PairedProofRepair

/-- Ignoring diagnostics from another scope makes a stale exclusion observationally inert. -/
theorem stale_mark_is_inert {α : Type} (current reported : ℕ) (head : α) (missing : Set α)
    (stale : reported ≠ current) :
    (if reported = current then insert head missing else missing) = missing := by
  simp [stale]

/-- Any dependency-closed verification queue checks grandchildren of a changed root. -/
theorem check_descendant {α : Type} (imports : α → α → Prop) (queued : Set α)
    (closed : ∀ {parent child}, parent ∈ queued → imports child parent → child ∈ queued)
    {root parent child : α} (edit : root ∈ queued)
    (first : imports parent root) (second : imports child parent) : child ∈ queued :=
  closed (closed edit first) second

#print axioms stale_mark_is_inert
#print axioms check_descendant

end PairedProofRepair
