"""add durable document jobs

Revision ID: bf2f4d98c31a
Revises: 860c5e33e830
Create Date: 2026-12-31 13:27:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "bf2f4d98c31a"
down_revision: Union[str, Sequence[str], None] = "860c5e33e830"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "document_jobs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("document_id", sa.UUID(), nullable=False),
        sa.Column("job_type", sa.String(length=20), nullable=False),
        sa.Column(
            "status",
            sa.String(length=20),
            server_default="pending",
            nullable=False,
        ),
        sa.Column(
            "attempt_count",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
        sa.Column(
            "max_attempts",
            sa.Integer(),
            server_default="3",
            nullable=False,
        ),
        sa.Column(
            "available_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("locked_by", sa.String(length=128), nullable=True),
        sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "job_type IN ('ingestion', 'deletion')",
            name="ck_document_jobs_job_type",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'processing', 'completed', 'failed')",
            name="ck_document_jobs_status",
        ),
        sa.CheckConstraint(
            "attempt_count >= 0 AND max_attempts > 0 AND attempt_count <= max_attempts",
            name="ck_document_jobs_attempts",
        ),
        sa.CheckConstraint(
            "(status = 'processing' AND locked_by IS NOT NULL AND locked_until IS NOT NULL) "
            "OR (status <> 'processing' AND locked_by IS NULL AND locked_until IS NULL)",
            name="ck_document_jobs_lease_matches_status",
        ),
        sa.ForeignKeyConstraint(
            ["document_id"],
            ["documents.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_document_jobs_available",
        "document_jobs",
        ["available_at", "created_at"],
        postgresql_where=sa.text("status = 'pending'"),
    )
    op.create_index(
        "ix_document_jobs_expired_lease",
        "document_jobs",
        ["locked_until"],
        postgresql_where=sa.text("status = 'processing'"),
    )
    op.create_index(
        "ix_document_jobs_document_id",
        "document_jobs",
        ["document_id"],
    )
    op.create_index(
        "uq_document_jobs_active_operation",
        "document_jobs",
        ["document_id", "job_type"],
        unique=True,
        postgresql_where=sa.text("status IN ('pending', 'processing')"),
    )

    # Queue rows are internal backend data. User-facing access continues to go
    # through the authenticated document API and its existing ownership checks.
    op.execute("ALTER TABLE public.document_jobs ENABLE ROW LEVEL SECURITY")
    op.execute("REVOKE ALL ON TABLE public.document_jobs FROM anon, authenticated")
    op.execute("GRANT ALL ON TABLE public.document_jobs TO service_role")


def downgrade() -> None:
    op.execute("REVOKE ALL ON TABLE public.document_jobs FROM anon, authenticated")
    op.drop_index("uq_document_jobs_active_operation", table_name="document_jobs")
    op.drop_index("ix_document_jobs_document_id", table_name="document_jobs")
    op.drop_index("ix_document_jobs_expired_lease", table_name="document_jobs")
    op.drop_index("ix_document_jobs_available", table_name="document_jobs")
    op.drop_table("document_jobs")
