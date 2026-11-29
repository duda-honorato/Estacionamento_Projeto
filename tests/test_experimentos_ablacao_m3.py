
import pytest

from estacionamento import experimentos_ablacao_m3


def test_calcular_mae_contagem_retorna_erro_medio_por_imagem():
    registros = [
        {
            "imagem": "0.png",
            "ocupada_referencia": 1,
            "modelo_previsto": 1,
        },
        {
            "imagem": "0.png",
            "ocupada_referencia": 0,
            "modelo_previsto": 1,
        },
        {
            "imagem": "1.png",
            "ocupada_referencia": 1,
            "modelo_previsto": 0,
        },
        {
            "imagem": "1.png",
            "ocupada_referencia": 0,
            "modelo_previsto": 0,
        },
    ]

    erro_medio, resultados = (
        experimentos_ablacao_m3.calcular_mae_contagem(
            registros,
            "modelo_previsto"
        )
    )

    assert erro_medio == 1.0
    assert len(resultados) == 2
    assert resultados[0]["imagem"] == "0.png"
    assert resultados[0]["erro_absoluto_contagem"] == 1
    assert resultados[1]["imagem"] == "1.png"
    assert resultados[1]["erro_absoluto_contagem"] == 1


def test_calcular_mae_contagem_rejeita_lista_vazia():
    with pytest.raises(ValueError):
        experimentos_ablacao_m3.calcular_mae_contagem(
            [],
            "modelo_previsto"
        )


def test_calcular_matriz_confusao_retorna_quatro_resultados():
    referencias = [1, 1, 1, 0, 0, 0]
    previsoes = [1, 0, 1, 1, 0, 0]

    matriz = experimentos_ablacao_m3.calcular_matriz_confusao(
        referencias,
        previsoes
    )

    assert matriz["VP"] == 2
    assert matriz["FP"] == 1
    assert matriz["FN"] == 1
    assert matriz["VN"] == 2


def test_calcular_matriz_confusao_rejeita_tamanhos_diferentes():
    with pytest.raises(ValueError):
        experimentos_ablacao_m3.calcular_matriz_confusao(
            [1, 0, 1],
            [1, 0]
        )


def test_avaliar_loio_ablacao_rejeita_lista_vazia():
    with pytest.raises(ValueError):
        experimentos_ablacao_m3.avaliar_loio_ablacao([])


def test_avaliar_loio_ablacao_separa_imagem_de_avaliacao(
    monkeypatch
):
    linhas = [
        {
            "imagem": "0.png",
            "vaga_id": "vaga_01",
            "ocupada": 1,
            "densidade_bordas": 0.8,
        },
        {
            "imagem": "0.png",
            "vaga_id": "vaga_02",
            "ocupada": 0,
            "densidade_bordas": 0.2,
        },
        {
            "imagem": "1.png",
            "vaga_id": "vaga_01",
            "ocupada": 1,
            "densidade_bordas": 0.7,
        },
        {
            "imagem": "1.png",
            "vaga_id": "vaga_02",
            "ocupada": 0,
            "densidade_bordas": 0.1,
        },
    ]

    imagens_utilizadas_no_treinamento = []

    def simular_melhor_limiar(valores, referencias):
        return 0.5

    def simular_treinamento(amostras_treinamento, atributos):
        imagens_treinamento = {
            amostra["imagem"]
            for amostra in amostras_treinamento
        }

        imagens_utilizadas_no_treinamento.append(
            imagens_treinamento
        )

        return {
            "atributos": atributos,
        }

    def simular_previsoes(amostras_avaliacao, modelo):
        return [
            int(amostra["densidade_bordas"] >= 0.5)
            for amostra in amostras_avaliacao
        ]

    monkeypatch.setattr(
        experimentos_ablacao_m3,
        "melhor_limiar",
        simular_melhor_limiar
    )

    monkeypatch.setattr(
        experimentos_ablacao_m3,
        "treinar_classificador_centroides",
        simular_treinamento
    )

    monkeypatch.setattr(
        experimentos_ablacao_m3,
        "prever_amostras",
        simular_previsoes
    )

    previsoes, resultados = (
        experimentos_ablacao_m3.avaliar_loio_ablacao(linhas)
    )

    assert len(previsoes) == 4
    assert len(imagens_utilizadas_no_treinamento) == 8

    assert imagens_utilizadas_no_treinamento[0] == {"1.png"}
    assert imagens_utilizadas_no_treinamento[4] == {"0.png"}

    assert resultados["resumo"]["quantidade_imagens"] == 2
    assert resultados["resumo"]["quantidade_amostras"] == 4

    assert "baseline_m2" in resultados["resumo"]["resultados"]
    assert "estrutural" in resultados["resumo"]["resultados"]
    assert "estrutural_hsv" in resultados["resumo"]["resultados"]
    assert "estrutural_glcm" in resultados["resumo"]["resultados"]
    assert "m3_completo" in resultados["resumo"]["resultados"]
