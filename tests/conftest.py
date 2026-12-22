"""Les tests ont besoin d'un vrai PostgreSQL : POSTGRES_TEST_URL désigne une base vide qui sera effacée."""
import os
from pathlib import Path
import sys

import psycopg
import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE), str(RACINE / "donnees")]
from outils.charger_postgresql import charger  # noqa: E402

URL = os.environ.get("POSTGRES_TEST_URL")


@pytest.fixture(scope="session")
def boutique():
    if not URL:
        pytest.skip("POSTGRES_TEST_URL n'est pas défini")
    return URL, *charger(URL, "petit", bavard=False)


@pytest.fixture
def pg(boutique):
    """Une transaction par test, annulée à la fin : chaque test part des mêmes données."""
    with psycopg.connect(boutique[0]) as cnx:
        yield cnx
        cnx.rollback()
