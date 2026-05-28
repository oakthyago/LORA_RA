import json
import os


def preparar_treino(config):
    entrada = os.path.join(config['dados']['raw'], config['arquivos']['treino_entrada'])
    saida = os.path.join(config['dados']['processed'], config['arquivos']['treino_saida'])

    with open(entrada, 'r', encoding='utf-8') as f:
        dados = json.load(f)

    registros = []
    for item in dados.get('data', []):
        original = item.get('original', {})
        analise = item.get('analise_cesgranrio', {})

        enunciado = original.get('enunciado', '')
        alternativas = original.get('alternativas', {})
        gabarito = original.get('gabarito', '')
        texto_alternativas = "\n".join([f"{k}) {v}" for k, v in alternativas.items()])

        alt_correta = analise.get('alternativa_correta', {})
        justificativa = alt_correta.get('justificativa', '')
        distratores = analise.get('distratores', [])
        texto_distratores = "\n".join(
            [f"- Alternativa {d.get('letra')}: {d.get('tecnica_de_engano')}" for d in distratores]
        )

        prompt_usuario = (
            f"Resolva a questão a seguir e explique a lógica do gabarito oficial.\n\n"
            f"ENUNCIADO:\n{enunciado}\n\n"
            f"ALTERNATIVAS:\n{texto_alternativas}\n\n"
            f"GABARITO OFICIAL: {gabarito}"
        )

        resposta_assistente = (
            f"A alternativa correta é a {gabarito}.\n\n"
            f"Justificativa: {justificativa}\n\n"
            f"Análise das alternativas incorretas:\n{texto_distratores}"
        )

        registros.append({
            "messages": [
                {"role": "system", "content": f"Você é um professor especializado em provas de concurso da banca {config['projeto']['banca']}."},
                {"role": "user", "content": prompt_usuario},
                {"role": "assistant", "content": resposta_assistente}
            ]
        })

    with open(saida, 'w', encoding='utf-8') as f:
        for reg in registros:
            f.write(json.dumps(reg, ensure_ascii=False) + '\n')

    print(f"Treino: {len(registros)} questões salvas em '{saida}'.")
