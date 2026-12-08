# Salje plocice karte na zaseban hosting (rclone). Ista prednost kao razvojni server: gradske plocice iz
# projekta, sve ostalo iz radnog foldera opcine.
#   .\scripts\objavi_plocice.ps1 -Odrediste r2:karta-sanski-most -Probno    (samo ispise sta bi poslao)
#   .\scripts\objavi_plocice.ps1 -Odrediste r2:karta-sanski-most
param(
  [Parameter(Mandatory = $true)][string]$Odrediste,
  [string]$Grad = (Join-Path $PSScriptRoot '..\public\mapa'),
  [string]$Opcina = (Join-Path $PSScriptRoot '..\..\mapa-opcina\public\mapa'),
  [switch]$Probno
)
$ErrorActionPreference = 'Stop'
if (-not (Get-Command rclone -ErrorAction SilentlyContinue)) { throw 'rclone nije instaliran: winget install Rclone.Rclone' }
foreach ($f in @((Join-Path $Grad 'grad.json'), (Join-Path $Grad 'grad-rub-225.dzi'), (Join-Path $Opcina 'slojevi.json'))) {
  if (-not (Test-Path $f)) { throw "Nedostaje $f (grad-rub pravi: python generator/opcina/rubovi.py grad)" }
}
$zajedno = @('--transfers', '32', '--checkers', '32', '--fast-list', '--progress', '--header-upload', 'Cache-Control: public, max-age=86400')
if ($Probno) { $zajedno += '--dry-run' }

rclone copy $Grad $Odrediste @zajedno
if ($LASTEXITCODE) { throw 'Slanje gradskih plocica nije uspjelo' }
rclone copy $Opcina $Odrediste --exclude '/grad.json' --exclude '/grad-[0-9]*' --exclude '/grad-[0-9]*/**' --exclude '/grad-noc*' --exclude '/grad-noc*/**' --exclude '/grad-rub*' --exclude '/grad-rub*/**' --exclude '/svjetla.json' @zajedno
if ($LASTEXITCODE) { throw 'Slanje plocica opcine nije uspjelo' }
