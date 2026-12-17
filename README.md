# shop-crud

CRUD completo de **clientes**, **produtos** e **pedidos** em Python puro com **SQLite**, usado por uma interface clássica de terminal. Inclui regras de negócio de estoque e geração de relatórios em CSV.

Sem dependências externas: só a biblioteca padrão do Python.

## Funcionalidades

- **Clientes:** cadastrar, listar, editar e excluir (e-mail único).
- **Produtos:** cadastrar, listar, editar e excluir (preço e estoque validados).
- **Pedidos:** criar, listar, atualizar status e excluir, ligando um cliente a um produto.
- **Relatórios:** gera `clients.csv`, `products.csv` e `orders.csv` em `output/` com os dados atuais.

## Regras de negócio

- Criar um pedido **baixa o estoque** do produto; não é possível pedir mais do que há em estoque.
- **Cancelar** ou **excluir** um pedido devolve a quantidade ao estoque.
- Um pedido cancelado não pode mais ser alterado.
- Cliente ou produto que já tem pedidos **não pode ser excluído** (integridade referencial).

## Como rodar

Requer Python 3.8 ou superior.

```bash
git clone https://github.com/<seu-usuario>/shop-crud.git
cd shop-crud
python main.py
```

O arquivo `shop.db` é criado automaticamente na primeira execução.

## Menu

```
==================================================
 SHOP - CRUD  (shop.db)
==================================================
  [1] Clientes
  [2] Produtos
  [3] Pedidos
  [4] Gerar relatórios (CSV em output/)
  [0] Sair
```

Exemplo da listagem de pedidos:

```
ID | Cliente    | Produto          | Qtd | Total     | Status   | Data
---+------------+------------------+-----+-----------+----------+--------------------
1  | Ana Souza  | Mouse sem fio    | 3   | R$ 149.70 | pendente | 2026-12-17 17:30:50
2  | Bruno Lima | Teclado mecânico | 1   | R$ 259.00 | pendente | 2026-12-17 17:30:50
```

## Estrutura

```
shop-crud/
├── README.md
├── .gitignore
├── main.py        # menu principal e geração de relatórios
├── database.py    # conexão, criação das tabelas e helpers do terminal
├── clients.py     # CRUD de clientes
├── products.py    # CRUD de produtos
├── orders.py      # CRUD de pedidos e regras de estoque
└── output/        # relatórios CSV gerados
    └── .gitkeep
```

## Banco de dados

```mermaid
erDiagram
    clients ||--o{ orders : faz
    products ||--o{ orders : "está em"
    clients {
        int id PK
        text name
        text email UK
        text phone
    }
    products {
        int id PK
        text name
        real price "CHECK >= 0"
        int stock "CHECK >= 0"
    }
    orders {
        int id PK
        int client_id FK
        int product_id FK
        int quantity "CHECK > 0"
        text status
        text created_at
    }
```

## O que o projeto demonstra

- Modelagem relacional com chaves estrangeiras, `UNIQUE`, `NOT NULL` e `CHECK`.
- Consultas SQL parametrizadas (`?`), que evitam SQL injection.
- Transações: o pedido e a baixa de estoque acontecem juntos, ou não acontecem.
- Validação de entrada e tratamento de erros sem derrubar o programa.
- Código organizado em módulos, um por entidade.
- Exportação de relatórios CSV compatíveis com o Excel (`;` como separador e UTF-8 com BOM).

## Relatórios

A opção **4** do menu sobrescreve os arquivos de `output/` com o estado atual do banco:

| Arquivo | Conteúdo |
|---|---|
| `clients.csv` | id, nome, email, telefone |
| `products.csv` | id, nome, preço, estoque |
| `orders.csv` | id, cliente, produto, quantidade, total, status, data |

Os CSVs e o `shop.db` não são versionados (ver `.gitignore`).
