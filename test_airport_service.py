from pathlib import Path
from shutil import copyfile

import pytest

from airport_service import AirportService


def test_init():
    service = AirportService()
    assert(len(service.airports) == 13)


def test_get_airports():
    service = AirportService()
    airports = service.get_airports()
    assert(len(airports) == 13)


def test_get_airport():
    service = AirportService()
    airport = service.get_airport('NZCH')
    assert(airport.icao == 'NZCH')
    assert(airport.city == 'Christchurch')


def test_bundled_and_explicit_csv_paths_from_another_directory(tmp_path, monkeypatch):
    override = tmp_path / 'airports.csv'
    copyfile(Path(__file__).with_name('small.csv'), override)
    monkeypatch.chdir(tmp_path)

    assert len(AirportService().get_airports()) == 13

    for csv_filename in (override.name, override):
        airports = AirportService(csv_filename).get_airports()
        assert [airport.icao for airport in airports] == ['NZCH', 'NZAA']


def test_missing_explicit_csv_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        AirportService(tmp_path / 'missing.csv')
