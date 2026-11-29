$d = 'C:\Users\User\digestra_anim'
Set-Location $d
Remove-Item frames2\*.png, comp2\*.png, anchors2_*.json -ErrorAction SilentlyContinue
$t0 = Get-Date
$bl = 'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe'
$ff = 'C:\Users\User\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe'
$p = 0..2 | ForEach-Object {
  $a = $_ * 600; $b = $a + 599
  Start-Process -FilePath $bl -ArgumentList '-b','--python','render2.py','--',"$a","$b",'1','48','100' -WorkingDirectory $d -NoNewWindow -PassThru -RedirectStandardOutput "log2_$_.txt" -RedirectStandardError "err2_$_.txt"
}
$p | Wait-Process
"RENDER {0:n1} min, frames={1}" -f ((Get-Date)-$t0).TotalMinutes, (Get-ChildItem frames2\*.png).Count
py -3.12 overlay2.py
& $ff -y -loglevel error -framerate 30 -i comp2\%04d.png -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart DIGESTRA_animasi_v2.mp4
& $ff -y -loglevel error -ss 2.5 -i DIGESTRA_animasi_v2.mp4 -vf fps=1/5,scale=640:-1,tile=3x4 -frames:v 1 -q:v 3 sheet_v2.jpg
"ALL {0:n1} min" -f ((Get-Date)-$t0).TotalMinutes
Get-Item DIGESTRA_animasi_v2.mp4 | Select-Object Name, Length
