"""privacy and gdpr controls

Revision ID: 004_privacy_gdpr
Revises: 003_mcq_and_hints
Create Date: 2026-02-10
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "004_privacy_gdpr"
down_revision: str | None = "003_mcq_and_hints"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


PRIVACY_MODE = sa.Enum("full", "anonymous", "stealth", "delayed", name="privacy_mode_enum")
EXPORT_STATUS = sa.Enum("pending", "processing", "ready", "expired", name="export_status_enum")
DELETION_STATUS = sa.Enum("pending", "verified", "completed", "cancelled", name="deletion_status_enum")


def upgrade() -> None:
    bind = op.get_bind()
    PRIVACY_MODE.create(bind, checkfirst=True)
    EXPORT_STATUS.create(bind, checkfirst=True)
    DELETION_STATUS.create(bind, checkfirst=True)

    op.create_table(
        "platform_settings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("privacy_mode", PRIVACY_MODE, nullable=False, server_default="full"),
        sa.Column("delayed_minutes", sa.Integer(), nullable=False, server_default="15"),
        sa.Column("reveal_time", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "user_data_exports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", EXPORT_STATUS, nullable=False, server_default="pending"),
        sa.Column("file_path", sa.String(255), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "deletion_requests",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", DELETION_STATUS, nullable=False, server_default="pending"),
        sa.Column("grace_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("verification_hash", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_index("idx_exports_user_status", "user_data_exports", ["user_id", "status"])
    op.create_index("idx_deletion_user_status", "deletion_requests", ["user_id", "status"])


def downgrade() -> None:
    op.drop_index("idx_deletion_user_status", table_name="deletion_requests")
    op.drop_index("idx_exports_user_status", table_name="user_data_exports")
    op.drop_table("deletion_requests")
    op.drop_table("user_data_exports")
    op.drop_table("platform_settings")

    bind = op.get_bind()
    DELETION_STATUS.drop(bind, checkfirst=True)
    EXPORT_STATUS.drop(bind, checkfirst=True)
    PRIVACY_MODE.drop(bind, checkfirst=True)
