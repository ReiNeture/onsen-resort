# 本機靜態伺服器：只用 Windows 內建的 PowerShell，不需安裝任何東西。只接受本機連線。
param([switch]$NoOpen)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath($PSScriptRoot).TrimEnd('\') + '\'
$mime = @{ '.html'='text/html; charset=utf-8'; '.js'='text/javascript; charset=utf-8'; '.json'='application/json'; '.jpg'='image/jpeg'; '.png'='image/png'; '.glb'='model/gltf-binary'; '.ttf'='font/ttf'; '.ogg'='audio/ogg'; '.wav'='audio/wav' }
$port = 0; $listener = $null
foreach ($p in 5180..5199) { try { $l = New-Object System.Net.HttpListener; $l.Prefixes.Add("http://localhost:$p/"); $l.Start(); $listener = $l; $port = $p; break } catch { } }
if (-not $listener) { Write-Host '找不到可用的連接埠（5180-5199）。請關掉其他視窗後再試一次。'; Read-Host '按 Enter 結束'; exit 1 }
$url = "http://localhost:$port/"
Write-Host ''; Write-Host "  宵雪庵已啟動： $url"; Write-Host '  看完後把這個視窗關掉就會結束。'; Write-Host ''
$pool = [RunspaceFactory]::CreateRunspacePool(1, 8); $pool.Open()
$work = {
  param($ctx, $root, $mime)
  $res = $ctx.Response
  try {
    $rel = [Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath).TrimStart('/'); if ($rel -eq '') { $rel = 'index.html' }
    $file = [IO.Path]::GetFullPath([IO.Path]::Combine($root, $rel))
    if (-not $file.StartsWith($root, [StringComparison]::OrdinalIgnoreCase) -or -not [IO.File]::Exists($file)) { $res.StatusCode = 404 }
    else {
      $ext = [IO.Path]::GetExtension($file).ToLower(); $res.ContentType = $(if ($mime.ContainsKey($ext)) { $mime[$ext] } else { 'application/octet-stream' })
      $res.Headers.Add('Cache-Control', 'no-cache'); $fs = [IO.File]::OpenRead($file)
      try { $res.ContentLength64 = $fs.Length; $fs.CopyTo($res.OutputStream, 1048576) } finally { $fs.Dispose() }
    }
  } catch { } finally { try { $res.Close() } catch { } }
}
if (-not $NoOpen) {
  $edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($edge) { Start-Process $edge $url } else { Start-Process $url }
}
while ($listener.IsListening) { $ctx = $listener.GetContext(); $ps = [PowerShell]::Create(); $ps.RunspacePool = $pool; [void]$ps.AddScript($work).AddArgument($ctx).AddArgument($root).AddArgument($mime); [void]$ps.BeginInvoke() }
