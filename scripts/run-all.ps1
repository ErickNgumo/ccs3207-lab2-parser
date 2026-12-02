param(
    [Parameter(Mandatory = $true)]
    [string]$JaccJar
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
New-Item -ItemType Directory -Force evidence/team, evidence/review | Out-Null

$Tests = 1..6 | ForEach-Object { "case{0:D2}.expr" -f $_ }
$Tests += 1..6 | ForEach-Object { "case{0:D2}b.expr" -f $_ }

foreach ($Test in $Tests) {
    $Stem = [System.IO.Path]::GetFileNameWithoutExtension($Test)
    java -jar $JaccJar -p -t -v TeamArithmetic.jacc -r $Test |
        Set-Content "evidence/team/$Stem.trace.txt"
}

java -jar $JaccJar -p -t -v TeamArithmetic.jacc -r teammate-check.expr |
    Set-Content evidence/team/teammate-check.trace.txt
java -jar $JaccJar -p -t -v ReviewCopy.jacc -r teammate-check.expr |
    Set-Content evidence/review/teammate-check.trace.txt
java -jar $JaccJar -p -t -v TeamArithmetic.jacc -r challenge.expr |
    Set-Content evidence/team/challenge.trace.txt
java -jar $JaccJar -p -t -v ReviewCopy.jacc -r challenge.expr |
    Set-Content evidence/review/challenge.trace.txt

Get-ChildItem evidence/team/*.trace.txt, evidence/review/*.trace.txt | ForEach-Object {
    $CleanLines = Get-Content $_.FullName | ForEach-Object { $_.TrimEnd() }
    Set-Content $_.FullName $CleanLines
}

Write-Host "Generated traces in evidence/team and evidence/review."
