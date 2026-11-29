import json
import os
import queue
import subprocess
import sys
import threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

ATRIBUTOS = [
    "desvio_padrao",
    "densidade_bordas",
    "area_mascara",
    "maior_componente",
    "num_componentes",
]

CONFIG_BASELINE = RAIZ / "config" / "baseline_congelado.json"

with CONFIG_BASELINE.open("r", encoding="utf-8") as _arquivo:
    BASELINE = json.load(_arquivo)

_PARAMETROS = BASELINE["parametros"]
_CLASSIFICADOR = BASELINE["classificador"]

PADROES = {
    "input": "images/input",
    "imagem_referencia": "images/input/3.png",
    "annotations": "annotations/vagas.json",
    "labels": "annotations/rotulos.csv",
    "recortes": "images/output",
    "output": "data/results",
    "experimentos": "data/experimentos",
    "quantidade_vagas": 6,
    # Daqui para baixo tudo vem do baseline congelado (não editar aqui).
    "blur": _PARAMETROS["blur"],
    "canny_min": _PARAMETROS["canny_min"],
    "canny_max": _PARAMETROS["canny_max"],
    "kernel_fechamento": _PARAMETROS["kernel_fechamento"],
    "kernel_abertura": _PARAMETROS["kernel_abertura"],
    "area_minima": _PARAMETROS["area_minima_componente"],
    "clahe": _PARAMETROS["usar_clahe"],
    "sem_morfologia": not _PARAMETROS["usar_morfologia"],
    "atributo": _CLASSIFICADOR["atributo"],
    "limiar": str(_CLASSIFICADOR["limiar_m2"]).replace(".", ","),
}

def montar_ambiente() -> dict[str, str]:
    """Copia as variáveis de ambiente e coloca a pasta src no PYTHONPATH."""
    ambiente = os.environ.copy()
    caminho_src = str(RAIZ / "src")
    anterior = ambiente.get("PYTHONPATH")
    ambiente["PYTHONPATH"] = (
        caminho_src if not anterior else caminho_src + os.pathsep + anterior
    )
    ambiente["PYTHONIOENCODING"] = "utf-8"
    return ambiente


def converter_limiar(texto: str) -> float | None:
    """Aceita '0.06' ou '0,06'. Texto vazio = sem classificação."""
    texto = texto.strip().replace(",", ".")
    if not texto:
        return None
    return float(texto)


# ---------------------------------------------------------------------------
# Comandos (um para cada script do projeto)
# ---------------------------------------------------------------------------

def comando_modulo(modulo: str, *argumentos: str) -> list[str]:
    return [sys.executable, "-m", modulo, *argumentos]


def argumentos_parametros(opcoes: dict) -> list[str]:
    """Parâmetros de processamento, compartilhados pelo pipeline e pelos experimentos."""
    argumentos = [
        "--blur", str(int(opcoes["blur"])),
        "--canny-min", str(int(opcoes["canny_min"])),
        "--canny-max", str(int(opcoes["canny_max"])),
        "--kernel-fechamento", str(int(opcoes["kernel_fechamento"])),
        "--kernel-abertura", str(int(opcoes["kernel_abertura"])),
        "--area-minima", str(int(opcoes["area_minima"])),
    ]
    if opcoes["clahe"]:
        argumentos.append("--clahe")
    if opcoes["sem_morfologia"]:
        argumentos.append("--sem-morfologia")
    return argumentos


def comando_verificar_imagem(opcoes: dict) -> list[str]:
    """__main__.py: leitura e validação da imagem de referência."""
    return comando_modulo("estacionamento", "--input", opcoes["imagem_referencia"])


def comando_delimitar(opcoes: dict) -> list[str]:
    """anotar_vagas.py: delimitação manual das vagas (abre janela do OpenCV)."""
    return comando_modulo(
        "estacionamento.anotar_vagas",
        "--input", opcoes["imagem_referencia"],
        "--annotations", opcoes["annotations"],
        "--output", opcoes["recortes"],
        "--quantidade", str(int(opcoes["quantidade_vagas"])),
    )


def comando_recortes(opcoes: dict) -> list[str]:
    """processar_vagas.py: imagens delimitadas e recortes de todas as imagens."""
    return comando_modulo(
        "estacionamento.processar_vagas",
        "--input", opcoes["input"],
        "--annotations", opcoes["annotations"],
        "--output", opcoes["recortes"],
    )


def comando_rotular(opcoes: dict) -> list[str]:
    """rotular_vagas.py: rotulagem manual (abre janela do OpenCV, teclas 0 e 1)."""
    return comando_modulo(
        "estacionamento.rotular_vagas",
        "--input", opcoes["input"],
        "--annotations", opcoes["annotations"],
        "--output", opcoes["labels"],
    )


def comando_testes() -> list[str]:
    return comando_modulo("pytest", "-v", "tests")


def comando_pipeline(opcoes: dict) -> list[str]:
    """pipeline.py: extração de características e classificação."""
    comando = comando_modulo(
        "estacionamento.pipeline",
        "--input", opcoes["input"],
        "--annotations", opcoes["annotations"],
        "--output", opcoes["output"],
        "--atributo", opcoes["atributo"],
        *argumentos_parametros(opcoes),
    )

    if opcoes["labels"].strip():
        comando += ["--labels", opcoes["labels"]]

    limiar = converter_limiar(opcoes["limiar"])
    if limiar is not None:
        comando += ["--limiar", str(limiar)]

    return comando


def comando_experimentos(opcoes: dict) -> list[str]:
    """experimentos.py: comparação de parâmetros a partir da configuração da tela."""
    comando = comando_modulo(
        "estacionamento.experimentos",
        "--input", opcoes["input"],
        "--annotations", opcoes["annotations"],
        "--labels", opcoes["labels"],
        "--output", opcoes["experimentos"],
        *argumentos_parametros(opcoes),
    )

    limiar = converter_limiar(opcoes["limiar"])
    if limiar is not None:
        comando += ["--limiar", str(limiar)]

    return comando


def executar(comando: list[str], imprimir) -> int:
    """Executa o comando na raiz do projeto, enviando cada linha para imprimir()."""
    imprimir("$ " + " ".join(comando[1:]) + "\n")

    processo = subprocess.Popen(
        comando,
        cwd=RAIZ,
        env=montar_ambiente(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    for linha in processo.stdout:
        imprimir(linha)

    return processo.wait()
def resumir_experimentos(pasta_experimentos: Path) -> str:
    """Mostra no log as tabelas geradas pelo experimentos.py."""
    caminho = pasta_experimentos / "resultados_experimentos.md"
    if not caminho.is_file():
        return ""
    texto = caminho.read_text(encoding="utf-8")
    return (
        "\n" + texto
        + f"\nGráficos e tabelas em: {pasta_experimentos}\n"
    )


def abrir_pasta(caminho: Path) -> None:
    caminho.mkdir(parents=True, exist_ok=True)
    if sys.platform.startswith("win"):
        os.startfile(caminho)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(caminho)])
    else:
        subprocess.Popen(["xdg-open", str(caminho)])

# ---------------------------------------------------------------------------
# Janela
# ---------------------------------------------------------------------------

def iniciar_interface() -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinter.scrolledtext import ScrolledText

    janela = tk.Tk()
    janela.title("Detecção de Vagas - M2")
    janela.geometry("920x800")
    janela.minsize(760, 640)

    mensagens: queue.Queue[str] = queue.Queue()
    botoes: list[ttk.Button] = []

    # ---- variáveis ligadas aos campos ----
    variaveis = {
        "input": tk.StringVar(value=PADROES["input"]),
        "imagem_referencia": tk.StringVar(value=PADROES["imagem_referencia"]),
        "annotations": tk.StringVar(value=PADROES["annotations"]),
        "labels": tk.StringVar(value=PADROES["labels"]),
        "recortes": tk.StringVar(value=PADROES["recortes"]),
        "output": tk.StringVar(value=PADROES["output"]),
        "experimentos": tk.StringVar(value=PADROES["experimentos"]),
        "quantidade_vagas": tk.IntVar(value=PADROES["quantidade_vagas"]),
        "blur": tk.IntVar(value=PADROES["blur"]),
        "canny_min": tk.IntVar(value=PADROES["canny_min"]),
        "canny_max": tk.IntVar(value=PADROES["canny_max"]),
        "kernel_fechamento": tk.IntVar(value=PADROES["kernel_fechamento"]),
        "kernel_abertura": tk.IntVar(value=PADROES["kernel_abertura"]),
        "area_minima": tk.IntVar(value=PADROES["area_minima"]),
        "clahe": tk.BooleanVar(value=PADROES["clahe"]),
        "sem_morfologia": tk.BooleanVar(value=PADROES["sem_morfologia"]),
        "atributo": tk.StringVar(value=PADROES["atributo"]),
        "limiar": tk.StringVar(value=PADROES["limiar"]),
    }

    # ---- arquivos ----
    quadro_arquivos = ttk.LabelFrame(janela, text="Arquivos", padding=8)
    quadro_arquivos.pack(fill="x", padx=10, pady=(10, 5))
    quadro_arquivos.columnconfigure(1, weight=1)

    def escolher(chave: str, tipo: str) -> None:
        if tipo == "pasta":
            escolhido = filedialog.askdirectory(initialdir=RAIZ)
        else:
            escolhido = filedialog.askopenfilename(initialdir=RAIZ)
        if escolhido:
            caminho = Path(escolhido)
            try:
                caminho = caminho.relative_to(RAIZ)
            except ValueError:
                pass
            variaveis[chave].set(str(caminho))

    campos_arquivo = [
        ("Pasta de imagens", "input", "pasta"),
        ("Imagem de referência", "imagem_referencia", "arquivo"),
        ("Vagas (JSON)", "annotations", "arquivo"),
        ("Rótulos (CSV)", "labels", "arquivo"),
        ("Pasta de recortes", "recortes", "pasta"),
        ("Pasta de resultados", "output", "pasta"),
        ("Pasta de experimentos", "experimentos", "pasta"),
    ]
    for linha, (rotulo, chave, tipo) in enumerate(campos_arquivo):
        ttk.Label(quadro_arquivos, text=rotulo).grid(row=linha, column=0, sticky="w", pady=2)
        ttk.Entry(quadro_arquivos, textvariable=variaveis[chave]).grid(
            row=linha, column=1, sticky="ew", padx=6
        )
        ttk.Button(
            quadro_arquivos, text="...", width=3,
            command=lambda c=chave, t=tipo: escolher(c, t)
        ).grid(row=linha, column=2)

    # ---- parâmetros ----
    quadro_parametros = ttk.LabelFrame(janela, text="Baseline congelado", padding=8)
    quadro_parametros.pack(fill="x", padx=10, pady=5)

    texto_baseline = (
        f"{PADROES['atributo']} >= {PADROES['limiar']}  ->  ocupada\n"
        f"Blur {PADROES['blur']}x{PADROES['blur']} | Canny {PADROES['canny_min']}/{PADROES['canny_max']} | "
        f"Fechamento {PADROES['kernel_fechamento']}x{PADROES['kernel_fechamento']} | "
        f"Abertura {PADROES['kernel_abertura']}x{PADROES['kernel_abertura']} | "
        f"Área mínima {PADROES['area_minima']} px | CLAHE {'sim' if PADROES['clahe'] else 'não'}\n"
        "Parâmetros congelados em config/baseline_congelado.json (não editáveis)."
    )
    ttk.Label(quadro_parametros, text=texto_baseline, justify="left").grid(
        row=0, column=0, columnspan=4, sticky="w"
    )
    ttk.Label(quadro_parametros, text="Qtd. de vagas (delimitação)").grid(
        row=1, column=0, sticky="w", padx=(0, 4), pady=(6, 2)
    )
    ttk.Spinbox(
        quadro_parametros, from_=1, to=200, increment=1,
        textvariable=variaveis["quantidade_vagas"], width=6
    ).grid(row=1, column=1, sticky="w", pady=(6, 2))

    # ---- botões ----
    quadro_preparacao = ttk.LabelFrame(
        janela, text="1. Preparação das vagas (feita uma vez)", padding=(8, 6)
    )
    quadro_preparacao.pack(fill="x", padx=10, pady=(5, 0))

    quadro_execucao = ttk.LabelFrame(janela, text="2. Execução e avaliação", padding=(8, 6))
    quadro_execucao.pack(fill="x", padx=10, pady=5)

    quadro_utilidades = ttk.Frame(janela, padding=(10, 0))
    quadro_utilidades.pack(fill="x")

    # ---- log ----
    log = ScrolledText(janela, height=16, font=("Consolas", 10), state="disabled")
    log.pack(fill="both", expand=True, padx=10, pady=(5, 10))

    def escrever(texto: str) -> None:
        log.configure(state="normal")
        log.insert("end", texto)
        log.see("end")
        log.configure(state="disabled")

    def atualizar_log() -> None:
        while not mensagens.empty():
            escrever(mensagens.get_nowait())
        janela.after(100, atualizar_log)

    def travar(travado: bool) -> None:
        for botao in botoes:
            botao.configure(state="disabled" if travado else "normal")

    def em_segundo_plano(tarefa) -> None:
        """Roda a tarefa sem congelar a janela."""
        travar(True)

        def alvo() -> None:
            try:
                tarefa()
            except Exception as erro:  # mostra qualquer erro no log
                mensagens.put(f"\nERRO: {erro}\n")
            finally:
                janela.after(0, lambda: travar(False))

        threading.Thread(target=alvo, daemon=True).start()

    def ler_opcoes() -> dict | None:
        try:
            opcoes = {chave: variavel.get() for chave, variavel in variaveis.items()}
            converter_limiar(opcoes["limiar"])
        except (tk.TclError, ValueError):
            messagebox.showerror("Valor inválido", "Confira os parâmetros numéricos e o limiar.")
            return None
        if int(opcoes["blur"]) % 2 == 0:
            messagebox.showerror("Valor inválido", "O blur precisa ser ímpar (3, 5, 7...).")
            return None
        return opcoes

    def confirmar_sobrescrever(chave: str, descricao: str, opcoes: dict) -> bool:
        caminho = RAIZ / opcoes[chave]
        if not caminho.exists():
            return True
        return messagebox.askyesno(
            "Sobrescrever arquivo?",
            f"{descricao} já existe:\n{opcoes[chave]}\n\n"
            "Ele será substituído pelo novo resultado. Continuar?",
        )

    # ---- etapas (cada uma devolve True se deu certo) ----
    def etapa(titulo: str, comando: list[str], sucesso: str = "", erro: str = "") -> bool:
        mensagens.put(f"\n=== {titulo} ===\n")
        codigo = executar(comando, mensagens.put)
        if codigo == 0:
            if sucesso:
                mensagens.put(sucesso)
            return True
        mensagens.put(erro or f"{titulo}: terminou com erro (veja acima).\n")
        return False

    def etapa_testes() -> bool:
        return etapa(
            "Testes", comando_testes(), "Todos os testes passaram.\n",
            "Algum teste falhou (veja acima). Se apareceu "
            "'No module named pytest', rode: py -m pip install pytest\n",
        )

    def etapa_recortes(opcoes: dict) -> bool:
        return etapa("Imagens delimitadas e recortes", comando_recortes(opcoes))

    def etapa_pipeline(opcoes: dict) -> bool:
        if etapa("Pipeline (todas as imagens da pasta)", comando_pipeline(opcoes)):
            return True
        return False

    def etapa_experimentos(opcoes: dict) -> bool:
        if not opcoes["labels"].strip():
            mensagens.put("\nExperimentos precisam do arquivo de rótulos (CSV).\n")
            return False
        if etapa(
            "Experimentos (comparação de parâmetros)", comando_experimentos(opcoes),
            erro="Os experimentos terminaram com erro (veja acima). Se apareceu "
                 "'No module named matplotlib', rode: py -m pip install matplotlib\n",
        ):
            mensagens.put(resumir_experimentos(RAIZ / opcoes["experimentos"]))
            return True
        return False

    # ---- ações dos botões ----
    def acao(funcao, precisa_opcoes: bool = True, confirmar: tuple[str, str] | None = None):
        def executar_acao() -> None:
            opcoes = ler_opcoes() if precisa_opcoes else {}
            if opcoes is None:
                return
            if confirmar and not confirmar_sobrescrever(*confirmar, opcoes):
                return
            em_segundo_plano(lambda: funcao(opcoes))
        return executar_acao

    def verificar_imagem(opcoes: dict) -> None:
        etapa("Leitura da imagem de referência", comando_verificar_imagem(opcoes))

    def delimitar(opcoes: dict) -> None:
        mensagens.put(
            "\nNa janela do OpenCV: desenhe cada vaga com o mouse e "
            "confirme com ENTER ou ESPAÇO.\n"
        )
        etapa("Delimitação manual das vagas", comando_delimitar(opcoes))

    def rotular(opcoes: dict) -> None:
        mensagens.put(
            "\nNa janela do OpenCV: pressione 0 para LIVRE ou 1 para OCUPADA "
            "(a janela precisa estar selecionada).\n"
        )
        etapa("Rotulagem manual", comando_rotular(opcoes))

    def testes_e_pipeline(opcoes: dict) -> None:
        if not etapa_testes():
            mensagens.put("Testes falharam; o pipeline não foi executado.\n")
            return
        etapa_pipeline(opcoes)

    def executar_tudo(opcoes: dict) -> None:
        """Etapas automáticas em sequência (delimitação e rotulagem são manuais)."""
        if not etapa_testes():
            mensagens.put("Testes falharam; as demais etapas não foram executadas.\n")
            return
        if not etapa_recortes(opcoes):
            return
        if not etapa_pipeline(opcoes):
            return
        if etapa_experimentos(opcoes):
            mensagens.put("\n=== Tudo concluído ===\n")

    def abrir(chave: str):
        def abrir_acao() -> None:
            try:
                abrir_pasta(RAIZ / variaveis[chave].get())
            except Exception as erro:
                messagebox.showerror("Erro", str(erro))
        return abrir_acao

    def limpar_log() -> None:
        log.configure(state="normal")
        log.delete("1.0", "end")
        log.configure(state="disabled")

    botoes_preparacao = [
        ("Verificar imagem", acao(verificar_imagem)),
        ("Delimitar vagas", acao(delimitar, confirmar=("annotations", "O arquivo de vagas"))),
        ("Gerar recortes", acao(etapa_recortes)),
        ("Rotular vagas", acao(rotular, confirmar=("labels", "O arquivo de rótulos"))),
    ]
    botoes_execucao = [
        ("Rodar testes", acao(lambda _: etapa_testes(), precisa_opcoes=False)),
        ("Processar todas as imagens", acao(etapa_pipeline)),
        ("Testes + processar", acao(testes_e_pipeline)),
        ("Rodar experimentos", acao(etapa_experimentos)),
        ("Executar tudo", acao(executar_tudo)),
    ]
    for quadro, lista in ((quadro_preparacao, botoes_preparacao),
                          (quadro_execucao, botoes_execucao)):
        for texto, comando in lista:
            botao = ttk.Button(quadro, text=texto, command=comando)
            botao.pack(side="left", padx=(0, 6))
            botoes.append(botao)

    ttk.Button(quadro_utilidades, text="Limpar log", command=limpar_log).pack(side="right")
    for texto, chave in (("Abrir experimentos", "experimentos"),
                         ("Abrir resultados", "output"),
                         ("Abrir recortes", "recortes")):
        ttk.Button(quadro_utilidades, text=texto, command=abrir(chave)).pack(
            side="right", padx=(0, 6)
        )

    escrever(
        f"Projeto: {RAIZ}\nPython: {sys.executable}\n"
        "'Executar tudo' = testes -> recortes -> pipeline -> experimentos.\n"
        "Delimitar e rotular são manuais e ficam fora do 'Executar tudo'.\n"
    )
    atualizar_log()
    janela.mainloop()


if __name__ == "__main__":
    iniciar_interface()
