import json
from dataclasses import asdict
from pathlib import Path

from estacionamento.pipeline import ATRIBUTOS, limiar_baseline
from estacionamento.processamento import Parametros

CAMINHO = Path(__file__).resolve().parent.parent / "config" / "baseline_congelado.json"


def carregar():
    with CAMINHO.open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def test_parametros_padrao_iguais_ao_baseline_congelado():
    assert asdict(Parametros()) == carregar()["parametros"]


def test_atributo_do_baseline_existe():
    assert carregar()["classificador"]["atributo"] in ATRIBUTOS


def test_limiar_padrao_da_cli_igual_ao_baseline():
    assert limiar_baseline() == carregar()["classificador"]["limiar_m2"]


def test_interface_usa_exatamente_o_baseline():
    from interface import PADROES

    config = carregar()
    parametros = config["parametros"]
    classificador = config["classificador"]

    assert PADROES["blur"] == parametros["blur"]
    assert PADROES["canny_min"] == parametros["canny_min"]
    assert PADROES["canny_max"] == parametros["canny_max"]
    assert PADROES["kernel_fechamento"] == parametros["kernel_fechamento"]
    assert PADROES["kernel_abertura"] == parametros["kernel_abertura"]
    assert PADROES["area_minima"] == parametros["area_minima_componente"]
    assert PADROES["clahe"] == parametros["usar_clahe"]
    assert PADROES["sem_morfologia"] == (not parametros["usar_morfologia"])
    assert PADROES["atributo"] == classificador["atributo"]
    assert float(PADROES["limiar"].replace(",", ".")) == classificador["limiar_m2"]
