# Ekspor .docx ke PDF lewat Microsoft Word (LibreOffice tidak terpasang di laptop ini).
# Pakai: powershell -NoProfile -File proposal_v2\build\export_pdf.ps1 <in.docx> <out.pdf>
param([Parameter(Mandatory)][string]$In, [Parameter(Mandatory)][string]$Out)
$in = (Resolve-Path $In).Path
$outDir = Split-Path -Parent $Out
if ($outDir -and -not (Test-Path $outDir)) { New-Item -ItemType Directory -Force $outDir | Out-Null }
$out = [System.IO.Path]::GetFullPath($Out)
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    $d = $w.Documents.Open($in, $false, $true)
    $d.ExportAsFixedFormat($out, 17)
    $d.Close($false)
    Write-Output "PDF: $out"
} finally {
    $w.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($w) | Out-Null
}
