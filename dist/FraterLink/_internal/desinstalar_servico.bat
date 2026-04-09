@echo off
REM desinstalar_servico.bat
REM Para e desinstala o servico FraterLink.
REM Execute como ADMINISTRADOR.

echo ============================================
echo  FraterLink - Desinstalacao do Servico
echo ============================================
echo.

REM Verifica se esta sendo executado como admin
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERRO: Execute este script como ADMINISTRADOR.
    pause
    exit /b 1
)

set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

echo [1/3] Parando servico...
sc stop FraterLink >nul 2>&1
timeout /t 2 /nobreak >nul

echo [2/3] Desinstalando servico...
python "%SCRIPT_DIR%windows_service.py" remove

echo [3/3] Limpeza concluida!

echo.
echo ============================================
echo  Servico FraterLink desinstalado!
echo ============================================
pause