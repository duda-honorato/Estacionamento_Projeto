import cv2
import numpy as np


NIVEIS_QUANTIZACAO_GLCM = 16


def extrair_caracteristicas_cor_hsv(roi: np.ndarray) -> dict[str, float]:
    if roi is None or roi.size == 0:
        raise ValueError("A região de interesse não pode estar vazia.")

    if roi.ndim != 3 or roi.shape[2] != 3:
        raise ValueError("A região de interesse deve possuir três canais BGR.")

    imagem_hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    canal_saturacao = imagem_hsv[:, :, 1].astype(np.float64)
    canal_valor = imagem_hsv[:, :, 2].astype(np.float64)

    return {
        "hsv_media_saturacao": float(np.mean(canal_saturacao) / 255.0),
        "hsv_desvio_saturacao": float(np.std(canal_saturacao) / 255.0),
        "hsv_media_valor": float(np.mean(canal_valor) / 255.0),
        "hsv_desvio_valor": float(np.std(canal_valor) / 255.0),
    }


def calcular_matriz_coocorrencia(
    imagem_cinza: np.ndarray,
    niveis_quantizacao: int = NIVEIS_QUANTIZACAO_GLCM
) -> np.ndarray:
    if imagem_cinza is None or imagem_cinza.size == 0:
        raise ValueError("A imagem em níveis de cinza não pode estar vazia.")

    if imagem_cinza.ndim != 2:
        raise ValueError("A imagem para GLCM deve possuir apenas um canal.")

    if niveis_quantizacao < 2 or niveis_quantizacao > 256:
        raise ValueError("A quantização deve estar entre 2 e 256 níveis.")

    imagem_quantizada = (
        imagem_cinza.astype(np.uint16) * niveis_quantizacao // 256
    ).astype(np.uint8)

    matriz_coocorrencia = np.zeros(
        (niveis_quantizacao, niveis_quantizacao),
        dtype=np.float64
    )

    pares_direita_origem = imagem_quantizada[:, :-1].ravel()
    pares_direita_destino = imagem_quantizada[:, 1:].ravel()
    pares_abaixo_origem = imagem_quantizada[:-1, :].ravel()
    pares_abaixo_destino = imagem_quantizada[1:, :].ravel()

    for valores_origem, valores_destino in (
        (pares_direita_origem, pares_direita_destino),
        (pares_abaixo_origem, pares_abaixo_destino),
    ):
        indices = valores_origem * niveis_quantizacao + valores_destino
        contagens = np.bincount(
            indices,
            minlength=niveis_quantizacao * niveis_quantizacao
        )
        matriz_direcao = contagens.reshape(
            niveis_quantizacao,
            niveis_quantizacao
        )
        matriz_coocorrencia += matriz_direcao
        matriz_coocorrencia += matriz_direcao.T

    soma_coocorrencias = float(np.sum(matriz_coocorrencia))

    if soma_coocorrencias == 0:
        return matriz_coocorrencia

    return matriz_coocorrencia / soma_coocorrencias


def extrair_caracteristicas_textura_glcm(
    roi: np.ndarray,
    niveis_quantizacao: int = NIVEIS_QUANTIZACAO_GLCM
) -> dict[str, float]:
    if roi is None or roi.size == 0:
        raise ValueError("A região de interesse não pode estar vazia.")

    if roi.ndim == 3:
        imagem_cinza = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    elif roi.ndim == 2:
        imagem_cinza = roi
    else:
        raise ValueError("A região de interesse possui formato inválido.")

    matriz_coocorrencia = calcular_matriz_coocorrencia(
        imagem_cinza,
        niveis_quantizacao
    )

    indices_niveis = np.arange(niveis_quantizacao, dtype=np.float64)
    diferencas = indices_niveis[:, np.newaxis] - indices_niveis[np.newaxis, :]
    diferencas_absolutas = np.abs(diferencas)
    diferencas_quadradas = diferencas ** 2

    contraste = float(np.sum(matriz_coocorrencia * diferencas_quadradas))
    homogeneidade = float(
        np.sum(matriz_coocorrencia / (1.0 + diferencas_quadradas))
    )
    energia = float(np.sum(matriz_coocorrencia ** 2))

    return {
        "glcm_contraste": contraste,
        "glcm_homogeneidade": homogeneidade,
        "glcm_energia": energia,
    }


def extrair_caracteristicas_m3(
    roi: np.ndarray,
    densidade_bordas: float,
    desvio_padrao: float
) -> dict[str, float]:
    caracteristicas_cor = extrair_caracteristicas_cor_hsv(roi)
    caracteristicas_textura = extrair_caracteristicas_textura_glcm(roi)

    return {
        "densidade_bordas": float(densidade_bordas),
        "desvio_padrao": float(desvio_padrao),
        **caracteristicas_cor,
        **caracteristicas_textura,
    }
