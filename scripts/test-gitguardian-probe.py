#!/usr/bin/env python3
"""
Unit Tests para scripts/manage_gitguardian.py:
Valida aislamiento por repositorio (evitando fallos cruzados por otros repos del workspace),
política fail-closed ante incidentes sin metadatos de origen, redacción Zero-Secrets
y timeout HTTP estricto (<= 10s).
"""
import os
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.manage_gitguardian import (
    DEFAULT_HTTP_TIMEOUT,
    classify_incidents_by_repo,
    extract_incident_repos,
    matches_target_repo,
    redact_incident_secrets,
)


class TestExtractIncidentRepos(unittest.TestCase):
    """Pruebas unitarias para extract_incident_repos."""

    def test_extrae_de_source_full_name(self):
        """Debe extraer el nombre del repositorio desde occurrences[].source.full_name."""
        incident = {
            "id": 101,
            "occurrences": [
                {"source": {"full_name": "merolhack/xeon-nexus-sentinel"}},
                {"source": {"full_name": "mach-playbook/mach-playbook.github.io"}},
            ],
        }
        fetch_detail = Mock()
        repos = extract_incident_repos("token", incident, fetch_detail_fn=fetch_detail)
        self.assertEqual(
            repos,
            ["merolhack/xeon-nexus-sentinel", "mach-playbook/mach-playbook.github.io"],
        )
        fetch_detail.assert_not_called()

    def test_extrae_de_occurrence_url(self):
        """Debe extraer owner/repo desde occurrences[].url cuando falta source.full_name."""
        incident = {
            "id": 102,
            "occurrences": [
                {
                    "url": "https://github.com/merolhack/xeon-nexus-sentinel/commit/fb375cc#diff-123"
                }
            ],
        }
        fetch_detail = Mock()
        repos = extract_incident_repos("token", incident, fetch_detail_fn=fetch_detail)
        self.assertEqual(repos, ["merolhack/xeon-nexus-sentinel"])
        fetch_detail.assert_not_called()

    def test_fallback_a_fetch_detail_cuando_occurrences_vacio(self):
        """Cuando el listado devuelve occurrences vacío, debe consultar fetch_detail_fn."""
        incident = {"id": 41427444, "occurrences": []}
        fetch_detail = Mock(return_value=["merolhack/xeon-nexus-sentinel"])
        repos = extract_incident_repos("token", incident, fetch_detail_fn=fetch_detail)
        self.assertEqual(repos, ["merolhack/xeon-nexus-sentinel"])
        fetch_detail.assert_called_once_with("token", incident)


class TestClassifyIncidentsByRepo(unittest.TestCase):
    """Pruebas unitarias para aislamiento por repositorio y fail-closed."""

    def test_incidente_externo_no_contamina_mach_playbook(self):
        """Un incidente en merolhack/xeon-nexus-sentinel va a external_incidents, no a repo_incidents."""
        incident = {
            "id": 41427444,
            "occurrences": [{"source": {"full_name": "merolhack/xeon-nexus-sentinel"}}],
        }
        repo_inc, ext_inc = classify_incidents_by_repo(
            "token", [incident], repo_filter="mach-playbook", fetch_detail_fn=Mock(return_value=[])
        )
        self.assertEqual(len(repo_inc), 0)
        self.assertEqual(len(ext_inc), 1)
        self.assertIs(ext_inc[0], incident)

    def test_incidente_propio_detectado_en_mach_playbook(self):
        """Un incidente en mach-playbook/mach-playbook.github.io o merolhack/mach-playbook bloquea CI."""
        inc_org = {
            "id": 201,
            "occurrences": [{"source": {"full_name": "mach-playbook/mach-playbook.github.io"}}],
        }
        inc_legacy = {
            "id": 202,
            "occurrences": [{"source": {"full_name": "merolhack/mach-playbook"}}],
        }
        repo_inc, ext_inc = classify_incidents_by_repo(
            "token",
            [inc_org, inc_legacy],
            repo_filter="mach-playbook",
            fetch_detail_fn=Mock(return_value=[]),
        )
        self.assertEqual(len(repo_inc), 2)
        self.assertEqual(len(ext_inc), 0)

    def test_fail_closed_cuando_origen_es_desconocido(self):
        """Si la API no devuelve repositorio de origen, por seguridad se clasifica en repo_incidents."""
        inc_unknown = {"id": 301, "occurrences": []}
        repo_inc, ext_inc = classify_incidents_by_repo(
            "token",
            [inc_unknown],
            repo_filter="mach-playbook",
            fetch_detail_fn=Mock(return_value=[]),
        )
        self.assertEqual(len(repo_inc), 1)
        self.assertEqual(len(ext_inc), 0)
        self.assertTrue(matches_target_repo([], repo_filter="mach-playbook"))


class TestSecurityAndTimeoutGuards(unittest.TestCase):
    """Verifica guardias Zero-Secrets y Anti-Hang."""

    def test_default_http_timeout_cumple_anti_hang(self):
        """DEFAULT_HTTP_TIMEOUT debe ser explicito y <= 10 segundos."""
        self.assertGreaterEqual(DEFAULT_HTTP_TIMEOUT, 5)
        self.assertLessEqual(DEFAULT_HTTP_TIMEOUT, 10)

    def test_redact_incident_secrets_elimina_matches_y_hash(self):
        """redact_incident_secrets nunca debe exponer matches ni secret_hash."""
        raw = {
            "id": 41427444,
            "secret_hash": "super-sensitive-hash",
            "occurrences": [
                {
                    "filepath": ".env.example",
                    "matches": [{"match": "RAW_SECRET_VALUE"}],
                }
            ],
        }
        redacted = redact_incident_secrets(raw)
        self.assertNotIn("secret_hash", redacted)
        self.assertNotIn("matches", redacted["occurrences"][0])
        self.assertEqual(redacted["occurrences"][0]["filepath"], ".env.example")


if __name__ == "__main__":
    unittest.main(verbosity=2)
