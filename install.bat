@echo off
chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

:: install.bat - Windows 安装脚本
:: 用法: install.bat [--uninstall]

set "OMC_SKILLS=%USERPROFILE%\.claude\skills"
set "REPO_DIR=%~dp0"
:: 去掉末尾的反斜杠
set "REPO_DIR=%REPO_DIR:~0,-1%"

if "%1"=="--uninstall" goto :uninstall
if "%1"=="-u" goto :uninstall
if "%1"=="--help" goto :help
if "%1"=="-h" goto :help
goto :install

:install
echo === 安装自定义 OMC Skills ===
echo 目标目录: %OMC_SKILLS%
echo.

:: 确保 OMC skills 目录存在
if not exist "%OMC_SKILLS%" mkdir "%OMC_SKILLS%"

set installed=0

:: 遍历 skill 目录
for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        if exist "%OMC_SKILLS%\!skill_name!" (
            echo [更新] !skill_name! (已存在，覆盖更新)
        ) else (
            echo [安装] !skill_name!
        )
        xcopy "%%D\*" "%OMC_SKILLS%\!skill_name!\" /E /Y /Q >nul
        set /a installed+=1
    )
)

echo.
if !installed! gtr 0 (
    set "installed_copy=!installed!"
    setlocal disabledelayedexpansion
    call echo 完成! 已安装 %%installed_copy%% 个 skill^(s^)
    endlocal
    echo.
    echo 在 Claude Code 中使用 /oh-my-claudecode:^^^<skill-name^^^> 调用
) else (
    echo 未找到可安装的 skill
)
goto :end

:uninstall
echo === 卸载自定义 OMC Skills ===
echo.

set uninstalled=0

for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        if exist "%OMC_SKILLS%\!skill_name!" (
            rmdir /s /q "%OMC_SKILLS%\!skill_name!"
            echo [卸载] !skill_name!
            set /a uninstalled+=1
        ) else (
            echo [跳过] !skill_name! (未安装)
        )
    )
)

echo.
if !uninstalled! gtr 0 (
    echo 完成! 已卸载 !uninstalled! 个 skill(s^)
) else (
    echo 没有已安装的 skill 需要卸载
)
goto :end

:help
echo 用法: %~nx0 [--uninstall^|--help]
echo.
echo   (无参数)     安装所有 skills
echo   --uninstall  卸载所有本仓库安装的 skills
echo   --help       显示帮助
goto :end

:end
endlocal
