"""Banco SQLite (shop.db) e funções auxiliares da interface de terminal."""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = "shop.db"
DB_PATH = os.path.join(BASE_DIR, DB_NAME)


# ---------------------------------------------------------------- banco
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Cria as tabelas caso ainda não existam."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS clients (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                name  TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT
            );

            CREATE TABLE IF NOT EXISTS products (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                name  TEXT NOT NULL,
                price REAL NOT NULL CHECK (price >= 0),
                stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0)
            );

            CREATE TABLE IF NOT EXISTS orders (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id  INTEGER NOT NULL REFERENCES clients(id),
                product_id INTEGER NOT NULL REFERENCES products(id),
                quantity   INTEGER NOT NULL CHECK (quantity > 0),
                status     TEXT NOT NULL DEFAULT 'pendente',
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            );
            """
        )


# ------------------------------------------------------ terminal (UI)
def clear():
    os.system("cls" if os.name == "nt" else "clear")


def header(title):
    print("=" * 50)
    print(f" {title}")
    print("=" * 50)


def pause():
    input("\nPressione ENTER para continuar...")


def ask(prompt, required=True, default=None):
    suffix = f" [{default}]" if default not in (None, "") else ""
    while True:
        value = input(f"{prompt}{suffix}: ").strip()
        if not value and default is not None:
            return str(default)
        if value or not required:
            return value
        print("  Campo obrigatório.")


def ask_int(prompt, min_value=None, default=None):
    while True:
        raw = ask(prompt, default=default)
        try:
            value = int(raw)
        except ValueError:
            print("  Digite um número inteiro.")
            continue
        if min_value is not None and value < min_value:
            print(f"  O valor mínimo é {min_value}.")
            continue
        return value


def ask_float(prompt, min_value=None, default=None):
    while True:
        raw = ask(prompt, default=default).replace(",", ".")
        try:
            value = float(raw)
        except ValueError:
            print("  Digite um número válido.")
            continue
        if min_value is not None and value < min_value:
            print(f"  O valor mínimo é {min_value}.")
            continue
        return value


def confirm(prompt):
    return input(f"{prompt} (s/N): ").strip().lower() in ("s", "sim", "y", "yes")


def print_table(headers, rows):
    if not rows:
        print("  Nenhum registro encontrado.")
        return
    rows = [[str(c) if c is not None else "" for c in r] for r in rows]
    widths = [
        max(len(h), *(len(r[i]) for r in rows)) for i, h in enumerate(headers)
    ]
    print(" | ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print("-+-".join("-" * w for w in widths))
    for r in rows:
        print(" | ".join(c.ljust(w) for c, w in zip(r, widths)))
    print(f"\n  Total: {len(rows)} registro(s)")


def menu(title, options):
    """Mostra um menu e retorna a opção escolhida (string)."""
    clear()
    header(title)
    for key, label in options:
        print(f"  [{key}] {label}")
    print("-" * 50)
    return input("Escolha uma opção: ").strip()
