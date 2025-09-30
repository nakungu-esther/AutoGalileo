# init_db.py
from backend.database import Base, engine
from backend import models

print("Creating tables in Neon...")
Base.metadata.create_all(bind=engine)
print("✅ Tables created!")
