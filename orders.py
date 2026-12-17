"""CRUD de pedidos."""
from database import (ask_int, confirm, get_connection, header, menu, pause,
                      print_table)

STATUSES = ["pendente", "pago", "enviado", "entregue", "cancelado"]

LIST_QUERY = """
    SELECT o.id, c.name AS client, p.name AS product, o.quantity,
           ROUND(p.price * o.quantity, 2) AS total, o.status, o.created_at
    FROM orders o
    JOIN clients  c ON c.id = o.client_id
    JOIN products p ON p.id = o.product_id
    ORDER BY o.id
"""


def create_order():
    from clients import list_clients
    from products import list_products

    header("Novo pedido")
    list_clients()
    client_id = ask_int("\nID do cliente", min_value=1)
    with get_connection() as conn:
        if not conn.execute("SELECT 1 FROM clients WHERE id = ?", (client_id,)).fetchone():
            print("\n  Cliente não encontrado.")
            return
        print()
        list_products()
        product_id = ask_int("\nID do produto", min_value=1)
        product = conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if not product:
            print("\n  Produto não encontrado.")
            return
        quantity = ask_int("Quantidade", min_value=1)
        if quantity > product["stock"]:
            print(f"\n  Estoque insuficiente (disponível: {product['stock']}).")
            return
        cur = conn.execute(
            "INSERT INTO orders (client_id, product_id, quantity) VALUES (?, ?, ?)",
            (client_id, product_id, quantity),
        )
        conn.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?",
            (quantity, product_id),
        )
    print(f"\n  Pedido {cur.lastrowid} criado. Total: R$ {product['price'] * quantity:.2f}")


def list_orders():
    header("Pedidos")
    with get_connection() as conn:
        rows = conn.execute(LIST_QUERY).fetchall()
    print_table(
        ["ID", "Cliente", "Produto", "Qtd", "Total", "Status", "Data"],
        [
            (r["id"], r["client"], r["product"], r["quantity"],
             f"R$ {r['total']:.2f}", r["status"], r["created_at"])
            for r in rows
        ],
    )


def update_order_status():
    header("Atualizar status do pedido")
    list_orders()
    order_id = ask_int("\nID do pedido", min_value=1)
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
        if not row:
            print("\n  Pedido não encontrado.")
            return
        if row["status"] == "cancelado":
            print("\n  Pedido cancelado não pode ser alterado.")
            return
        print("\n  Status disponíveis:")
        for i, s in enumerate(STATUSES, 1):
            print(f"  [{i}] {s}")
        option = ask_int("Novo status", min_value=1)
        if option > len(STATUSES):
            print("\n  Opção inválida.")
            return
        new_status = STATUSES[option - 1]
        conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id)
        )
        if new_status == "cancelado":  # devolve ao estoque
            conn.execute(
                "UPDATE products SET stock = stock + ? WHERE id = ?",
                (row["quantity"], row["product_id"]),
            )
    print("\n  Status atualizado.")


def delete_order():
    header("Excluir pedido")
    list_orders()
    order_id = ask_int("\nID do pedido", min_value=1)
    if not confirm("Confirma a exclusão?"):
        print("\n  Operação cancelada.")
        return
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
        if not row:
            print("\n  Pedido não encontrado.")
            return
        if row["status"] != "cancelado":  # devolve ao estoque
            conn.execute(
                "UPDATE products SET stock = stock + ? WHERE id = ?",
                (row["quantity"], row["product_id"]),
            )
        conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    print("\n  Pedido excluído.")


def orders_menu():
    actions = {
        "1": create_order,
        "2": list_orders,
        "3": update_order_status,
        "4": delete_order,
    }
    while True:
        choice = menu(
            "PEDIDOS",
            [("1", "Criar pedido"), ("2", "Listar"), ("3", "Atualizar status"),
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
