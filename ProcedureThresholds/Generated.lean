import ProcedureThresholds.Basic

set_option maxHeartbeats 0
set_option maxRecDepth 20000

namespace ProcedureThresholds.Generated

open ProcedureThresholds

/- Corpus commit `736055ecb1cecf8a1a739a04ae59545ebcbd44fd`. -/

def conditions : List Condition := [
  { act := Act.civilProcedure, code := 190000, headingOrdinal := 1, part := 6, line := 797, index := 1, person := Person.any, role := Role.smallClaim, cmp := Cmp.le, count := 30 },
  { act := Act.civilProcedure, code := 190000, headingOrdinal := 1, part := 6, line := 803, index := 1, person := Person.any, role := Role.notSmallByCourt, cmp := Cmp.gt, count := 80 },
  { act := Act.civilProcedure, code := 190000, headingOrdinal := 1, part := 6, line := 821, index := 1, person := Person.any, role := Role.consumerSmallClaim, cmp := Cmp.le, count := 60 },
  { act := Act.civilProcedure, code := 1610000, headingOrdinal := 1, part := 1, line := 4449, index := 1, person := Person.any, role := Role.orderOnContract, cmp := Cmp.le, count := 100 },
  { act := Act.civilProcedure, code := 2740000, headingOrdinal := 1, part := 4, line := 7563, index := 1, person := Person.any, role := Role.notSimplified, cmp := Cmp.gt, count := 250 },
  { act := Act.civilProcedure, code := 2790000, headingOrdinal := 1, part := 6, line := 7671, index := 1, person := Person.any, role := Role.noHearing, cmp := Cmp.le, count := 30 },
  { act := Act.civilProcedure, code := 3690000, headingOrdinal := 1, part := 1, line := 9693, index := 1, person := Person.any, role := Role.appealWithoutNotice, cmp := Cmp.lt, count := 30 },
  { act := Act.civilProcedure, code := 3890000, headingOrdinal := 1, part := 3, line := 10077, index := 1, person := Person.any, role := Role.noCassation, cmp := Cmp.le, count := 250 },
  { act := Act.administrativeProcedure, code := 120000, headingOrdinal := 1, part := 4, line := 719, index := 1, person := Person.any, role := Role.generalOnlyDamage, cmp := Cmp.gt, count := 100 },
  { act := Act.administrativeProcedure, code := 120000, headingOrdinal := 1, part := 4, line := 728, index := 1, person := Person.legal, role := Role.generalOnlyRecovery, cmp := Cmp.gt, count := 500 },
  { act := Act.administrativeProcedure, code := 120000, headingOrdinal := 1, part := 4, line := 728, index := 2, person := Person.natural, role := Role.generalOnlyRecovery, cmp := Cmp.gt, count := 80 },
  { act := Act.administrativeProcedure, code := 120000, headingOrdinal := 1, part := 6, line := 767, index := 1, person := Person.legal, role := Role.minorRecovery, cmp := Cmp.le, count := 100 },
  { act := Act.administrativeProcedure, code := 120000, headingOrdinal := 1, part := 6, line := 767, index := 2, person := Person.natural, role := Role.minorRecovery, cmp := Cmp.le, count := 30 },
  { act := Act.administrativeProcedure, code := 2570000, headingOrdinal := 1, part := 4, line := 7157, index := 1, person := Person.any, role := Role.notSimplifiedDamage, cmp := Cmp.gt, count := 100 },
  { act := Act.administrativeProcedure, code := 2570000, headingOrdinal := 1, part := 4, line := 7166, index := 1, person := Person.legal, role := Role.notSimplifiedRecovery, cmp := Cmp.gt, count := 500 },
  { act := Act.administrativeProcedure, code := 2570000, headingOrdinal := 1, part := 4, line := 7166, index := 2, person := Person.natural, role := Role.notSimplifiedRecovery, cmp := Cmp.gt, count := 100 },
  { act := Act.administrativeProcedure, code := 2630000, headingOrdinal := 1, part := 1, line := 7304, index := 1, person := Person.legal, role := Role.writtenRecovery, cmp := Cmp.le, count := 100 },
  { act := Act.administrativeProcedure, code := 2630000, headingOrdinal := 1, part := 1, line := 7304, index := 2, person := Person.natural, role := Role.writtenRecovery, cmp := Cmp.le, count := 30 },
]

def pairs : List Pair := [
  { act := Act.administrativeProcedure, firstLine := 719, firstPerson := Person.any, secondLine := 7157, secondPerson := Person.any },
  { act := Act.administrativeProcedure, firstLine := 728, firstPerson := Person.legal, secondLine := 7166, secondPerson := Person.legal },
  { act := Act.administrativeProcedure, firstLine := 728, firstPerson := Person.natural, secondLine := 7166, secondPerson := Person.natural },
  { act := Act.civilProcedure, firstLine := 797, firstPerson := Person.any, secondLine := 7671, secondPerson := Person.any },
  { act := Act.civilProcedure, firstLine := 797, firstPerson := Person.any, secondLine := 9693, secondPerson := Person.any },
  { act := Act.civilProcedure, firstLine := 10077, firstPerson := Person.any, secondLine := 7563, secondPerson := Person.any },
]

def brackets : List Bracket := [
  { code := 1800000, headingOrdinal := 1, part := 5, point := 1, line := 6272, lowYears := none, highYears := some 3, sumLow := 2, sumHigh := 5 },
  { code := 1800000, headingOrdinal := 1, part := 5, point := 2, line := 6278, lowYears := some 3, highYears := some 5, sumLow := 5, sumHigh := 10 },
  { code := 1800000, headingOrdinal := 1, part := 5, point := 3, line := 6284, lowYears := some 5, highYears := some 10, sumLow := 10, sumHigh := 20 },
  { code := 1800000, headingOrdinal := 1, part := 5, point := 4, line := 6290, lowYears := some 10, highYears := none, sumLow := 20, sumHigh := 50 },
]

theorem conditions_ok : conditionsOk conditions = true := by decide
theorem condition_count : conditions.length = 18 := rfl
theorem bracket_count : brackets.length = 4 := rfl

/-- How the two conditions of every pair stand to each other. -/
theorem pair_relations :
    pairs.map (pairRelation conditions) = [
      some Relation.same,
      some Relation.same,
      some Relation.differentNumber,
      some Relation.same,
      some Relation.differentEnd,
      some Relation.cleanCut,
    ] := by decide

/-- The numbers the theorems below use, as stored. -/
theorem pair_numbers :
    pairs.map (pairCounts conditions) = [
      some (100, 100),
      some (500, 500),
      some (80, 100),
      some (30, 30),
      some (30, 30),
      some (250, 250),
    ] := by decide

/-- For every sum and every subsistence minimum: the two articles of the Code of
Administrative Procedure answer differently for a natural person exactly when the
sum is above the lower number and not above the higher one. -/
theorem natural_persons_band (a M : Nat) :
    (holds Cmp.gt 80 a M ∧ ¬ holds Cmp.gt 100 a M) ↔ (80 * M < a ∧ a ≤ 100 * M) := by
  show (80 * M < a ∧ ¬ 100 * M < a) ↔ _
  omega

/-- The reverse never happens. -/
theorem natural_persons_never_the_other_way (a M : Nat) :
    ¬ (holds Cmp.gt 100 a M ∧ ¬ holds Cmp.gt 80 a M) := by
  show ¬ (100 * M < a ∧ ¬ 80 * M < a)
  omega

/-- A natural person's case in that band is not a minor one either. -/
theorem the_band_is_not_minor (a M : Nat) (h : holds Cmp.gt 80 a M) :
    ¬ holds Cmp.le 30 a M := by
  have h' : 80 * M < a := h
  show ¬ a ≤ 30 * M
  omega

/-- For legal persons the two articles agree for every sum. -/
theorem legal_persons_agree (a M : Nat) :
    holds Cmp.gt 500 a M ↔ holds Cmp.gt 500 a M := Iff.rfl

theorem damage_claims_agree (a M : Nat) :
    holds Cmp.gt 100 a M ↔ holds Cmp.gt 100 a M := Iff.rfl

/-- For every claim and every subsistence minimum: the small claim of article 19 and
the appeal without notice of article 369 of the Civil Procedure Code part ways
exactly at the number itself. -/
theorem appeal_parts_at_the_number (a M : Nat) :
    (holds Cmp.le 30 a M ∧ ¬ holds Cmp.lt 30 a M) ↔ a = 30 * M := by
  show (a ≤ 30 * M ∧ ¬ a < 30 * M) ↔ _
  omega

theorem appeal_without_notice_is_a_small_claim (a M : Nat) (h : holds Cmp.lt 30 a M) :
    holds Cmp.le 30 a M := by
  have h' : a < 30 * M := h
  show a ≤ 30 * M
  omega

/-- Every claim is on exactly one side of the cassation number. -/
theorem cassation_cuts_cleanly (a M : Nat) :
    holds Cmp.le 250 a M ↔ ¬ holds Cmp.gt 250 a M := by
  show a ≤ 250 * M ↔ ¬ 250 * M < a
  omega

/-- The four brackets of article 180 of the Criminal Procedure Code, as stored. -/
theorem bracket_bounds :
    brackets.map (fun b => (b.lowYears, b.highYears)) =
      [(none, some 3), (some 3, some 5), (some 5, some 10), (some 10, none)] := by decide

/-- `y` is a term and `k` the number of its units in a year. For every term:
the first and the second bracket both hold exactly at the shared number of years. -/
theorem brackets_one_two_share (y k : Nat) :
    (inBracket none (some 3) y k ∧ inBracket (some 3) (some 5) y k) ↔
      y = 3 * k := by
  show ((True ∧ y ≤ 3 * k) ∧ (3 * k ≤ y ∧ y ≤ 5 * k)) ↔ _
  simp only [true_and]
  omega

theorem brackets_two_three_share (y k : Nat) :
    (inBracket (some 3) (some 5) y k ∧
      inBracket (some 5) (some 10) y k) ↔ y = 5 * k := by
  show ((3 * k ≤ y ∧ y ≤ 5 * k) ∧ (5 * k ≤ y ∧ y ≤ 10 * k)) ↔ _
  omega

/-- The last two never hold together: the last one starts strictly above. -/
theorem last_two_brackets_never_overlap (y k : Nat) :
    ¬ (inBracket (some 5) (some 10) y k ∧ overBracket 10 y k) := by
  show ¬ ((5 * k ≤ y ∧ y ≤ 10 * k) ∧ 10 * k < y)
  omega

/-- Every term falls into at least one bracket. -/
theorem every_term_has_a_bracket (y k : Nat) :
    inBracket none (some 3) y k ∨ inBracket (some 3) (some 5) y k ∨
      inBracket (some 5) (some 10) y k ∨ overBracket 10 y k := by
  show (True ∧ y ≤ 3 * k) ∨ (3 * k ≤ y ∧ y ≤ 5 * k) ∨
    (5 * k ≤ y ∧ y ≤ 10 * k) ∨ 10 * k < y
  simp only [true_and]
  omega

/-- The sums of neighbouring brackets meet at one number, so at a shared term the
penalty may be anything from the lower bracket's floor to the higher one's ceiling. -/
theorem bracket_sums_meet :
    brackets.map (fun b => (b.sumLow, b.sumHigh)) =
      [(2, 5), (5, 10), (10, 20), (20, 50)] := by decide

end ProcedureThresholds.Generated
