"""create employees table

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-12

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: Union[str, Sequence[str], None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE employees (
            id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            clinic_id      BIGINT NOT NULL,
            name           VARCHAR(150) NOT NULL,
            email          VARCHAR(255) NOT NULL,
            phone          VARCHAR(20),
            document       VARCHAR(14),
            rg             VARCHAR(20),
            passport       VARCHAR(20),
            birth_date     DATE,
            street         VARCHAR(150),
            number         VARCHAR(10),
            complement     VARCHAR(100),
            neighborhood   VARCHAR(100),
            city           VARCHAR(100),
            state          CHAR(2),
            cep            VARCHAR(9),
            job_title      VARCHAR(100),
            department     VARCHAR(100),
            password_hash  TEXT NOT NULL,
            role           VARCHAR(20) NOT NULL
                           CHECK (role IN ('admin', 'collaborator')),
            is_active      BOOLEAN NOT NULL DEFAULT true,
            created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
            CONSTRAINT fk_employees_clinic
                FOREIGN KEY (clinic_id) REFERENCES clinics(id),
            CONSTRAINT uq_employees_clinic_email
                UNIQUE (clinic_id, email)
        );
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS employees;")