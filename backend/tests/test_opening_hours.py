from datetime import datetime

from recommendation.opening_hours import is_open


def test_is_open_dentro_do_intervalo():
    hours = {"monday": ["11:00", "19:00"]}

    assert is_open(hours, day_of_week="monday", time="12:30") is True


def test_is_open_fora_do_intervalo():
    hours = {"monday": ["11:00", "19:00"]}

    assert is_open(hours, day_of_week="monday", time="20:00") is False
    assert is_open(hours, day_of_week="monday", time="19:00") is False


def test_is_open_aceita_dois_turnos():
    hours = {"monday": ["11:00", "15:00", "18:00", "23:00"]}

    assert is_open(hours, day_of_week="monday", time="12:00") is True
    assert is_open(hours, day_of_week="monday", time="16:00") is False
    assert is_open(hours, day_of_week="monday", time="20:00") is True


def test_is_open_lista_vazia_e_fechado():
    assert is_open({"sunday": []}, day_of_week="sunday", time="12:00") is False


def test_is_open_reconhece_24h_nos_dois_formatos():
    assert is_open({"sunday": ["24h"]}, day_of_week="sunday", time="03:00") is True
    assert is_open({"sunday": "24h"}, day_of_week="sunday", time="03:00") is True


def test_is_open_atravessa_meia_noite():
    hours = {"friday": ["18:00", "02:00"]}

    assert is_open(hours, day_of_week="friday", time="01:00") is True
    assert is_open(hours, day_of_week="friday", time="03:00") is False


def test_is_open_dia_ausente_e_indisponivel():
    assert is_open({"monday": ["11:00", "19:00"]}, day_of_week="tuesday") is None


def test_is_open_usa_o_dia_atual_quando_nao_informado():
    monday = datetime(2026, 11, 23, 12, 0)

    assert is_open({"monday": ["11:00", "19:00"]}, now=monday) is True


def test_is_open_sem_dado_e_indisponivel():
    assert is_open(None) is None


def test_is_open_lista_malformada_e_indisponivel():
    assert is_open({"monday": ["11:00"]}, day_of_week="monday") is None
