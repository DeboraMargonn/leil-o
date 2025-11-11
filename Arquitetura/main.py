import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import time
from registrarLance import lambda_handler as registrar
from avaliarLance import lambda_handler as avaliar


def print_section(title):
    print(f"\n{title}")
    print("." * 40)
    time.sleep(0.5)

def main():
    print_section("Registrando Lance")
    evento = {
        "leilao_id": "L123",
        "usuario_id": "user_010",
        "valor": 1800
    }
    resposta_registro = registrar(evento)
    print(json.dumps(resposta_registro, indent=4, ensure_ascii=False))

    print_section("Avaliando Lance")
    resposta_avaliacao = avaliar()
    print(json.dumps(resposta_avaliacao, indent=4, ensure_ascii=False))

    print_section("Notificações")
    try:
        with open("notificacoes.json", "r") as f:
            notificacoes = json.load(f)
            for n in notificacoes:
                print(f"- [{n['leilao_id']}] {n['mensagem']} (usuário: {n['usuario']})")
    except FileNotFoundError:
        print("Nenhuma notificação gerada.")


    print("Processo completo de leilão finalizado com sucesso ")

if __name__ == "__main__":
    main()
