# Salje plocice iz jedinstvenog izvora, uz podatke koje koristi razvojni server.
#   .\scripts\objavi_plocice.ps1 -Odrediste r2:karta-sanski-most -Probno    (samo ispise sta bi poslao)
#   .\scripts\objavi_plocice.ps1 -Odrediste r2:karta-sanski-most
param(
  [Parameter(Mandatory = $true)][string]$Odrediste,
  [string]$Podaci = (Join-Path $PSScriptRoot '..\public\mapa'),
  [string]$Opcina = (Join-Path $PSScriptRoot '..\..\mapa-opcina\public\mapa'),
  [switch]$Probno
)
$ErrorActionPreference = 'Stop'
if (-not (Get-Command rclone -ErrorAction SilentlyContinue)) { throw 'rclone nije instaliran: winget install Rclone.Rclone' }
$podaciIzProjekta = @('objekti.json', 'objekti-dodatni.json', 'svjetla.json', 'slojevi.json')
foreach ($f in @((Join-Path $Opcina 'grad.json'), (Join-Path $Opcina 'grad-rub-225.dzi'), (Join-Path $Opcina 'opcina.json'), (Join-Path $Opcina 'ostro.json'))) {
  if (-not (Test-Path -LiteralPath $f -PathType Leaf)) { throw "Nedostaje $f" }
}
foreach ($ime in $podaciIzProjekta) {
  if (-not (Test-Path -LiteralPath (Join-Path $Podaci $ime) -PathType Leaf)) { throw "Nedostaje $ime u $Podaci" }
}
$zajedno = @('--transfers', '32', '--checkers', '32', '--fast-list', '--checksum', '--s3-no-check-bucket',
             '--header-upload', 'Cache-Control: public, max-age=86400')
if ($Probno) { $zajedno += @('--dry-run', '--stats=30s', '--stats-one-line') }
else { $zajedno += '--progress' }

$iskljuci = @()
foreach ($ime in $podaciIzProjekta) { $iskljuci += @('--exclude', "/$ime") }
rclone copy $Opcina $Odrediste @iskljuci @zajedno
if ($LASTEXITCODE) { throw 'Slanje plocica opcine nije uspjelo' }
foreach ($ime in $podaciIzProjekta) {
  rclone copyto (Join-Path $Podaci $ime) "$($Odrediste.TrimEnd('/'))/$ime" @zajedno
  if ($LASTEXITCODE) { throw "Slanje $ime nije uspjelo" }
}
