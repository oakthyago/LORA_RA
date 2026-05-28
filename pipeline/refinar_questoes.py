import json
import os
from datetime import datetime
from openai import OpenAI


def _build_system_prompt(config):
    banca = config['projeto']['banca']
    return f"""Você é o Coordenador-Sênior de Itens da {banca}.
Sua missão é o refino final de questões de alta complexidade.

DIRETRIZES DE ENUNCIADO:
1. OFUSCAÇÃO TÉCNICA: Não mencione termos que entreguem a resposta diretamente no texto.
   Descreva a necessidade funcional ou o problema de infraestrutura.
2. DIFICULDADE: O enunciado deve exigir que o candidato interprete o cenário de negócio
   antes de aplicar o conceito técnico.

DIRETRIZES DE ALTERNATIVAS E LIMPEZA (RIGOR 5):
1. EXATAMENTE 5 alternativas (A, B, C, D, E). Proibido repetir texto ou lógica.
2. LIMPEZA DE RASCUNHO: Extraia APENAS a afirmativa técnica, remova os rótulos.
3. DISTRATORES: Devem ser erros conceituais comuns.
4. GABARITO SAGRADO: A letra informada no campo 'gabarito' é a VERDADE ABSOLUTA.
5. COMENTÁRIOS: Explique o erro técnico de CADA alternativa incorreta e valide a correta.

FORMATO DE SAÍDA OBRIGATÓRIO (JSON PURO):
{{
  "enunciado": "Texto refinado.",
  "alternativas": {{"A": "...", "B": "...", "C": "...", "D": "...", "E": "..."}},
  "gabarito": "LETRA_ORIGINAL_INTACTA",
  "comentario_professor": "Sua explicação detalhada."
}}"""


def refinar_questoes(config):
    processed = config['dados']['processed']
    entrada = os.path.join(processed, config['arquivos']['refinamento_entrada'])
    saida = os.path.join(processed, config['arquivos']['refinamento_saida'])

    modelo = config['modelo']['nome']
    temperatura = config['modelo']['temperatura']
    max_tokens = config['modelo']['max_tokens']

    client = OpenAI()
    system_prompt = _build_system_prompt(config)

    with open(entrada, "r", encoding="utf-8") as f:
        linhas = [json.loads(line) for line in f if line.strip()]

    total = len(linhas)
    questoes_refinadas = []
    print(f"Refinando {total} questões com {modelo}...")

    for i, item in enumerate(linhas):
        item_id = item.get("id_origem")
        rascunho_bruto = item.get("questao_final", {})
        gabarito_original = rascunho_bruto.get("gabarito")

        print(f"[{i+1}/{total}] ID: {item_id} (Gabarito: {gabarito_original})")

        try:
            rascunho_str = json.dumps(rascunho_bruto, ensure_ascii=False)

            response = client.chat.completions.create(
                model=modelo,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Refine este rascunho:\n{rascunho_str}"}
                ],
                temperature=temperatura,
                max_completion_tokens=max_tokens,
                response_format={"type": "json_object"}
            )

            conteudo_final = json.loads(response.choices[0].message.content)

            if conteudo_final.get("gabarito") != gabarito_original:
                print(f"   AVISO: Gabarito alterado. Revertendo para '{gabarito_original}'.")
                conteudo_final["gabarito"] = gabarito_original

            conteudo_final["id_origem"] = item_id
            questoes_refinadas.append(conteudo_final)

            if (i + 1) % 5 == 0 or (i + 1) == total:
                with open(saida, "w", encoding="utf-8") as f_out:
                    json.dump({
                        "metadados": {
                            "modelo": modelo,
                            "timestamp": datetime.now().isoformat(),
                            "total": len(questoes_refinadas)
                        },
                        "questoes": questoes_refinadas
                    }, f_out, ensure_ascii=False, indent=2)

        except Exception as e:
            print(f"   Erro no ID {item_id}: {e}")

    print(f"Refinamento concluído. '{saida}' pronto.")
