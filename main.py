import argparse
import yaml

from pipeline.preparar_treino import preparar_treino
from pipeline.gerar_input_rag import gerar_input_rag
from pipeline.refinar_questoes import refinar_questoes
from pipeline.gerar_latex import gerar_latex


def carregar_config():
    with open('config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


ETAPAS = {
    'treino':  preparar_treino,
    'rag':     gerar_input_rag,
    'refinar': refinar_questoes,
    'latex':   gerar_latex,
}


def main():
    parser = argparse.ArgumentParser(description='Pipeline de questões para concursos')
    parser.add_argument(
        '--etapa',
        choices=[*ETAPAS.keys(), 'tudo'],
        required=True,
        help='Etapa do pipeline a executar'
    )
    args = parser.parse_args()
    config = carregar_config()

    etapas = list(ETAPAS.values()) if args.etapa == 'tudo' else [ETAPAS[args.etapa]]
    for etapa in etapas:
        etapa(config)


if __name__ == '__main__':
    main()
