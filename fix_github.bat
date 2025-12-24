@echo off
cd /d "%~dp0"

echo --- Corrigindo configuracao do GitHub ---

echo 1. Configurando a URL do repositorio remoto...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/svfabi/Alta_Resolucao_Modelos.git

echo 2. Garantindo que a branch se chame 'main'...
git branch -M main

echo 3. Enviando arquivos para o GitHub...
git push -u origin main

echo.
echo --- PROCESSO FINALIZADO ---
pause