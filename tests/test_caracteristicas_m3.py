import cv2
import numpy as np
import pytest

from estacionamento.caracteristicas_m3 import (
    calcular_matriz_coocorrencia,
    extrair_caracteristicas_cor_hsv,
    extrair_caracteristicas_m3,
    extrair_caracteristicas_textura_glcm,
)
from estacionamento.classificador_m3 import (
    ATRIBUTOS_M3,
    prever_amostra,
    treinar_classificador_centroides,
)
from estacionamento.processamento import Parametros, processar_vaga


def criar_roi_livre() -> np.ndarray:
    return np.full((60, 50, 3), 90, dtype=np.uint8)


def criar_roi_ocupada() -> np.ndarray:
    roi = criar_roi_livre()
    cv2.rectangle(roi, (12, 8), (38, 52), (220, 220, 220), -1)
    cv2.rectangle(roi, (16, 16), (34, 26), (30, 30, 30), -1)
    return roi


def test_extrair_caracteristicas_cor_hsv_retorna_valores_normalizados() -> None:
    caracteristicas = extrair_caracteristicas_cor_hsv(criar_roi_ocupada())

    assert set(caracteristicas) == {
        "hsv_media_saturacao",
        "hsv_desvio_saturacao",
        "hsv_media_valor",
        "hsv_desvio_valor",
    }
    assert all(0.0 <= valor <= 1.0 for valor in caracteristicas.values())


def test_calcular_matriz_coocorrencia_retorna_matriz_normalizada() -> None:
    imagem_cinza = np.full((20, 20), 100, dtype=np.uint8)

    matriz = calcular_matriz_coocorrencia(imagem_cinza, 16)

    assert matriz.shape == (16, 16)
    assert np.sum(matriz) == pytest.approx(1.0)
    assert np.count_nonzero(matriz) == 1


def test_calcular_matriz_coocorrencia_rejeita_quantizacao_invalida() -> None:
    with pytest.raises(ValueError, match="entre 2 e 256"):
        calcular_matriz_coocorrencia(np.zeros((10, 10), dtype=np.uint8), 1)


def test_extrair_caracteristicas_textura_glcm_retorna_descritores() -> None:
    caracteristicas = extrair_caracteristicas_textura_glcm(criar_roi_ocupada())

    assert set(caracteristicas) == {
        "glcm_contraste",
        "glcm_homogeneidade",
        "glcm_energia",
    }
    assert caracteristicas["glcm_contraste"] >= 0.0
    assert 0.0 <= caracteristicas["glcm_homogeneidade"] <= 1.0
    assert 0.0 <= caracteristicas["glcm_energia"] <= 1.0


def test_extrair_caracteristicas_m3_combina_bordas_cor_e_textura() -> None:
    roi = criar_roi_ocupada()

    caracteristicas = extrair_caracteristicas_m3(
        roi,
        densidade_bordas=0.12,
        desvio_padrao=45.0
    )

    assert caracteristicas["densidade_bordas"] == 0.12
    assert caracteristicas["desvio_padrao"] == 45.0
    assert len(caracteristicas) == len(ATRIBUTOS_M3)


def test_processar_vaga_inclui_caracteristicas_m3_sem_remover_etapas() -> None:
    resultado = processar_vaga(criar_roi_ocupada(), Parametros())

    assert all(atributo in resultado.caracteristicas for atributo in ATRIBUTOS_M3)
    assert {"roi", "cinza", "bordas", "morfologia", "componentes"}.issubset(
        resultado.intermediarias
    )


def test_classificador_m3_separa_exemplos_sinteticos() -> None:
    amostras_treinamento = []

    for indice in range(4):
        amostra_livre = {atributo: 0.1 + indice * 0.001 for atributo in ATRIBUTOS_M3}
        amostra_livre["ocupada"] = 0
        amostras_treinamento.append(amostra_livre)

        amostra_ocupada = {atributo: 0.8 + indice * 0.001 for atributo in ATRIBUTOS_M3}
        amostra_ocupada["ocupada"] = 1
        amostras_treinamento.append(amostra_ocupada)

    modelo = treinar_classificador_centroides(amostras_treinamento)

    amostra_livre_teste = {atributo: 0.12 for atributo in ATRIBUTOS_M3}
    amostra_ocupada_teste = {atributo: 0.82 for atributo in ATRIBUTOS_M3}

    assert prever_amostra(amostra_livre_teste, modelo) == 0
    assert prever_amostra(amostra_ocupada_teste, modelo) == 1


def test_classificador_m3_exige_as_duas_classes() -> None:
    amostras_treinamento = [
        {**{atributo: 0.1 for atributo in ATRIBUTOS_M3}, "ocupada": 0}
    ]

    with pytest.raises(ValueError, match="precisa conter exemplos"):
        treinar_classificador_centroides(amostras_treinamento)
