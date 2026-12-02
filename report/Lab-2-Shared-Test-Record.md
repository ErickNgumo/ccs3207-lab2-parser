# CCS 3207 Compiler Construction - Group Lab 2

## Shared test record: Can you trust an accepted expression?

**Date:** 2 December 2026

**Correct grammar:** `TeamArithmetic.jacc`

**Review grammar:** `ReviewCopy.jacc`

### Group members

| Owner | Name | Investigation |
|---:|---|---|
| 1 | [add name] | `20 - 8 / 2` |
| 2 | Erick Ngumo | `(20 - 8) / 2` |
| 3 | [add name] | `24 / 6 / 2` |
| 4 | [add name] | `2 ^ 3 ^ 2` |
| 5 | [add name] | `3 * 2 ^ 3` |
| 6 | [add name] | `2 ^ ^ 3` |

> Complete the five name placeholders and the real peer-prediction record before submission. These facts cannot be reconstructed from parser output.

## 1. Grammar design

The grammar encodes precedence through nonterminal levels. `Expr` handles the lowest-precedence `+` and `-`; `Term` handles `*` and `/`; `Power` handles `^`; and `Factor` handles numbers and parenthesized expressions. Left recursion makes the first two levels left-associative. The power rule is right-recursive:

```text
Power : Factor '^' Power
      | Factor
```

The right operand is another `Power`, so `2 ^ 3 ^ 2` becomes `2 ^ (3 ^ 2)`. Parentheses become a `Factor` through `Factor : '(' Expr ')'`, allowing them to override the normal precedence.

The final line of `TeamArithmetic.output` is:

```text
0 shift/reduce and 0 reduce/reduce conflicts reported.
```

## 2. Original investigations

### Owner 1 - `case01.expr` - `20 - 8 / 2`

**Prediction before running:** Accept and group as `20 - (8 / 2)` because division is in `Term`, one level above subtraction in `Expr`. The right operand of subtraction is the complete term `8 / 2`.

**Observed:** Accept; grouping `20 - (8 / 2)` (numerically `16`).

**Decisive trace excerpt:**

```text
reduce :  Expr '-' _ Term '/' ...
goto   :  Expr '-' Term _ '/' ...
shift  :  Expr '-' Term '/' _ NUMBER ...
```

The parser shifts `/` to extend the right-hand `Term` before it can reduce the subtraction.

### Owner 2 - `case02.expr` - `(20 - 8) / 2`

**Prediction before running:** Accept and group as `(20 - 8) / 2`. The parentheses require the subtraction to finish before the outside division is processed.

**Observed:** Accept; grouping `(20 - 8) / 2` (numerically `6`). Compared with case 1, subtraction is now completed first instead of division.

**Decisive trace excerpt:**

```text
shift  :  '(' Expr ')' _ '/' ...
reduce :  _ Factor '/' ...
goto   :  Factor _ '/' ...
```

The responsible rule is `Factor : '(' Expr ')'`. It turns the completed parenthesized subtraction into one `Factor`; that factor then becomes the left operand of `Term : Term '/' Power`.

### Owner 3 - `case03.expr` - `24 / 6 / 2`

**Prediction before running:** Accept and group left-to-right as `(24 / 6) / 2` because the division rule is left-recursive.

**Observed:** Accept; grouping `(24 / 6) / 2` (numerically `2`). The second slash is still waiting as lookahead when the first division reduces.

**Decisive trace excerpt:**

```text
reduce :  Term '/' _ Power '/' ...
goto   :  Term '/' Power _ '/' ...
reduce :  _ Term '/' ...
```

The slash to the right of the underscore is the second slash, which has not yet been consumed.

### Owner 4 - `case04.expr` - `2 ^ 3 ^ 2`

**Prediction before running:** Accept and group as `2 ^ (3 ^ 2)` because the right side of the power rule is another `Power`.

**Observed:** Accept; the inner/right power reduces first, so the value is `2 ^ 9 = 512`, not `64`.

**Decisive trace excerpt:**

```text
shift  :  Factor '^' Factor '^' _ NUMBER ...
reduce :  Factor '^' Factor '^' _ Power $end
reduce :  Factor '^' _ Power $end
```

The parser shifts the second `^` before reducing the first power. It therefore builds the right-hand power first.

### Owner 5 - `case05.expr` - `3 * 2 ^ 3`

**Prediction before running:** Accept and group as `3 * (2 ^ 3)` because power has higher precedence than multiplication.

**Observed:** Accept; grouping `3 * (2 ^ 3)` (numerically `24`).

**Decisive trace excerpt:**

```text
shift  :  Term '*' NUMBER _ '^' ...
reduce :  Term '*' _ Factor '^' ...
shift  :  Term '*' Factor '^' _ NUMBER ...
```

When `^` appears after the second number, the number becomes a `Factor` and the parser shifts the power sign. Multiplication waits until the complete `Power` is available.

### Owner 6 - `case06.expr` - `2 ^ ^ 3`

**Prediction before running:** Reject at the second `^`. After the first power sign, the grammar requires a new `Power`, which must begin with `NUMBER` or `(`.

**Observed:** First error at the second power sign: `error in state 9, next symbol '^'`.

**Decisive trace excerpt:**

```text
reduce :  _ Factor '^' ...
goto   :  Factor _ '^' ...
shift  :  Factor '^' _ '^' ...
error in state 9, next symbol '^'
```

State 9 in `TeamArithmetic.output` accepts `NUMBER` or `(` at this point, not another `^`.

## 3. Companion cases

| File | Change | Prediction and observed effect |
|---|---|---|
| `case01b.expr` | Replace `-` with `+` | Accept as `20 + (8 / 2)`; it also ensures the twelve files include addition. |
| `case02b.expr` | Remove `)` | Reject at end-of-input in state 12 because the parenthesized expression never closes. |
| `case03b.expr` | Add parentheses around `6 / 2` | Accept as `24 / (6 / 2)`, changing the original left grouping. |
| `case04b.expr` | Add parentheses around `2 ^ 3` | Accept as `(2 ^ 3) ^ 2 = 64`, overriding right associativity. |
| `case05b.expr` | Add parentheses around `3 * 2` | Accept as `(3 * 2) ^ 3 = 216`, forcing multiplication before power. |
| `case06b.expr` | Remove the extra `^` | Accept as `2 ^ 3`; this repairs case 6. |

All observed outcomes matched these predictions. Full traces are saved under `evidence/team/`.

## 4. Review of the proposed division change

The proposed `ReviewCopy.jacc` moves division to the same level as addition and subtraction while leaving multiplication in `Term`:

```text
Expr : Expr '+' Term
     | Expr '-' Term
     | Expr '/' Term
     | Term
```

### First check

The teammate's `8 / 2` check is accepted by both grammars. It contains only one operator, so it cannot reveal a precedence relationship between division and another operator.

### Short challenge

`challenge.expr` contains:

```text
NUMBER '+' NUMBER '/' NUMBER
```

Using `8 + 4 / 2` as the concrete example:

| Grammar | Predicted and observed grouping | Hand calculation |
|---|---|---:|
| `TeamArithmetic.jacc` | `8 + (4 / 2)` | `10` |
| `ReviewCopy.jacc` | `(8 + 4) / 2` | `6` |

At the decisive `/` token, the correct grammar shifts the slash to extend the `Term` on the right of `+`:

```text
Team:   goto   : Expr '+' Term _ '/' ...
Team:   shift  : Expr '+' Term '/' _ NUMBER ...
```

The review grammar instead reduces the addition to `Expr` before shifting `/`:

```text
Review: goto   : Expr '+' Term _ '/' ...
Review: reduce : _ Expr '/' ...
Review: shift  : Expr '/' _ NUMBER ...
```

**Decision:** Do not merge the change. It gives division the same low precedence as addition and subtraction, contrary to the agreed calculator rules. The first test missed the fault because a single division has no competing operator with which to expose precedence.

Both grammars are conflict-free, which shows that zero parser conflicts and `Accept!` prove only that an input fits a grammar. They do not prove that the grammar implements the intended meaning.

## 5. Commands for the live demonstration

```powershell
..\jacc.bat -p -t -v TeamArithmetic.jacc -r challenge.expr
..\jacc.bat -p -t -v ReviewCopy.jacc -r challenge.expr
```

## 6. Peer-pair challenge record - complete during the group rehearsal

This section is intentionally left as a truthful live record rather than inventing peer activity.

| Receiving pair / names | Companion file chosen | Prediction before running | Observed result and what the pair learned |
|---|---|---|---|
| Pair 1: [add names] | [choose file] | [write before running] | [record after running] |
| Pair 2: [add names] | [choose file] | [write before running] | [record after running] |
| Pair 3: [add names] | [choose file] | [write before running] | [record after running] |

### AI claim checked against evidence

Claim to check: “Parentheses make the enclosed expression behave as one factor.” In `case02.expr`, the supporting lines are `shift : '(' Expr ')' _ '/' ...` followed by `reduce : _ Factor '/' ...`. The trace supports the claim because the entire parenthesized expression is reduced to `Factor` before the outside slash is processed.

## Conclusion

`TeamArithmetic.jacc` implements the agreed precedence and associativity rules and reports zero conflicts. The review experiment demonstrates why parser acceptance alone is insufficient: both grammars accept the challenge, but only the correct grammar gives division higher precedence than addition. The decision is therefore to keep the team grammar and reject the proposed change.
