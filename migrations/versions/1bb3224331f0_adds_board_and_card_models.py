
"""adds Board and Card models

Revision ID: 1bb3224331f0
Revises:
Create Date: 2026-12-08 11:47:50.366076
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1bb3224331f0'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    # Create Board table
    op.create_table(
        'board',
        sa.Column('board_id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('owner', sa.String(length=255), nullable=False)
    )

    # Create Card table
    op.create_table(
        'card',
        sa.Column('card_id', sa.Integer(), primary_key=True),
        sa.Column('message', sa.String(length=500), nullable=False),
        sa.Column('likes_count', sa.Integer(), nullable=True),
        sa.Column('board_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ['board_id'],
            ['board.board_id']
        )
    )


def downgrade():

    op.drop_table('card')
    op.drop_table('board')
