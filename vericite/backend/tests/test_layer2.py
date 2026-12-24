"""Kiểm thử Lớp 2: so khớp câu trích với tài liệu nguồn (TC18, TC19, đủ 5 mã L2-*)."""
from pathlib import Path

from sqlalchemy import select

from app.db.models import UploadedFileKindEnum, UploadedFiles
from app.db.session import SessionLocal
from app.pipeline import layer2


SOURCE_DOC = (
    "Quy trình phát triển phần mềm RUP chia vòng đời thành bốn pha tuần tự: "
    "Khởi tạo, Xây dựng chi tiết, Cài đặt và Chuyển giao.\n\n"
    "Kiểm thử đơn vị giúp phát hiện sớm các lỗi logic trong từng hàm riêng lẻ "
    "trước khi tích hợp toàn bộ hệ thống phần mềm.\f"
    "Hệ thống VeriCite áp dụng kiểm chứng tất định qua ba lớp độc lập nhằm loại bỏ "
    "ảo giác trích dẫn trong bài viết học thuật của sinh viên đại học."
)


def _post_check(client, headers, **payload):
    base = {"title": "Kiểm tra Lớp 2", "llm_consent": True}
    return client.post("/api/v1/checks", headers=headers, json=base | payload)


def test_source_text_saved_to_disk_and_uploaded_files(client, login, tmp_path, monkeypatch):
    """POST /checks với source_text lưu tệp .txt và ghi một dòng uploaded_files (GĐ-03, QĐ8)."""
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    text = (
        'Theo giáo trình: "Quy trình phát triển phần mềm RUP chia vòng đời thành bốn pha tuần tự: '
        'Khởi tạo, Xây dựng chi tiết, Cài đặt và Chuyển giao."'
    )
    res = _post_check(client, auth, text=text, source_text=SOURCE_DOC)
    assert res.status_code == 202, res.text
    check_id = res.json()["id"]

    with SessionLocal() as db:
        row = db.scalar(select(UploadedFiles).where(UploadedFiles.check_id == check_id))
        assert row is not None
        assert row.file_kind == UploadedFileKindEnum.SOURCE_DOCUMENT
        assert row.mime_type == "text/plain"
        assert row.has_text_layer is True
        assert row.file_size_bytes == len(SOURCE_DOC.encode("utf-8"))
        assert len(row.sha256_checksum) == 64
        saved_file = Path(row.storage_path)
        assert saved_file.is_file()
        assert saved_file.suffix == ".txt"
        assert saved_file.read_text(encoding="utf-8") == SOURCE_DOC


def test_tc18_exact_quote_match_verified(client, login, tmp_path, monkeypatch):
    """TC18: câu trích khớp nguyên văn 100% -> verified + L2-KHOP-NGUYEN-VAN, chỉ rõ trang và đoạn."""
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    # Câu trích nằm ở trang 2 (sau ký tự \f)
    text = (
        'Tài liệu khẳng định: “Hệ thống VeriCite áp dụng kiểm chứng tất định qua ba lớp độc lập '
        'nhằm loại bỏ ảo giác trích dẫn trong bài viết học thuật của sinh viên đại học.”'
    )
    res = _post_check(client, auth, text=text, source_text=SOURCE_DOC)
    assert res.status_code == 202, res.text
    report = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()

    assert report["summary"] == {"total": 1, "verified": 1, "unverified": 0, "conflicted": 0}
    item = report["items"][0]
    assert item["item_type"] == "quote"
    assert item["verification_layer"] == 2
    assert item["label"] == "verified"
    assert item["reason_code"] == "L2-KHOP-NGUYEN-VAN"
    assert item["similarity_score"] == 100.0
    assert report["text"][item["char_start"]:item["char_end"]] == item["raw_text"]
    assert item["verification_detail"]["page_number"] == 2
    assert item["verification_detail"]["paragraph_index"] == 1


def test_tc19_near_match_depends_on_risk_mode_90_vs_95(client, login, tmp_path, monkeypatch):
    """TC19 (QĐ6, QĐ7): câu trích khớp ~92% -> Đã xác minh ở normal (90%), Mâu thuẫn ở strict_academic (95%)."""
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    # Đổi 'bốn' -> 'năm' và bỏ 'tuần tự' tạo độ tương đồng nằm giữa 90% và 95%
    near_quote = (
        '"Quy trình phát triển phần mềm RUP chia vòng đời thành năm pha: '
        'Khởi tạo, Xây dựng chi tiết, Cài đặt và Chuyển giao."'
    )
    text = f"Sinh viên trích lại như sau: {near_quote}"

    # 1. Chế độ Thông thường (ngưỡng 90%) -> L2-KHOP-GAN-DUNG (verified) kèm diff_tokens
    res_normal = _post_check(client, auth, text=text, source_text=SOURCE_DOC, risk_mode="normal")
    assert res_normal.status_code == 202, res_normal.text
    rep_normal = client.get(f"/api/v1/checks/{res_normal.json()['id']}", headers=auth).json()
    item_n = rep_normal["items"][0]
    assert 90.0 <= item_n["similarity_score"] < 95.0, item_n
    assert item_n["label"] == "verified"
    assert item_n["reason_code"] == "L2-KHOP-GAN-DUNG"
    assert any(tok["op"] != "equal" for tok in item_n["verification_detail"]["diff_tokens"])

    # 2. Chế độ Học thuật nghiêm ngặt (ngưỡng 95%) -> L2-SAI-LECH-CAU-TRICH (conflicted)
    res_strict = _post_check(client, auth, text=text, source_text=SOURCE_DOC, risk_mode="strict_academic")
    assert res_strict.status_code == 202, res_strict.text
    rep_strict = client.get(f"/api/v1/checks/{res_strict.json()['id']}", headers=auth).json()
    item_s = rep_strict["items"][0]
    assert item_s["similarity_score"] == item_n["similarity_score"]
    assert item_s["label"] == "conflicted"
    assert item_s["reason_code"] == "L2-SAI-LECH-CAU-TRICH"
    assert item_s["verification_detail"]["threshold_applied"] == 95.0
    assert any(tok["op"] != "equal" for tok in item_s["verification_detail"]["diff_tokens"])


def test_partial_conflict_between_70_and_90(client, login, tmp_path, monkeypatch):
    """Câu trích bị sửa nhiều (70% <= score < 90%) -> conflicted + L2-SAI-LECH-CAU-TRICH."""
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    altered = (
        '"Kiểm thử đơn vị giúp phát hiện muộn mọi lỗi giao diện trong từng tệp độc lập '
        'sau khi triển khai toàn bộ hệ thống phần mềm."'
    )
    res = _post_check(client, auth, text=f"Nhận xét: {altered}", source_text=SOURCE_DOC)
    assert res.status_code == 202, res.text
    item = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()["items"][0]
    assert 70.0 <= item["similarity_score"] < 90.0, item
    assert item["label"] == "conflicted"
    assert item["reason_code"] == "L2-SAI-LECH-CAU-TRICH"


def test_quote_below_70_is_not_found_in_source(client, login, tmp_path, monkeypatch):
    """Câu trích hoàn toàn không có trong tài liệu nguồn (< 70%) -> conflicted + L2-KHONG-TIM-THAY-NGUON."""
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    unrelated = '"Mạng nơ-ron tích chập hai chiều giúp phân đoạn ảnh vệ tinh địa không gian đạt độ chính xác tuyệt đối."'
    res = _post_check(client, auth, text=f"Bài viết chèn: {unrelated}", source_text=SOURCE_DOC)
    assert res.status_code == 202, res.text
    item = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()["items"][0]
    assert item["similarity_score"] < 70.0
    assert item["label"] == "conflicted"
    assert item["reason_code"] == "L2-KHONG-TIM-THAY-NGUON"


def test_quote_without_source_gives_unreadable_source(client, login):
    """Có câu trích nhưng không cung cấp tài liệu nguồn -> unverified + L2-NGUON-KHONG-DOC-DUOC."""
    auth, _ = login()
    quote = '"Quy trình phát triển phần mềm RUP chia vòng đời thành bốn pha tuần tự."'
    res = _post_check(client, auth, text=f"Tác giả nêu: {quote}")
    assert res.status_code == 202, res.text
    report = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()
    item = report["items"][0]
    assert item["label"] == "unverified"
    assert item["reason_code"] == "L2-NGUON-KHONG-DOC-DUOC"
    assert item["similarity_score"] is None


def test_combined_layer1_and_layer2_in_document_order(client, login, tmp_path, monkeypatch):
    """Kết hợp Lớp 1 và Lớp 2 trong cùng văn bản: bám đúng vị trí và tổng summary khớp tổng items."""
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path))
    auth, _ = login()
    text = (
        'Trích dẫn đầu: "Kiểm thử đơn vị giúp phát hiện sớm các lỗi logic trong từng hàm riêng lẻ '
        'trước khi tích hợp toàn bộ hệ thống phần mềm."\n'
        "Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.\n"
        'Trích dẫn bịa nguồn: "Blockchain lượng tử thay thế hoàn toàn hệ quản trị cơ sở dữ liệu quan hệ truyền thống."'
    )
    res = _post_check(client, auth, text=text, source_text=SOURCE_DOC)
    assert res.status_code == 202, res.text
    report = client.get(f"/api/v1/checks/{res.json()['id']}", headers=auth).json()

    assert report["summary"] == {"total": 3, "verified": 2, "unverified": 0, "conflicted": 1}
    assert [i["verification_layer"] for i in report["items"]] == [2, 1, 2]
    assert [i["reason_code"] for i in report["items"]] == [
        "L2-KHOP-NGUYEN-VAN",
        "L1-KHOP-CSDL",
        "L2-KHONG-TIM-THAY-NGUON",
    ]
    for item in report["items"]:
        assert report["text"][item["char_start"]:item["char_end"]] == item["raw_text"]


def test_extract_quotes_skips_short_strings_and_excluded_ranges():
    """Unit test bóc tách câu trích: bỏ chuỗi ngắn, tránh trùng vùng trích dẫn Lớp 1."""
    text = 'Khái niệm "AI" rất phổ biến. "Attention is all you need in modern transformers." Còn "Câu trích hợp lệ đủ dài để kiểm chứng Lớp 2."'
    # Giả sử câu trích thứ nhất nằm trong vùng trích dẫn Lớp 1
    first_start = text.index('"Attention')
    first_end = first_start + len('"Attention is all you need in modern transformers."')
    quotes = layer2.extract_quotes(text, exclude_ranges=[(first_start, first_end)])
    assert len(quotes) == 1
    assert quotes[0].quote_text == "Câu trích hợp lệ đủ dài để kiểm chứng Lớp 2."
    assert text[quotes[0].char_start:quotes[0].char_end] == quotes[0].raw_text


def test_prose_with_quotes_is_not_an_ieee_citation(client, login):
    """Câu văn 'Theo khảo sát, "..."' không bị FakeLLM nhận là trích dẫn IEEE, nên Lớp 2 vẫn so khớp câu trích."""
    auth, _ = login()
    text = ('Theo khảo sát, "Mô hình ngôn ngữ lớn có thể tạo ra trích dẫn trông hợp lệ nhưng không tồn tại." '
            'Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.')
    text = text.replace(" Vaswani", "\nVaswani")
    source = "Mô hình ngôn ngữ lớn có thể tạo ra trích dẫn trông hợp lệ nhưng không tồn tại."
    check_id = client.post("/api/v1/checks", headers=auth, json={
        "title": "Câu văn", "text": text, "source_text": source, "llm_consent": True}).json()["id"]
    items = client.get(f"/api/v1/checks/{check_id}", headers=auth).json()["items"]
    assert [(i["item_type"], i["reason_code"]) for i in items] == [
        ("quote", "L2-KHOP-NGUYEN-VAN"), ("citation", "L1-KHOP-CSDL")]


def test_changed_number_is_conflicted_even_with_high_similarity():
    """TC19 câu B: sửa 18% thành 55% chỉ lệch 2 ký tự (~97%) nhưng phải là Mâu thuẫn với nguồn (QĐ6)."""
    import uuid

    from app.db.models import RiskModeEnum
    from app.pipeline.layer2 import Quote, SourceDocument, verify_quote

    body = "Có tới 55% trích dẫn do mô hình tạo ra không thể truy vết tới nguồn gốc."
    source = SourceDocument(uuid.uuid4(), "nguon.txt", "Có tới 18% trích dẫn do mô hình tạo ra không thể truy vết tới nguồn gốc.")
    v = verify_quote(Quote(f'"{body}"', body, 0, len(body) + 2), [source], RiskModeEnum.NORMAL)
    assert v.reason_code == "L2-SAI-LECH-CAU-TRICH" and v.label.value == "conflicted"
    assert {"op": "replace", "submitted": "55%", "source": "18%"} in v.verification_detail["diff_tokens"]
