@echo off
cd /d "%~dp0"
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo Ambiente virtual ativado! Voce pode digitar comandos agora.
    cmd /k
) else (
    echo Erro: Pasta 'venv' nao encontrada. Execute setup_env.bat primeiro.
    pause
)