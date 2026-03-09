import os
import pandas as pd
from dotenv import load_dotenv
from extract_and_save_data import connect_mongo, create_connect_db, create_connect_collection

load_dotenv()

DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")


def visualize_collection(col) -> None:
    """Imprime todos os documentos da coleção no console.

    Args:
        col: Objeto da coleção MongoDB.
    """
    for doc in col.find():
        print(doc)


def rename_column(col, col_name: str, new_name: str) -> None:
    """Renomeia um campo em todos os documentos da coleção.

    Args:
        col: Objeto da coleção MongoDB.
        col_name: Nome atual do campo.
        new_name: Novo nome do campo.
    """
    col.update_many({}, {"$rename": {col_name: new_name}})


def select_category(col, category: str) -> list:
    """Seleciona documentos de uma categoria específica.

    Args:
        col: Objeto da coleção MongoDB.
        category: Valor da categoria a ser filtrada no campo 'Categoria do Produto'.

    Returns:
        Lista de documentos que correspondem à categoria informada.
    """
    query = {"Categoria do Produto": category}
    return list(col.find(query))


def make_regex(col, regex: str) -> list:
    """Seleciona documentos cujo campo 'Data da Compra' corresponde a uma expressão regular.

    Args:
        col: Objeto da coleção MongoDB.
        regex: Expressão regular aplicada ao campo 'Data da Compra'.

    Returns:
        Lista de documentos que correspondem à expressão regular.
    """
    query = {"Data da Compra": {"$regex": regex}}
    return list(col.find(query))


def create_dataframe(lista: list) -> pd.DataFrame:
    """Cria um DataFrame pandas a partir de uma lista de documentos.

    Args:
        lista: Lista de documentos (dicionários).

    Returns:
        DataFrame com os dados da lista.
    """
    return pd.DataFrame(lista)


def format_date(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Converte uma coluna de datas do formato 'DD/MM/YYYY' para 'YYYY-MM-DD'.

    Args:
        df: DataFrame contendo a coluna de datas.
        col: Nome da coluna de datas a ser formatada.

    Returns:
        DataFrame com a coluna de datas formatada.
    """
    df[col] = pd.to_datetime(df[col], format="%d/%m/%Y")
    df[col] = df[col].dt.strftime('%Y-%m-%d')
    return df


def save_csv(df: pd.DataFrame, path: str) -> None:
    """Salva um DataFrame como arquivo CSV.

    Args:
        df: DataFrame a ser salvo.
        path: Caminho completo do arquivo CSV de destino.
    """
    df.to_csv(path, index=False)


if __name__ == "__main__":
    uri = os.getenv("MONGO_URI")
    db_name = os.getenv("MONGO_DB_NAME")
    collection_name = os.getenv("MONGO_COLLECTION")

    client = connect_mongo(uri)
    db = create_connect_db(client, db_name)
    col = create_connect_collection(db, collection_name)

    rename_column(col, "lat", "Latitude")
    rename_column(col, "lon", "Longitude")

    lista_livros = select_category(col, "livros")
    df_livros = create_dataframe(lista_livros)
    df_livros = format_date(df_livros, "Data da Compra")
    save_csv(df_livros, os.path.join(DATA_DIR, "tb_livros.csv"))

    lista_produtos = make_regex(col, "202[1-9]$")
    df_produtos = create_dataframe(lista_produtos)
    df_produtos = format_date(df_produtos, "Data da Compra")
    save_csv(df_produtos, os.path.join(DATA_DIR, "tb_2021_em_diante.csv"))

    client.close()
    print("Transformação concluída e arquivos CSV salvos.")
