"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-03-07
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "sessions",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("scenario", sa.String(length=80), nullable=False),
        sa.Column("custom_context", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_sessions_user_id", "sessions", ["user_id"])

    op.create_table(
        "turns",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("session_id", sa.String(length=36), sa.ForeignKey("sessions.id", ondelete="CASCADE")),
        sa.Column("user_text", sa.Text(), nullable=False),
        sa.Column("coach_reply", sa.Text(), nullable=False),
        sa.Column("top_fix", sa.Text(), nullable=False),
        sa.Column("better_version", sa.Text(), nullable=False),
        sa.Column("score_clarity", sa.Integer(), nullable=False),
        sa.Column("score_structure", sa.Integer(), nullable=False),
        sa.Column("score_brevity", sa.Integer(), nullable=False),
        sa.Column("score_confidence", sa.Integer(), nullable=False),
        sa.Column("fillers", sa.JSON(), nullable=True),
        sa.Column("patterns", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_turns_session_id", "turns", ["session_id"])

    op.create_table(
        "pattern_stats",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("tag", sa.String(length=64), nullable=False),
        sa.Column("count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("first_seen_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "tag", name="uq_user_pattern_tag"),
    )
    op.create_index("ix_pattern_stats_user_id", "pattern_stats", ["user_id"])
    op.create_index("ix_pattern_stats_tag", "pattern_stats", ["tag"])

    op.create_table(
        "drills",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("pattern_tag", sa.String(length=64), nullable=False),
        sa.Column("prompt_text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_drills_user_id", "drills", ["user_id"])


def downgrade() -> None:
    op.drop_table("drills")
    op.drop_table("pattern_stats")
    op.drop_table("turns")
    op.drop_table("sessions")
    op.drop_table("users")
