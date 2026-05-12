@echo off
chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

:: install.bat - 安装 Skills 到 Trae 或 Claude Code
:: 用法: install.bat [--target trae|claude|all] [--uninstall] [--help]

set "REPO_DIR=%~dp0"
set "REPO_DIR=%REPO_DIR:~0,-1%"

:: 默认安装到 Trae
set "TARGET=trae"

:: 解析参数
:parse_args
if "%~1"=="" goto :done_parse
if /i "%~1"=="--target" (
    if /i "%~2"=="trae" set "TARGET=trae" & shift & shift & goto :parse_args
    if /i "%~2"=="claude" set "TARGET=claude" & shift & shift & goto :parse_args
    if /i "%~2"=="all" set "TARGET=all" & shift & shift & goto :parse_args
    echo 错误: --target 需要 trae^|claude^|all
    goto :help
)
if "%~1"=="--uninstall" goto :uninstall
if "%~1"=="-u" goto :uninstall
if "%~1"=="--help" goto :help
if "%~1"=="-h" goto :help
echo 未知参数: %~1
goto :help
:done_parse

if "%TARGET%"=="trae" goto :install_trae
if "%TARGET%"=="claude" goto :install_claude
if "%TARGET%"=="all" goto :install_all
goto :help

:: ============ 安装到 Trae ============
:install_trae
set "TRAE_RULES=%USERPROFILE%\.trae\rules"
echo === 安装 Skills 到 Trae ===
echo 目标目录: %TRAE_RULES%
echo.

if not exist "%TRAE_RULES%" mkdir "%TRAE_RULES%"

set installed=0
for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        if exist "%TRAE_RULES%\!skill_name!.md" (
            echo [更新] !skill_name!.md
        ) else (
            echo [安装] !skill_name!.md
        )
        copy "%%D\SKILL.md" "%TRAE_RULES%\!skill_name!.md" >nul
        set /a installed+=1
    )
)

echo.
if !installed! gtr 0 (
    echo 完成! 已安装 !installed! 个 skill(s) 到 Trae
    echo.
    echo 在 Trae 中打开项目，AI 助手会自动加载这些规则
) else (
    echo 未找到可安装的 skill
)
goto :end

:: ============ 安装到 Claude Code ============
:install_claude
set "CLAUDE_SKILLS=%USERPROFILE%\.claude\skills"
echo === 安装 Skills 到 Claude Code ===
echo 目标目录: %CLAUDE_SKILLS%
echo.

if not exist "%CLAUDE_SKILLS%" mkdir "%CLAUDE_SKILLS%"

set installed=0
for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        if exist "%CLAUDE_SKILLS%\!skill_name!" (
            echo [更新] !skill_name! ^(已存在，覆盖更新^)
        ) else (
            echo [安装] !skill_name!
        )
        xcopy "%%D\*" "%CLAUDE_SKILLS%\!skill_name!\" /E /Y /Q >nul
        set /a installed+=1
    )
)

echo.
if !installed! gtr 0 (
    echo 完成! 已安装 !installed! 个 skill(s) 到 Claude Code
    echo.
    echo 在 Claude Code 中使用 /oh-my-claudecode:^<skill-name^> 调用
) else (
    echo 未找到可安装的 skill
)
goto :end

:: ============ 安装到全部 ============
:install_all
echo === 安装 Skills 到 Trae + Claude Code ===
echo.

set "TRAE_RULES=%USERPROFILE%\.trae\rules"
set "CLAUDE_SKILLS=%USERPROFILE%\.claude\skills"

if not exist "%TRAE_RULES%" mkdir "%TRAE_RULES%"
if not exist "%CLAUDE_SKILLS%" mkdir "%CLAUDE_SKILLS%"

echo [Trae] 目标目录: %TRAE_RULES%
set t_installed=0
for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        copy "%%D\SKILL.md" "%TRAE_RULES%\!skill_name!.md" >nul
        set /a t_installed+=1
    )
)
echo [Trae] 已安装 !t_installed! 个 skill(s)

echo.
echo [Claude Code] 目标目录: %CLAUDE_SKILLS%
set c_installed=0
for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        xcopy "%%D\*" "%CLAUDE_SKILLS%\!skill_name!\" /E /Y /Q >nul
        set /a c_installed+=1
    )
)
echo [Claude Code] 已安装 !c_installed! 个 skill(s)
goto :end

:: ============ 卸载 ============
:uninstall
set "TARGET=trae"
if /i "%~2"=="--target" (
    if /i not "%~3"=="" set "TARGET=%~3"
)

echo === 卸载 Skills ===
echo.

if "%TARGET%"=="trae" goto :uninstall_trae
if "%TARGET%"=="claude" goto :uninstall_claude
if "%TARGET%"=="all" goto :uninstall_all
echo 错误: 未知目标 %TARGET%
goto :help

:uninstall_trae
set "TRAE_RULES=%USERPROFILE%\.trae\rules"
set uninstalled=0
for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        if exist "%TRAE_RULES%\!skill_name!.md" (
            del "%TRAE_RULES%\!skill_name!.md"
            echo [卸载] !skill_name!.md
            set /a uninstalled+=1
        ) else (
            echo [跳过] !skill_name! ^(未安装^)
        )
    )
)
echo.
if !uninstalled! gtr 0 (
    echo 完成! 已卸载 !uninstalled! 个 skill(s) 从 Trae
) else (
    echo 没有已安装的 skill 需要卸载
)
goto :end

:uninstall_claude
set "CLAUDE_SKILLS=%USERPROFILE%\.claude\skills"
set uninstalled=0
for /d %%D in ("%REPO_DIR%\*") do (
    if exist "%%D\SKILL.md" (
        set "skill_name=%%~nxD"
        if exist "%CLAUDE_SKILLS%\!skill_name!" (
            rmdir /s /q "%CLAUDE_SKILLS%\!skill_name!"
            echo [卸载] !skill_name!
            set /a uninstalled+=1
        ) else (
            echo [跳过] !skill_name! ^(未安装^)
        )
    )
)
echo.
if !uninstalled! gtr 0 (
    echo 完成! 已卸载 !uninstalled! 个 skill(s) 从 Claude Code
) else (
    echo 没有已安装的 skill 需要卸载
)
goto :end

:uninstall_all
call :uninstall_trae
echo.
call :uninstall_claude
goto :end

:: ============ 帮助 ============
:help
echo 用法: %~nx0 [选项]
echo.
echo   (无参数)             安装所有 skills 到 Trae ^(默认^)
echo   --target trae        安装到 Trae ^(%USERPROFILE%\.trae\rules\^)
echo   --target claude      安装到 Claude Code ^(%USERPROFILE%\.claude\skills\^)
echo   --target all         安装到 Trae + Claude Code
echo   --uninstall          卸载所有 skills ^(默认从 Trae 卸载^)
echo   --uninstall --target claude  从 Claude Code 卸载
echo   --help               显示帮助
goto :end

:end
endlocal
