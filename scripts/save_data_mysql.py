import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")


def connect_mysql(host: str, user: str, password: str, database: str = None):
    """Estabelece conexão com o banco de dados MySQL.

    Args:
        host: Endereço do servidor MySQL.
        user: Nome de usuário do MySQL.
        password: Senha do usuário MySQL.
        database: Nome do banco de dados (opcional).

    Returns:
        Objeto de conexão MySQL.
    """
    params = {"host": host, "user": user, "password": password}
    if database:
        params["database"] = database
    return mysql.connector.connect(**params)


def create_database(cursor, db_name: str) -> None:
    """Cria um banco de dados MySQL caso não exista.

    Args:
        cursor: Cursor MySQL ativo.
        db_name: Nome do banco de dados a ser criado.
    """
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name};")


def create_table_livros(cursor) -> None:
    """Cria a tabela tb_livros no banco de dados caso não exista.

    Args:
        cursor: Cursor MySQL ativo.
    """
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tb_livros (
            id INT AUTO_INCREMENT PRIMARY KEY,
            produto VARCHAR(255),
            categoria_produto VARCHAR(255),
            preco FLOAT,
            frete FLOAT,
            data_compra DATE,
            vendedor VARCHAR(255),
            local_compra VARCHAR(100),
            avaliacao_compra INT,
            tipo_pagamento VARCHAR(100),
            qtd_parcelas INT,
            latitude FLOAT,
            longitude FLOAT
        );
    """)


def create_table_produtos_2021(cursor) -> None:
    """Cria a tabela tb_produtos_2021_em_diante no banco de dados caso não exista.

    Args:
        cursor: Cursor MySQL ativo.
    """
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tb_produtos_2021_em_diante (
            id INT AUTO_INCREMENT PRIMARY KEY,
            produto VARCHAR(255),
            categoria_produto VARCHAR(255),
            preco FLOAT,
            frete FLOAT,
            data_compra DATE,
            vendedor VARCHAR(255),
            local_compra VARCHAR(100),
            avaliacao_compra INT,
            tipo_pagamento VARCHAR(100),
            qtd_parcelas INT,
            latitude FLOAT,
            longitude FLOAT
        );
    """)


def load_csv(filepath: str) -> pd.DataFrame:
    """Carrega um arquivo CSV em um DataFrame pandas.

    Args:
        filepath: Caminho do arquivo CSV.

    Returns:
        DataFrame com os dados do CSV.
    """
    return pd.read_csv(filepath)


def insert_dataframe(cursor, cnx, df: pd.DataFrame, table: str) -> int:
    """Insere os dados de um DataFrame em uma tabela MySQL.

    Args:
        cursor: Cursor MySQL ativo.
        cnx: Conexão MySQL ativa (para commit).
        df: DataFrame com os dados a serem inseridos.
        table: Nome da tabela de destino.

    Returns:
        Quantidade de registros inseridos.
    """
    sql = f"""
        INSERT INTO {table}
        (produto, categoria_produto, preco, frete, data_compra, vendedor,
         local_compra, avaliacao_compra, tipo_pagamento, qtd_parcelas, latitude, longitude)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    records = [tuple(row[1:]) for row in df.itertuples()]
    cursor.executemany(sql, records)
    cnx.commit()
    return cursor.rowcount


if __name__ == "__main__":
    host = os.getenv("MYSQL_HOST")
    user = os.getenv("MYSQL_USER")
    password = os.getenv("MYSQL_PASSWORD")
    db_name = os.getenv("MYSQL_DATABASE")

    # Cria o banco de dados
    cnx = connect_mysql(host, user, password)
    cursor = cnx.cursor(buffered=True)
    create_database(cursor, db_name)
    cursor.close()
    cnx.close()

    # Reconecta já com o banco selecionado
    cnx = connect_mysql(host, user, password, db_name)
    cursor = cnx.cursor(buffered=True)

    # Tabela livros
    create_table_livros(cursor)
    df_livros = load_csv(os.path.join(DATA_DIR, "tb_livros.csv"))
    count_livros = insert_dataframe(cursor, cnx, df_livros, "tb_livros")
    print(f"{count_livros} registros inseridos em 'tb_livros'.")

    # Tabela produtos 2021+
    create_table_produtos_2021(cursor)
    df_produtos = load_csv(os.path.join(DATA_DIR, "tb_2021_em_diante.csv"))
    count_produtos = insert_dataframe(cursor, cnx, df_produtos, "tb_produtos_2021_em_diante")
    print(f"{count_produtos} registros inseridos em 'tb_produtos_2021_em_diante'.")

    cursor.close()
    cnx.close()
    print("Carga no MySQL concluída.")
