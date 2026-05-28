

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-e9d95e9733ab42ef906da7001cb39bbe-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzk3OTA5MDEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU2M2NkLWU3MDEtNzdiMi1hNTExLTI1MGI3OGFkYzM5OSJdfSwicnciOnsibnMiOlsiMDE5ZTYzY2QtZTcwMS03N2IyLWE1MTEtMjUwYjc4YWRjMzk5Il19fSwicmlkIjoiZWQzOWUzZjctYmExMC00YjNhLWE5MzEtZjBhNmRlZmI4NGVmIn0.qV59zsPxXhxz_cdzC-vqNG5BPgpDm4PiONwj_8hhRBRN1loWFweesCUTOpbAuwywGGuafCB3plGCMN1qU82yDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

