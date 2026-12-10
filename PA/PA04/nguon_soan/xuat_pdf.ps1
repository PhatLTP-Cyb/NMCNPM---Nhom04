# Cập nhật mục lục và xuất PDF bằng Microsoft Word (Windows).
# Chạy từ thư mục gốc repo, sau khi đã chạy build_docx.py:
#   powershell -ExecutionPolicy Bypass -File PA/PA04/nguon_soan/xuat_pdf.ps1
$d = Resolve-Path (Join-Path $PSScriptRoot "..")
$docx = Join-Path $d "PA04_Nhom04_TaiLieuKiemThu.docx"
$pdf = Join-Path $d "PA04_Nhom04_TaiLieuKiemThu.pdf"
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    $doc = $w.Documents.Open([string]$docx)
    foreach ($t in $doc.TablesOfContents) { $t.Update() }
    $doc.Save()
    $doc.ExportAsFixedFormat([string]$pdf, 17)
    "So trang: " + $doc.ComputeStatistics(2)
    $doc.Close()
} finally {
    try { $w.Quit() } catch {}
}
