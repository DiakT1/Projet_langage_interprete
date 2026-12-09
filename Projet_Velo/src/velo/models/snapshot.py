# src/velo/models/snapshot.py
class Snapshot:
    def __init__(self, timestamp, stations, last_updated):
        self.timestamp = timestamp
        self.stations = stations
        self.last_updated = last_updated