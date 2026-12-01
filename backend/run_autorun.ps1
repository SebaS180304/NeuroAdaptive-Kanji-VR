# Launched by run_autorun.cmd. Turns QuickEdit off for THIS console, then runs autorun as the kit does.
# -Backend: the backend folder to run from (default: this file's folder).
param([string]$Mode = 'run', [string]$Backend = $PSScriptRoot)

Add-Type -Namespace Win -Name Con -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int n);
[DllImport("kernel32.dll")] public static extern bool GetConsoleMode(IntPtr h, out uint m);
[DllImport("kernel32.dll")] public static extern bool SetConsoleMode(IntPtr h, uint m);
'@
$h = [Win.Con]::GetStdHandle(-10)   # console input
$before = 0; $after = 0
[void][Win.Con]::GetConsoleMode($h, [ref]$before)
# 0x40 = QuickEdit; 0x80 = extended flags, needed for the change to take
[void][Win.Con]::SetConsoleMode($h, ($before -band (-bnot 0x40)) -bor 0x80)
[void][Win.Con]::GetConsoleMode($h, [ref]$after)
$off = ($after -band 0x40) -eq 0
$modeLine = "console mode 0x{0:X} -> 0x{1:X} - QuickEdit {2}" -f $before, $after, $(if ($off) { 'off' } else { 'STILL ON: do not click in this window' })
$modeLine
$Host.UI.RawUI.WindowTitle = 'autorun'

if ($Mode -eq 'test') {
    $log = Join-Path $env:TEMP 'run_autorun_click_test.log'
    $Host.UI.RawUI.WindowTitle = 'autorun click test'
    $modeLine | Out-File $log
    "click test, 60 s: click and drag inside this window now" | Tee-Object $log -Append
    $last = Get-Date; $max = 0
    1..120 | ForEach-Object {
        Start-Sleep -Milliseconds 500
        $now = Get-Date; $gap = ($now - $last).TotalSeconds; $last = $now
        if ($gap -gt $max) { $max = $gap }
        "{0:HH:mm:ss.fff} line {1} gap {2:N2} s" -f $now, $_, $gap | Tee-Object $log -Append
    }
    "longest gap {0:N2} s -> {1}" -f $max, $(if ($off -and $max -lt 2) { 'PASS' } else { 'FAIL' }) | Tee-Object $log -Append
    return
}

Set-Location $Backend
$env:POSTGRES_HOST = '127.0.0.1'
$env:ENVIRONMENT = 'production'
.venv\Scripts\python -m app.eeg.autorun
