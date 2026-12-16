import FepSketches.finite_probability
import Mathlib.Tactic.Ring

namespace ValidationProofRepair

theorem reserve_check (spent probe check budget : ℕ) (h : spent + probe + check ≤ budget) :
    spent + probe ≤ budget ∧ check ≤ budget - (spent + probe) := by
  omega

#print axioms reserve_check

theorem complete_manifest (broken reachable checks : Set ℕ) (h : broken ⊆ reachable) (k : reachable ⊆ checks) :
    broken ⊆ checks := by
  exact Set.Subset.trans h k

#print axioms complete_manifest

end ValidationProofRepair
