param(
    [Parameter(Mandatory)][string]$Results,
    [Parameter(Mandatory)][string]$Output,
    [string]$LocalCli
)
$ErrorActionPreference = 'Stop'
$inputPath = (Resolve-Path -LiteralPath $Results).Path
if ($LocalCli) {
    $cli = (Resolve-Path -LiteralPath $LocalCli).Path
    & $cli generate $inputPath -o $Output
} elseif (Get-Command allure -ErrorAction SilentlyContinue) {
    & allure generate $inputPath -o $Output
} elseif ((Get-Command java -ErrorAction SilentlyContinue) -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot '../node_modules/allure-commandline/dist/lib'))) {
    $lib = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../node_modules/allure-commandline/dist/lib')).Path
    & java -cp (Join-Path $lib '*') io.qameta.allure.CommandLine generate $inputPath -o $Output
} else {
    & npx --yes --package allure-commandline@2.34.1 allure generate $inputPath -o $Output
}
if ($LASTEXITCODE -ne 0) { throw "Allure terminó con código $LASTEXITCODE" }
