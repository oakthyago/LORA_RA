# LoRA RA — Pipeline de Questões para Concursos

Pipeline automatizado para geração, refinamento e exportação de questões de concurso, com foco em provas da banca **CESGRANRIO** para o **TJ-RJ**. Usa a API da OpenAI para refinar questões via LLM e gera simulados prontos para impressão em **LaTeX**.

## Visão Geral

O pipeline possui 4 etapas independentes, controláveis por linha de comando:

```
data/raw/          →  [treino]   →  data/processed/treino_lora.jsonl
data/raw/          →  [rag]      →  data/processed/input_rag_TJRJ.jsonl
data/processed/    →  [refinar]  →  data/processed/questoes_refinadas.json
data/processed/    →  [latex]    →  data/output/simulado_final.tex
```

| Etapa | O que faz |
|---|---|
| `treino` | Converte questões brutas no formato ChatML (`.jsonl`) para fine-tuning LoRA |
| `rag` | Prepara questões do TJ-RJ como base de conhecimento para RAG |
| `refinar` | Envia rascunhos de questões para o LLM e retorna versões polidas com gabarito preservado |
| `latex` | Gera um simulado completo em `.tex` com capa, questões, espaço para rascunho e gabarito comentado |

## Estrutura

```
.
├── main.py              # Ponto de entrada do pipeline
├── config.yaml          # Configurações de modelo, projeto e caminhos
├── requirements.txt
├── pipeline/
│   ├── preparar_treino.py
│   ├── gerar_input_rag.py
│   ├── refinar_questoes.py
│   └── gerar_latex.py
└── data/
    ├── raw/             # Questões brutas (JSON, PDF)
    ├── processed/       # Saídas intermediárias (JSONL, JSON)
    └── output/          # Simulados finais (.tex)
```

## Instalação

```bash
pip install -r requirements.txt
```

Defina sua chave da OpenAI:

```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY = "sk-..."

# Linux/macOS
export OPENAI_API_KEY="sk-..."
```

## Uso

```bash
# Executar uma etapa específica
python main.py --etapa treino
python main.py --etapa rag
python main.py --etapa refinar
python main.py --etapa latex

# Executar todas as etapas em sequência
python main.py --etapa tudo
```

## Configuração (`config.yaml`)

```yaml
modelo:
  nome: gpt-5.2          # Modelo OpenAI a usar
  temperatura: 0.55
  max_tokens: 1200

projeto:
  banca: CESGRANRIO
  cargo: Cientista de Dados
  tribunal: TJ-RJ
  ano: 2026
```

Altere `config.yaml` para adaptar o pipeline a outra banca, cargo ou tribunal sem mexer no código.

## Dados

Os arquivos de dados não estão versionados neste repositório. Faça o download e coloque o conteúdo dentro das pastas correspondentes em `data/`:

**[Download dos dados no Google Drive](https://drive.google.com/drive/folders/19rBUwTvTu5fcCzKGX7OADXGyRb5RAO0a)**

| Pasta destino | Conteúdo |
|---|---|
| `data/raw/` | Questões brutas (JSON, PDF) |
| `data/processed/` | Arquivos intermediários (JSONL, JSON) |
| `data/output/` | Simulados gerados (.tex) |

## Compilando o LaTeX

Com o arquivo `.tex` gerado em `data/output/`, compile com:

```bash
pdflatex simulado_final.tex
```

Requer uma distribuição LaTeX instalada (ex: [MiKTeX](https://miktex.org/) no Windows ou TeX Live no Linux).
