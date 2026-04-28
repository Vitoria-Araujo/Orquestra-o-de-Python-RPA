$exclude = @("venv", "USPSZipCode.zip")
$files = Get-ChildItem -Path . -Exclude $exclude
Compress-Archive -Path $files -DestinationPath "USPSZipCode.zip" -Force