#!/usr/bin/env pwsh
# build.ps1 - Script de build para FraterLink
# Execute com: .\build.ps1
### No PowerShell como Administrador
### Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser


<#
.SYNOPSIS
    Script de build para FraterLink - PyInstaller com gerenciamento automático de venv

.DESCRIPTION
    Verifica/ativa/cria ambiente virtual, instala dependências e gera executável

.PARAMETER Clean
    Remove pastas build/, dist/ e arquivos .spec antes do build

.PARAMETER Release
    Build em modo release (janela sem console)

.PARAMETER Debug
    Build em modo debug (console visível)

.PARAMETER NoIcon
    Build sem ícone (ignora FraterLink.ico)

.PARAMETER OutputName
    Nome do executável de saída (padrão: FraterLink)

.EXAMPLE
    .\build.ps1                                    # Build padrão
    .\build.ps1 -Clean                             # Limpa e builda
    .\build.ps1 -Release -Clean                    # Release sem console
    .\build.ps1 -Debug -Clean                      # Debug com console
    .\build.ps1 -OutputName "FraterLink_v1.0"       # Nome customizado
    .\build.ps1 -NoIcon -Clean                     # Build sem ícone
    .\build.ps1 -Clean -Release -OutputName "FraterLink_Release"  # Múltiplas opções

.NOTES
    Execute no PowerShell (Administrador) na primeira vez:
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
#>


####################################################################################################

param(
    [switch]$Clean,           # Limpa pastas de build antes de compilar
    [switch]$Release,         # Build em modo release (sem console)
    [switch]$Debug,           # Build em modo debug (com console)
    [switch]$NoIcon,          # Build sem ícone
    [string]$OutputName = "FraterLink"  # Nome do executável de saída
)

# Configurações
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPath = Join-Path $ProjectRoot "venv"
$PythonCmd = "python"
$PipCmd = "pip"

# Cores para output
$Green = "Green"
$Red = "Red"
$Yellow = "Yellow"
$Cyan = "Cyan"

function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    Write-Host $Message -ForegroundColor $Color
}

function Write-Success {
    param([string]$Message)
    Write-ColorOutput "[✓] $Message" $Green
}

function Write-Error {
    param([string]$Message)
    Write-ColorOutput "[✗] $Message" $Red
}

function Write-Info {
    param([string]$Message)
    Write-ColorOutput "[i] $Message" $Cyan
}

function Write-Warning {
    param([string]$Message)
    Write-ColorOutput "[!] $Message" $Yellow
}

function Write-Step {
    param([string]$Message)
    Write-ColorOutput "`n▶ $Message" $Cyan
}

# Cabeçalho
Clear-Host
Write-ColorOutput @"
╔══════════════════════════════════════════════════════════╗
║           FraterLink - Build Script v1.0                  ║
╚══════════════════════════════════════════════════════════╝
"@ $Cyan

Write-Info "Projeto: $ProjectRoot"
Write-Info "Modo: $(if ($Release) { 'Release (sem console)' } elseif ($Debug) { 'Debug (com console)' } else { 'Padrão' })"
Write-Info ""

# 1. Verificar se está na venv
Write-Step "Verificando ambiente virtual..."

function Is-InVenv {
    return ($env:VIRTUAL_ENV -ne $null) -or ($env:CONDA_DEFAULT_ENV -ne $null) -or (Get-Command python -ErrorAction SilentlyContinue).Path -like "*venv*"
}

if (Is-InVenv) {
    Write-Success "Já está em um ambiente virtual"
    $currentVenv = if ($env:VIRTUAL_ENV) { $env:VIRTUAL_ENV } else { (Get-Command python).Path | Split-Path -Parent }
    Write-Info "Ambiente atual: $currentVenv"
} else {
    Write-Warning "Não está em um ambiente virtual"
    
    # 2. Verificar se a venv existe
    if (Test-Path $VenvPath) {
        Write-Info "Ambiente virtual encontrado em: $VenvPath"
        
        # Ativar a venv
        Write-Info "Ativando ambiente virtual..."
        $activateScript = Join-Path $VenvPath "Scripts\Activate.ps1"
        
        if (Test-Path $activateScript) {
            try {
                & $activateScript
                Write-Success "Ambiente virtual ativado com sucesso!"
            } catch {
                Write-Error "Falha ao ativar ambiente virtual: $_"
                exit 1
            }
        } else {
            Write-Error "Script de ativação não encontrado: $activateScript"
            exit 1
        }
    } else {
        Write-Warning "Ambiente virtual não encontrado. Criando nova venv..."
        
        # Criar nova venv
        try {
            & python -m venv $VenvPath
            Write-Success "Ambiente virtual criado em: $VenvPath"
            
            # Ativar a nova venv
            $activateScript = Join-Path $VenvPath "Scripts\Activate.ps1"
            & $activateScript
            Write-Success "Ambiente virtual ativado!"
        } catch {
            Write-Error "Falha ao criar ambiente virtual: $_"
            exit 1
        }
    }
}

# 3. Atualizar pip e instalar dependências
Write-Step "Configurando dependências..."

Write-Info "Atualizando pip..."
& python -m pip install --upgrade pip

Write-Info "Instalando dependências do requirements.txt..."
$requirementsFile = Join-Path $ProjectRoot "requirements.txt"

if (Test-Path $requirementsFile) {
    & pip install -r $requirementsFile
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Dependências instaladas com sucesso!"
    } else {
        Write-Error "Falha ao instalar dependências"
        exit 1
    }
} else {
    Write-Warning "Arquivo requirements.txt não encontrado!"
}

# 4. Instalar PyInstaller se necessário
Write-Step "Verificando PyInstaller..."

$pyinstallerInstalled = & pip show pyinstaller 2>$null
if (-not $pyinstallerInstalled) {
    Write-Info "Instalando PyInstaller..."
    & pip install pyinstaller
    Write-Success "PyInstaller instalado!"
} else {
    Write-Success "PyInstaller já está instalado"
}

# 5. Limpar builds anteriores se solicitado
if ($Clean) {
    Write-Step "Limpando builds anteriores..."
    
    $foldersToClean = @("build", "dist", "*.spec")
    foreach ($folder in $foldersToClean) {
        if (Test-Path $folder) {
            Remove-Item -Recurse -Force $folder
            Write-Info "Removido: $folder"
        }
    }
    Write-Success "Limpeza concluída!"
}

# 6. Configurar parâmetros do PyInstaller
Write-Step "Configurando build..."

$specFile = Join-Path $ProjectRoot "FraterLink.spec"
$mainFile = Join-Path $ProjectRoot "main.py"

# Verificar arquivo principal
if (-not (Test-Path $mainFile)) {
    Write-Error "Arquivo main.py não encontrado em: $mainFile"
    exit 1
}

# Parâmetros base
$pyinstallerArgs = @(
    "--name", $OutputName,
    "--add-data", "FraterLink/assets;assets",
    "--add-data", "FraterLink/docs;docs",
    "--add-data", "FraterLink/templates;templates",
    "--add-data", "FraterLink/output;output",
    "--add-data", "FraterLink/examples;examples"
)

# Configurar ícone
if (-not $NoIcon) {
    $iconPath = Join-Path $ProjectRoot "FraterLink/assets/icons/FraterLink.ico"
    if (Test-Path $iconPath) {
        $pyinstallerArgs += "--icon", $iconPath
        Write-Success "Ícone encontrado: $iconPath"
    } else {
        Write-Warning "Ícone não encontrado: $iconPath"
    }
}

# Configurar modo (console ou windowed)
if ($Release) {
    $pyinstallerArgs += "--windowed"
    Write-Info "Modo Release: Janela sem console"
} elseif ($Debug) {
    $pyinstallerArgs += "--console"
    Write-Info "Modo Debug: Console visível"
} else {
    # Modo padrão (sem console)
    $pyinstallerArgs += "--windowed"
    Write-Info "Modo padrão: Janela sem console"
}

# Adicionar outros parâmetros
$pyinstallerArgs += @(
    "--onefile",
    "--clean",
    "--noconfirm"
)

# Usar spec file ou comando direto
if (Test-Path $specFile) {
    Write-Info "Usando arquivo spec: $specFile"
    $buildCommand = @("pyinstaller", $specFile)
} else {
    Write-Warning "Arquivo spec não encontrado. Usando comando direto..."
    $buildCommand = @("pyinstaller") + $pyinstallerArgs + @($mainFile)
}

# 7. Executar build
Write-Step "Executando build..."

Write-Info "Comando: $($buildCommand -join ' ')"
Write-Info ""

try {
    & $buildCommand
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Build concluído com sucesso!"
        
        # 8. Informações finais
        $distPath = Join-Path $ProjectRoot "dist"
        $exePath = Join-Path $distPath "$OutputName.exe"
        
        if (Test-Path $exePath) {
            $fileSize = (Get-Item $exePath).Length / 1MB
            Write-Info ""
            Write-ColorOutput "═══════════════════════════════════════════════════════════" $Cyan
            Write-Success "BUILD FINALIZADO!"
            Write-Info "Executável: $exePath"
            Write-Info "Tamanho: {0:N2} MB" -f $fileSize
            Write-ColorOutput "═══════════════════════════════════════════════════════════" $Cyan
        } else {
            Write-Warning "Executável não encontrado em: $exePath"
        }
    } else {
        Write-Error "Falha no build. Código de saída: $LASTEXITCODE"
        exit 1
    }
} catch {
    Write-Error "Erro durante o build: $_"
    exit 1
}

# 9. Opção para testar
Write-Step "Build concluído!"
Write-Info "Para testar o executável, execute:"
Write-Info "  .\dist\$OutputName.exe"
Write-Info ""
Write-Info "Para fazer um novo build:"
Write-Info "  .\build.ps1 -Clean -Release"
Write-Info "  .\build.ps1 -Clean -Debug"

# Fim
Write-ColorOutput "`nBuild script finalizado!" $Green