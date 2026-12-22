from datetime import date

import pytest

from streamlit.testing.v1 import AppTest

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "dashboards" / "app.py")


def verificar_erros(app):

    assert not app.exception
    assert not app.error


def obter_indicador(app, nome):

    for metric in app.metric:

        if metric.label == nome:
            return metric.value

    raise AssertionError(
        f"Indicador nao encontrado: {nome}"
    )


def test_indicadores_executivos():

    app = AppTest.from_file(
        APP, default_timeout=60
    ).run()

    verificar_erros(app)

    assert obter_indicador(
        app, "Entregas"
    ) == "30.000"

    assert obter_indicador(
        app, "Viagens"
    ) == "8.000"

    assert obter_indicador(
        app, "Margem (%)"
    ) == "19,60%"

    assert obter_indicador(
        app, "OTIF"
    ) == "85,04%"


@pytest.mark.parametrize("pagina", [
    "Visão executiva",
    "Clientes",
    "Rotas",
    "Frota",
    "Simulações"
])
def test_navegacao(pagina):

    app = AppTest.from_file(
        APP, default_timeout=60
    ).run()

    app.radio[0].set_value(pagina).run()

    verificar_erros(app)

    assert len(app.metric) > 0 or len(app.dataframe) > 0


def test_filtro_estado():

    app = AppTest.from_file(
        APP, default_timeout=60
    ).run()

    app.multiselect[0].set_value(["SP"]).run()

    verificar_erros(app)

    entregas = obter_indicador(
        app, "Entregas"
    )

    quantidade = int(entregas.replace(".", ""))

    assert 0 < quantidade < 30000


def test_filtro_periodo():

    app = AppTest.from_file(
        APP, default_timeout=60
    ).run()

    app.date_input[0].set_value((
        date(2025, 1, 1),
        date(2025, 1, 31)
    )).run()

    verificar_erros(app)

    assert obter_indicador(
        app, "Entregas"
    ) == "2.103"


def test_simulacao_combustivel():

    app = AppTest.from_file(
        APP, default_timeout=60
    ).run()

    app.radio[0].set_value("Simulações").run()

    app.slider[0].set_value(5).run()

    verificar_erros(app)

    assert obter_indicador(
        app, "Economia no periodo"
    ) == "R$ 374,31 mil"

    assert obter_indicador(
        app, "Nova margem percentual"
    ) == "21,81%"
