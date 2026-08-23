-- A native macOS application launcher.  It starts the verified MPS script in
-- a detached process so Finder never treats the long-running Python/Qt event
-- loop as the application shell itself.
on run
    set appPath to POSIX path of (path to me)
    set repoDir to (do shell script "/usr/bin/dirname " & quoted form of appPath) & "/"
    set launcherPath to repoDir & "run_macos.sh"
    set runtimeDir to repoDir & ".runtime-macos"
    set logPath to runtimeDir & "/desktop-launch.log"
    set failureScript to "display alert \"Music to MIDI 启动失败\" message \"请查看日志：" & logPath & "\" as critical"
    set launchCommand to "/bin/mkdir -p " & quoted form of runtimeDir & "; " & ¬
        "/bin/date '+[%Y-%m-%d %H:%M:%S] Native Finder launcher invoked' >> " & quoted form of logPath & "; " & ¬
        "/bin/bash " & quoted form of launcherPath & " >> " & quoted form of logPath & " 2>&1; " & ¬
        "status=$?; /bin/date '+[%Y-%m-%d %H:%M:%S] native launcher exit status: ' >> " & quoted form of logPath & "; " & ¬
        "echo $status >> " & quoted form of logPath & "; " & ¬
        "if [ $status -ne 0 ]; then /usr/bin/osascript -e " & quoted form of failureScript & "; fi"
    do shell script "/bin/bash -lc " & quoted form of launchCommand & " >/dev/null 2>&1 &"
end run
