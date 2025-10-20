"""add_agent_knowledge_relationship

Revision ID: add_agent_knowledge
Revises: 4f548ce6c30a
Create Date: 2025-10-19 23:23:00

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_agent_knowledge'
down_revision = '4f548ce6c30a'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create association table for many-to-many relationship
    op.create_table(
        'agent_knowledge',
        sa.Column('agent_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('knowledge_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['knowledge_id'], ['knowledge.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('agent_id', 'knowledge_id')
    )
    
    # Create indexes for better query performance
    op.create_index('ix_agent_knowledge_agent_id', 'agent_knowledge', ['agent_id'])
    op.create_index('ix_agent_knowledge_knowledge_id', 'agent_knowledge', ['knowledge_id'])


def downgrade() -> None:
    op.drop_index('ix_agent_knowledge_knowledge_id', table_name='agent_knowledge')
    op.drop_index('ix_agent_knowledge_agent_id', table_name='agent_knowledge')
    op.drop_table('agent_knowledge')

