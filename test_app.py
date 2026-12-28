"""Integration tests for the Bottle web application."""

import json
import subprocess
import sys
from pathlib import Path
from wsgiref.util import setup_testing_defaults

import pytest
from bottle import default_app

import app


def test_app_imports_from_another_directory(tmp_path):
    project_root = Path(__file__).resolve().parent
    script = """\
import sys
sys.path.insert(0, sys.argv[1])
import app
assert app.AIRPORT_SERVICE.get_airport('NZCH') is not None
"""
    result = subprocess.run(
        [sys.executable, '-c', script, str(project_root)],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr


def get_response(path):
    """Send a GET request to the imported Bottle application."""
    environ = {}
    setup_testing_defaults(environ)
    environ['PATH_INFO'] = path
    environ['REQUEST_METHOD'] = 'GET'
    response_status = None

    def start_response(status, _headers, _exc_info=None):
        nonlocal response_status
        response_status = status

    response_body = b''.join(default_app()(environ, start_response))
    return response_status, response_body


def test_unknown_airport_returns_not_found():
    """Unknown ICAO codes are missing resources."""
    status, _ = get_response('/airports/XXXX')
    assert status == '404 Not Found'


@pytest.mark.parametrize('icao', ['NZCH', 'nzch', 'NzCh'])
def test_airport_lookup_is_case_insensitive(icao):
    """A known ICAO code returns the same GeoJSON point in any case."""
    status, body = get_response(f'/airports/{icao}')
    assert status == '200 OK'
    feature = json.loads(body)
    assert feature['type'] == 'Feature'
    assert feature['geometry']['type'] == 'Point'
    assert feature['properties']['city'] == 'Christchurch'


def test_imported_app_serves_flight_schedule():
    """The imported WSGI application has initialized route dependencies."""
    assert app.AIRPORT_SERVICE is not None
    response_status, response_body = get_response('/flightschedule')
    payload = json.loads(response_body)

    assert response_status == '200 OK'
    assert payload['type'] == 'FeatureCollection'
    assert payload['features']
