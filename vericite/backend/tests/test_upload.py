"""Tải tệp kiểm tra và tài liệu nguồn qua multipart (TC10A, TC10B, TC10C, TC11, TC12)."""
import io
import zipfile
from xml.sax.saxutils import escape

from sqlalchemy import select

from app.db.models import UploadedFileKindEnum, UploadedFiles
from app.db.session import SessionLocal
from app.services.files import read_upload

SOURCE_PAGES = [
    "Chuong mot gioi thieu tong quan ve kiem thu phan mem.",
    "Kiem thu don vi giup phat hien som cac loi logic trong tung ham rieng le truoc khi tich hop.",
]
QUOTE_TEXT = ('Theo tai lieu: "Kiem thu don vi giup phat hien som cac loi logic trong tung ham '
              'rieng le truoc khi tich hop."')


def make_pdf(pages: list[str]) -> bytes:
    """PDF tối giản, mỗi phần tử là một trang; chuỗi rỗng là trang không có chữ (giống bản scan)."""
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for text in pages:
        stream = f"BT /F1 11 Tf 40 700 Td ({text}) Tj ET".encode() if text else b""
        objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream")
        content_id = len(objects)
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                       f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>")
        kids.append(f"{len(objects)} 0 R")
    objects[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"
    out, offsets = io.BytesIO(b"%PDF-1.4\n"), []
    out.seek(0, 2)
    for i, obj in enumerate(objects, 1):
        offsets.append(out.tell())
        body = obj if isinstance(obj, bytes) else obj.encode()
        out.write(f"{i} 0 obj\n".encode() + body + b"\nendobj\n")
    xref = out.tell()
    out.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    out.write("".join(f"{o:010d} 00000 n \n" for o in offsets).encode())
    out.write(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode())
    return out.getvalue()


def make_docx(paragraphs: list[str]) -> bytes:
    ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    body = "".join(f"<w:p><w:r><w:t xml:space=\"preserve\">{escape(p)}</w:t></w:r></w:p>" for p in paragraphs)
    buf = io.BytesIO()
    pkg = "http://schemas.openxmlformats.org/package/2006"
    with zipfile.ZipFile(buf, "w") as z:  # gói tối thiểu mà Word mở được
        z.writestr("[Content_Types].xml", (
            f'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="{pkg}/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'))
        z.writestr("_rels/.rels", (
            f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="{pkg}/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
            'relationships/officeDocument" Target="word/document.xml"/></Relationships>'))
        z.writestr("word/document.xml", f'<?xml version="1.0" encoding="UTF-8"?>'
                                        f'<w:document xmlns:w="{ns}"><w:body>{body}</w:body></w:document>')
    return buf.getvalue()


def post(client, auth, files, **fields):
    data = {"title": "Tải tệp", "llm_consent": "true"} | fields
    return client.post("/api/v1/checks", headers=auth, data=data, files=files)


def quota(client, auth):
    return client.get("/api/v1/users/me", headers=auth).json()["quota"]["remaining"]


def test_read_pdf_docx_txt():
    pdf = read_upload("a.pdf", make_pdf(SOURCE_PAGES))
    assert pdf.has_text_layer and pdf.text.split("\f")[1].startswith("Kiem thu don vi")
    assert not read_upload("scan.pdf", make_pdf(["", ""])).has_text_layer
    docx = read_upload("b.docx", make_docx(["Đoạn một có dấu tiếng Việt.", "Đoạn hai."]))
    assert docx.text == "Đoạn một có dấu tiếng Việt.\n\nĐoạn hai."
    assert read_upload("c.txt", "Văn bản UTF-8".encode()).text == "Văn bản UTF-8"


def test_rejects_format_size_words_without_using_quota(client, login, tmp_path, monkeypatch):  # TC10A, B, C
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    before = quota(client, auth)

    res = post(client, auth, {"file": ("anh-chup.png", b"\x89PNG" + b"0" * 1000, "image/png")})
    assert res.status_code == 422
    assert res.json()["detail"] == "anh-chup.png: định dạng không hỗ trợ. Chỉ nhận PDF, DOCX, TXT."

    big = b"%PDF" + b"0" * int(14.2 * 1024 * 1024)
    res = post(client, auth, {"file": ("Luan-van-ban-day-du.pdf", big, "application/pdf")})
    assert res.status_code == 422 and res.json()["detail"] == "Luan-van-ban-day-du.pdf: 14,2 MB vượt giới hạn 10 MB."

    res = post(client, auth, {"file": ("Ban-thao.docx", make_docx(["chữ " * 10_001]), "application/octet-stream")})
    assert res.status_code == 422 and res.json()["detail"] == "Ban-thao.docx: 10.001 từ, vượt giới hạn 10.000 từ"

    res = post(client, auth, {"sources": ("nguon.exe", b"MZ", "application/octet-stream")}, text=QUOTE_TEXT)
    assert res.status_code == 422 and "nguon.exe: định dạng không hỗ trợ" in res.json()["detail"]

    res = post(client, auth, {"file": ("hong.pdf", b"khong phai pdf", "application/pdf")})
    assert res.status_code == 422 and "tệp hỏng" in res.json()["detail"]

    assert quota(client, auth) == before
    assert client.get("/api/v1/checks", headers=auth).json()["total"] == 0


def test_check_file_with_several_sources(client, login, tmp_path, monkeypatch):  # TC11
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    files = [
        ("file", ("bai-nop.docx", make_docx(["Mở đầu.", QUOTE_TEXT]), "application/octet-stream")),
        ("sources", ("nguon-1.txt", "Một tài liệu khác không liên quan.".encode(), "text/plain")),
        ("sources", ("nguon-2.pdf", make_pdf(SOURCE_PAGES), "application/pdf")),
    ]
    res = client.post("/api/v1/checks", headers=auth, files=files, data={"llm_consent": "true"})
    assert res.status_code == 202, res.text
    assert res.json()["warnings"] == []
    report = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()
    assert report["title"] == "bai-nop.docx"  # bỏ trống tiêu đề thì lấy tên tệp
    assert report["submission_file"] == "bai-nop.docx"
    assert report["source_files"] == ["nguon-1.txt", "nguon-2.pdf"]
    item = report["items"][0]
    assert (item["label"], item["reason_code"]) == ("verified", "L2-KHOP-NGUYEN-VAN")
    detail = item["verification_detail"]
    assert (detail["source_filename"], detail["page_number"]) == ("nguon-2.pdf", 2)
    with SessionLocal() as db:
        kinds = db.scalars(select(UploadedFiles.file_kind).where(UploadedFiles.check_id == report["id"])).all()
    assert sorted(k.value for k in kinds) == ["source_document", "source_document", "submission"]


def test_scanned_pdf(client, login, tmp_path, monkeypatch):  # TC12
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    before = quota(client, auth)
    scan = make_pdf(["", ""])

    res = post(client, auth, {"file": ("ban-scan.pdf", scan, "application/pdf")})
    assert res.status_code == 422 and "không đọc được lớp văn bản" in res.json()["detail"]
    assert quota(client, auth) == before

    res = post(client, auth, {"sources": ("nguon-scan.pdf", scan, "application/pdf")}, text=QUOTE_TEXT)
    assert res.status_code == 202 and "nguon-scan.pdf" in res.json()["warnings"][0]
    report = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()
    assert report["unreadable_source_files"] == ["nguon-scan.pdf"]
    item = report["items"][0]
    assert (item["label"], item["reason_code"]) == ("unverified", "L2-NGUON-KHONG-DOC-DUOC")

    # Có thêm nguồn đọc được nhưng không chứa câu trích: vẫn chưa kết luận vì còn tệp scan
    files = [("sources", ("nguon-scan.pdf", scan, "application/pdf")),
             ("sources", ("khac.txt", "Nội dung hoàn toàn khác với câu trích ở trên.".encode(), "text/plain"))]
    res = post(client, auth, files, text=QUOTE_TEXT)
    item = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()["items"][0]
    assert (item["label"], item["reason_code"]) == ("unverified", "L2-NGUON-KHONG-DOC-DUOC")


def test_purge_after_30_days_keeps_report(client, login, tmp_path, monkeypatch):  # TC26 (phần 30 ngày), QĐ8
    from datetime import timedelta

    from sqlalchemy import update

    from app.core.security import now
    from app.db.models import Checks
    from app.worker.tasks import purge_expired_files

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    res = post(client, auth, {"sources": ("nguon.pdf", make_pdf(SOURCE_PAGES), "application/pdf")}, text=QUOTE_TEXT)
    check_id = res.json()["id"]
    with SessionLocal() as db:
        path = db.scalar(select(UploadedFiles.storage_path).where(UploadedFiles.check_id == check_id))
        old = now() - timedelta(days=31)
        db.execute(update(UploadedFiles).where(UploadedFiles.check_id == check_id)
                   .values(created_at=old - timedelta(seconds=1), expires_at=old + timedelta(days=-0, seconds=0)))
        db.execute(update(Checks).where(Checks.id == check_id).values(created_at=old))
        db.commit()
    assert purge_expired_files() >= 1
    report = client.get(f"/api/v1/checks/{check_id}", headers=auth).json()
    assert report["files_purged"] and report["text"] is None and report["source_files"] == []
    assert report["items"][0]["reason_code"] == "L2-KHOP-NGUYEN-VAN"  # báo cáo giữ nguyên
    from pathlib import Path
    assert not Path(path).exists()
