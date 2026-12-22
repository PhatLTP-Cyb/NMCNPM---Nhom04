"""Đọc tệp tải lên (QĐ2, U004, U005): PDF có lớp văn bản, DOCX, TXT; mỗi tệp tối đa 10 MB."""
import io
import re
import zipfile
from dataclasses import dataclass
from xml.etree import ElementTree

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_SOURCE_FILES = 10  # PA02 không nêu số tệp nguồn tối đa; chặn để một lượt không quá nặng
ALLOWED = {".pdf": "application/pdf", ".txt": "text/plain",
           ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class FileRejected(ValueError):
    """Tệp không nhận: thông báo đã có tên tệp và chỉ số vượt ngưỡng (TC10)."""


@dataclass
class ReadFile:
    filename: str
    mime_type: str
    data: bytes
    text: str           # trang PDF phân cách bằng \f để Lớp 2 báo được số trang
    has_text_layer: bool


def mb(size: int) -> str:
    """14889779 -> '14,2 MB'."""
    return f"{size / 1024 / 1024:.1f}".replace(".", ",") + " MB"


def extension(filename: str) -> str:
    m = re.search(r"\.[A-Za-z0-9]+$", filename or "")
    return m.group(0).lower() if m else ""


def check_basic(filename: str, size: int) -> None:
    """Định dạng và dung lượng, kiểm trước khi đọc nội dung (TC10A, TC10B)."""
    if extension(filename) not in ALLOWED:
        raise FileRejected(f"{filename}: định dạng không hỗ trợ. Chỉ nhận PDF, DOCX, TXT.")
    if size > MAX_FILE_BYTES:
        raise FileRejected(f"{filename}: {mb(size)} vượt giới hạn 10 MB.")
    if size == 0:
        raise FileRejected(f"{filename}: tệp rỗng.")


def _pdf_text(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    return "\f".join((page.extract_text() or "") for page in reader.pages)


def _docx_text(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        root = ElementTree.fromstring(z.read("word/document.xml"))
    paragraphs = []
    for p in root.iter(f"{_W}p"):
        parts = []
        for node in p.iter():
            if node.tag == f"{_W}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{_W}tab":
                parts.append("\t")
            elif node.tag in (f"{_W}br", f"{_W}cr"):
                parts.append("\n")
        paragraphs.append("".join(parts))
    return "\n\n".join(paragraphs)  # dòng trống giữa các đoạn: Lớp 2 tách đoạn theo dòng trống


def read_upload(filename: str, data: bytes) -> ReadFile:
    check_basic(filename, len(data))
    ext = extension(filename)
    try:
        if ext == ".pdf":
            if not data.startswith(b"%PDF"):
                raise ValueError
            text = _pdf_text(data)
        elif ext == ".docx":
            text = _docx_text(data)
        else:
            text = data.decode("utf-8-sig") if _is_utf8(data) else data.decode("cp1258", errors="replace")
    except Exception as exc:
        raise FileRejected(f"{filename}: tệp hỏng hoặc không đúng định dạng {ext[1:].upper()}.") from exc
    # PDF scan: có trang nhưng gần như không có chữ
    has_text = len(re.sub(r"\s", "", text)) >= 20
    return ReadFile(filename, ALLOWED[ext], data, text, has_text)


def _is_utf8(data: bytes) -> bool:
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False
