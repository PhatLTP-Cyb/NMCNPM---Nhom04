import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal

SAMPLE = """Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.
Devlin, J., Chang, M. (2018). BERT: Pre-training of deep bidirectional transformers for language understanding. Proceedings of NAACL-HLT.
Nguyen, V. A. (2023). Mot bai bao khong ton tai. Tap chi Gia Dinh."""


def submit(client, headers, **extra):
    return client.post("/api/v1/checks", headers=headers,
                       json={"title": "Thử", "text": SAMPLE, "llm_consent": True} | extra)


def test_walking_skeleton_gives_three_labels(client, login):
    auth, _ = login()
    created = submit(client, auth)
    assert created.status_code == 202, created.text
    check_id = created.json()["id"]

    status = client.get(f"/api/v1/checks/{check_id}/status", headers=auth).json()
    assert (status["status"], status["percent"]) == ("completed", 100)

    report = client.get(f"/api/v1/checks/{check_id}", headers=auth).json()
    assert [i["label"] for i in report["items"]] == ["verified", "conflicted", "unverified"]
    assert [i["reason_code"] for i in report["items"]] == ["L1-KHOP-CSDL", "L1-SAI-TRUONG", "L1-KHONG-TIM-THAY"]
    assert report["summary"] == {"total": 3, "verified": 1, "unverified": 1, "conflicted": 1}
    for item in report["items"]:
        assert report["text"][item["char_start"]:item["char_end"]] == item["raw_text"]
    assert client.get("/api/v1/users/me", headers=auth).json()["quota"]["used_today"] == 1


def test_consent_is_required(client, login):
    assert submit(client, login()[0], llm_consent=False).status_code == 400  # TC10E


def test_daily_quota(client, login):
    auth, _ = login("student")
    for _ in range(10):  # GĐ-06
        assert submit(client, auth).status_code == 202
    assert submit(client, auth).status_code == 429


def test_only_owner_sees_report(client, login):
    check_id = submit(client, login()[0]).json()["id"]
    assert client.get(f"/api/v1/checks/{check_id}", headers=login()[0]).status_code == 403
    assert client.get(f"/api/v1/checks/{check_id}").status_code == 401


def test_roles(client, login):
    assert client.get("/api/v1/admin/users", headers=login("student")[0]).status_code == 403
    assert client.get("/api/v1/admin/users", headers=login("admin")[0]).status_code == 501
    assert client.get("/api/v1/batches", headers=login("lecturer")[0]).status_code == 501


def test_lock_after_five_wrong_passwords(client, login):
    _, email = login()
    bad = {"email": email, "password": "sai"}
    # TC03: sai 4 lần chưa khóa, lần thứ 5 khóa ngay, trong lúc khóa mật khẩu đúng cũng bị từ chối
    assert [client.post("/api/v1/auth/login", json=bad).status_code for _ in range(5)] == [401] * 4 + [423]
    good = {"email": email, "password": "mat-khau-thu-123"}
    assert client.post("/api/v1/auth/login", json=good).status_code == 423


def test_logout_revokes_token(client, login):
    auth, _ = login()
    assert client.post("/api/v1/auth/logout", headers=auth).status_code == 204
    assert client.get("/api/v1/users/me", headers=auth).status_code == 401


def test_database_forbids_verified_in_layer_3(client, login):
    auth, _ = login()
    check_id = submit(client, auth).json()["id"]
    with SessionLocal() as db, pytest.raises(IntegrityError, match="qd5"):  # QĐ5
        db.execute(text("UPDATE check_items SET verification_layer = 3 WHERE check_id = :id AND label = 'verified'"),
                   {"id": check_id})
