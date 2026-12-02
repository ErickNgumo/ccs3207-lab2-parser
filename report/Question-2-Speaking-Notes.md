# Question 2 speaking notes

## Expression

`(20 - 8) / 2`

## Short answer to say in the demonstration

> My prediction was that the parser would accept the expression and group it as `(20 - 8) / 2`, giving 6 by hand. This differs from case 1, `20 - 8 / 2`, which groups as `20 - (8 / 2)` because division normally has higher precedence. The rule responsible for the change is `Factor : '(' Expr ')'`. It forces the subtraction inside the parentheses to become a single factor before the outside division can be handled. In the trace, `shift : '(' Expr ')' _ '/' ...` is followed by `reduce : _ Factor '/' ...`. That shows the parser has completed the parenthesized subtraction and reduced it to one factor before processing the slash.

## If the lecturer asks follow-up questions

**What grouping changed from case 1?**

Case 1 is `20 - (8 / 2)`. Case 2 is `(20 - 8) / 2`. The operation performed first changes from division to subtraction.

**Which exact rules matter?**

```text
Expr   : Expr '-' Term
Term   : Term '/' Power
Factor : '(' Expr ')'
```

`Term : Term '/' Power` normally gives division higher precedence than subtraction. `Factor : '(' Expr ')'` overrides that default by packaging the enclosed subtraction as one factor.

**How do you interpret the underscore?**

The stack is on the left and the unread input is on the right. In `shift : '(' Expr ')' _ '/' ...`, the closing parenthesis is already on the stack and the outside slash is still the next input token.

**What is the hand calculation?**

`20 - 8 = 12`, then `12 / 2 = 6`.

**What happens if the closing parenthesis is removed?**

The parser reaches end-of-input in state 12 and reports an error because it is still waiting for `)` to finish `Factor : '(' Expr ')'`.

## Memory cue

**Predict -> compare -> rule -> trace:**

1. Predict `(20 - 8) / 2` and `6`.
2. Compare with case 1: `20 - (8 / 2)`.
3. Name `Factor : '(' Expr ')'`.
4. Point to `shift '(' Expr ')' _ '/'` then `reduce _ Factor '/'`.
