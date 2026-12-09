from alembic import op
import sqlalchemy as sa
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

def timestamps():
    return [sa.Column("id", sa.Integer(), primary_key=True), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False)]

def upgrade():
    op.create_table("categories", *timestamps(), sa.Column("name", sa.String(100), nullable=False, unique=True), sa.Column("description", sa.Text()))
    op.create_table("books", *timestamps(), sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False), sa.Column("title", sa.String(150), nullable=False), sa.Column("author", sa.String(100), nullable=False), sa.Column("isbn", sa.String(20), unique=True, nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False))
    op.create_index("ix_books_category_id", "books", ["category_id"])

def downgrade():
    op.drop_index("ix_books_category_id", table_name="books")
    op.drop_table("books")
    op.drop_table("categories")
