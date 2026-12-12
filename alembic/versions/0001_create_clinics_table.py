"""create clinics table

Revision ID: 0001
Revises:
Create Date: 2026-12-12

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE clinics (
            id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            name          VARCHAR(150) NOT NULL,
            cnpj          VARCHAR(18) NOT NULL UNIQUE,
            street        VARCHAR(150) NOT NULL,
            number        VARCHAR(10),
            complement    VARCHAR(100),
            neighborhood  VARCHAR(100),
            city          VARCHAR(100) NOT NULL,
            state         CHAR(2) NOT NULL,
            cep           VARCHAR(9),
            created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS clinics;")