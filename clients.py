"""CRUD de clientes."""
import sqlite3

from database import (ask, ask_int, confirm, get_connection, header, menu,
                      pause, print_table)


def create_client():
    header("Novo cliente")
    name = ask("Nome")
    email = ask("E-mail")
    phone = ask("Telefone", required=False)
    try:
        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO clients (name, email, phone) VALUES (?, ?, ?)",
                (name, email, phone),
            )
        print(f"\n  Cliente cadastrado com ID {cur.lastrowid}.")
    except sqlite3.IntegrityError:
        print("\n  Já existe um cliente com esse e-mail.")


def list_clients():
    header("Clientes")
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, name, email, phone FROM clients ORDER BY id"
        ).fetchall()
    print_table(["ID", "Nome", "E-mail", "Telefone"], [tuple(r) for r in rows])


def update_client():
    header("Editar cliente")
    list_clients()
    client_id = ask_int("\nID do cliente", min_value=1)
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM clients WHERE id = ?", (client_id,)
        ).fetchone()
        if not row:
            print("\n  Cliente não encontrado.")
            return
        print("  (ENTER mantém o valor atual)")
        name = ask("Nome", default=row["name"])
        email = ask("E-mail", default=row["email"])
        phone = ask("Telefone", required=False, default=row["phone"] or "")
        try:
            conn.execute(
                "UPDATE clients SET name = ?, email = ?, phone = ? WHERE id = ?",
                (name, email, phone, client_id),
            )
            print("\n  Cliente atualizado.")
        except sqlite3.IntegrityError:
            print("\n  Já existe outro cliente com esse e-mail.")


def delete_client():
    header("Excluir cliente")
    list_clients()
    client_id = ask_int("\nID do cliente", min_value=1)
    if not confirm("Confirma a exclusão?"):
        print("\n  Operação cancelada.")
        return
    try:
        with get_connection() as conn:
            cur = conn.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        print("\n  Cliente excluído." if cur.rowcount else "\n  Cliente não encontrado.")
    except sqlite3.IntegrityError:
        print("\n  Não é possível excluir: o cliente possui pedidos.")


def clients_menu():
    actions = {
        "1": create_client,
        "2": list_clients,
        "3": update_client,
        "4": delete_client,
    }
    while True:
        choice = menu(
            "CLIENTES",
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
