@echo off
REM instalar_servico.bat
REM Instala e inicia o FraterLink como servico Windows.
REM Execute como ADMINISTRADOR.

setlocal enabledelayedexpansion

echo ============================================
echo  FraterLink - Instalacao do Servico Windows
echo ============================================
echo.

REM Verifica se esta sendo executado como admin
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Execute este script como ADMINISTRADOR.
    echo        Clique com botao direito e selecione "Executar como administrador".
    pause
    exit /b 1
)

REM Diretorio do script
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"
echo Diretorio: %SCRIPT_DIR%
echo.

REM ============================================
REM 1. VERIFICAR PYTHON
REM ============================================
echo [1/6] Verificando Python...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Python nao encontrado no PATH.
    echo        Instale o Python e garanta que esta no PATH.
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version 2^>^&1') do echo        %%i
echo.

REM ============================================
REM 2. CONFIGURAR AMBIENTE VIRTUAL
REM ============================================
echo [2/6] Configurando ambiente virtual...

if exist "%SCRIPT_DIR%venv\Scripts\activate" (
    echo        Ambiente virtual encontrado!
    call "%SCRIPT_DIR%venv\Scripts\activate"
) else (
    echo        Criando novo ambiente virtual...
    python -m venv "%SCRIPT_DIR%venv"
    if %errorLevel% neq 0 (
        echo [ERRO] Falha ao criar ambiente virtual.
        pause
        exit /b 1
    )
    call "%SCRIPT_DIR%venv\Scripts\activate"
    echo        Ambiente virtual criado e ativado!
)
echo.

REM ============================================
REM 3. INSTALAR DEPENDENCIAS
REM ============================================
echo [3/6] Instalando dependencias...
echo        Isso pode levar alguns minutos...

REM Atualiza pip
python -m pip install --upgrade pip --quiet

REM Instala todas as dependencias
echo        Instalando pywin32...
python -m pip install pywin32 --quiet
if %errorLevel% neq 0 (
    echo [AVISO] Falha ao instalar pywin32
)

echo        Instalando python-telegram-bot...
python -m pip install python-telegram-bot --quiet

echo        Instalando pandas...
python -m pip install pandas --quiet

echo        Instalando openpyxl...
python -m pip install openpyxl --quiet

echo        Instalando schedule...
python -m pip install schedule --quiet

echo        Instalando python-dotenv...
python -m pip install python-dotenv --quiet

echo        Dependencias instaladas!
echo.

REM ============================================
REM 4. POST-INSTALL PYWIN32
REM ============================================
echo [4/6] Configurando pywin32...
python -c "import pywin32_postinstall; pywin32_postinstall.install()" >nul 2>&1
echo        pywin32 configurado!
echo.

REM ============================================
REM 5. INSTALAR SERVICO
REM ============================================
echo [5/6] Instalando servico FraterLink...

REM Para o servico se estiver rodando
sc stop FraterLink >nul 2>&1
timeout /t 2 /nobreak >nul

REM Remove instalacao anterior se existir
python "%SCRIPT_DIR%windows_service.py" remove >nul 2>&1

REM Instala o servico
python "%SCRIPT_DIR%windows_service.py" install
if %errorLevel% neq 0 (
    echo [ERRO] Falha ao instalar o servico.
    pause
    exit /b 1
)
echo        Servico instalado!
echo.

REM ============================================
REM 6. CONFIGURAR E INICIAR
REM ============================================
echo [6/6] Configurando e iniciando servico...

REM Configura para inicio automatico
sc config FraterLink start= auto >nul 2>&1
echo        Inicio configurado como: Automatico

REM Inicia o servico
sc start FraterLink >nul 2>&1
if %errorLevel% neq 0 (
    echo [AVISO] Nao foi possivel iniciar automaticamente.
    echo        Inicie manualmente com: sc start FraterLink
) else (
    echo        Servico iniciado com sucesso!
)

echo.
echo ============================================
echo  ✅ INSTALACAO CONCLUIDA!
echo ============================================
echo.
echo  COMANDOS UTEIS:
echo  ---------------
echo  Ver status:    sc query FraterLink
echo  Parar:         sc stop FraterLink
echo  Iniciar:       sc start FraterLink
echo  Desinstalar:   python windows_service.py remove
echo.
echo  LOGS:
echo  -----
echo  App:           %SCRIPT_DIR%app.log
echo  Windows:       Event Viewer > Aplicativos
echo.
echo ============================================
pause