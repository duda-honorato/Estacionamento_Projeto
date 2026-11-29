import numpy as np


ATRIBUTOS_M3 = [
    "densidade_bordas",
    "desvio_padrao",
    "hsv_media_saturacao",
    "hsv_desvio_saturacao",
    "hsv_media_valor",
    "hsv_desvio_valor",
    "glcm_contraste",
    "glcm_homogeneidade",
    "glcm_energia",
]


def converter_para_matriz(
    amostras: list[dict],
    atributos: list[str] = ATRIBUTOS_M3
) -> np.ndarray:
    if not amostras:
        raise ValueError("É necessário fornecer amostras para classificação.")

    matriz_caracteristicas = np.array(
        [
            [float(amostra[atributo]) for atributo in atributos]
            for amostra in amostras
        ],
        dtype=np.float64
    )

    if not np.all(np.isfinite(matriz_caracteristicas)):
        raise ValueError("As características devem possuir valores numéricos finitos.")

    return matriz_caracteristicas


def treinar_classificador_centroides(
    amostras_treinamento: list[dict],
    atributos: list[str] = ATRIBUTOS_M3
) -> dict:
    if not amostras_treinamento:
        raise ValueError("O conjunto de treinamento não pode estar vazio.")

    referencias = np.array(
        [int(amostra["ocupada"]) for amostra in amostras_treinamento],
        dtype=np.int32
    )

    classes_presentes = set(referencias.tolist())

    if classes_presentes != {0, 1}:
        raise ValueError(
            "O treinamento precisa conter exemplos das classes livre (0) e ocupada (1)."
        )

    matriz_caracteristicas = converter_para_matriz(
        amostras_treinamento,
        atributos
    )

    medias_treinamento = np.mean(matriz_caracteristicas, axis=0)
    desvios_treinamento = np.std(matriz_caracteristicas, axis=0)
    desvios_treinamento[desvios_treinamento == 0] = 1.0

    matriz_normalizada = (
        matriz_caracteristicas - medias_treinamento
    ) / desvios_treinamento

    centroides = {}

    for classe in (0, 1):
        amostras_classe = matriz_normalizada[referencias == classe]
        centroides[classe] = np.mean(amostras_classe, axis=0)

    return {
        "atributos": list(atributos),
        "medias_treinamento": medias_treinamento,
        "desvios_treinamento": desvios_treinamento,
        "centroide_livre": centroides[0],
        "centroide_ocupada": centroides[1],
    }


def prever_amostra(
    amostra: dict,
    modelo: dict
) -> int:
    atributos = modelo["atributos"]
    vetor_caracteristicas = np.array(
        [float(amostra[atributo]) for atributo in atributos],
        dtype=np.float64
    )

    if not np.all(np.isfinite(vetor_caracteristicas)):
        raise ValueError("A amostra possui características não numéricas ou inválidas.")

    vetor_normalizado = (
        vetor_caracteristicas - modelo["medias_treinamento"]
    ) / modelo["desvios_treinamento"]

    distancia_livre = float(
        np.linalg.norm(vetor_normalizado - modelo["centroide_livre"])
    )
    distancia_ocupada = float(
        np.linalg.norm(vetor_normalizado - modelo["centroide_ocupada"])
    )

    return int(distancia_ocupada < distancia_livre)


def prever_amostras(
    amostras: list[dict],
    modelo: dict
) -> list[int]:
    return [prever_amostra(amostra, modelo) for amostra in amostras]
