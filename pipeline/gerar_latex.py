import json
import os


def _clean_tex(text):
    if not text:
        return ""
    return (text
            .replace('&', r'\&')
            .replace('%', r'\%')
            .replace('$', r'\$')
            .replace('#', r'\#')
            .replace('_', r'\_')
            .replace('{', r'\{')
            .replace('}', r'\}'))


def _cabecalho_latex(config, num_questoes):
    banca = config['projeto']['banca']
    cargo = config['projeto']['cargo']
    tribunal = config['projeto']['tribunal']
    ano = config['projeto']['ano']

    return (
        r"\documentclass[11pt,a4paper]{article}" + "\n"
        r"\usepackage[utf8]{inputenc}" + "\n"
        r"\usepackage[T1]{fontenc}" + "\n"
        r"\usepackage[portuguese]{babel}" + "\n"
        r"\usepackage{amsmath, amssymb, amsfonts}" + "\n"
        r"\usepackage{enumitem}" + "\n"
        r"\usepackage{geometry}" + "\n"
        r"\usepackage{fancyhdr}" + "\n"
        r"\usepackage{tcolorbox}" + "\n"
        r"\usepackage{xcolor}" + "\n"
        r"\usepackage{charter}" + "\n\n"
        r"\definecolor{tjrj_blue}{HTML}{003366}" + "\n"
        r"\definecolor{header_gray}{HTML}{4D4D4D}" + "\n"
        r"\definecolor{draft_gray}{HTML}{F9F9F9}" + "\n\n"
        r"\geometry{margin=2.5cm, top=3cm, bottom=2.5cm}" + "\n\n"
        r"\pagestyle{fancy}" + "\n"
        r"\fancyhf{}" + "\n"
        r"\lhead{\small \textcolor{header_gray}{" + f"SIMULADO {banca} {ano} -- {cargo.upper()}" + r"}}" + "\n"
        r"\rhead{\small \textcolor{tjrj_blue}{\textbf{" + f"{tribunal} / TECNOLOGIA DA INFORMAÇÃO" + r"}}}" + "\n"
        r"\cfoot{\small Página \thepage}" + "\n\n"
        r"\begin{document}" + "\n\n"
        r"\begin{titlepage}" + "\n"
        r"    \flushleft" + "\n"
        r"    \vspace*{2cm}" + "\n"
        r"    \textcolor{tjrj_blue}{\rule{6cm}{10pt}} \\" + "\n"
        r"    \vspace{0.5cm}" + "\n"
        r"    \huge \textbf{Simulado Especializado: \\ " + cargo + r"} \par" + "\n"
        r"    \vspace{1cm}" + "\n"
        r"    \Large \textcolor{header_gray}{Banca: " + banca + r" | " + tribunal + r"} \par" + "\n"
        r"    \vfill" + "\n"
        r"    \begin{minipage}{0.3\textwidth}" + "\n"
        r"        \centering" + "\n"
        r"        \textcolor{tjrj_blue}{\huge \textbf{" + str(num_questoes) + r"}} \\" + "\n"
        r"        \small QUESTÕES REVISADAS" + "\n"
        r"    \end{minipage}" + "\n"
        r"\end{titlepage}" + "\n\n"
        r"\newpage" + "\n"
    )


def gerar_latex(config):
    processed = config['dados']['processed']
    output = config['dados']['output']

    entrada = os.path.join(processed, config['arquivos']['refinamento_saida'])
    saida = os.path.join(output, config['arquivos']['latex_saida'])

    os.makedirs(output, exist_ok=True)

    with open(entrada, 'r', encoding='utf-8') as f:
        data = json.load(f)

    questoes = data.get('questoes', [])
    latex_content = _cabecalho_latex(config, len(questoes))

    for i in range(0, len(questoes), 2):
        bloco = questoes[i:i+2]

        for j, q in enumerate(bloco):
            num_q = i + j + 1
            latex_content += f"\\section*{{QUESTÃO {num_q}}}\n"
            latex_content += f"\\normalsize {_clean_tex(q['enunciado'])}\n\n"
            latex_content += "\\begin{enumerate}[label=\\textbf{\\Alph*)}, leftmargin=1.5cm]\n"
            for texto in q['alternativas'].values():
                latex_content += f"    \\item {_clean_tex(texto)}\n"
            latex_content += "\\end{enumerate}\n"
            latex_content += (
                "\n\\vspace{0.3cm}\n"
                "\\begin{tcolorbox}[colback=draft_gray, colframe=draft_gray, arc=0mm, height=2.5cm, "
                "title=\\tiny \\textcolor{gray}{ESPAÇO PARA RASCUNHO}]\n"
                "\\end{tcolorbox}\n"
                "\\vspace{0.5cm}\n"
            )

        latex_content += "\\newpage\n"
        latex_content += "\\section*{PARECER TÉCNICO E RESOLUÇÃO}\n\\hrule\n\\vspace{0.5cm}\n"

        for j, q in enumerate(bloco):
            num_q = i + j + 1
            latex_content += f"\\subsection*{{Questão {num_q} -- Gabarito: \\textcolor{{tjrj_blue}}{{{q['gabarito']}}}}}\n"
            latex_content += (
                "\\begin{tcolorbox}[colback=white, colframe=tjrj_blue, arc=2mm, boxrule=0.5pt, "
                "title=\\small Justificativa Oficial]\n"
            )
            latex_content += f"\\small {_clean_tex(q.get('comentario_professor', 'Sem comentário.'))}\n"
            latex_content += "\\end{tcolorbox}\n\\vspace{1cm}\n"

        latex_content += "\\newpage\n"

    latex_content += "\\end{document}"

    with open(saida, 'w', encoding='utf-8') as f:
        f.write(latex_content)

    print(f"LaTeX: '{saida}' gerado com sucesso.")
