"""add user ownership and RLS

Revision ID: 860c5e33e830
Revises: d76fe190055c
Create Date: 2026-12-31 13:09:37.272616

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '860c5e33e830'
down_revision: Union[str, Sequence[str], None] = 'd76fe190055c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add nullable ownership fields and enable owner policies."""
    op.add_column("documents", sa.Column("user_id", sa.UUID(), nullable=True))
    op.add_column("conversations", sa.Column("user_id", sa.UUID(), nullable=True))
    op.create_index("ix_documents_user_id", "documents", ["user_id"])
    op.create_index("ix_conversations_user_id", "conversations", ["user_id"])
    op.create_foreign_key(
        "fk_documents_user_id_auth_users",
        "documents",
        "users",
        ["user_id"],
        ["id"],
        source_schema="public",
        referent_schema="auth",
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_conversations_user_id_auth_users",
        "conversations",
        "users",
        ["user_id"],
        ["id"],
        source_schema="public",
        referent_schema="auth",
        ondelete="SET NULL",
    )

    op.execute("ALTER TABLE public.documents ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE public.conversations ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE public.messages ENABLE ROW LEVEL SECURITY")

    op.execute("""
        CREATE POLICY documents_select_own ON public.documents
        FOR SELECT TO authenticated
        USING (user_id = (SELECT auth.uid()))
    """)
    op.execute("""
        CREATE POLICY documents_insert_own ON public.documents
        FOR INSERT TO authenticated
        WITH CHECK (user_id = (SELECT auth.uid()))
    """)
    op.execute("""
        CREATE POLICY documents_update_own ON public.documents
        FOR UPDATE TO authenticated
        USING (user_id = (SELECT auth.uid()))
        WITH CHECK (user_id = (SELECT auth.uid()))
    """)
    op.execute("""
        CREATE POLICY documents_delete_own ON public.documents
        FOR DELETE TO authenticated
        USING (user_id = (SELECT auth.uid()))
    """)

    op.execute("""
        CREATE POLICY conversations_select_own ON public.conversations
        FOR SELECT TO authenticated
        USING (user_id = (SELECT auth.uid()))
    """)
    op.execute("""
        CREATE POLICY conversations_insert_own ON public.conversations
        FOR INSERT TO authenticated
        WITH CHECK (
            user_id = (SELECT auth.uid())
            AND (
                document_id IS NULL
                OR EXISTS (
                    SELECT 1 FROM public.documents
                    WHERE documents.id = conversations.document_id
                      AND documents.user_id = (SELECT auth.uid())
                )
            )
        )
    """)
    op.execute("""
        CREATE POLICY conversations_update_own ON public.conversations
        FOR UPDATE TO authenticated
        USING (user_id = (SELECT auth.uid()))
        WITH CHECK (
            user_id = (SELECT auth.uid())
            AND (
                document_id IS NULL
                OR EXISTS (
                    SELECT 1 FROM public.documents
                    WHERE documents.id = conversations.document_id
                      AND documents.user_id = (SELECT auth.uid())
                )
            )
        )
    """)
    op.execute("""
        CREATE POLICY conversations_delete_own ON public.conversations
        FOR DELETE TO authenticated
        USING (user_id = (SELECT auth.uid()))
    """)

    op.execute("""
        CREATE POLICY messages_select_own ON public.messages
        FOR SELECT TO authenticated
        USING (
            EXISTS (
                SELECT 1 FROM public.conversations
                WHERE conversations.id = messages.conversation_id
                  AND conversations.user_id = (SELECT auth.uid())
            )
        )
    """)
    op.execute("""
        CREATE POLICY messages_insert_own ON public.messages
        FOR INSERT TO authenticated
        WITH CHECK (
            EXISTS (
                SELECT 1 FROM public.conversations
                WHERE conversations.id = messages.conversation_id
                  AND conversations.user_id = (SELECT auth.uid())
            )
        )
    """)
    op.execute("""
        CREATE POLICY messages_update_own ON public.messages
        FOR UPDATE TO authenticated
        USING (
            EXISTS (
                SELECT 1 FROM public.conversations
                WHERE conversations.id = messages.conversation_id
                  AND conversations.user_id = (SELECT auth.uid())
            )
        )
        WITH CHECK (
            EXISTS (
                SELECT 1 FROM public.conversations
                WHERE conversations.id = messages.conversation_id
                  AND conversations.user_id = (SELECT auth.uid())
            )
        )
    """)
    op.execute("""
        CREATE POLICY messages_delete_own ON public.messages
        FOR DELETE TO authenticated
        USING (
            EXISTS (
                SELECT 1 FROM public.conversations
                WHERE conversations.id = messages.conversation_id
                  AND conversations.user_id = (SELECT auth.uid())
            )
        )
    """)
    op.execute("""
        GRANT SELECT, INSERT, UPDATE, DELETE
        ON TABLE public.documents, public.conversations, public.messages
        TO authenticated
    """)

    # Keep original lecture files private and enforce user-scoped paths for
    # any direct authenticated Storage access. The API uses a server secret
    # only after checking document ownership in PostgreSQL.
    op.execute("""
        INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
        VALUES ('lecture-documents', 'lecture-documents', false, 10485760, ARRAY['application/pdf'])
        ON CONFLICT (id) DO UPDATE SET
            name = EXCLUDED.name,
            public = false,
            file_size_limit = 10485760,
            allowed_mime_types = ARRAY['application/pdf']
    """)
    op.execute("""
        CREATE POLICY lecture_documents_insert_own ON storage.objects
        FOR INSERT TO authenticated
        WITH CHECK (
            bucket_id = 'lecture-documents'
            AND (storage.foldername(name))[1] = (SELECT auth.uid()::text)
        )
    """)
    op.execute("""
        CREATE POLICY lecture_documents_select_own ON storage.objects
        FOR SELECT TO authenticated
        USING (
            bucket_id = 'lecture-documents'
            AND (storage.foldername(name))[1] = (SELECT auth.uid()::text)
        )
    """)
    op.execute("""
        CREATE POLICY lecture_documents_delete_own ON storage.objects
        FOR DELETE TO authenticated
        USING (
            bucket_id = 'lecture-documents'
            AND (storage.foldername(name))[1] = (SELECT auth.uid()::text)
        )
    """)


def downgrade() -> None:
    """Remove ownership policies and columns."""
    for policy in (
        "lecture_documents_delete_own",
        "lecture_documents_select_own",
        "lecture_documents_insert_own",
    ):
        op.execute(f"DROP POLICY IF EXISTS {policy} ON storage.objects")

    op.execute("""
        REVOKE SELECT, INSERT, UPDATE, DELETE
        ON TABLE public.documents, public.conversations, public.messages
        FROM authenticated
    """)

    # Keep the bucket and its objects on downgrade so rollback never deletes
    # uploaded user files.
    for table, policy in (
        ("messages", "messages_delete_own"),
        ("messages", "messages_update_own"),
        ("messages", "messages_insert_own"),
        ("messages", "messages_select_own"),
        ("conversations", "conversations_delete_own"),
        ("conversations", "conversations_update_own"),
        ("conversations", "conversations_insert_own"),
        ("conversations", "conversations_select_own"),
        ("documents", "documents_delete_own"),
        ("documents", "documents_update_own"),
        ("documents", "documents_insert_own"),
        ("documents", "documents_select_own"),
    ):
        op.execute(f"DROP POLICY IF EXISTS {policy} ON public.{table}")

    op.drop_constraint("fk_conversations_user_id_auth_users", "conversations", type_="foreignkey")
    op.drop_constraint("fk_documents_user_id_auth_users", "documents", type_="foreignkey")
    op.drop_index("ix_conversations_user_id", table_name="conversations")
    op.drop_index("ix_documents_user_id", table_name="documents")
    op.drop_column("conversations", "user_id")
    op.drop_column("documents", "user_id")
