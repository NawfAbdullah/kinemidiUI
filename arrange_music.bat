@echo off
SETLOCAL ENABLEDELAYEDEXPANSION

REM Advanced Music Arrangement System - Windows Launcher
REM =====================================================

cls
echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║         XMUSIC - ADVANCED MUSIC ARRANGEMENT SYSTEM             ║
echo ║                                                                ║
echo ║    Transform dance videos into full orchestrated music!        ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Check if video file is provided
if "%~1"=="" (
    echo Usage: drag and drop a video file onto this script
    echo        or use: arrange_music.bat video.mp4
    echo.
    echo Supported formats: .mp4, .avi, .mov, .mkv, .flv, .wmv
    echo.
    pause
    exit /b 1
)

REM Get video file path
set "VIDEO_PATH=%~1"

REM Check if file exists
if not exist "%VIDEO_PATH%" (
    echo ERROR: Video file not found: %VIDEO_PATH%
    pause
    exit /b 1
)

echo Video: %VIDEO_PATH%
echo.

REM Ask for arrangement style
echo Choose arrangement style:
echo   1 = Balanced (clean, modern) - DEFAULT
echo   2 = Orchestral (rich, lush, cinematic)
echo   3 = Minimal (spacious, atmospheric)
echo   4 = Full (complex, layered, maximum)
echo.

set STYLE=balanced
set /p STYLE_INPUT="Enter choice [1-4] (default 1): "

if "%STYLE_INPUT%"=="1" set STYLE=balanced
if "%STYLE_INPUT%"=="2" set STYLE=orchestral
if "%STYLE_INPUT%"=="3" set STYLE=minimal
if "%STYLE_INPUT%"=="4" set STYLE=full

echo Selected: %STYLE%
echo.

REM Ask for drum pattern
echo Choose drum pattern:
echo   1 = Pop 4/4 (modern pop/dance) - DEFAULT
echo   2 = Rock (powerful, energetic)
echo   3 = Jazz (sophisticated, swinging)
echo   4 = Funk (groovy, syncopated)
echo   5 = Minimal (sparse, atmospheric)
echo.

set DRUMS=pop_4_4
set /p DRUMS_INPUT="Enter choice [1-5] (default 1): "

if "%DRUMS_INPUT%"=="1" set DRUMS=pop_4_4
if "%DRUMS_INPUT%"=="2" set DRUMS=rock
if "%DRUMS_INPUT%"=="3" set DRUMS=jazz
if "%DRUMS_INPUT%"=="4" set DRUMS=funk
if "%DRUMS_INPUT%"=="5" set DRUMS=minimal

echo Selected: %DRUMS%
echo.

REM Ask for tempo
set TEMPO=120
set /p TEMPO="Enter tempo in BPM (default 120): "

echo.
echo ════════════════════════════════════════════════════════════════
echo GENERATING MUSIC...
echo ════════════════════════════════════════════════════════════════
echo.

REM Run the generation pipeline
python generate_complete.py "%VIDEO_PATH%" ^
    --arrangement-style %STYLE% ^
    --drum-pattern %DRUMS% ^
    --tempo %TEMPO% ^
    --advanced-audio ^
    --sync-video

if errorlevel 1 (
    echo.
    echo ERROR: Generation failed!
    echo Please check the console output above for details.
    pause
    exit /b 1
)

echo.
echo ════════════════════════════════════════════════════════════════
echo ✓ SUCCESS!
echo ════════════════════════════════════════════════════════════════
echo.
echo Your music has been generated in the 'outputs' folder:
echo.
echo   - melody.mid (generated melody)
echo   - arranged.mid (full arrangement)
echo   - arranged.wav (audio before sync)
echo   - final_synced.wav (final audio - ready to use!)
echo.
echo You can use final_synced.wav directly in video editing software.
echo.
pause
