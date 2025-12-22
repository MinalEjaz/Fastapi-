"""update_facebook_users_table

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2025-12-19 12:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import text


# revision identifiers, used by Alembic.
revision: str = 'b2c3d4e5f6a7'
down_revision: Union[str, Sequence[str], None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema - Add new fields to facebook_users table."""
    
    # Add new columns to facebook_users table
    op.add_column('facebook_users', sa.Column('first_name', sa.String(), nullable=True))
    op.add_column('facebook_users', sa.Column('last_name', sa.String(), nullable=True))
    op.add_column('facebook_users', sa.Column('profile_picture_url', sa.String(), nullable=True))
    op.add_column('facebook_users', sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('facebook_users', sa.Column('unread_count', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('facebook_users', sa.Column('last_seen', sa.DateTime(), nullable=True))
    op.add_column('facebook_users', sa.Column('created_at', sa.DateTime(), nullable=True))
    op.add_column('facebook_users', sa.Column('updated_at', sa.DateTime(), nullable=True))
    
    # Set default values for existing rows
    # Set created_at and updated_at to current timestamp for existing rows
    op.execute(text("""
        UPDATE facebook_users 
        SET created_at = CURRENT_TIMESTAMP, 
            updated_at = CURRENT_TIMESTAMP,
            is_active = true,
            unread_count = 0
        WHERE created_at IS NULL
    """))
    
    # Make created_at and updated_at NOT NULL after setting defaults
    op.alter_column('facebook_users', 'created_at', nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'))
    op.alter_column('facebook_users', 'updated_at', nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'))
    op.alter_column('facebook_users', 'is_active', nullable=False, server_default='true')
    op.alter_column('facebook_users', 'unread_count', nullable=False, server_default='0')
    
    # Update username to be nullable (since model allows Optional)
    op.alter_column('facebook_users', 'username', nullable=True)
    
    # Update ai_enabled default to True (to match model)
    op.alter_column('facebook_users', 'ai_enabled', server_default='true')
    
    # Create indexes for new fields
    op.create_index(op.f('ix_facebook_users_first_name'), 'facebook_users', ['first_name'], unique=False)
    op.create_index(op.f('ix_facebook_users_last_name'), 'facebook_users', ['last_name'], unique=False)
    op.create_index(op.f('ix_facebook_users_is_active'), 'facebook_users', ['is_active'], unique=False)
    op.create_index(op.f('ix_facebook_users_unread_count'), 'facebook_users', ['unread_count'], unique=False)
    op.create_index(op.f('ix_facebook_users_last_seen'), 'facebook_users', ['last_seen'], unique=False)
    op.create_index(op.f('ix_facebook_users_created_at'), 'facebook_users', ['created_at'], unique=False)
    op.create_index(op.f('ix_facebook_users_updated_at'), 'facebook_users', ['updated_at'], unique=False)


def downgrade() -> None:
    """Downgrade schema - Remove new fields from facebook_users table."""
    
    # Drop indexes
    op.drop_index(op.f('ix_facebook_users_updated_at'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_created_at'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_last_seen'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_unread_count'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_is_active'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_last_name'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_first_name'), table_name='facebook_users')
    
    # Drop columns
    op.drop_column('facebook_users', 'updated_at')
    op.drop_column('facebook_users', 'created_at')
    op.drop_column('facebook_users', 'last_seen')
    op.drop_column('facebook_users', 'unread_count')
    op.drop_column('facebook_users', 'is_active')
    op.drop_column('facebook_users', 'profile_picture_url')
    op.drop_column('facebook_users', 'last_name')
    op.drop_column('facebook_users', 'first_name')
    
    # Revert username to NOT NULL
    op.alter_column('facebook_users', 'username', nullable=False)
    
    # Revert ai_enabled default
    op.alter_column('facebook_users', 'ai_enabled', server_default=None)
