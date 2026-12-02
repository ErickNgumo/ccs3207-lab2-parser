#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 /path/to/jacc.jar" >&2
  exit 2
fi

JACC_JAR=$1
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT_DIR"

mkdir -p evidence/team evidence/review

for test_file in case{01..06}.expr case{01..06}b.expr; do
  java -jar "$JACC_JAR" -p -t -v TeamArithmetic.jacc -r "$test_file" \
    > "evidence/team/${test_file%.expr}.trace.txt"
done

java -jar "$JACC_JAR" -p -t -v TeamArithmetic.jacc -r teammate-check.expr \
  > evidence/team/teammate-check.trace.txt
java -jar "$JACC_JAR" -p -t -v ReviewCopy.jacc -r teammate-check.expr \
  > evidence/review/teammate-check.trace.txt
java -jar "$JACC_JAR" -p -t -v TeamArithmetic.jacc -r challenge.expr \
  > evidence/team/challenge.trace.txt
java -jar "$JACC_JAR" -p -t -v ReviewCopy.jacc -r challenge.expr \
  > evidence/review/challenge.trace.txt

# jacc leaves a space after some end-of-input underscores; normalize the records.
sed -i 's/[[:space:]]*$//' evidence/team/*.trace.txt evidence/review/*.trace.txt

echo "Generated traces in evidence/team and evidence/review."
