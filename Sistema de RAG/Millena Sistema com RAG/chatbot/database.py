import json
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "ouvidoria.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS manifestacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            protocolo TEXT UNIQUE NOT NULL,
            tipo TEXT NOT NULL,
            texto_original TEXT NOT NULL,
            resumo TEXT,
            data_criacao TEXT NOT NULL,
            status TEXT DEFAULT 'Registrada',
            embedding TEXT
        )
        """
    )

    colunas = [row["name"] for row in conn.execute("PRAGMA table_info(manifestacoes)")]
    if "embedding" not in colunas:
        conn.execute("ALTER TABLE manifestacoes ADD COLUMN embedding TEXT")

    conn.commit()
    conn.close()


def salvar_manifestacao(
    protocolo: str, tipo: str, texto_original: str, resumo: str, embedding: list[float] | None = None
) -> None:
    """Persiste uma nova manifestação no banco de dados.

    O embedding (usado pela busca RAG) é salvo como texto JSON, já que o
    SQLite não tem um tipo nativo para vetores.
    """
    conn = get_connection()
    embedding_json = json.dumps(embedding) if embedding is not None else None
    conn.execute(
        """
        INSERT INTO manifestacoes (protocolo, tipo, texto_original, resumo, data_criacao, embedding)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            protocolo, tipo, texto_original, resumo,
            datetime.now().isoformat(timespec="seconds"), embedding_json,
        ),
    )
    conn.commit()
    conn.close()


def _parse_embedding(registro: dict) -> dict:
    if registro.get("embedding"):
        registro["embedding"] = json.loads(registro["embedding"])
    return registro


def buscar_por_protocolo(protocolo: str):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM manifestacoes WHERE protocolo = ?", (protocolo,)
    ).fetchone()
    conn.close()
    return _parse_embedding(dict(row)) if row else None


def listar_todas():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM manifestacoes ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [_parse_embedding(dict(r)) for r in rows]