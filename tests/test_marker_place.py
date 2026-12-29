import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


def places(features, vehicles):
    """Where app.js puts each vehicle's marker, given these drawn lines."""
    app = (ROOT / "public/app.js").read_text(encoding="utf-8")
    source, = re.findall(r"^const TRACK_REACH.*?^}$", app, re.M | re.S)
    script = f"""{source}
        const {{lineFeatures, vehicles}} = JSON.parse(require("fs").readFileSync(0, "utf8"));
        console.log(JSON.stringify(vehicles.map(markerPlace)));"""
    result = subprocess.run([NODE, "-e", script], check=True, capture_output=True, encoding="utf-8",
                            input=json.dumps({"lineFeatures": features, "vehicles": vehicles}))
    return json.loads(result.stdout)


def line(codes, *points):
    return {"properties": {"line": codes[0], "service_ids": codes},
            "geometry": {"type": "LineString", "coordinates": points}}


@unittest.skipUnless(NODE, "needs Node.js")
class MarkerPlaceTests(unittest.TestCase):
    # An east-west line. 0.0001 degrees of latitude is about 11 metres.
    track = line(["T1", "BMT"], [151.0, -33.9], [151.01, -33.9])

    def check(self, vehicle, lon, lat, features=None):
        place, = places(features or [self.track], [vehicle])
        self.assertAlmostEqual(place[0], lon, 6)
        self.assertAlmostEqual(place[1], lat, 6)

    def test_nearby_train_sits_on_its_line(self):
        for code in ("T1", "BMT"):
            self.check({"line": code, "lon": 151.005, "lat": -33.9002}, 151.005, -33.9)

    def test_train_past_the_end_sits_on_the_last_point(self):
        self.check({"line": "T1", "lon": 151.0101, "lat": -33.9}, 151.01, -33.9)

    def test_distant_train_stays_where_it_is(self):
        self.check({"line": "T1", "lon": 151.005, "lat": -33.9004}, 151.005, -33.9004)

    def test_train_ignores_other_lines(self):
        self.check({"line": "T2", "lon": 151.005, "lat": -33.9001}, 151.005, -33.9001)
        self.check({"line": None, "lon": 151.005, "lat": -33.9001}, 151.005, -33.9001)

    def test_nearest_track_wins(self):
        other = line(["T1"], [151.0, -33.9003], [151.01, -33.9003])
        self.check({"line": "T1", "lon": 151.005, "lat": -33.9002}, 151.005, -33.9003, [self.track, other])

    def test_olympic_park_train_moves_to_the_drawn_platform_track(self):
        features = json.loads((ROOT / "public/service-corridors.geojson").read_bytes())["features"]
        reported = {"line": "T7", "lon": 151.07072, "lat": -33.84603}
        (lon, lat), = places(features, [reported])
        moved = ((lon - reported["lon"]) * 93000, (lat - reported["lat"]) * 111320)
        self.assertTrue(10 < (moved[0] ** 2 + moved[1] ** 2) ** 0.5 < 20)


if __name__ == "__main__":
    unittest.main()
