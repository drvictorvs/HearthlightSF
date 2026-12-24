@echo off
setlocal
cd /d "%~dp0"
rem Run this in an "x64 Native Tools" command prompt of Visual Studio.
rem Folder of CommonLibSF, folder of its built .lib files, spdlog and nlohmann json
set "libsf=C:\path\to\commonlibsf"
set "sfbuild=C:\path\to\commonlibsf\build\windows\x64\releasedbg"
set "spd=C:\path\to\spdlog"
set "json=C:\path\to\nlohmann_json"
if not exist "mod\SFSE\Plugins" mkdir "mod\SFSE\Plugins"
set flags=/nologo /MD /Zi /O2 /std:c++23preview /EHsc /permissive- /bigobj /Zc:preprocessor /Zc:templateScope /Zc:enumTypes /utf-8 /wd4200 /wd4201 /wd4324 /we4715
cl %flags% /DNDEBUG /DSPDLOG_COMPILED_LIB /DSPDLOG_USE_STD_FORMAT /DSPDLOG_WCHAR_TO_UTF8_SUPPORT /I"%libsf%\include" /I"%libsf%\lib\commonlib-shared\include" /I"vendor" /I"%spd%\include" /I"%json%\include" /LD HearthlightFX.cpp Platform.cpp /link /OUT:mod\SFSE\Plugins\HearthlightFX.dll /PDB:HearthlightFX.pdb /PDBALTPATH:%%_PDB%% /IMPLIB:HearthlightFX.lib /INCREMENTAL:NO /OPT:REF /OPT:ICF "%sfbuild%\commonlibsf.lib" "%sfbuild%\commonlib-shared.lib" "%spd%\lib\spdlog.lib" User32.lib Shell32.lib Ole32.lib Advapi32.lib Version.lib bcrypt.lib d3d11.lib d3dcompiler.lib dbghelp.lib dxgi.lib ws2_32.lib
if errorlevel 1 exit /b 1
dumpbin /exports mod\SFSE\Plugins\HearthlightFX.dll | findstr SFSEPlugin
cl %flags% tests.cpp Platform.cpp /Fe:Tests.exe /link User32.lib
if errorlevel 1 exit /b 1
Tests.exe


