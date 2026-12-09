#!/usr/bin/env bash
# Installs the APK on the emulator, starts it, and reports what happened as
# workflow annotations (readable on the run page even without the raw log).
set -u
APK=$(ls apk/*x86_64*.apk apk/*.apk 2>/dev/null | head -1)
PKG=io.github.youssefbouhaous.amiralandalus
echo "Installing $APK"
adb install -r "$APK" || { echo "::error::adb install failed"; exit 1; }
adb logcat -c
adb shell am start -n "$PKG/org.kivy.android.PythonActivity"
sleep 75
adb logcat -d > logcat.txt
adb exec-out screencap -p > screen.png || true
# Judged by what is printed: before Android 7, adb shell does not pass on exit codes.
# pidof where Android has it; before that, ps lists every process.
if adb shell pidof "$PKG" 2>/dev/null | grep -q "[0-9]" || adb shell ps 2>/dev/null | grep -q "$PKG"; then
  STATE=running
else
  STATE=stopped
fi
echo "App state after 75 s: $STATE"
grep -E "python|Python|SDL|AndroidRuntime|FATAL|DEBUG|linker|dlopen|Traceback|Error|amiralandalus" logcat.txt \
  | grep -vE "chatty|GnssHAL|NetworkMonitor" > relevant.txt || true
echo "::notice title=App state::$STATE after 75 s"
# The game's own messages (display setup, warnings, tracebacks).
game_lines=$(grep -E " python  : (INFO|WARNING|ERROR|CRITICAL|Traceback|  File|[A-Za-z]*Error)" logcat.txt | tail -n 30 | sed 's/%/%25/g' | sed ':a;N;$!ba;s/
/%0A/g')
echo "::notice title=Game log::${game_lines:-none}"
# Annotations: at most 10 per step, so send the last 400 lines in 10 parts.
tail -n 400 relevant.txt | split -l 40 - part_
for part in part_*; do
  [ -f "$part" ] || continue
  body=$(sed 's/%/%25/g' "$part" | sed ':a;N;$!ba;s/\n/%0A/g')
  echo "::warning title=logcat $part::$body"
done
[ "$STATE" = running ]
