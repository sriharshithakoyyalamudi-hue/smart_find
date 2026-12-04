from app import app
from models import db
from sqlalchemy import inspect

# Check database tables
with app.app_context():

    inspector = inspect(db.engine)

    tables = inspector.get_table_names()

    print("\n===== SMART FIND DATABASE =====")

    for table in tables:
        print("Table created:", table)

    print("\nTotal tables:", len(tables))

    if len(tables) == 4:
        print("Database created successfully!")

    else:
        print("Please check database models.")

    print("===============================")