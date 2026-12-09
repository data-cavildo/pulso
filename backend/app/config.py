cat << 'EOF' > backend/app/config.py
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    SUPABASE_URL: str = os.environ["SUPABASE_URL"]
    SUPABASE_SERVICE_ROLE_KEY: str = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    PEY_API_KEY: str = os.environ.get("PEY_API_KEY", "")
    PEY_WEBHOOK_SECRET: str = os.environ["PEY_WEBHOOK_SECRET"]


settings = Settings()
EOF
