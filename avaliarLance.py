import json
import os
from decimal import Decimal

FILA_PATH = "fila_lances.json"
TABELA_PATH = "leilaoLances.json"
NOTIFICACOES_PATH = "notificacoes.json"

def lambda_handler(event=None, context=None):
 
    if not os.path.exists(FILA_PATH):
        return {"statusCode": 200, "body": "Nenhum lance na fila."}

    with open(FILA_PATH, "r") as f:
        try:
            fila = json.load(f)
        except json.JSONDecodeError:
            fila = []

    if not fila:
        return {"statusCode": 200, "body": "Fila vazia."}

    with open(TABELA_PATH, "r") as f:
        leiloes = json.load(f)

    notificacoes = []
    atualizados = []

    for lance in fila:
        leilao_id = lance["leilao_id"]
        valor = Decimal(str(lance["valor"]))
        usuario = lance["usuario_id"]

        for leilao in leiloes:
            if leilao["leilao_id"] == leilao_id:
                if leilao["status"] != "ativo":
                    notificacoes.append({
                        "leilao_id": leilao_id,
                        "mensagem": f"Lance rejeitado — leilão encerrado.",
                        "usuario": usuario
                    })
                    break

                maior_lance_atual = Decimal(str(leilao["maior_lance"]))

                # Novo lance é maior que o atual
                if valor > maior_lance_atual:
                    leilao["maior_lance"] = float(valor)
                    leilao["vencedor_atual"] = usuario

                    # Adiciona histórico
                    if "bids" not in leilao:
                        leilao["bids"] = []
                    leilao["bids"].append({
                        "usuario_id": usuario,
                        "valor": float(valor),
                        "data": lance["data"]
                    })

                    notificacoes.append({
                        "leilao_id": leilao_id,
                        "mensagem": f"Novo lance válido: R${valor} por {usuario}",
                        "usuario": usuario
                    })

                    atualizados.append({
                        "leilao_id": leilao_id,
                        "novo_vencedor": usuario,
                        "valor": float(valor)
                    })
                else:
                    notificacoes.append({
                        "leilao_id": leilao_id,
                        "mensagem": f"Lance rejeitado — valor menor ou igual ao atual ({maior_lance_atual}).",
                        "usuario": usuario
                    })
                break

    # Atualiza leilões
    with open(TABELA_PATH, "w") as f:
        json.dump(leiloes, f, indent=4)

    # Limpa a fila
    with open(FILA_PATH, "w") as f:
        json.dump([], f)

    # Grava notificações
    with open(NOTIFICACOES_PATH, "w") as f:
        json.dump(notificacoes, f, indent=4)

    return {
        "statusCode": 200,
        "body": f"Lances processados: {atualizados}, notificações: {len(notificacoes)}"
    }


if __name__ == "__main__":
    print(lambda_handler())
