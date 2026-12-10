"""
load_db.py
------------
Loads our final cleaned/analyzed data into a real Postgres database
(hosted on Supabase), and provides a reusable way to connect to it.
"""
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

connection_params = get_supabase_connection_params()

st.write("Host:", connection_params["host"])
st.write("Port:", connection_params["port"])
st.write("Database:", connection_params["database"])
st.write("User:", connection_params["user"])

engine = get_engine(connection_params)

def get_engine(connection_params):
    """Create a secure SQLAlchemy connection to Supabase."""

    db_url = URL.create(
        drivername="postgresql+psycopg2",
        username=connection_params["user"],
        password=connection_params["password"],
        host=connection_params["host"],
        port=int(connection_params["port"]),
        database=connection_params["database"],
    )

    engine = create_engine(
        db_url,
        connect_args={
            "sslmode": "require",
            "connect_timeout": 10,
        },
        pool_pre_ping=True,
    )

    return engine


def load_creators_into_db(csv_path, connection_params):
    df = pd.read_csv(csv_path)
    engine = get_engine(connection_params)

    df.to_sql("creators", engine, if_exists="replace", index=False)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM creators"))
        row_count = result.scalar()
        print(f"Loaded {row_count} rows into the 'creators' table on Supabase")

        result = conn.execute(text(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_name = 'creators'"
        ))
        print("\nColumns in the table:")
        for row in result:
            print(f"  {row[0]} ({row[1]})")

    engine.dispose()
