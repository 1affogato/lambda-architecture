"""Pruebas del puerto de PostgreSQL usado por el launcher.

No requieren Docker ni una base de datos real: comprueban el parseo de
``DB_PORT`` y el chequeo TCP que usa el panel de control.
"""

import os
import socket
import unittest
from unittest.mock import patch

from main_launcher import LambdaCommandCenter, _leer_puerto_postgres


class TestPuertoPostgres(unittest.TestCase):
    def test_lee_puerto_configurado(self):
        with patch.dict(os.environ, {"DB_PORT": "5433"}):
            self.assertEqual(_leer_puerto_postgres(), 5433)

    def test_usa_respaldo_si_falta(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DB_PORT", None)
            self.assertEqual(_leer_puerto_postgres(), 5432)

    def test_usa_respaldo_si_no_es_numero(self):
        with patch.dict(os.environ, {"DB_PORT": "abc"}):
            self.assertEqual(_leer_puerto_postgres(), 5432)

    def test_rechaza_puerto_fuera_de_rango(self):
        with patch.dict(os.environ, {"DB_PORT": "70000"}):
            self.assertEqual(_leer_puerto_postgres(), 5432)


class TestCheckPort(unittest.TestCase):
    def test_detecta_puerto_abierto(self):
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.bind(("127.0.0.1", 0))
        servidor.listen(1)
        puerto = servidor.getsockname()[1]
        try:
            self.assertTrue(LambdaCommandCenter.check_port("127.0.0.1", puerto))
        finally:
            servidor.close()

    def test_detecta_puerto_cerrado(self):
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.bind(("127.0.0.1", 0))
        puerto = servidor.getsockname()[1]
        servidor.close()
        self.assertFalse(LambdaCommandCenter.check_port("127.0.0.1", puerto))


if __name__ == "__main__":
    unittest.main()
