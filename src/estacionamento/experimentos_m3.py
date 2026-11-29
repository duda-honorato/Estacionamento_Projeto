import argparse
import csv
import json
from pathlib import Path

from .classificador_m3 import ATRIBUTOS_M3, prever_amostras, treinar_classificador_centroides
from .experimentos import carregar_amostras, extrair, melhor_limiar, metricas
from .processamento import Parametros


def calcular_mae_contagem(registros: list[dict], nome_previsao: str) -> tuple[float, list[dict]]:
    imagens = sorted({registro["imagem"] for registro in registros})
    resultados_por_imagem = []

    for nome_imagem in imagens:
        registros_imagem = [
            registro for registro in registros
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


def avaliar_loio_m3(linhas: list[dict]) -> tuple[list[dict], dict]:
    imagens = sorted({linha["imagem"] for linha in linhas})
    previsoes_finais = []

    for imagem_avaliacao in imagens:
        amostras_treinamento = [
            linha for linha in linhas
            if linha["imagem"] != imagem_avaliacao
        ]
        amostras_avaliacao = [
            linha for linha in linhas
            if linha["imagem"] == imagem_avaliacao
        ]

        limiar_baseline = melhor_limiar(
            [linha["densidade_bordas"] for linha in amostras_treinamento],
            [int(linha["ocupada"]) for linha in amostras_treinamento]
        )

        previsoes_baseline = [
            int(linha["densidade_bordas"] >= limiar_baseline)
            for linha in amostras_avaliacao
        ]

        modelo_m3 = treinar_classificador_centroides(
            amostras_treinamento,
            ATRIBUTOS_M3
        )
        previsoes_m3 = prever_amostras(
            amostras_avaliacao,
            modelo_m3
        )

        for indice, amostra in enumerate(amostras_avaliacao):
            previsoes_finais.append({
                "imagem": amostra["imagem"],
                "vaga_id": amostra["vaga_id"],
                "ocupada_referencia": int(amostra["ocupada"]),
                "baseline_limiar_treino": float(limiar_baseline),
                "baseline_prevista": previsoes_baseline[indice],
                "m3_prevista": previsoes_m3[indice],
            })

    referencias = [registro["ocupada_referencia"] for registro in previsoes_finais]
    previsoes_baseline = [registro["baseline_prevista"] for registro in previsoes_finais]
    previsoes_m3 = [registro["m3_prevista"] for registro in previsoes_finais]

    metricas_baseline = metricas(referencias, previsoes_baseline)
    metricas_m3 = metricas(referencias, previsoes_m3)

    matriz_baseline = {
        "VP": sum(real == 1 and previsto == 1 for real, previsto in zip(referencias, previsoes_baseline)),
        "FP": sum(real == 0 and previsto == 1 for real, previsto in zip(referencias, previsoes_baseline)),
        "FN": sum(real == 1 and previsto == 0 for real, previsto in zip(referencias, previsoes_baseline)),
        "VN": sum(real == 0 and previsto == 0 for real, previsto in zip(referencias, previsoes_baseline)),
    }
    matriz_m3 = {
        "VP": sum(real == 1 and previsto == 1 for real, previsto in zip(referencias, previsoes_m3)),
        "FP": sum(real == 0 and previsto == 1 for real, previsto in zip(referencias, previsoes_m3)),
        "FN": sum(real == 1 and previsto == 0 for real, previsto in zip(referencias, previsoes_m3)),
        "VN": sum(real == 0 and previsto == 0 for real, previsto in zip(referencias, previsoes_m3)),
    }
    mae_baseline, contagens_baseline = calcular_mae_contagem(
        previsoes_finais,
        "baseline_prevista"
    )
    mae_m3, contagens_m3 = calcular_mae_contagem(
        previsoes_finais,
        "m3_prevista"
    )

    contagens_por_imagem = []
    for resultado_baseline, resultado_m3 in zip(contagens_baseline, contagens_m3):
        contagens_por_imagem.append({
            "imagem": resultado_baseline["imagem"],
            "ocupadas_reais": resultado_baseline["ocupadas_reais"],
            "baseline_ocupadas_previstas": resultado_baseline["ocupadas_previstas"],
            "baseline_erro_absoluto": resultado_baseline["erro_absoluto_contagem"],
            "m3_ocupadas_previstas": resultado_m3["ocupadas_previstas"],
            "m3_erro_absoluto": resultado_m3["erro_absoluto_contagem"],
        })

    resumo = {
        "protocolo": "Leave-One-Image-Out (LOIO)",
        "quantidade_imagens": len(imagens),
        "quantidade_amostras": len(previsoes_finais),
        "baseline_m2": {
            **metricas_baseline,
            "matriz_confusao": matriz_baseline,
            "mae_contagem_por_imagem": mae_baseline,
        },
        "solucao_m3": {
            **metricas_m3,
            "matriz_confusao": matriz_m3,
            "mae_contagem_por_imagem": mae_m3,
        },
        "limitacao": (
            "Avaliação exploratória com cinco imagens. O protocolo separa uma imagem "
            "inteira por rodada, mas não comprova generalização para outras câmeras, "
            "sessões ou estacionamentos."
        ),
    }

    return previsoes_finais, {
        "resumo": resumo,
        "contagens_por_imagem": contagens_por_imagem,
    }


def salvar_csv(caminho: Path, registros: list[dict]) -> None:
    if not registros:
        raise ValueError("Não há registros para salvar.")

    caminho.parent.mkdir(parents=True, exist_ok=True)

    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=list(registros[0].keys())
        )
        escritor.writeheader()
        escritor.writerows(registros)


def executar_experimentos_m3(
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
    linhas_caracteristicas = extrair(amostras, parametros)
    previsoes, resultados = avaliar_loio_m3(linhas_caracteristicas)

    diretorio_saida.mkdir(parents=True, exist_ok=True)

    salvar_csv(
        diretorio_saida / "caracteristicas_m3.csv",
        linhas_caracteristicas
    )
    salvar_csv(
        diretorio_saida / "previsoes_loio.csv",
        previsoes
    )
    salvar_csv(
        diretorio_saida / "contagem_por_imagem.csv",
        resultados["contagens_por_imagem"]
    )

    caminho_resumo = diretorio_saida / "metricas_comparacao.json"
    with caminho_resumo.open("w", encoding="utf-8") as arquivo:
        json.dump(
            resultados["resumo"],
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    caminho_configuracao = diretorio_saida / "configuracao_m3.json"
    with caminho_configuracao.open("w", encoding="utf-8") as arquivo:
        json.dump(
            {
                "metodo": "Classificador por centroides com distância euclidiana",
                "normalizacao": "Média e desvio-padrão calculados somente no conjunto de treinamento de cada rodada",
                "atributos": ATRIBUTOS_M3,
                "textura": "GLCM simétrica, quantização em 16 níveis, deslocamentos horizontal e vertical",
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
            },
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    return resultados["resumo"]


def configurar_argumentos() -> argparse.Namespace:
    analisador = argparse.ArgumentParser(
        description="Compara o baseline da M2 com a solução de características da M3."
    )
    analisador.add_argument("--input", required=True, type=Path)
    analisador.add_argument("--annotations", required=True, type=Path)
    analisador.add_argument("--labels", required=True, type=Path)
    analisador.add_argument("--output", required=True, type=Path)
    return analisador.parse_args()


def main() -> None:
    argumentos = configurar_argumentos()
    resumo = executar_experimentos_m3(
        argumentos.input,
        argumentos.annotations,
        argumentos.labels,
        argumentos.output
    )
    print(json.dumps(resumo, ensure_ascii=False, indent=4))


if __name__ == "__main__":
    main()
