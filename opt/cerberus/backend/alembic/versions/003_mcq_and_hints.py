"""mcq and hints

Revision ID: 003_mcq_and_hints
Revises: 002
Create Date: 2026-02-10
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "003_mcq_and_hints"
down_revision: str | None = "002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


QUESTION_TYPE = sa.Enum("single", "multiple", "true_false", name="question_type_enum")
UNLOCK_MODE = sa.Enum("manual", "timed", "progressive", "attempt_based", "purchase", name="unlock_mode_enum")
DEDUCTION_TYPE = sa.Enum("points", "percentage", "time_penalty", name="deduction_type_enum")


def upgrade() -> None:
    bind = op.get_bind()
    QUESTION_TYPE.create(bind, checkfirst=True)
    UNLOCK_MODE.create(bind, checkfirst=True)
    DEDUCTION_TYPE.create(bind, checkfirst=True)

    op.create_table(
        "mcq_challenges",
        sa.Column("id", postgresql.UUID(as_uuid=True), sa.ForeignKey("challenges.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("allow_multiple_answers", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("shuffle_options", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("show_correct_after_submit", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("time_limit_seconds", sa.Integer(), nullable=True),
        sa.Column("points_per_question", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("penalty_per_wrong", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("partial_credit", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("passing_percentage", sa.Numeric(5, 2), nullable=False, server_default="70.00"),
    )

    op.create_table(
        "mcq_questions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("challenge_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("mcq_challenges.id", ondelete="CASCADE"), nullable=False),
        sa.Column("question_text", sa.Text(), nullable=False),
        sa.Column("question_type", QUESTION_TYPE, nullable=False, server_default="single"),
        sa.Column("explanation", sa.Text(), nullable=True),
        sa.Column("difficulty_weight", sa.Numeric(3, 2), nullable=False, server_default="1.00"),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("image_url", sa.String(255), nullable=True),
        sa.Column("code_snippet", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "mcq_options",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("question_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("mcq_questions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("option_text", sa.Text(), nullable=False),
        sa.Column("is_correct", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("explanation", sa.Text(), nullable=True),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
    )

    op.create_table(
        "mcq_attempts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("challenge_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("mcq_challenges.id"), nullable=False),
        sa.Column("question_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("mcq_questions.id"), nullable=False),
        sa.Column("selected_options", postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=False),
        sa.Column("is_correct", sa.Boolean(), nullable=True),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column("time_spent_seconds", sa.Integer(), nullable=True),
        sa.Column("ip_address", postgresql.INET(), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.UniqueConstraint("user_id", "question_id", "attempt_number", name="uq_mcq_attempts_user_question_attempt"),
    )

    op.create_table(
        "hint_config",
        sa.Column("challenge_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("challenges.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("unlock_mode", UNLOCK_MODE, nullable=False, server_default="manual"),
        sa.Column("auto_unlock_minutes", sa.Integer(), nullable=True),
        sa.Column("progressive_chain", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("deduction_type", DEDUCTION_TYPE, nullable=False, server_default="points"),
        sa.Column("deduction_value", sa.Numeric(10, 2), nullable=False, server_default="10.00"),
        sa.Column("max_hints_visible", sa.Integer(), nullable=True),
        sa.Column("cooldown_seconds", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "hints",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("challenge_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("challenges.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("content_type", sa.String(20), nullable=False, server_default="text"),
        sa.Column("attachment_url", sa.String(255), nullable=True),
        sa.Column("sequence_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("unlock_after_minutes", sa.Integer(), nullable=True),
        sa.Column("unlock_after_attempts", sa.Integer(), nullable=True),
        sa.Column("unlock_after_hint_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("hints.id"), nullable=True),
        sa.Column("custom_cost", sa.Numeric(10, 2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "user_hints",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("hint_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("hints.id"), nullable=False),
        sa.Column("challenge_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("challenges.id"), nullable=False),
        sa.Column("unlocked_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("points_deducted", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("time_into_challenge", sa.Interval(), nullable=True),
        sa.Column("attempt_number_when_used", sa.Integer(), nullable=True),
        sa.UniqueConstraint("user_id", "hint_id", name="uq_user_hints_once"),
    )

    op.create_index("idx_mcq_attempts_user_challenge", "mcq_attempts", ["user_id", "challenge_id"])
    op.create_index("idx_hints_challenge", "hints", ["challenge_id", "sequence_order"])
    op.create_index("idx_user_hints_user", "user_hints", ["user_id", "challenge_id"])


def downgrade() -> None:
    op.drop_index("idx_user_hints_user", table_name="user_hints")
    op.drop_index("idx_hints_challenge", table_name="hints")
    op.drop_index("idx_mcq_attempts_user_challenge", table_name="mcq_attempts")
    op.drop_table("user_hints")
    op.drop_table("hints")
    op.drop_table("hint_config")
    op.drop_table("mcq_attempts")
    op.drop_table("mcq_options")
    op.drop_table("mcq_questions")
    op.drop_table("mcq_challenges")

    bind = op.get_bind()
    DEDUCTION_TYPE.drop(bind, checkfirst=True)
    UNLOCK_MODE.drop(bind, checkfirst=True)
    QUESTION_TYPE.drop(bind, checkfirst=True)
