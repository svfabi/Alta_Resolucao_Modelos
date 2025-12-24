@echo off
cd /d "%~dp0"
echo Criando ambiente virtual (venv) na pasta do projeto...
"C:\ProgramData\miniconda3\python.exe" -m venv venv

echo Ativando ambiente...
call venv\Scripts\activate

echo Instalando bibliotecas do requirements.txt...
pip install -r requirements.txt

echo Concluido! Para usar, digite: .\venv\Scripts\activate
pause