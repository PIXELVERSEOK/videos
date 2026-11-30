# Windows PowerShell: une las partes y verifica el hash.
Set-Location (Split-Path $MyInvocation.MyCommand.Path)
$out = [System.IO.File]::Create("recopilacionjugadas.mp4")
Get-ChildItem -Filter "parte_*.mp4part" | Sort-Object Name | ForEach-Object {
  $bytes = [System.IO.File]::ReadAllBytes($_.FullName); $out.Write($bytes,0,$bytes.Length)
}
$out.Close()
"MD5 esperado: 872d241b859cb340d43c3a9c318f86fe"
(Get-FileHash recopilacionjugadas.mp4 -Algorithm MD5).Hash.ToLower()
(Get-Item recopilacionjugadas.mp4).Length
