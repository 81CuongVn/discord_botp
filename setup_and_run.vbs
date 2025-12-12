Dim WshShell, strPath
Set WshShell = CreateObject("WScript.Shell")
strPath = Left(WScript.ScriptFullName, InStrRev(WScript.ScriptFullName, "\"))
WshShell.Run chr(34) & strPath & "setup_and_run.bat" & Chr(34), 0
Set WshShell = Nothing