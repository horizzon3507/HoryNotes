# HoryNotes installer for Windows (PowerShell 5.1+)
$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$RepoUrl = if ($env:HORYNOTES_REPO) { $env:HORYNOTES_REPO } else { "https://github.com/horizzon3507/HoryNotes" }
$Branch = if ($env:HORYNOTES_BRANCH) { $env:HORYNOTES_BRANCH } else { "main" }
$InstallDir = if ($env:HORYNOTES_INSTALL_DIR) { $env:HORYNOTES_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA "HoryNotes" }
$VenvDir = Join-Path $InstallDir ".venv"
$AssetsDir = Join-Path $InstallDir "assets"

function Write-Step {
    param([string]$Message)
    Write-Host "==> $Message"
}

function Find-Python {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $version = & py -3 --version 2>&1
        if ($LASTEXITCODE -eq 0 -and ("$version" -match "Python 3\.")) {
            return @{ Exe = "py"; Prefix = @("-3") }
        }
    }
    foreach ($candidate in @("python", "python3")) {
        $command = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($command -and $command.Source -notlike "*WindowsApps*") {
            $version = & $command.Source --version 2>&1
            if ($LASTEXITCODE -eq 0 -and ("$version" -match "Python 3\.")) {
                return @{ Exe = $command.Source; Prefix = @() }
            }
        }
    }
    $roots = @(
        (Join-Path $env:LOCALAPPDATA "Programs\Python"),
        $env:ProgramFiles,
        ${env:ProgramFiles(x86)},
        "C:\"
    ) | Where-Object { $_ -and (Test-Path $_) }
    foreach ($root in $roots) {
        $found = Get-ChildItem -Path $root -Filter "Python3*" -Directory -ErrorAction SilentlyContinue |
            Sort-Object Name -Descending |
            ForEach-Object { Join-Path $_.FullName "python.exe" } |
            Where-Object { Test-Path $_ } |
            Select-Object -First 1
        if ($found) {
            return @{ Exe = $found; Prefix = @() }
        }
    }
    return $null
}

function Install-Python {
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if ($winget) {
        Write-Step "Python 3 nao encontrado; instalando via winget..."
        & winget install --id Python.Python.3.12 -e --scope user --silent --accept-package-agreements --accept-source-agreements *> $null
        if ($LASTEXITCODE -eq 0) {
            return
        }
        Write-Step "winget nao instalou o Python; baixando o instalador oficial..."
    }
    $arch = $env:PROCESSOR_ARCHITECTURE
    $installerName = if ($arch -eq "ARM64") { "python-3.12.10-arm64.exe" } else { "python-3.12.10-amd64.exe" }
    $installerPath = Join-Path ([System.IO.Path]::GetTempPath()) $installerName
    Write-Step "Baixando Python 3..."
    Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.12.10/$installerName" -OutFile $installerPath -UseBasicParsing
    Write-Step "Instalando Python 3..."
    $process = Start-Process -FilePath $installerPath -ArgumentList @("/quiet", "InstallAllUsers=0", "PrependPath=1", "Include_pip=1") -Wait -PassThru
    Remove-Item -Path $installerPath -Force -ErrorAction SilentlyContinue
    if ($process.ExitCode -ne 0) {
        throw "Falha ao instalar o Python 3 (codigo $($process.ExitCode))."
    }
}

$TempDir = $null
try {
    $SourceDir = $null
    if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot "horyhours_notes.py"))) {
        $SourceDir = $PSScriptRoot
    } else {
        $TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("horynotes-" + [Guid]::NewGuid().ToString("N"))
        New-Item -ItemType Directory -Path $TempDir | Out-Null
        Write-Step "Baixando HoryNotes ($Branch)..."
        $ZipPath = Join-Path $TempDir "horynotes.zip"
        Invoke-WebRequest -Uri "$RepoUrl/archive/refs/heads/$Branch.zip" -OutFile $ZipPath -UseBasicParsing
        Expand-Archive -Path $ZipPath -DestinationPath $TempDir -Force
        $Extracted = Get-ChildItem -Path $TempDir -Directory |
            Where-Object { Test-Path (Join-Path $_.FullName "horyhours_notes.py") } |
            Select-Object -First 1
        if (-not $Extracted) {
            throw "Nao foi possivel localizar o codigo-fonte baixado."
        }
        $SourceDir = $Extracted.FullName
    }

    $Python = Find-Python
    if (-not $Python) {
        Install-Python
        $Python = Find-Python
    }
    if (-not $Python) {
        throw "Python 3 nao encontrado mesmo apos a instalacao. Instale manualmente em https://www.python.org/downloads/."
    }
    $PythonExe = $Python.Exe
    $PythonPrefix = $Python.Prefix

    Write-Step "Instalando em $InstallDir..."
    New-Item -ItemType Directory -Path $AssetsDir -Force | Out-Null
    Copy-Item (Join-Path $SourceDir "horyhours_notes.py") $InstallDir -Force
    Copy-Item (Join-Path $SourceDir "requirements.txt") $InstallDir -Force
    Copy-Item (Join-Path $SourceDir "assets\*") $AssetsDir -Recurse -Force
    $ReadmePath = Join-Path $SourceDir "README.md"
    if (Test-Path $ReadmePath) {
        Copy-Item $ReadmePath $InstallDir -Force
    }

    $VenvPython = Join-Path $VenvDir "Scripts\python.exe"
    if (-not (Test-Path $VenvPython)) {
        Write-Step "Criando ambiente Python..."
        & $PythonExe @PythonPrefix -m venv $VenvDir
        if ($LASTEXITCODE -ne 0) {
            throw "Falha ao criar o ambiente Python."
        }
    }
    Write-Step "Instalando dependencias..."
    & $VenvPython -m pip install --disable-pip-version-check -q -r (Join-Path $InstallDir "requirements.txt")
    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao instalar as dependencias."
    }

    $Pythonw = Join-Path $VenvDir "Scripts\pythonw.exe"
    if (-not (Test-Path $Pythonw)) {
        $Pythonw = $VenvPython
    }
    $IconPath = Join-Path $AssetsDir "HoryNotes-Icon.ico"
    if (-not (Test-Path $IconPath)) {
        $IconPath = Join-Path $AssetsDir "HoryNotes-Icon-512.png"
    }

    function New-HoryNotesShortcut {
        param([string]$ShortcutPath)
        $Shell = New-Object -ComObject WScript.Shell
        $Shortcut = $Shell.CreateShortcut($ShortcutPath)
        $Shortcut.TargetPath = $Pythonw
        $Shortcut.Arguments = '"' + (Join-Path $InstallDir "horyhours_notes.py") + '"'
        $Shortcut.WorkingDirectory = $InstallDir
        $Shortcut.IconLocation = "$IconPath,0"
        $Shortcut.Description = "HoryNotes"
        $Shortcut.Save()
    }

    Write-Step "Criando atalhos e icones..."
    $StartMenuDir = [Environment]::GetFolderPath("Programs")
    if ($StartMenuDir) {
        New-Item -ItemType Directory -Path $StartMenuDir -Force | Out-Null
        New-HoryNotesShortcut (Join-Path $StartMenuDir "HoryNotes.lnk")
    }
    $DesktopDir = [Environment]::GetFolderPath("Desktop")
    if ($DesktopDir -and (Test-Path $DesktopDir)) {
        New-HoryNotesShortcut (Join-Path $DesktopDir "HoryNotes.lnk")
    }

    Write-Step "HoryNotes instalado."
    Write-Step "Abra pelo atalho na area de trabalho ou no menu Iniciar."
}
finally {
    if ($TempDir -and (Test-Path $TempDir)) {
        Remove-Item -Path $TempDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}
