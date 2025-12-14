"""Change upload_time from Date to DateTime

Revision ID: f804919f1823
Revises: 
Create Date: 2025-12-13 17:01:40.254048

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f804919f1823'
down_revision: Union[str, None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Change upload_time column from Date to DateTime
    op.alter_column('files', 'upload_time',
                    existing_type=sa.Date(),
                    type_=sa.DateTime(),
                    existing_nullable=False)


def downgrade() -> None:
    # Revert upload_time column from DateTime to Date
    op.alter_column('files', 'upload_time',
                    existing_type=sa.DateTime(),
                    type_=sa.Date(),
                    existing_nullable=False)

