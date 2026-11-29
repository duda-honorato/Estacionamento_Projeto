
import argparse
import csv
import json
from pathlib import Path

from .classificador_m3 import (
    ATRIBUTOS_M3,
    prever_amostras,
    treinar_classificador_centroides,
)
from .experimentos import carregar_amostras, extrair, melhor_limiar, metricas
from .processamento import Parametros


CONFIGURACOES_ATRIBUTOS = {
    "estrutural": [
        "densidade_bordas",
        "desvio_padrao",
    ],
    "estrutural_hsv": [
        "densidade_bordas",
        "desvio_padrao",
        "hsv_media_saturacao",
        "hsv_desvio_saturacao",
        "hsv_media_valor",
        "hsv_desvio_valor",
    ],
    "estrutural_glcm": [
        "densidade_bordas",
        "desvio_padrao",
        "glcm_contraste",
        "glcm_homogeneidade",
        "glcm_energia",
    ],
    "m3_completo": ATRIBUTOS_M3,
}



def calcular_mae_contagem(
    registros: list[dict],
    nome_previsao: str
) -> tuple[float, list[dict]]:
    if not registros:
        raise ValueError("Nao ha registros para calcular a contagem.")

    imagens = sorted({
        registro["imagem"]
        for registro in registros
    })

    resultados_por_imagem = []

    for nome_imagem in imagens:
        registros_imagem = [
            registro
            for registro in registros
            if registro["imagem"] == nome_imagem
        ]

        quantidade_real_ocupadas = sum(
            int(registro["ocupada_referencia"])
            for registro in registros_imagem
        )

        quantidade_prevista_ocupadas = sum(
            int(registro[nome_previsao])
            for registro in registros_imagem
        )

        resultados_por_imagem.append({
            "imagem": nome_imagem,
            "ocupadas_reais": quantidade_real_ocupadas,
            "ocupadas_previstas": quantidade_prevista_ocupadas,
            "erro_absoluto_contagem": abs(
                quantidade_real_ocupadas - quantidade_prevista_ocupadas
            ),
        })

    erro_absoluto_medio = sum(
        resultado["erro_absoluto_contagem"]
        for resultado in resultados_por_imagem
    ) / len(resultados_por_imagem)

    return erro_absoluto_medio, resultados_por_imagem




def calcular_matriz_confusao(
    referencias: list[int],
    previsoes: list[int]
) -> dict:
    if len(referencias) != len(previsoes):
        raise ValueError(
            "As listas de referencias e previsoes devem ter o mesmo tamanho."
        )

    return {
        "VP": sum(
            real == 1 and previsto == 1
            for real, previsto in zip(referencias, previsoes)
        ),
        "FP": sum(
            real == 0 and previsto == 1
            for real, previsto in zip(referencias, previsoes)
        ),
        "FN": sum(
            real == 1 and previsto == 0
            for real, previsto in zip(referencias, previsoes)
        ),
        "VN": sum(
            real == 0 and previsto == 0
            for real, previsto in zip(referencias, previsoes)
        ),
    }



def avaliar_loio_ablacao(
    linhas: list[dict]
) -> tuple[list[dict], dict]:
    if not linhas:
        raise ValueError(
            "Nenhuma amostra foi fornecida para a avaliacao LOIO."
        )

    imagens = sorted({
        linha["imagem"]
        for linha in linhas
    })

    previsoes_finais = []

    for imagem_avaliacao in imagens:
        amostras_treinamento = [
            linha
            for linha in linhas
            if linha["imagem"] != imagem_avaliacao
        ]

        amostras_avaliacao = [
            linha
            for linha in linhas
            if linha["imagem"] == imagem_avaliacao
        ]

        limiar_baseline = melhor_limiar(
            [
                linha["densidade_bordas"]
                for linha in amostras_treinamento
            ],
            [
                int(linha["ocupada"])
                for linha in amostras_treinamento
            ]
        )

        previsoes_baseline = [
            int(linha["densidade_bordas"] >= limiar_baseline)
            for linha in amostras_avaliacao
        ]

        previsoes_por_configuracao = {}

        for nome_configuracao, atributos in CONFIGURACOES_ATRIBUTOS.items():
            modelo = treinar_classificador_centroides(
                amostras_treinamento,
                atributos
            )

            previsoes_por_configuracao[nome_configuracao] = prever_amostras(
                amostras_avaliacao,
                modelo
            )

        for indice, amostra in enumerate(amostras_avaliacao):
            registro = {
                "imagem": amostra["imagem"],
                "vaga_id": amostra["vaga_id"],
                "ocupada_referencia": int(amostra["ocupada"]),
                "baseline_limiar_treino": float(limiar_baseline),
                "baseline_m2_prevista": previsoes_baseline[indice],
            }

            for nome_configuracao, previsoes in previsoes_por_configuracao.items():
                registro[f"{nome_configuracao}_prevista"] = previsoes[indice]

            previsoes_finais.append(registro)

    referencias = [
        registro["ocupada_referencia"]
        for registro in previsoes_finais
    ]

    resultados_modelos = {}

    nomes_modelos = [
        "baseline_m2",
        *CONFIGURACOES_ATRIBUTOS.keys(),
    ]

    nome_colunas_previsao = {
        "baseline_m2": "baseline_m2_prevista",
        **{
            nome: f"{nome}_prevista"
            for nome in CONFIGURACOES_ATRIBUTOS
        },
    }

    for nome_modelo in nomes_modelos:
        nome_coluna = nome_colunas_previsao[nome_modelo]

        previsoes = [
            registro[nome_coluna]
            for registro in previsoes_finais
        ]

        metricas_modelo = metricas(referencias, previsoes)

        matriz_confusao = calcular_matriz_confusao(
            referencias,
            previsoes
        )

        mae_contagem, contagens_por_imagem = calcular_mae_contagem(
            previsoes_finais,
            nome_coluna
        )

        resultados_modelos[nome_modelo] = {
            **metricas_modelo,
            "matriz_confusao": matriz_confusao,
            "mae_contagem_por_imagem": mae_contagem,
        }

        if nome_modelo == "baseline_m2":
            contagens_comparacao = [
                {
                    "imagem": resultado["imagem"],
                    "ocupadas_reais": resultado["ocupadas_reais"],
                    "baseline_m2_ocupadas_previstas": resultado["ocupadas_previstas"],
                    "baseline_m2_erro_absoluto": resultado["erro_absoluto_contagem"],
                }
                for resultado in contagens_por_imagem
            ]
        else:
            for indice, resultado in enumerate(contagens_por_imagem):
                contagens_comparacao[indice][
                    f"{nome_modelo}_ocupadas_previstas"
                ] = resultado["ocupadas_previstas"]

                contagens_comparacao[indice][
                    f"{nome_modelo}_erro_absoluto"
                ] = resultado["erro_absoluto_contagem"]

    resumo = {
        "protocolo": "Leave-One-Image-Out (LOIO)",
        "quantidade_imagens": len(imagens),
        "quantidade_amostras": len(previsoes_finais),
        "resultados": resultados_modelos,
        "limitacao": (
            "Avaliacao exploratoria com cinco imagens e trinta amostras. "
            "O protocolo separa uma imagem inteira por rodada, mas nao "
            "comprova generalizacao para outras cameras, sessoes ou estacionamentos."
        ),
    }

    return previsoes_finais, {
        "resumo": resumo,
        "contagens_por_imagem": contagens_comparacao,
    }


def salvar_csv(
    caminho: Path,
    registros: list[dict]
) -> None:
    if not registros:
        raise ValueError("Nao ha registros para salvar.")

    caminho.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with caminho.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=list(registros[0].keys())
        )

        escritor.writeheader()
        escritor.writerows(registros)


def executar_experimentos_ablacao(
    diretorio_imagens: Path,
    caminho_anotacoes: Path,
    caminho_rotulos: Path,
    diretorio_saida: Path
) -> dict:
    amostras = carregar_amostras(
        diretorio_imagens,
        caminho_anotacoes,
        caminho_rotulos
    )

    if not amostras:
        raise ValueError("Nenhuma amostra rotulada foi encontrada.")

    parametros = Parametros()

    linhas_caracteristicas = extrair(
        amostras,
        parametros
    )

    previsoes, resultados = avaliar_loio_ablacao(
        linhas_caracteristicas
    )

    diretorio_saida.mkdir(
        parents=True,
        exist_ok=True
    )

    salvar_csv(
        diretorio_saida / "previsoes_ablacao_loio.csv",
        previsoes
    )

    salvar_csv(
        diretorio_saida / "contagem_ablacao_por_imagem.csv",
        resultados["contagens_por_imagem"]
    )

    with (
        diretorio_saida / "metricas_ablacao.json"
    ).open("w", encoding="utf-8") as arquivo:
        json.dump(
            resultados["resumo"],
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    configuracao = {
        "metodo": "Classificador por centroides com distancia euclidiana",
        "protocolo": "Leave-One-Image-Out (LOIO)",
        "normalizacao": (
            "Media e desvio-padrao calculados somente no conjunto "
            "de treinamento de cada rodada"
        ),
        "configuracoes_atributos": CONFIGURACOES_ATRIBUTOS,
        "parametros_preprocessamento": {
            "blur": parametros.blur,
            "canny_min": parametros.canny_min,
            "canny_max": parametros.canny_max,
            "usar_clahe": parametros.usar_clahe,
            "usar_morfologia": parametros.usar_morfologia,
            "kernel_fechamento": parametros.kernel_fechamento,
            "kernel_abertura": parametros.kernel_abertura,
            "area_minima_componente": parametros.area_minima_componente,
        },
    }

    with (
        diretorio_saida / "configuracao_ablacao.json"
    ).open("w", encoding="utf-8") as arquivo:
        json.dump(
            configuracao,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    return resultados["resumo"]


def configurar_argumentos() -> argparse.Namespace:
    analisador = argparse.ArgumentParser(
        description="Executa a ablação das características da M3."
    )

    analisador.add_argument(
        "--input",
        required=True,
        type=Path
    )

    analisador.add_argument(
        "--annotations",
        required=True,
        type=Path
    )

    analisador.add_argument(
        "--labels",
        required=True,
        type=Path
    )

    analisador.add_argument(
        "--output",
        required=True,
        type=Path
    )

    return analisador.parse_args()


def main() -> None:
    argumentos = configurar_argumentos()

    resumo = executar_experimentos_ablacao(
        argumentos.input,
        argumentos.annotations,
        argumentos.labels,
        argumentos.output
    )

    print(
        json.dumps(
            resumo,
            ensure_ascii=False,
            indent=4
        )
    )


if __name__ == "__main__":
    main()
