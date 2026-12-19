"""Schema 16 bảng của PA03 + sequence cho mã lượt."""
from pathlib import Path

from alembic import op

revision = "0001"
down_revision = None


def upgrade():
    sql = (Path(__file__).parent.parent / "schema_v1.sql").read_text(encoding="utf-8")
    # cursor thô, không tham số: chạy được nhiều câu lệnh và không hiểu nhầm ký tự %
    op.get_bind().connection.cursor().execute(sql)
    op.execute("CREATE SEQUENCE check_code_seq")


def downgrade():
    raise NotImplementedError("Migration đầu không hỗ trợ hạ cấp")
