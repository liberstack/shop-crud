"""CRUD de produtos."""
import sqlite3

from database import (ask, ask_float, ask_int, confirm, get_connection, header,
                      menu, pause, print_table)


def create_product():
    header("Novo produto")
    name = ask("Nome")
    price = ask_float("Preço", min_value=0)
    stock = ask_int("Estoque", min_value=0, default=0)
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
            (name, price, stock),
        )
    print(f"\n  Produto cadastrado com ID {cur.lastrowid}.")


def list_products():
    header("Produtos")
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, name, price, stock FROM products ORDER BY id"
        ).fetchall()
    print_table(
        ["ID", "Nome", "Preço", "Estoque"],
        [(r["id"], r["name"], f"R$ {r['price']:.2f}", r["stock"]) for r in rows],
    )


def update_product():
    header("Editar produto")
    list_products()
    product_id = ask_int("\nID do produto", min_value=1)
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if not row:
            print("\n  Produto não encontrado.")
            return
        print("  (ENTER mantém o valor atual)")
        name = ask("Nome", default=row["name"])
        price = ask_float("Preço", min_value=0, default=row["price"])
        stock = ask_int("Estoque", min_value=0, default=row["stock"])
        conn.execute(
            "UPDATE products SET name = ?, price = ?, stock = ? WHERE id = ?",
            (name, price, stock, product_id),
        )
    print("\n  Produto atualizado.")


def delete_product():
    header("Excluir produto")
    list_products()
    product_id = ask_int("\nID do produto", min_value=1)
    if not confirm("Confirma a exclusão?"):
        print("\n  Operação cancelada.")
        return
    try:
        with get_connection() as conn:
            cur = conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        print("\n  Produto excluído." if cur.rowcount else "\n  Produto não encontrado.")
    except sqlite3.IntegrityError:
        print("\n  Não é possível excluir: o produto está em pedidos.")


def products_menu():
    actions = {
        "1": create_product,
        "2": list_products,
        "3": update_product,
        "4": delete_product,
    }
    while True:
        choice = menu(
            "PRODUTOS",
            [("1", "Cadastrar"), ("2", "Listar"), ("3", "Editar"),
             ("4", "Excluir"), ("0", "Voltar")],
        )
        if choice == "0":
            return
        action = actions.get(choice)
        if action:
            print()
            action()
        else:
            print("\n  Opção inválida.")
        pause()
