/-
Thresholds of three procedure codes.

A condition compares a sum with a number of subsistence minimums for able-bodied
persons. The sum `a` and the minimum `M` are in one unit of money; nothing is
divided. The Civil Procedure Code and the Code of Administrative Procedure each
fix the minimum as of 1 January of the year of the procedural act, so within one
case at one time `M` is one number.

A bracket of article 180 of the Criminal Procedure Code compares a term of
imprisonment with numbers of years. The term `y` is counted in any unit of
which a year has `k`.
-/

namespace ProcedureThresholds

inductive Act where
  | civilProcedure
  | administrativeProcedure
  | criminalProcedure
deriving Repr, DecidableEq, BEq

inductive Person where
  | any
  | legal
  | natural
deriving Repr, DecidableEq, BEq

/-- `le`: «не перевищує»; `lt`: «менше»; `gt`: «перевищує»; `ge` is not met in these codes. -/
inductive Cmp where
  | le
  | lt
  | gt
  | ge
deriving Repr, DecidableEq, BEq

inductive Role where
  | smallClaim
  | notSmallByCourt
  | consumerSmallClaim
  | orderOnContract
  | notSimplified
  | noHearing
  | appealWithoutNotice
  | noCassation
  | generalOnlyDamage
  | generalOnlyRecovery
  | minorRecovery
  | notSimplifiedDamage
  | notSimplifiedRecovery
  | writtenRecovery
deriving Repr, DecidableEq, BEq

structure Condition where
  act : Act
  code : Nat
  headingOrdinal : Nat
  part : Nat
  line : Nat
  index : Nat
  person : Person
  role : Role
  cmp : Cmp
  count : Nat
deriving Repr, DecidableEq, BEq

/-- The sum `a` meets the comparison with `n` minimums of `M` each. -/
def holds (cmp : Cmp) (n a M : Nat) : Prop :=
  match cmp with
  | Cmp.le => a ≤ n * M
  | Cmp.lt => a < n * M
  | Cmp.gt => n * M < a
  | Cmp.ge => n * M ≤ a

def conditionsOk (xs : List Condition) : Bool :=
  xs.all fun c =>
    decide (0 < c.code) && decide (c.headingOrdinal = 1) && decide (0 < c.part) &&
      decide (0 < c.line) && decide (0 < c.index) && decide (0 < c.count)

inductive Relation where
  /-- The same comparison with the same number. -/
  | same
  /-- The same comparison with another number. -/
  | differentNumber
  /-- The same number and the same side, one with the number itself and one without. -/
  | differentEnd
  /-- The same number, opposite sides, the number itself on exactly one of them. -/
  | cleanCut
  | other
deriving Repr, DecidableEq, BEq

def relation (c d : Condition) : Relation :=
  if c.cmp = d.cmp then
    if c.count = d.count then Relation.same else Relation.differentNumber
  else if c.count ≠ d.count then Relation.other
  else
    match c.cmp, d.cmp with
    | Cmp.le, Cmp.lt | Cmp.lt, Cmp.le | Cmp.gt, Cmp.ge | Cmp.ge, Cmp.gt => Relation.differentEnd
    | Cmp.le, Cmp.gt | Cmp.gt, Cmp.le | Cmp.lt, Cmp.ge | Cmp.ge, Cmp.lt => Relation.cleanCut
    | _, _ => Relation.other

/-- Two conditions of one act set side by side, each named by its line and person. -/
structure Pair where
  act : Act
  firstLine : Nat
  firstPerson : Person
  secondLine : Nat
  secondPerson : Person
deriving Repr, DecidableEq, BEq

def conditionAt (xs : List Condition) (act : Act) (line : Nat) (person : Person) : Option Condition :=
  xs.find? fun c => c.act == act && c.line == line && c.person == person

def pairRelation (xs : List Condition) (p : Pair) : Option Relation :=
  match conditionAt xs p.act p.firstLine p.firstPerson, conditionAt xs p.act p.secondLine p.secondPerson with
  | some c, some d => some (relation c d)
  | _, _ => none

def pairCounts (xs : List Condition) (p : Pair) : Option (Nat × Nat) :=
  match conditionAt xs p.act p.firstLine p.firstPerson, conditionAt xs p.act p.secondLine p.secondPerson with
  | some c, some d => some (c.count, d.count)
  | _, _ => none

/-- For every sum: two conditions that stand as `same` hold together or not at all. -/
theorem same_conditions_agree (c d : Condition) (h : relation c d = Relation.same) (a M : Nat) :
    holds c.cmp c.count a M ↔ holds d.cmp d.count a M := by
  unfold relation at h
  by_cases h1 : c.cmp = d.cmp
  · by_cases h2 : c.count = d.count
    · rw [h1, h2]
    · simp [h1, h2] at h
  · simp only [h1, ite_false] at h
    by_cases h2 : c.count ≠ d.count
    · simp [h2] at h
    · simp only [h2, ite_false] at h
      cases hc : c.cmp <;> cases hd : d.cmp <;> simp [hc, hd] at h

/-- A bracket of article 180: the penalty on a surety for a term between two numbers of years. -/
structure Bracket where
  code : Nat
  headingOrdinal : Nat
  part : Nat
  point : Nat
  line : Nat
  /-- `none`: «не більше» alone, no lower number. -/
  lowYears : Option Nat
  /-- `none`: «понад», the lower number itself is outside. -/
  highYears : Option Nat
  sumLow : Nat
  sumHigh : Nat
deriving Repr, DecidableEq, BEq

/-- «не більше `high`» and «від `low` до `high`», both ends inside. -/
def inBracket (low high : Option Nat) (y k : Nat) : Prop :=
  (match low with | some l => l * k ≤ y | none => True) ∧
    (match high with | some h => y ≤ h * k | none => True)

/-- «понад `low`». -/
def overBracket (low y k : Nat) : Prop := low * k < y

end ProcedureThresholds
