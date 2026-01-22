from installer_gen.db.database import init_db
from installer_gen.cli import app

if __name__ == "__main__":
    init_db()
    app()
