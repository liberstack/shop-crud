"""Ponto de entrada: menu principal do CRUD (terminal) e geração de relatórios."""
import csv
import os

from clients import clients_menu
from database import BASE_DIR, DB_NAME, get_connection, header, init_db, menu, pause
from orders import LIST_QUERY, orders_menu
from products import products_menu

OUTPUT_DIR = os.path.join(BASE_DIR, "output")

REPORTS = {
    "clients.csv": (
        ["id", "nome", "email", "telefone"],
        "SELECT id, name, email, phone FROM clients ORDER BY id",
    ),
    "products.csv": (
        ["id", "nome", "preco", "estoque"],
        "SELECT id, name, price, stock FROM products ORDER BY id",
    ),
    "orders.csv": (
        ["id", "cliente", "produto", "quantidade", "total", "status", "data"],
        LIST_QUERY,
    ),
}


def generate_reports():
    """Gera (ou sobrescreve) os CSVs em output/ com os dados atuais."""
    header("Gerar relatórios")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with get_connection() as conn:
        for filename, (headers, query) in REPORTS.items():
            rows = conn.execute(query).fetchall()
            path = os.path.join(OUTPUT_DIR, filename)
            # utf-8-sig e ";" para o Excel abrir corretamente
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(headers)
                writer.writerows([tuple(r) for r in rows])
            print(f"  output/{filename}  ({len(rows)} registro(s))")
    print("\n  Relatórios atualizados com sucesso.")


def main():
    init_db()
    while True:
        choice = menu(
            f"SHOP - CRUD  ({DB_NAME})",
            [
                ("1", "Clientes"),
                ("2", "Produtos"),
                ("3", "Pedidos"),
                ("4", "Gerar relatórios (CSV em output/)"),
                ("0", "Sair"),
            ],
        )
        if choice == "1":
            clients_menu()
        elif choice == "2":
            products_menu()
        elif choice == "3":
            orders_menu()
        elif choice == "4":
            print()
            generate_reports()
            pause()
        elif choice == "0":
            print("\nAté logo!")
            break
        else:
            print("\n  Opção inválida.")
            pause()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nEncerrado.")
