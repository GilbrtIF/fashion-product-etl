import psycopg
from .errors import checked
from .transform import FIELDS


@checked
def load_to_postgres(df, dsn):
    if df.empty or not dsn:
        raise ValueError("Data atau koneksi kosong")
    with psycopg.connect(dsn, connect_timeout=10) as conn, conn.cursor() as cur:
        cur.execute("""CREATE TABLE IF NOT EXISTS fashion_products (
            title text NOT NULL, price numeric(16,2) NOT NULL CHECK(price > 0),
            rating double precision NOT NULL CHECK(rating BETWEEN 0 AND 5),
            colors integer NOT NULL CHECK(colors > 0), size text NOT NULL,
            gender text NOT NULL, extracted_at timestamptz NOT NULL)""")
        cur.execute("TRUNCATE TABLE fashion_products")
        cur.executemany("""INSERT INTO fashion_products
            (title, price, rating, colors, size, gender, extracted_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            df[FIELDS + ["timestamp"]].itertuples(index=False, name=None))
        cur.execute("SELECT count(*) FROM fashion_products")
        if cur.fetchone()[0] != len(df):
            raise ValueError("Jumlah baris PostgreSQL berbeda")
