"""
A service for providing airports
"""
from pathlib import Path

import pandas as pd

from airport import Airport


class AirportService:
    """
    A module for getting the airports
    """

    airports = None

    def __init__(self, csv_filename=None):
        """Load the bundled data by default or use the caller's CSV path."""
        if csv_filename is None:
            csv_filename = Path(__file__).resolve().with_name('airports.csv')
        self.airports = self.read_airports_from_csv(csv_filename)

    @classmethod
    def read_airports_from_csv(cls, csv_filename):
        """
        Read airports from specified csv file
        """
        airports_df = pd.read_csv(csv_filename)
        airports = []

        for row in airports_df.itertuples(index=False, name="Airport"):
            airports.append(
                Airport(
                    row.icao,
                    row.latitude,
                    row.longitude,
                    row.city
                )
            )

        return airports

    def get_airports(self):
        """
        Get list of available airports
        """
        return self.airports

    def get_airport(self, icao):
        """Get airport by ICAO code"""
        for airport in self.airports:
            if airport.icao == icao:
                return airport
        return None
