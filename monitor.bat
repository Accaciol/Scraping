@echo off
REM Script de Monitoramento Contínuo para Windows
REM Permite escolher entre diferentes tipos de monitoramento

title Monitor Deal Finder
color 0A

echo.
echo ================================================
echo           MONITOR DEAL FINDER v2.0
echo ================================================
echo.
echo Escolha o tipo de monitoramento:
echo.
echo [1] Monitor Rapido (a cada 5 minutos)
echo [2] Monitor Rapido (intervalo personalizado)
echo [3] Monitor Completo (verificacoes detalhadas)
echo [4] Verificacao unica
echo [5] Sair
echo.
set /p choice="Digite sua opcao (1-5): "

if "%choice%"=="1" goto quick_default
if "%choice%"=="2" goto quick_custom
if "%choice%"=="3" goto full_monitor
if "%choice%"=="4" goto single_check
if "%choice%"=="5" goto exit
goto invalid

:quick_default
echo.
echo 🚀 Iniciando Monitor Rapido (5 minutos)...
echo.
python quick_monitor.py
goto end

:quick_custom
echo.
set /p interval="Digite o intervalo em minutos: "
echo.
echo 🚀 Iniciando Monitor Rapido (%interval% minutos)...
echo.
python quick_monitor.py --interval %interval%
goto end

:full_monitor
echo.
echo 🚀 Iniciando Monitor Completo...
echo ⚠️  Este monitor e mais detalhado e usa mais recursos
echo.
python continuous_monitor.py
goto end

:single_check
echo.
echo 🔍 Executando verificacao unica...
echo.
python quick_monitor.py --once
echo.
pause
goto menu

:invalid
echo.
echo ❌ Opcao invalida! Tente novamente.
echo.
pause
goto menu

:exit
echo.
echo 👋 Saindo...
exit /b 0

:end
echo.
echo 📋 Monitor finalizado.
pause

:menu
cls
goto start