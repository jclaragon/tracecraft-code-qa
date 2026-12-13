/- Lean 4.24.0, core only. The labels match the guide. -/
namespace RightTurn

-- A vector paired with itself gives its squared length.
def sq {V S : Type} (dot : V → V → S) (x : V) : S := dot x x

-- The rule we use twice, once for each leg.
theorem keepOne {V S : Type} [Add V] [Add S] [Zero S]
    (dot : V → V → S)
    (split : ∀ a b c, dot (a + b) c = dot a c + dot b c)
    (flip : ∀ a b, dot a b = dot b a)
    (addZero : ∀ t : S, t + 0 = t)
    (a b : V) (right : dot a b = 0) :
    dot a (a + b) = sq dot a := by
  calc
    dot a (a + b) = dot (a + b) a := flip a (a + b)
    _ = dot a a + dot b a := split a b a
    _ = dot a a + 0 := by rw [flip b a, right]
    _ = sq dot a := addZero (dot a a)

-- A to B is u, B to C is v, so A to C is u + v.
theorem pythagoras {V S : Type} [Add V] [Add S] [Zero S]
    (dot : V → V → S)
    (split : ∀ a b c, dot (a + b) c = dot a c + dot b c)
    (flip : ∀ a b, dot a b = dot b a)
    (addZero : ∀ t : S, t + 0 = t)
    (swapSum : ∀ a b : V, a + b = b + a)
    (u v : V) (right : dot u v = 0) :
    sq dot (u + v) = sq dot u + sq dot v := by
  -- 1. A right angle still looks right from the other side.
  have back : dot v u = 0 := (flip v u).trans right
  -- 2. Only the u part survives when we pair with u.
  have first : dot u (u + v) = sq dot u :=
    keepOne dot split flip addZero u v right
  -- 3. Reverse the sum so the same rule works for v.
  have second : dot v (u + v) = sq dot v := by
    rw [swapSum u v]
    exact keepOne dot split flip addZero v u back
  -- 4. The two surviving contributions make the diagonal square.
  calc
    sq dot (u + v) = dot u (u + v) + dot v (u + v) := split u v (u + v)
    _ = sq dot u + sq dot v := by rw [first, second]

end RightTurn

#print axioms RightTurn.pythagoras

-- A concrete plane, with integer coordinates for exact arithmetic.
namespace Walk

structure Arrow where
  x : Int
  y : Int

instance : Add Arrow where
  add a b := ⟨a.x + b.x, a.y + b.y⟩

def dot (a b : Arrow) := a.x * b.x + a.y * b.y

theorem split (a b c : Arrow) : dot (a + b) c = dot a c + dot b c := by
  change (a.x + b.x) * c.x + (a.y + b.y) * c.y = _
  unfold dot
  rw [Int.add_mul, Int.add_mul]
  rw [Int.add_assoc, Int.add_left_comm (b.x * c.x), ← Int.add_assoc]

theorem flip (a b : Arrow) : dot a b = dot b a := by
  unfold dot
  rw [Int.mul_comm a.x b.x, Int.mul_comm a.y b.y]

theorem swapSum (a b : Arrow) : a + b = b + a := by
  change Arrow.mk (a.x + b.x) (a.y + b.y) = Arrow.mk (b.x + a.x) (b.y + a.y)
  rw [Int.add_comm a.x, Int.add_comm a.y]

-- Any two perpendicular steps on this grid, without numeric restrictions.
theorem grid (a b : Arrow) (right : dot a b = 0) :
    RightTurn.sq dot (a + b) = RightTurn.sq dot a + RightTurn.sq dot b :=
  RightTurn.pythagoras dot split flip Int.add_zero swapSum a b right

def u : Arrow := ⟨9, 12⟩
def v : Arrow := ⟨-16, 12⟩

example : dot u v = 0 := by decide
example : RightTurn.sq dot (u + v) = RightTurn.sq dot u + RightTurn.sq dot v :=
  grid u v (by decide)
example : RightTurn.sq dot u = 15 * 15 := by decide
example : RightTurn.sq dot v = 20 * 20 := by decide
example : RightTurn.sq dot (u + v) = 25 * 25 := by decide

#eval (dot u v, RightTurn.sq dot u, RightTurn.sq dot v, RightTurn.sq dot (u + v))

end Walk
#print axioms Walk.grid
