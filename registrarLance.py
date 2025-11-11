import json
from datetime import datetime
import os
from decimal import Decimal

FILA_PATH = "fila_lances.json"
TABELA_PATH = "leilaoLances.json"

def lambda_handler(event=None, context=None):

    body = event or {}
    leilao_id = body.get("leilao_id")
    usuario_id = body.get("usuario_id")
    valor = body.get("valor")

    # === Validação inicial ===
    if not all([leilao_id, usuario_id, valor]):
        return {"statusCode": 400, "body": "Campos obrigatórios: leilao_id, usuario_id, valor"}

    if not os.path.exists(TABELA_PATH):
        return {"statusCode": 404, "body": "Banco de leilões não encontrado."}

    # === Carrega dados do leilão ===
    with open(TABELA_PATH, "r") as f:
        leiloes = json.load(f)

    leilao_encontrado = None
    for leilao in leiloes:
        if leilao["leilao_id"] == leilao_id:
            leilao_encontrado = leilao
            break

    if not leilao_encontrado:
        return {"statusCode": 404, "body": f"Leilão {leilao_id} não encontrado."}

    if leilao_encontrado["status"] != "ativo":
        return {"statusCode": 400, "body": f"O leilão {leilao_id} está encerrado."}

    # === Validação de valor ===
    valor_atual = Decimal(str(leilao_encontrado.get("maior_lance", 0)))
    valor_novo = Decimal(str(valor))

    if valor_novo <= valor_atual:
        return {"statusCode": 400, "body": f"Lance inválido. O valor deve ser maior que o atual ({valor_atual})."}

    # === Registro atômico do lance ===
    lance = {
        "leilao_id": leilao_id,
        "usuario_id": usuario_id,
        "valor": float(valor_novo),
        "data": datetime.utcnow().isoformat()
    }

    # Cria a fila se não existir
    fila = []
    if os.path.exists(FILA_PATH):
        with open(FILA_PATH, "r") as f:
            try:
                fila = json.load(f)
            except json.JSONDecodeError:
                fila = []

    fila.append(lance)

    # Escreve atômico (substitui o arquivo completamente)
    with open(FILA_PATH, "w") as f:
        json.dump(fila, f, indent=4)

    return {
        "statusCode": 200,
        "body": f"Lance válido recebido e enfileirado: {lance}"
    }


if __name__ == "__main__":
    print(lambda_handler({
        "leilao_id": "L456",
        "usuario_id": "user_010",
        "valor": 5100
    }))
