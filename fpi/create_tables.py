from fpi.database import engine, Base

import fpi.models as models

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("Database Tables Created Successfully!")
