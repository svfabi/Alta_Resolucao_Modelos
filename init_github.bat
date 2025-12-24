@echo off
cd /d "%~dp0"

echo Inicializando repositorio Git...
git init

echo Adicionando arquivos...
git add .

echo Realizando commit da versao v01...
git commit -m "Commit inicial - Versao v01 com Interface Moderna e Super-Resolucao"

echo.
echo --- PRONTO! ---
echo Agora crie um repositorio no site do GitHub (https://github.com/new).
echo Depois, digite no terminal: git remote add origin SEU_LINK_AQUI
echo E por fim: git push -u origin master
pause