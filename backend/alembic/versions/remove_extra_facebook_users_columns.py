"""remove_extra_facebook_users_columns

Revision ID: c3d4e5f6a7b8
Revises: b2c3d4e5f6a7
Create Date: 2025-12-19 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3d4e5f6a7b8'
down_revision: Union[str, Sequence[str], None] = 'b2c3d4e5f6a7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema - Remove extra columns from facebook_users table."""
    
    # Drop indexes first
    op.drop_index(op.f('ix_facebook_users_last_seen'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_unread_count'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_is_active'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_last_name'), table_name='facebook_users')
    op.drop_index(op.f('ix_facebook_users_first_name'), table_name='facebook_users')
    
    # Drop columns
    op.drop_column('facebook_users', 'last_seen')
    op.drop_column('facebook_users', 'unread_count')
    op.drop_column('facebook_users', 'is_active')
    op.drop_column('facebook_users', 'profile_picture_url')
    op.drop_column('facebook_users', 'last_name')
    op.drop_column('facebook_users', 'first_name')


def downgrade() -> None:
    """Downgrade schema - Add back the extra columns to facebook_users table."""
    
    # Add columns back
    op.add_column('facebook_users', sa.Column('first_name', sa.String(), nullable=True))
    op.add_column('facebook_users', sa.Column('last_name', sa.String(), nullable=True))
    op.add_column('facebook_users', sa.Column('profile_picture_url', sa.String(), nullable=True))
    op.add_column('facebook_users', sa.Column('is_active', sa.Boolean(), nullable=True, server_default='true'))
    op.add_column('facebook_users', sa.Column('unread_count', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('facebook_users', sa.Column('last_seen', sa.DateTime(), nullable=True))
    
    # Create indexes
    op.create_index(op.f('ix_facebook_users_first_name'), 'facebook_users', ['first_name'], unique=False)
    op.create_index(op.f('ix_facebook_users_last_name'), 'facebook_users', ['last_name'], unique=False)
    op.create_index(op.f('ix_facebook_users_is_active'), 'facebook_users', ['is_active'], unique=False)
    op.create_index(op.f('ix_facebook_users_unread_count'), 'facebook_users', ['unread_count'], unique=False)
    op.create_index(op.f('ix_facebook_users_last_seen'), 'facebook_users', ['last_seen'], unique=False)
