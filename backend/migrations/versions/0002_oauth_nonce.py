from alembic import op
from backend.app.models import OAuthNonce

revision = "0002_oauth_nonce"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    OAuthNonce.__table__.create(bind=op.get_bind(), checkfirst=True)

def downgrade():
    OAuthNonce.__table__.drop(bind=op.get_bind(), checkfirst=True)
