# CCS 3207 Compiler Construction - Lab 2

This repository contains the completed grammar experiment for **“Can you trust an accepted expression?”** It keeps the required submission files at the root so they are easy to demonstrate, with supporting traces, the report, and the original references in separate folders.

## What was done

- Extended the Lab 1 grammar with subtraction, division, and exponentiation.
- Implemented `+` and `-` at the lowest precedence, `*` and `/` at the middle level, and `^` at the highest level.
- Used left recursion for the left-associative operators and right recursion for powers.
- Created all six original cases and six companion cases.
- Included addition, a missing closing parenthesis, and a repaired version of case 6.
- Built `ReviewCopy.jacc` with the proposed incorrect division rule.
- Added a short challenge accepted by both grammars but grouped differently.
- Ran every input with jacc and saved the traces under `evidence/`.
- Verified that both generated `.output` files report zero shift/reduce and zero reduce/reduce conflicts.
- Prepared a shared report and focused speaking notes for Question 2.

## Main files

```text
TeamArithmetic.jacc       correct calculator grammar
ReviewCopy.jacc           proposed grammar being reviewed
case01.expr ... case06.expr
case01b.expr ... case06b.expr
challenge.expr            NUMBER '+' NUMBER '/' NUMBER
teammate-check.expr       NUMBER '/' NUMBER
TeamArithmetic.output     parser states and conflict count
ReviewCopy.output         review parser states and conflict count
evidence/                 saved jacc traces
report/                   shared report and Question 2 notes
references/               assignment, Lab 1, and starter files
scripts/                  optional scripts to rerun all cases
```

## Commands for the live challenge

From the group folder in the layout used by the lab sheet:

```powershell
..\jacc.bat -p -t -v TeamArithmetic.jacc -r challenge.expr
..\jacc.bat -p -t -v ReviewCopy.jacc -r challenge.expr
```

If running the jar directly on Linux or macOS:

```bash
java -jar /path/to/jacc.jar -p -t -v TeamArithmetic.jacc -r challenge.expr
java -jar /path/to/jacc.jar -p -t -v ReviewCopy.jacc -r challenge.expr
```

The token file can represent `8 + 4 / 2`. The correct grammar groups it as `8 + (4 / 2)`, while the review grammar groups it as `(8 + 4) / 2`.

## Rerun the complete test set

PowerShell:

```powershell
.\scripts\run-all.ps1 -JaccJar C:\path\to\jacc.jar
```

Bash:

```bash
./scripts/run-all.sh /path/to/jacc.jar
```

## Before submission

Replace the five `[add name]` placeholders in the report and record the three real peer-pair predictions. They are intentionally not invented here. Owner 2 is listed as Erick Ngumo because Question 2 is the requested presentation focus.
