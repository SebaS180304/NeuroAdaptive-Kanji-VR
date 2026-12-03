"""final_evaluations and final_eval_responses: the final evaluation (D-F6-377 (1))

Revision ID: 0025
Revises: 0024
Create Date: 2026-12-03

Same pattern as 0002-0024: the SQL lives in sql/0025_final_eval_up.sql and
sql/0025_final_eval_down.sql and runs as is.
"""

from pathlib import Path
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0025"
down_revision: Union[str, None] = "0024"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SQL_DIR = Path(__file__).resolve().parent / "sql"


def _run(name: str) -> None:
    sql = (_SQL_DIR / name).read_text(encoding="utf-8")
    op.get_bind().exec_driver_sql(sql, execution_options={"no_parameters": True})


def upgrade() -> None:
    _run("0025_final_eval_up.sql")


def downgrade() -> None:
    _run("0025_final_eval_down.sql")
