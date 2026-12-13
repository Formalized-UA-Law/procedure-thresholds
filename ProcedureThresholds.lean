import ProcedureThresholds.Basic
import ProcedureThresholds.Generated

open ProcedureThresholds.Generated

/-
`lake build` elaborates every theorem.
These commands record the axioms of one theorem of each kind.
`tools/verify.py` prints the axioms of every theorem.
-/

#print axioms conditions_ok
#print axioms pair_relations
#print axioms natural_persons_band
#print axioms appeal_parts_at_the_number
#print axioms brackets_one_two_share
#print axioms ProcedureThresholds.same_conditions_agree
