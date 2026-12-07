# Goetheanum-Schriften installieren (Windows)
#
# Entfernt alle frueheren Goetheanum-Schriften und installiert die aktuelle
# Fassung: das Office-Set (Goetheanum Schrift, Ruhig, Deutlich, Kursiv, Icons, Pfeile)
# und Source Sans 3 (Adobe 3.052R, unveraendert). Auf Wunsch dazu Goetheanum
# Kyrillisch, Goetheanum Arabisch und die variable Schrift fuer die Gestaltung.
# Alte Kopien von Source Sans 3 (auch die variable) werden ersetzt,
# Source Sans Pro bleibt. War Kyrillisch oder Arabisch schon da, kommt es
# auch ohne Angabe wieder mit.
#
# Fuer alle (pro Benutzer, ohne Adminrechte), in PowerShell:
#   irm https://werkzeuge.goetheanum.ch/assets/fonts/goetheanum/Installer/windows.ps1 | iex
# Mit variabler Schrift:
#   & ([scriptblock]::Create((irm https://werkzeuge.goetheanum.ch/assets/fonts/goetheanum/Installer/windows.ps1))) -Variabel
# Ebenso -Kyrillisch und -Arabisch (kombinierbar).
#
# Fuer die IT (als Administrator, fuer alle Benutzer des Geraets):
#   .\windows.ps1 -AlleBenutzer [-Kyrillisch] [-Arabisch] [-Variabel] [-Quelle <entpackter Ordner Goetheanum-Schriften/Einzeldateien>]
#
# Ohne Fenster (Setup-App, Intune): -OhneRueckfrage fragt nicht nach offenen
# Programmen; gesperrte Dateien enden dann mit Code 1.
#
# Exit-Codes: 0 fertig - 1 Fehler (Download, Datei gesperrt) -
#             2 alte Fassung fuer alle Benutzer gefunden, braucht Adminrechte
#
# Die Dateiliste folgt assets/fonts/goetheanum/Office, Begleitschriften und
# Variable - bei neuer
# Fassung hier mitziehen (CLAUDE-REF.md Schnitt-System).

param(
  [switch]$Variabel,
  [switch]$Kyrillisch,
  [switch]$Arabisch,
  [switch]$AlleBenutzer,
  [switch]$OhneRueckfrage,
  [string]$Quelle = ''
)

$ErrorActionPreference = 'Stop'
$Fassung = '2.9'
$Basis = 'https://werkzeuge.goetheanum.ch/assets/fonts/goetheanum'

# Datei -> Name im Schriftmenue (Registry-Eintrag)
$Schriften = [ordered]@{
  'Office/GoetheanumSchriftKlar.ttf'     = 'Goetheanum Schrift (TrueType)'
  'Office/GoetheanumSchriftLaut.ttf'     = 'Goetheanum Schrift Bold (TrueType)'
  'Office/GoetheanumSchriftLeise.ttf'    = 'Goetheanum Schrift Italic (TrueType)'
  'Office/GoetheanumSchriftRuhig.ttf'    = 'Goetheanum Schrift Ruhig (TrueType)'
  'Office/GoetheanumSchriftDeutlich.ttf' = 'Goetheanum Schrift Deutlich (TrueType)'
  'Office/GoetheanumKursiv.ttf'          = 'Goetheanum Kursiv (TrueType)'
  'Office/GoetheanumIcons.ttf'           = 'Goetheanum Icons (TrueType)'
  'Office/GoetheanumPfeile.ttf'          = 'Goetheanum Pfeile (TrueType)'
  'Begleitschriften/SourceSans3-Regular.ttf'    = 'Source Sans 3 (TrueType)'
  'Begleitschriften/SourceSans3-It.ttf'         = 'Source Sans 3 Italic (TrueType)'
  'Begleitschriften/SourceSans3-Bold.ttf'       = 'Source Sans 3 Bold (TrueType)'
  'Begleitschriften/SourceSans3-BoldIt.ttf'     = 'Source Sans 3 Bold Italic (TrueType)'
  'Begleitschriften/SourceSans3-Semibold.ttf'   = 'Source Sans 3 Semibold (TrueType)'
  'Begleitschriften/SourceSans3-SemiboldIt.ttf' = 'Source Sans 3 Semibold Italic (TrueType)'
}

# Was beim Aufraeumen ersetzt wird: jede Goetheanum-Schrift und jede Kopie von
# Source Sans 3 (statisch oder variabel). Source Sans Pro passt nicht und bleibt.
$Muster = 'Goetheanum|SourceSans3|Source Sans 3'

$NutzerOrdner = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
$SystemOrdner = Join-Path $env:WINDIR 'Fonts'
$NutzerReg = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
$SystemReg = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts'

# Schon installierte Wahl bleiben: Kyrillisch/Arabisch kommen wieder mit
function Schon-Da([string]$teil) {
  foreach ($o in @($NutzerOrdner, $SystemOrdner)) {
    if (Get-ChildItem -Path $o -File -Filter "*$teil*" -ErrorAction SilentlyContinue) { return $true }
  }
  $false
}
if (-not $Kyrillisch -and (Schon-Da 'GoetheanumKyrillisch')) { $Kyrillisch = [switch]$true }
if (-not $Arabisch -and (Schon-Da 'GoetheanumArabisch')) { $Arabisch = [switch]$true }

if ($Kyrillisch) {
  $Schriften['Begleitschriften/GoetheanumKyrillisch-Regular.ttf'] = 'Goetheanum Kyrillisch (TrueType)'
  $Schriften['Begleitschriften/GoetheanumKyrillisch-Bold.ttf']    = 'Goetheanum Kyrillisch Bold (TrueType)'
}
if ($Arabisch) {
  $Schriften['Begleitschriften/GoetheanumArabischKlar.ttf']     = 'Goetheanum Arabisch (TrueType)'
  $Schriften['Begleitschriften/GoetheanumArabischLaut.ttf']     = 'Goetheanum Arabisch Bold (TrueType)'
  $Schriften['Begleitschriften/GoetheanumArabischLeise.ttf']    = 'Goetheanum Arabisch Italic (TrueType)'
  $Schriften['Begleitschriften/GoetheanumArabischRuhig.ttf']    = 'Goetheanum Arabisch Ruhig (TrueType)'
  $Schriften['Begleitschriften/GoetheanumArabischDeutlich.ttf'] = 'Goetheanum Arabisch Deutlich (TrueType)'
}
if ($Variabel) {
  $Schriften["Variable/Goetheanum-Variabel-v$Fassung.otf"] = 'Goetheanum Variabel (OpenType)'
  $Schriften["Variable/Goetheanum-Kursiv-Variabel-v$Fassung.otf"] = 'Goetheanum Kursiv Variabel (OpenType)'
  if ($Arabisch) {
    $Schriften['Begleitschriften/GoetheanumArabisch-Variabel.ttf'] = 'Goetheanum Arabisch Variabel (TrueType)'
  }
}

# Programme, die Schriftdateien sperren
$Programme = 'WINWORD','POWERPNT','EXCEL','OUTLOOK','ONENOTE','MSPUB','VISIO',
             'InDesign','Illustrator','Photoshop','AfterFX','Acrobat',
             'Designer','Photo','Publisher','Figma'

function Melde([string]$text) { Write-Host "  $text" }
function Halt([string]$text) {
  Write-Host ''
  Write-Host "  $text" -ForegroundColor Red
  Write-Host ''
}

function Ist-Admin {
  $id = [Security.Principal.WindowsIdentity]::GetCurrent()
  (New-Object Security.Principal.WindowsPrincipal $id).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)
}

if (-not ('Goetheanum.Gdi' -as [type])) {
  Add-Type -Namespace Goetheanum -Name Gdi -MemberDefinition @'
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
public static extern int AddFontResource(string file);
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
public static extern bool RemoveFontResource(string file);
[DllImport("user32.dll", CharSet = CharSet.Unicode)]
public static extern System.IntPtr SendMessageTimeout(System.IntPtr hWnd, uint Msg,
  System.UIntPtr wParam, System.IntPtr lParam, uint flags, uint timeout, out System.UIntPtr result);
'@
}

function Melde-Schriftwechsel {
  $r = [UIntPtr]::Zero
  [void][Goetheanum.Gdi]::SendMessageTimeout([IntPtr]0xffff, 0x001D,
    [UIntPtr]::Zero, [IntPtr]::Zero, 2, 1000, [ref]$r)
}

# Alte Goetheanum-Schriften und Source-Sans-3-Kopien in einem Bereich (Registry + Ordner) finden
function Finde-Alte([string]$reg, [string]$ordner) {
  $funde = @()
  if (Test-Path $reg) {
    $eintraege = Get-ItemProperty -Path $reg
    foreach ($p in $eintraege.PSObject.Properties) {
      if ($p.Name -like 'PS*') { continue }
      if ($p.Name -match $Muster -or "$($p.Value)" -match $Muster) {
        $pfad = "$($p.Value)"
        if (-not [IO.Path]::IsPathRooted($pfad)) { $pfad = Join-Path $ordner $pfad }
        $funde += [pscustomobject]@{ Name = $p.Name; Pfad = $pfad; Reg = $reg }
      }
    }
  }
  if (Test-Path $ordner) {
    Get-ChildItem -Path $ordner -File | Where-Object { $_.Name -match $Muster } | ForEach-Object {
      $f = $_.FullName
      if (-not ($funde | Where-Object { $_.Pfad -eq $f })) {
        $funde += [pscustomobject]@{ Name = $null; Pfad = $f; Reg = $reg }
      }
    }
  }
  $funde
}

# IT-Fall: Kopien pro Benutzer in allen Profilen (Registry nur der geladenen Profile;
# verwaiste Eintraege ohne Datei uebergeht Windows)
function Finde-AlteProfile {
  $funde = @()
  Get-ChildItem -Path 'Registry::HKEY_USERS' -ErrorAction SilentlyContinue |
    Where-Object { $_.PSChildName -match '^S-1-5-21-[\d-]+$' } | ForEach-Object {
      $reg = "Registry::HKEY_USERS\$($_.PSChildName)\Software\Microsoft\Windows NT\CurrentVersion\Fonts"
      $funde += @(Finde-Alte $reg $NutzerOrdner)
    }
  $benutzer = Join-Path $env:SystemDrive 'Users'
  Get-ChildItem -Path $benutzer -Directory -ErrorAction SilentlyContinue | ForEach-Object {
    $ordner = Join-Path $_.FullName 'AppData\Local\Microsoft\Windows\Fonts'
    if (Test-Path $ordner) {
      Get-ChildItem -Path $ordner -File | Where-Object { $_.Name -match $Muster } | ForEach-Object {
        $f = $_.FullName
        if (-not ($funde | Where-Object { $_.Pfad -eq $f })) {
          $funde += [pscustomobject]@{ Name = $null; Pfad = $f; Reg = $null }
        }
      }
    }
  }
  $funde
}

function Entferne($funde) {
  $gesperrt = @()
  foreach ($a in $funde) {
    if ($a.Pfad -and (Test-Path -LiteralPath $a.Pfad)) {
      [void][Goetheanum.Gdi]::RemoveFontResource($a.Pfad)
      try { Remove-Item -LiteralPath $a.Pfad -Force }
      catch { $gesperrt += $a.Pfad; continue }
    }
    if ($a.Name -and $a.Reg) { Remove-ItemProperty -Path $a.Reg -Name $a.Name -ErrorAction SilentlyContinue }
    Melde "entfernt: $(Split-Path $a.Pfad -Leaf)"
  }
  $gesperrt
}

function Installiere {
  Write-Host ''
  Write-Host "  Goetheanum-Schriften $Fassung installieren"
  Write-Host ''

  if ($AlleBenutzer -and -not (Ist-Admin)) {
    Halt 'Fuer alle Benutzer braucht es Adminrechte: PowerShell als Administrator starten.'
    return 1
  }

  # 1. Laden, bevor irgendetwas geloescht wird
  $tmp = Join-Path ([IO.Path]::GetTempPath()) ("goetheanum-" + [guid]::NewGuid())
  New-Item -ItemType Directory -Path $tmp | Out-Null
  try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072
    foreach ($datei in $Schriften.Keys) {
      $ziel = Join-Path $tmp (Split-Path $datei -Leaf)
      if ($Quelle) {
        Copy-Item -LiteralPath (Join-Path $Quelle $datei) -Destination $ziel
      } else {
        Invoke-WebRequest -Uri "$Basis/$datei" -OutFile $ziel -UseBasicParsing
      }
      if ((Get-Item $ziel).Length -lt 1000) { throw "unvollstaendig: $datei" }
    }
  } catch {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
    Halt "Die Schriften liessen sich nicht laden ($($_.Exception.Message)). Nichts wurde veraendert."
    return 1
  }
  Melde 'Schriften geladen.'

  # 2. Offene Programme schliessen lassen
  $interaktiv = -not $OhneRueckfrage -and [Environment]::UserInteractive -and -not [Console]::IsInputRedirected
  $offen = Get-Process -Name $Programme -ErrorAction SilentlyContinue
  while ($offen -and $interaktiv) {
    Write-Host ''
    Melde 'Bitte zuerst schliessen (sie halten die alten Schriften fest):'
    $offen | Select-Object -ExpandProperty ProcessName -Unique | ForEach-Object { Melde "  - $_" }
    [void](Read-Host '  Danach Enter druecken')
    $offen = Get-Process -Name $Programme -ErrorAction SilentlyContinue
  }

  # 3. Alte Fassungen entfernen
  $altSystem = @(Finde-Alte $SystemReg $SystemOrdner)
  if (-not (Ist-Admin)) {
    # Source Sans 3 fuer alle Benutzer (etwa von der IT) bleibt stehen; dann
    # kommt sie nicht noch einmal pro Benutzer dazu.
    $ssSystem = @($altSystem | Where-Object { "$($_.Name) $($_.Pfad)" -notmatch 'Goetheanum' })
    if ($ssSystem.Count -gt 0) {
      Melde 'Source Sans 3 ist schon fuer alle Benutzer installiert und bleibt.'
      foreach ($k in @($Schriften.Keys)) { if ($k -match 'SourceSans3') { $Schriften.Remove($k) } }
      $altSystem = @($altSystem | Where-Object { "$($_.Name) $($_.Pfad)" -match 'Goetheanum' })
    }
  }
  if ($altSystem.Count -gt 0 -and -not (Ist-Admin)) {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
    Write-Host ''
    Melde 'Auf diesem Rechner ist eine alte Fassung fuer alle Benutzer installiert:'
    $altSystem | ForEach-Object { Melde "  - $(Split-Path $_.Pfad -Leaf)" }
    Halt ('Sie laesst sich nur mit Adminrechten entfernen. Bitte die IT fragen oder ' +
          'PowerShell als Administrator starten und den Befehl dort wiederholen. ' +
          'Nichts wurde veraendert.')
    return 2
  }
  $alt = @(Finde-Alte $NutzerReg $NutzerOrdner) + @($altSystem)
  if ($AlleBenutzer) { $alt += @(Finde-AlteProfile) }
  $gesperrt = @(Entferne $alt)
  if ($gesperrt.Count -gt 0) {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
    Melde 'Diese Dateien sind noch in Gebrauch:'
    $gesperrt | ForEach-Object { Melde "  - $(Split-Path $_ -Leaf)" }
    Halt 'Bitte den Rechner neu starten und den Befehl gleich danach wiederholen.'
    return 1
  }
  if ($alt.Count -eq 0) { Melde 'Keine alte Fassung gefunden.' }

  # 4. Neue Fassung installieren
  if ($AlleBenutzer) { $ordner = $SystemOrdner; $reg = $SystemReg }
  else { $ordner = $NutzerOrdner; $reg = $NutzerReg }
  New-Item -ItemType Directory -Force -Path $ordner | Out-Null
  if (-not (Test-Path $reg)) { New-Item -Path $reg -Force | Out-Null }

  foreach ($datei in $Schriften.Keys) {
    $name = Split-Path $datei -Leaf
    $ziel = Join-Path $ordner $name
    Copy-Item -LiteralPath (Join-Path $tmp $name) -Destination $ziel -Force
    $wert = if ($AlleBenutzer) { $name } else { $ziel }
    New-ItemProperty -Path $reg -Name $Schriften[$datei] -Value $wert -PropertyType String -Force | Out-Null
    [void][Goetheanum.Gdi]::AddFontResource($ziel)
    Melde "installiert: $name"
  }
  Melde-Schriftwechsel
  Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue

  Write-Host ''
  Write-Host "  Fertig: Goetheanum-Schriften $Fassung sind installiert." -ForegroundColor Green
  Write-Host '  Word, PowerPoint und Co. jetzt (neu) starten.'
  Write-Host ''
  return 0
}

# Als Datei (IT): Exit-Code. Ueber irm | iex: das Fenster bleibt offen.
$code = Installiere
if ($PSCommandPath) { exit $code }
