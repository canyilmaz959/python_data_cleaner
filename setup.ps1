$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$pythonLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($pythonLauncher) {
    $launcherPath = $pythonLauncher.Source
    $launcherArguments = @("-3")
} else {
    $pythonLauncher = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonLauncher) {
        throw "Python 3.11 or newer was not found. Install Python and run setup.ps1 again."
    }

    $launcherPath = $pythonLauncher.Source
    $launcherArguments = @()
}

$pythonVersion = & $launcherPath @launcherArguments -c `
    "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
if ($LASTEXITCODE -ne 0) {
    throw "Could not determine the selected Python version."
}

$versionParts = $pythonVersion.Trim().Split(".")
$majorVersion = [int]$versionParts[0]
$minorVersion = [int]$versionParts[1]
if ($majorVersion -lt 3 -or ($majorVersion -eq 3 -and $minorVersion -lt 11)) {
    throw "Python 3.11 or newer is required; found Python $pythonVersion."
}

$venvPath = Join-Path $PSScriptRoot ".venv"
$venvPython = Join-Path $venvPath "Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    if (Test-Path -LiteralPath $venvPath) {
        throw "The .venv folder exists but has no Python interpreter. Resolve it manually; setup will not replace it."
    }

    Write-Host "Creating virtual environment with Python $pythonVersion..."
    & $launcherPath @launcherArguments -m venv $venvPath
    if ($LASTEXITCODE -ne 0) {
        throw "Virtual environment creation failed."
    }
}

Write-Host "Installing Python Data Cleaner and test dependencies..."
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    throw "Could not upgrade pip in .venv."
}

& $venvPython -m pip install -e ".[test]"
if ($LASTEXITCODE -ne 0) {
    throw "Project dependency installation failed."
}

Write-Host ""
Write-Host "Setup complete."
Write-Host "Activate the environment with: .\.venv\Scripts\Activate.ps1"
Write-Host "Or run directly with: .\.venv\Scripts\python.exe main.py --help"
