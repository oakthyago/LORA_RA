import json
import os


def gerar_input_rag(config):
    entrada = os.path.join(config['dados']['raw'], config['arquivos']['rag_entrada'])
    saida = os.path.join(config['dados']['processed'], config['arquivos']['rag_saida'])

    with open(entrada, 'r', encoding='utf-8') as f:
        dados_gerais = json.load(f)

    questoes = dados_gerais.get("questoes", [])
    dados_convertidos = []

    for questao in questoes:
        enunciado = questao.get("enunciado", "").strip()

        if "itens" in questao:
            enunciado += "\n\n"
            for item in questao["itens"]:
                enunciado += f"{item.get('numero', '')}. {item.get('texto', '')}\n"

        alternativas_dict = questao.get("alternativas", {})
        texto_alternativas = "\n".join([f"{letra}) {texto}" for letra, texto in alternativas_dict.items()])
        gabarito = questao.get("resposta_correta", "")
        comentario_real = questao.get("comentario", "Comentário não disponível.")

        input_formatado = (
            f"ENUNCIADO:\n{enunciado.strip()}\n\n"
            f"ALTERNATIVAS:\n{texto_alternativas}\n\n"
            f"GABARITO OFICIAL: {gabarito}\n\n"
            f"COMENTÁRIO BASE (Use isto como verdade absoluta para a sua justificativa):\n{comentario_real}"
        )

        dados_convertidos.append({
            "id_origem": questao.get("numero"),
            "input": input_formatado
        })

    with open(saida, 'w', encoding='utf-8') as f_out:
        for item in dados_convertidos:
            f_out.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"RAG: {len(dados_convertidos)} questões preparadas em '{saida}'.")
