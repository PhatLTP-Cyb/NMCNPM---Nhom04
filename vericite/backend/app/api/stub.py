from fastapi import APIRouter, Depends, HTTPException


def stub(router: APIRouter, method: str, path: str, use_case: str, guard=None):
    """Đăng ký route chưa làm: đã có phân quyền, thân trả 501. Làm xong thì thay bằng hàm thật."""

    def not_implemented():
        raise HTTPException(501, f"Chưa cài đặt ({use_case})")

    router.add_api_route(
        path, not_implemented, methods=[method], summary=f"{use_case} (chưa cài đặt)",
        dependencies=[Depends(guard)] if guard else [], name=f"{method} {path}",
    )
