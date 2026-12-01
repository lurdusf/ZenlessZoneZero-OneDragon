@echo off
chcp 65001 >nul 2>&1

rem Check whether running with administrator privileges
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo -------------------------------
    echo Requesting administrator privileges...
    echo -------------------------------
    rem Short delay: if this loops endlessly, you can stop the script here
    timeout /t 2
    PowerShell -Command "Start-Process '%~dpnx0' -Verb RunAs"
    exit /b
)

rem Check whether the path contains Chinese characters or spaces
powershell -command "if ('%~dp0' -match '[\u4e00-\u9fff]') { exit 1 } else { exit 0 }"
if %errorlevel% equ 1 echo [WARN] The current path contains Chinese characters

set "path_check=%~dp0"
if "%path_check%" neq "%path_check: =%" echo [WARN] The path contains spaces

:MENU
echo -------------------------------
echo Running with administrator privileges...
echo -------------------------------
echo.&echo 1. Force-configure Python environment&echo 2. Add Git safe directory&echo 3. Reinstall Pyautogui library&echo 4. Check PowerShell path&echo 5. Recreate virtual environment&echo 6. Install onnxruntime&echo 7. Configure Git SSL backend&echo 8. Run OneDragon in DEBUG mode&echo 9. Check whether the current version is supported&echo 10. Delete log and cache files&echo 11. Exit

echo.
set /p choice=Enter an option number and press Enter: 

if "%choice%"=="1" goto :CONFIG_PYTHON_ENV
if "%choice%"=="2" goto :ADD_GIT_SAFE_DIR
if "%choice%"=="3" goto :REINSTALL_PY_LIBS_CHOOSE_SOURCE
if "%choice%"=="4" goto :CHECK_PS_PATH
if "%choice%"=="5" goto :VENV
if "%choice%"=="6" goto :ONNX_CHOOSE_SOURCE
if "%choice%"=="7" goto :CONFIG_GIT_SSL
if "%choice%"=="8" goto :DEBUG
if "%choice%"=="9" goto :CHECK_VERSION
if "%choice%"=="10" goto :CLEAN_FILES
if "%choice%"=="11" exit /b
echo [ERROR] Invalid option, please choose again.

goto :MENU

:CONFIG_PYTHON_ENV
echo -------------------------------
echo Configuring Python environment...
echo -------------------------------

set "MAINPATH=zzz_od\gui\app.py"
set "ENV_DIR=%~dp0.install"

rem Call the environment setup script
call "%~dp0env.bat"
setx "PYTHON" "%~dp0.venv\scripts\python.exe"
setx "PYTHONPATH" "%~dp0src"

set "PYTHON=%~dp0.venv\scripts\python.exe"
set "PYTHONPATH=%~dp0src"
set "APPPATH=%PYTHONPATH%\%MAINPATH%"

if not exist "%PYTHON%" echo [WARN] Python.exe is not configured & pause & exit /b 1
if not exist "%PYTHONPATH%" echo [WARN] PYTHONPATH is not set & pause & exit /b 1
if not exist "%APPPATH%" echo [WARN] PYTHONPATH is wrong, cannot find %APPPATH% & pause & exit /b 1

goto :END

:ADD_GIT_SAFE_DIR
echo -------------------------------
echo Adding Git safe directory...
echo -------------------------------
setlocal enabledelayedexpansion
set "GIT_PATH=%~dp0.install\MinGit\bin\git.exe"
set "DIR_PATH=%~dp0"
set "DIR_PATH=%DIR_PATH:\=/%"
set "DIR_PATH=%DIR_PATH:\\=/%"
if "%DIR_PATH:~-1%"=="/" set "DIR_PATH=%DIR_PATH:~0,-1%"
"%GIT_PATH%" config --global --add safe.directory %DIR_PATH%
if %errorlevel% neq 0 echo [ERROR] Failed to add & pause & exit /b 1
echo [PASS] Git safe directory added

goto :END

:REINSTALL_PY_LIBS_CHOOSE_SOURCE
echo.&echo 1. Tsinghua mirror&echo 2. Aliyun mirror&echo 3. Official PyPI&echo 4. Back to main menu
echo.
set /p pip_choice=Choose a PIP source and press Enter: 
if /i "%pip_choice%"=="1" (
set "PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple"
    set "PIP_TRUSTED_HOST_CMD="
    goto :REINSTALL_PY_LIBS
)
if /i "%pip_choice%"=="2" (
    set "PIP_INDEX_URL=http://mirrors.aliyun.com/pypi/simple"
    set "PIP_TRUSTED_HOST_CMD=--trusted-host mirrors.aliyun.com"
    goto :REINSTALL_PY_LIBS
)
if /i "%pip_choice%"=="3" (
    set "PIP_INDEX_URL=https://pypi.org/simple"
    set "PIP_TRUSTED_HOST_CMD="
goto :REINSTALL_PY_LIBS
)
if /i "%pip_choice%"=="4" goto :MENU
echo [ERROR] Invalid option, please choose again.
goto :REINSTALL_PY_LIBS_CHOOSE_SOURCE

:REINSTALL_PY_LIBS
echo -------------------------------
echo Reinstalling Pyautogui library...
echo -------------------------------

call "%~dp0env.bat"

set "PYTHON=%~dp0.venv\scripts\python.exe"
set "PYTHONPATH=%~dp0src"
set "APPPATH=%PYTHONPATH%\%MAINPATH%"
set "UV=%~dp0.install\uv\uv.exe"

if not exist "%PYTHON%" echo [WARN] Python.exe is not configured & pause & exit /b 1
if not exist "%PYTHONPATH%" echo [WARN] PYTHONPATH is not set & pause & exit /b 1
if not exist "%APPPATH%" echo [WARN] PYTHONPATH is wrong, cannot find %APPPATH% & pause & exit /b 1
if not exist "%UV%" echo [ERROR] uv tool not found & pause & exit /b 1

%UV% pip uninstall pyautogui -y
%UV% pip install -i %PIP_INDEX_URL% %PIP_TRUSTED_HOST_CMD% pyautogui
%UV% pip uninstall pygetwindow -y
%UV% pip install -i %PIP_INDEX_URL% %PIP_TRUSTED_HOST_CMD% pygetwindow
echo Installation complete...
goto :END

:CHECK_PS_PATH
echo -------------------------------
echo Checking and adding PowerShell path...
echo -------------------------------

set PS_PATH=C:\Windows\System32\WindowsPowerShell\v1.0\
where powershell >nul 2>&1
if %errorlevel% neq 0 (
    echo PowerShell path not found, trying to add it...
    setx PATH "%PATH%;C:\Windows\System32\WindowsPowerShell\v1.0\"
    echo PowerShell path added to the system PATH...
) else (
    echo PowerShell path already exists
)

goto :END

:VENV
echo -------------------------------
echo Recreating virtual environment...
echo -------------------------------

set "PYTHON=%~dp0.install\python\python.exe"
if not exist "%PYTHON%" echo [WARN] Python.exe is not configured & pause & exit /b 1

set "UV=%~dp0.install\uv\uv.exe"
if not exist "%UV%" echo [ERROR] uv tool not found & pause & exit /b 1

%UV% venv "%~dp0.venv"
echo Virtual environment created...
goto :END

:ONNX_CHOOSE_SOURCE
echo.&echo 1. Tsinghua mirror&echo 2. Aliyun mirror&echo 3. Official PyPI&echo 4. Back to main menu
echo.
set /p pip_choice=Choose a PIP source and press Enter: 
if /i "%pip_choice%"=="1" (
set "PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple"
    set "PIP_TRUSTED_HOST_CMD="
    goto :PIP
)
if /i "%pip_choice%"=="2" (
    set "PIP_INDEX_URL=http://mirrors.aliyun.com/pypi/simple"
    set "PIP_TRUSTED_HOST_CMD=--trusted-host mirrors.aliyun.com"
    goto :PIP
)
if /i "%pip_choice%"=="3" (
    set "PIP_INDEX_URL=https://pypi.org/simple"
    set "PIP_TRUSTED_HOST_CMD="
goto :PIP
)
if /i "%pip_choice%"=="4" goto :MENU
echo [ERROR] Invalid option, please choose again.
goto :ONNX_CHOOSE_SOURCE

:ONNX
echo -------------------------------
echo Installing onnxruntime
echo -------------------------------

call "%~dp0env.bat"

set "PYTHON=%~dp0.venv\scripts\python.exe"
if not exist "%PYTHON%" echo [WARN] Python.exe is not configured & pause & exit /b 1

set "UV=%~dp0.install\uv\uv.exe"
if not exist "%UV%" echo [ERROR] uv tool not found & pause & exit /b 1

%UV% pip install onnxruntime==1.18.0 -i %PIP_INDEX_URL% %PIP_TRUSTED_HOST_CMD%


echo Installation complete...

goto :END

:DEBUG
set "MAINPATH=zzz_od\gui\app.py"
set "ENV_DIR=%~dp0.install"

rem Call the environment setup script
call "%~dp0env.bat"
set "PYTHON=%~dp0.venv\scripts\python.exe"
set "PYTHONPATH=%~dp0src"
set "APPPATH=%PYTHONPATH%\%MAINPATH%"

rem Print info
echo [PASS] PYTHON: %PYTHON%
echo [PASS] PYTHONPATH: %PYTHONPATH%
echo [PASS] APPPATH: %APPPATH%

rem Check the Python executable path
if not exist "%PYTHON%" (
    echo [WARN] Python.exe is not configured
    pause
    exit /b 1
)

rem Check the PythonPath directory
if not exist "%PYTHONPATH%" (
    echo [WARN] PYTHONPATH is not set
    pause
    exit /b 1
)

rem Check the application script path
if not exist "%APPPATH%" (
    echo [WARN] PYTHONPATH is wrong, cannot find %APPPATH%
    pause
    exit /b 1
)

echo [INFO] Starting... switching to DEBUG mode

%PYTHON% %APPPATH%

goto :END

:CONFIG_GIT_SSL
echo -------------------------------
echo Setting Git SSL backend to schannel...
echo -------------------------------
"%ProgramFiles%\Git\bin\git.exe" config --global http.sslBackend schannel
echo Git SSL backend set to schannel
goto :MENU

:CHECK_VERSION
echo -------------------------------
echo Checking current version...
echo -------------------------------
echo.

set "is_old_version=false"
set "is_uv_exist=false"
set "is_mingit_exist=false"

rem --- Check for OneDragon-Launcher.exe ---
if not exist "%~dp0OneDragon-Launcher.exe" (
    if exist "%~dp0OneDragon Launcher.exe" (
        echo [WARN] Found old launcher "OneDragon Launcher.exe"; the new one should be "OneDragon-Launcher.exe".
        set "is_old_version=true"
    ) else (
        echo [WARN] "OneDragon-Launcher.exe" not found; this may not be the correct directory.
        set "is_old_version=true"
    )
) else (
    echo Found "OneDragon-Launcher.exe".
)

echo.
echo --- Checking .install folder ---
if exist "%~dp0.install\uv" (
    echo [PASS] Found "uv" folder.
    set "is_uv_exist=true"
) else (
    echo [WARN] "uv" folder not found in the .install folder.
)

if exist "%~dp0.install\MinGit" (
    echo [PASS] Found "MinGit" folder.
    set "is_mingit_exist=true"
) else (
    echo [WARN] "MinGit" folder not found in the .install folder.
)

rem Decide from the checks whether this is an old version
if "%is_uv_exist%"=="false" (
    set "is_old_version=true"
)

echo.
echo --- Summary ---
if "%is_old_version%"=="true" (
    echo.
    echo ------------------------------------------
    echo.
    echo Conclusion: based on the checks above, you may be using an **old, no longer supported version**. Please download the latest installer.
    echo ------------------------------------------
    
    rem --- Open the download page in the browser ---
    echo.
    echo Opening the download page for you...
    start "" "https://one-dragon.com/zzz/zh/quickstart.html#%E5%AE%89%E8%A3%85"
    
) else (
    echo.
    echo Conclusion: no signs of an old version found; you are probably using **version 2.0 or later**.
    echo.
    echo ------------------------------------------
)

rem Special note about MinGit
if "%is_uv_exist%"=="true" if "%is_mingit_exist%"=="false" (
    echo.
    echo [TIP] MinGit not found. If you use your own Git install, your version is probably fine.
)

goto :END

:CLEAN_FILES
echo -------------------------------
echo Deleting log and cache files...
echo -------------------------------
echo.

set /p confirm=This will delete log and cache files. Continue? (Y/N): 

if /i "%confirm%"=="Y" (
    echo Cleaning up...
    
    rem Clear the contents of .debug/images/, keeping the folder itself
    if exist "%~dp0.debug\images\" (
        del /q "%~dp0.debug\images\*"
        for /d %%d in ("%~dp0.debug\images\*") do rmdir /s /q "%%d"
        echo [PASS] Cleared contents of .debug\images\ folder.
    ) else (
        echo [INFO] .debug\images\ folder does not exist, skipping.
    )

    rem Clear the contents of .log/, keeping the folder itself
    if exist "%~dp0.log\" (
        del /q "%~dp0.log\*"
        for /d %%d in ("%~dp0.log\*") do rmdir /s /q "%%d"
        echo [PASS] Cleared contents of .log folder.
    ) else (
        echo [INFO] .log\ folder does not exist, skipping.
    )

    rem Delete zip archives in the .install/ folder
    if exist "%~dp0.install\" (
        del /q "%~dp0.install\*.zip"
        echo [PASS] Deleted leftover install archives in .install\ folder.
    ) else (
        echo [INFO] .install\ folder does not exist, skipping zip cleanup.
    )

    rem Delete all .temp_clone* folders
    for /d %%i in ("%~dp0.temp_clone*") do (
        if exist "%%i\" (
            rmdir /s /q "%%i\"
            if not exist "%%i\" (
                echo [PASS] Deleted folder %%i\.
            ) else (
                echo [ERROR] Could not delete folder %%i\.
            )
        )
    )
    
    echo.
    echo Cleanup complete.
) else (
    echo Operation cancelled.
)

goto :END

:END
echo Operation complete.
pause
cls
goto :MENU
