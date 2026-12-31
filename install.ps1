#Requires -Version 5.1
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
            throw "Não foi possível localizar o código-fonte baixado."
        }
        $SourceDir = $Extracted.FullName
    }

    $PythonExe = $null
    $PythonPrefix = @()
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 --version *> $null
        if ($LASTEXITCODE -eq 0) {
            $PythonExe = "py"
            $PythonPrefix = @("-3")
        }
    }
    if (-not $PythonExe) {
        $PythonCommand = Get-Command python -ErrorAction SilentlyContinue
        if ($PythonCommand) {
            & $PythonCommand.Source --version *> $null
            if ($LASTEXITCODE -eq 0) {
                $PythonExe = $PythonCommand.Source
            }
        }
    }
    if (-not $PythonExe) {
        throw "Python 3 não encontrado. Instale em https://www.python.org/downloads/ e marque 'Add python.exe to PATH'."
    }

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
    Write-Step "Instalando dependências..."
    & $VenvPython -m pip install --disable-pip-version-check -q -r (Join-Path $InstallDir "requirements.txt")
    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao instalar as dependências."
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

    Write-Step "Criando atalhos e ícones..."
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
    Write-Step "Abra pelo atalho na área de trabalho ou no menu Iniciar."
}
finally {
    if ($TempDir -and (Test-Path $TempDir)) {
        Remove-Item -Path $TempDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}
