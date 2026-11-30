# Windows PowerShell: une las 2 partes y verifica el video.
Set-Location (Split-Path $MyInvocation.MyCommand.Path)
$out = [System.IO.File]::Create("recopilacionjugadas.mp4")
foreach ($p in @("parte_A_de_2.bin","parte_B_de_2.bin")) {
  $bytes = [System.IO.File]::ReadAllBytes((Join-Path (Get-Location) $p))
  $out.Write($bytes,0,$bytes.Length)
}
$out.Close()
"Archivo: recopilacionjugadas.mp4"
"Tamano esperado: 133256177 bytes"
(Get-Item recopilacionjugadas.mp4).Length
"MD5 esperado: 872d241b859cb340d43c3a9c318f86fe"
(Get-FileHash recopilacionjugadas.mp4 -Algorithm MD5).Hash.ToLower()
