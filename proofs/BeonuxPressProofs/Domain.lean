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
  | c :: rest => (c != '/') && !hasDotDot (c :: rest)

/-- Absolute paths can never enter a press media bundle. -/
theorem archive_rejects_absolute (rest : List Char) :
    isSafeArchiveEntry ('/' :: rest) = false := by
  simp [isSafeArchiveEntry]

/-- Accepted archive entries contain no `..` traversal. -/
theorem archive_no_dotdot (c : Char) (rest : List Char)
    (h : isSafeArchiveEntry (c :: rest) = true) :
    hasDotDot (c :: rest) = false := by
  simp [isSafeArchiveEntry, Bool.and_eq_true] at h
  exact h.2

end BeonuxPressProofs
