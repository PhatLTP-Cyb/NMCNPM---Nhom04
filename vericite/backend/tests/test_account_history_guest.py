"""Đăng ký và kích hoạt (TC01, TC02, TC04), lịch sử (TC25, TC26), dùng thử (TC08, TC09), giới hạn QĐ2 (TC10)."""
import logging
import os
import re
from datetime import timedelta
from pathlib import Path

from sqlalchemy import select, update

from app.core.security import now
from app.db.models import EmailTokens, UploadedFiles, Users, UserStatusEnum
from app.db.session import SessionLocal

PASSWORD = "mua-thu-ha-noi-2026"
SAMPLE = """Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.
Devlin, J., Chang, M. (2018). BERT: Pre-training of deep bidirectional transformers for language understanding. Proceedings of NAACL-HLT.
Nguyen, V. A. (2023). Mot bai bao khong ton tai. Tap chi Gia Dinh."""


def new_email():
    return f"sv-{os.urandom(5).hex()}@example.com"


def register(client, caplog, email, password=PASSWORD):
    caplog.clear()
    with caplog.at_level(logging.WARNING, logger="app.api.v1.auth"):
        res = client.post("/api/v1/auth/register", json={"full_name": "Nguyễn Văn A", "email": email, "password": password})
    links = re.findall(r"token=([\w-]+)", caplog.text)
    return res, links[-1] if links else None


def test_register_activate_login_logout(client, caplog):  # TC01
    email = new_email()
    res, token = register(client, caplog, email)
    assert res.status_code == 201 and token
    with SessionLocal() as db:
        user = db.scalar(select(Users).where(Users.email == email))
        assert (user.status, user.role.value) == (UserStatusEnum.UNVERIFIED, "student")
        assert user.password_hash.startswith("$argon2id$")  # NFR-04

    login = {"email": email, "password": PASSWORD}
    assert client.post("/api/v1/auth/login", json=login).status_code == 403  # chưa kích hoạt
    assert client.post("/api/v1/auth/activate", json={"token": token}).status_code == 200
    assert client.post("/api/v1/auth/activate", json={"token": token}).status_code == 400  # dùng lại (TC04)

    access = client.post("/api/v1/auth/login", json=login).json()["access_token"]
    auth = {"Authorization": f"Bearer {access}"}
    assert client.get("/api/v1/users/me", headers=auth).json()["email"] == email
    assert client.post("/api/v1/auth/logout", headers=auth).status_code == 204
    assert client.get("/api/v1/users/me", headers=auth).status_code == 401


def test_password_rules_and_uniform_message(client, caplog):  # TC02
    for bad, reason in [("1234567", "ít nhất 8"), ("12345678", "phổ biến"), ("password", "phổ biến")]:
        res, _ = register(client, caplog, new_email(), bad)
        assert res.status_code == 422 and reason in res.json()["detail"]

    email = new_email()
    first, _ = register(client, caplog, email)
    again, token = register(client, caplog, email)
    assert again.status_code == first.status_code == 201
    assert again.json() == first.json()  # GĐ-07: không lộ email đã đăng ký
    assert token is None  # không tạo tài khoản hay liên kết mới
    with SessionLocal() as db:
        assert len(db.scalars(select(Users).where(Users.email == email)).all()) == 1


def test_activation_link_expires_and_resend_invalidates_old(client, caplog):  # TC04 (phần kích hoạt)
    email = new_email()
    _, old = register(client, caplog, email)
    caplog.clear()
    with caplog.at_level(logging.WARNING, logger="app.api.v1.auth"):
        res = client.post("/api/v1/auth/resend-activation", json={"email": email})
    new = re.findall(r"token=([\w-]+)", caplog.text)[-1]
    assert res.json() == client.post("/api/v1/auth/resend-activation", json={"email": new_email()}).json()
    assert client.post("/api/v1/auth/activate", json={"token": old}).status_code == 400

    with SessionLocal() as db:  # đẩy hạn về quá khứ thay vì chờ 24 giờ
        db.execute(update(EmailTokens).where(EmailTokens.used_at.is_(None))
                   .values(created_at=now() - timedelta(hours=25), expires_at=now() - timedelta(hours=1)))
        db.commit()
    assert client.post("/api/v1/auth/activate", json={"token": new}).status_code == 410


def submit(client, auth, **extra):
    return client.post("/api/v1/checks", headers=auth, json={"title": "Thử", "text": SAMPLE, "llm_consent": True} | extra)


def test_history_lists_only_own_checks(client, login):  # TC25
    auth_a, _ = login()
    auth_b, _ = login()
    id_a = submit(client, auth_a).json()["id"]
    id_b = submit(client, auth_b).json()["id"]

    listed = client.get("/api/v1/checks", headers=auth_a).json()
    assert [c["id"] for c in listed["items"]] == [id_a] and listed["total"] == 1
    assert listed["items"][0]["summary"]["total"] == 3

    assert client.delete(f"/api/v1/checks/{id_b}", headers=auth_a).status_code == 403
    assert client.get(f"/api/v1/checks/{id_b}", headers=auth_b).status_code == 200  # lượt của B còn nguyên
    assert client.get("/api/v1/checks").status_code == 401


def test_delete_check_removes_items_and_files_but_keeps_quota(client, login):  # TC26 (phần xóa)
    auth, _ = login()
    check_id = submit(client, auth, source_text="Mot doan tai lieu nguon de luu thanh tep.").json()["id"]
    with SessionLocal() as db:
        path = Path(db.scalar(select(UploadedFiles.storage_path).where(UploadedFiles.check_id == check_id)))
    assert path.is_file()
    used = client.get("/api/v1/users/me", headers=auth).json()["quota"]["used_today"]

    assert client.delete(f"/api/v1/checks/{check_id}", headers=auth).status_code == 204
    assert client.get(f"/api/v1/checks/{check_id}", headers=auth).status_code == 404
    assert not path.exists()
    assert client.get("/api/v1/checks", headers=auth).json()["total"] == 0
    assert client.get("/api/v1/users/me", headers=auth).json()["quota"]["used_today"] == used  # xóa không hoàn lượt


def test_guest_trial(client):  # TC08, TC09
    headers = {"X-Real-IP": f"10.0.{os.urandom(1)[0]}.{os.urandom(1)[0]}"}
    assert client.get("/api/v1/guest/quota", headers=headers).json()["remaining"] == 3

    res = client.post("/api/v1/guest/checks", headers=headers, json={"text": SAMPLE})
    assert res.status_code == 200, res.text
    body = res.json()
    assert [i["label"] for i in body["items"]] == ["verified", "conflicted", "unverified"]
    assert all(i["reason_code"].startswith("L1-") and i["reason_title"] for i in body["items"])
    assert body["remaining"] == 2

    six = "\n".join(f"Tac Gia, A. ({2000 + i}). Bai {i}. Tap chi." for i in range(6))
    rejected = client.post("/api/v1/guest/checks", headers=headers, json={"text": six})
    assert rejected.status_code == 422 and "6 trích dẫn" in rejected.json()["detail"]
    assert client.get("/api/v1/guest/quota", headers=headers).json()["remaining"] == 2  # không trừ lượt

    for _ in range(2):
        assert client.post("/api/v1/guest/checks", headers=headers, json={"text": SAMPLE}).status_code == 200
    fourth = client.post("/api/v1/guest/checks", headers=headers, json={"text": SAMPLE})
    assert fourth.status_code == 429 and "Đăng ký" in fourth.json()["detail"]


def test_input_limits_do_not_use_quota(client, login):  # TC10C, TC10D
    auth, _ = login()
    too_long = submit(client, auth, text="từ " * 10_001)
    assert too_long.status_code == 422 and "10.001 từ" in too_long.json()["detail"]

    many = "\n".join(f"[{i}] Tac Gia, A. ({2000 + i % 20}). Bai {i}. Tap chi." for i in range(1, 56))
    too_many = submit(client, auth, text=many)
    assert too_many.status_code == 422 and "55 trích dẫn" in too_many.json()["detail"]
    assert client.get("/api/v1/users/me", headers=auth).json()["quota"]["used_today"] == 0
