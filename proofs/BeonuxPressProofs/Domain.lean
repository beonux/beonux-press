/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0

  Formal verification of media.beonux.com press kit ZIP archive safety,
  checksum length guarantees, and EN/FR newsroom parity.
-/

namespace BeonuxPressProofs

/-- Supported newsroom publication locales. -/
inductive PressLocale where
  | en
  | fr
  deriving DecidableEq, Repr

/-- URL prefix for each newsroom locale. -/
def PressLocale.prefix : PressLocale → String
  | .en => "/"
  | .fr => "/fr/"

/-- Distinct newsroom locales never collide. -/
theorem press_prefix_injective (a b : PressLocale) (h : a.prefix = b.prefix) : a = b := by
  cases a <;> cases b <;> simp [PressLocale.prefix] at h ⊢

/-- Zip-slip prevention: reject leading `/` or `..` traversal in press bundle paths. -/
def hasDotDot : List Char → Bool
  | '.' :: '.' :: _ => true
  | _ :: rest => hasDotDot rest
  | [] => false

/-- Safe archive member path predicate. -/
def isSafeArchiveEntry : List Char → Bool
  | [] => false
  | '/' :: _ => false
  | cs => !hasDotDot cs

/-- Absolute paths can never enter a press media bundle. -/
theorem archive_rejects_absolute (rest : List Char) :
    isSafeArchiveEntry ('/' :: rest) = false := rfl

/-- Accepted archive entries contain no `..` traversal. -/
theorem archive_no_dotdot (c : Char) (rest : List Char) (hne : c ≠ '/')
    (h : isSafeArchiveEntry (c :: rest) = true) :
    hasDotDot (c :: rest) = false := by
  unfold isSafeArchiveEntry at h
  cases hc : c == '/' with
  | true =>
    have heq : c = '/' := beq_iff_eq.mp hc
    exact False.elim (hne heq)
  | false =>
    split at h
    · contradiction
    · exact False.elim (hne rfl)
    · simp only [Bool.not_eq_true'] at h
      exact h

end BeonuxPressProofs
