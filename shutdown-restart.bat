@echo off
setlocal

if /i not "%~1"=="--gui" (
    start "" /min powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command ^
        "Start-Process -FilePath 'cmd.exe' -ArgumentList '/c', '\"\"%~f0\" --gui\"' -WindowStyle Hidden"
    exit /b 0
)

powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command ^
    "$raw = Get-Content -LiteralPath '%~f0' -Raw; $idx = $raw.IndexOf('# === POWERSHELL_GUI_START ==='); if ($idx -ge 0) { Invoke-Expression $raw.Substring($idx) }"

exit /b 0

# === POWERSHELL_GUI_START ===
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

function Invoke-PowerAction {
    param([string]$Action)

    $ans = [System.Windows.Forms.MessageBox]::Show(
        "Are you sure you want to $Action immediately?",
        "Confirm Power Action",
        [System.Windows.Forms.MessageBoxButtons]::YesNo,
        [System.Windows.Forms.MessageBoxIcon]::Warning,
        [System.Windows.Forms.MessageBoxDefaultButton]::Button2
    )

    if ($ans -eq [System.Windows.Forms.DialogResult]::Yes) {
        $flag = if ($Action -eq "Shutdown") { "/s" } else { "/r" }
        Start-Process -FilePath "shutdown.exe" -ArgumentList @($flag, "/f", "/t", "0") -WindowStyle Hidden
    }
}

$form = New-Object System.Windows.Forms.Form
$form.Text = "Quick Power"
$form.ClientSize = New-Object System.Drawing.Size(270, 130)
$form.FormBorderStyle = [System.Windows.Forms.FormBorderStyle]::FixedDialog
$form.MaximizeBox = $false
$form.MinimizeBox = $false
$form.StartPosition = [System.Windows.Forms.FormStartPosition]::CenterScreen
$form.TopMost = $true
$form.BackColor = [System.Drawing.Color]::FromArgb(24, 24, 27)
$form.KeyPreview = $true

$label = New-Object System.Windows.Forms.Label
$label.Text = "Power Controls (Timeout: 0s)"
$label.ForeColor = [System.Drawing.Color]::FromArgb(161, 161, 170)
$label.Font = New-Object System.Drawing.Font("Segoe UI", 9)
$label.Size = New-Object System.Drawing.Size(250, 24)
$label.Location = New-Object System.Drawing.Point(10, 14)
$label.TextAlign = [System.Windows.Forms.ContentAlignment]::MiddleCenter
$form.Controls.Add($label)

$btnShutdown = New-Object System.Windows.Forms.Button
$btnShutdown.Text = "Shutdown"
$btnShutdown.Size = New-Object System.Drawing.Size(112, 42)
$btnShutdown.Location = New-Object System.Drawing.Point(16, 56)
$btnShutdown.FlatStyle = [System.Windows.Forms.FlatStyle]::Flat
$btnShutdown.FlatAppearance.BorderSize = 0
$btnShutdown.BackColor = [System.Drawing.Color]::FromArgb(220, 38, 38)
$btnShutdown.ForeColor = [System.Drawing.Color]::White
$btnShutdown.Font = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
$btnShutdown.Cursor = [System.Windows.Forms.Cursors]::Hand
$btnShutdown.Add_Click({ Invoke-PowerAction -Action "Shutdown" })
$form.Controls.Add($btnShutdown)

$btnRestart = New-Object System.Windows.Forms.Button
$btnRestart.Text = "Restart"
$btnRestart.Size = New-Object System.Drawing.Size(112, 42)
$btnRestart.Location = New-Object System.Drawing.Point(142, 56)
$btnRestart.FlatStyle = [System.Windows.Forms.FlatStyle]::Flat
$btnRestart.FlatAppearance.BorderSize = 0
$btnRestart.BackColor = [System.Drawing.Color]::FromArgb(37, 99, 235)
$btnRestart.ForeColor = [System.Drawing.Color]::White
$btnRestart.Font = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
$btnRestart.Cursor = [System.Windows.Forms.Cursors]::Hand
$btnRestart.Add_Click({ Invoke-PowerAction -Action "Restart" })
$form.Controls.Add($btnRestart)

$form.Add_KeyDown({
    if ($_.KeyCode -eq [System.Windows.Forms.Keys]::Escape) {
        $form.Close()
    }
})

[void][System.Windows.Forms.Application]::EnableVisualStyles()
[void]$form.ShowDialog()