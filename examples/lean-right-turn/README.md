# Pythagoras in Lean 4 · Why two terms vanish

Walk from A to B, turn 90 degrees, then walk to C. Call your steps **u** and **v**. The shortcut from A to C is **u + v**. Why does its squared length equal the sum of the two squared step lengths?

![A 15-unit step and a 20-unit step meet at a right angle. The shortcut measures 25. Two of the four dot products are zero.](turn.svg)

## Check it yourself

With [Lean 4.24.0](https://github.com/leanprover/lean4/releases/tag/v4.24.0) available, run this command from the folder containing [RightTurn.lean](RightTurn.lean). The `lean-toolchain` file pins that release for Elan users. **Mathlib version** does not apply. The file uses only Lean core.

```sh
lean RightTurn.lean
```

Expected output on that release

```text
'RightTurn.pythagoras' does not depend on any axioms
(0, 225, 400, 625)
'Walk.grid' depends on axioms: [propext]
```

The middle line gives the dot product of the two steps, then the three squared lengths. The surrounding lines report exactly which [axioms](https://lean-lang.org/doc/reference/latest/Axioms/) each proof depends on. The general argument uses none. The integer example uses Lean's built-in propositional extensionality through library results. The file introduces no axioms.

## Start with four numbers

An arrow records how far you move horizontally and vertically. For two arrows, multiply their horizontal components, multiply their vertical components, then add the products. That number is their **dot product**, written **u · v**.

* **Check the turn.** The two arrows are (9, 12) and (−16, 12). Their dot product is 9 × (−16) + 12 × 12 = −144 + 144 = 0. For two nonzero arrows in the plane, zero means perpendicular.
* **Check the sides.** An arrow dotted with itself gives its squared Euclidean length. Here 9² + 12² = 225 and (−16)² + 12² = 400.
* **Check the shortcut.** Add the arrows to get (−7, 24). Its squared length is 49 + 576 = 625.

The example checks one walk. The next calculation explains every right turn. Multiply out the two copies of the sum just as you would multiply two brackets.

```text
(u + v) · (u + v)  =  u · u  +  u · v  +  v · u  +  v · v
                   =  u · u  +    0    +    0    +  v · v
                   =  u · u  +  v · v
```

The two zeros are the entire reason the shortcut obeys Pythagoras. Try replacing −16 with −15. The dot product becomes 9. Both mixed terms now contribute 9, so the shortcut's square exceeds the sum of the other squares by 18.

## Follow the proof in the file

The [general theorem](RightTurn.lean#L22-L42) takes any vectors and any scalar type satisfying the displayed rules. Real Euclidean vectors with the usual dot product satisfy them. Squared length here means the dot product with oneself. This formulation needs no square roots.

| Lines | What Lean knows or proves |
| --- | --- |
| [4–5](RightTurn.lean#L4-L5) | `sq dot x` abbreviates `dot x x`. |
| [8–19](RightTurn.lean#L8-L19) | `keepOne` computes one row of the table. Flip the arguments, split the sum, replace the perpendicular product with zero, then drop the zero. |
| [22–29](RightTurn.lean#L22-L29) | `split` distributes the dot product over addition. `flip` exchanges its arguments. `addZero` removes a trailing zero. `swapSum` exchanges the steps. The hypothesis `right` supplies the right angle. |
| [30–31](RightTurn.lean#L30-L31) | **1.** Reversing the dot product preserves zero. Name this fact `back`. |
| [32–34](RightTurn.lean#L32-L34) | **2.** Use `keepOne` with u first. The first row contributes only u · u. |
| [35–38](RightTurn.lean#L35-L38) | **3.** Write the sum as v + u. Use the same proof with v first and `back` for perpendicularity. The second row contributes only v · v. |
| [39–42](RightTurn.lean#L39-L42) | **4.** Split the shortcut square into those two rows. Substitute the proved results to finish. |

[Lines 51–77](RightTurn.lean#L51-L77) build a concrete plane with integer coordinates. Lean checks the rules directly using distributivity and the order of additions and multiplications. The resulting theorem covers **every** perpendicular pair on this grid. [Lines 79–89](RightTurn.lean#L79-L89) apply it to the pictured walk and separately verify each number.

## How Lean checks a proof

Lean is a proof assistant. A **type** describes what kind of object a piece of code supplies. For example, `Int` is the type of integers. A [proposition](https://lean-lang.org/theorem_proving_in_lean4/Propositions-and-Proofs/) such as `dot u v = 0` is itself a type. Giving Lean a term of that type supplies a proof.

In `(right : dot u v = 0)`, the name on the left is evidence of the statement on the right. Anyone using the theorem must provide that evidence. This is why changing −16 to −15 breaks the angle check.

[Tactics](https://lean-lang.org/doc/reference/latest/Tactic-Proofs/) help construct the proof. Read `have` as saving an intermediate result, `rw` as replacing equals by equals, and `exact` as supplying the missing evidence. A `calc` block chains equalities. The small kernel checks the finished proof term against the stated claim. The numerical examples use `decide` for computable equalities.

[Mathlib](https://leanprover-community.github.io/) is a community library of definitions and checked theorems. It supplies a ready-made theory of real inner product spaces. Keeping this proof small makes the handful of rules visible.

## Where this technique travels

[Lean users](https://lean-lang.org/use-cases/) formalize research mathematics and verify properties of software and hardware. A cryptography proof might check that an implementation computes a specified formula. AI systems can propose proof steps for the kernel to check. In class, changing one coordinate is an immediate way to see which hypothesis matters.

Prepared by TraceCraft for the Lean 4 challenge with OpenAI Codex. The diagram, explanation and proof are original to this entry.
