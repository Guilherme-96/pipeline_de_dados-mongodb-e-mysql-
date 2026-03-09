import os
import requests
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


def connect_mongo(uri: str) -> MongoClient:
    """Estabelece conexão com o MongoDB.

    Args:
        uri: URI de conexão do MongoDB.

    Returns:
        Cliente MongoDB conectado.
    """
    client = MongoClient(uri)
    return client


def create_connect_db(client: MongoClient, db_name: str):
    """Cria ou conecta a um banco de dados MongoDB.

    Args:
        client: Cliente MongoDB conectado.
        db_name: Nome do banco de dados.

    Returns:
        Objeto do banco de dados.
    """
    db = client[db_name]
    return db


def create_connect_collection(db, col_name: str):
    """Cria ou conecta a uma coleção MongoDB.

    Args:
        db: Objeto do banco de dados MongoDB.
        col_name: Nome da coleção.

    Returns:
        Objeto da coleção.
    """
    collection = db[col_name]
    return collection


def extract_api_data(url: str) -> list:
    """Extrai dados de uma API REST.

    Args:
        url: URL da API.

    Returns:
        Lista de documentos retornados pela API em formato JSON.
    """
    response = requests.get(url)
    response.raise_for_status()
    return response.json()


def insert_data(col, data: list) -> int:
    """Insere múltiplos documentos em uma coleção MongoDB.

    Args:
        col: Objeto da coleção MongoDB.
        data: Lista de documentos a serem inseridos.

    Returns:
        Quantidade de documentos inseridos.
    """
    result = col.insert_many(data)
    return len(result.inserted_ids)


if __name__ == "__main__":
    uri = os.getenv("MONGO_URI")
    db_name = os.getenv("MONGO_DB_NAME")
    collection_name = os.getenv("MONGO_COLLECTION")
    url = "https://labdados.com/produtos"

    client = connect_mongo(uri)
    db = create_connect_db(client, db_name)
    collection = create_connect_collection(db, collection_name)
    data = extract_api_data(url)
    inserted_count = insert_data(collection, data)
    print(f"{inserted_count} documentos inseridos na coleção '{collection_name}' do banco '{db_name}'.")
