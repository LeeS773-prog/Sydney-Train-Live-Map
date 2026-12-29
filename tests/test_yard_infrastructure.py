"""Verify the locally bundled, source-derived Rossmore track layer."""
import json
import unittest
from collections import defaultdict
from pathlib import Path

from test_physical_rail import NODE, run

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "public/infrastructure/rossmore.geojson"


class RossmoreDataTests(unittest.TestCase):
    def test_original_source_features_and_coordinates(self):
        features = json.loads(DATA.read_text())["features"]
        self.assertEqual(len(features), 56)
        self.assertEqual(len({f["id"] for f in features}), 56)
        coords = [c for f in features for c in f["geometry"]["coordinates"]]
        self.assertEqual(len(coords), 495)
        # Coordinate total checked against the original published query.
        checksum = sum(round(x * 1e6) + round(y * 1e6) for x, y in coords) % 2147483647
        self.assertEqual(checksum, 2006104913)
        self.assertTrue(all(f["geometry"]["type"] == "LineString" for f in features))
        self.assertTrue(all(f["id"] == f["properties"]["OBJECTID"] for f in features))

    def test_existing_tracks_connect_yard_to_station(self):
        graph = defaultdict(set)
        for f in json.loads(DATA.read_text())["features"]:
            coords = f["geometry"]["coordinates"]
            a, b = tuple(coords[0]), tuple(coords[-1])
            graph[a].add(b)
            graph[b].add(a)
        # Follow only supplied track endpoints. No synthetic connection.
        start = min(graph, key=lambda p: p[0])
        self.assertLess(start[0], 150.784)
        visited = {start}
        queue = [start]
        while queue:
            for p in graph[queue.pop()]:
                if p not in visited:
                    visited.add(p)
                    queue.append(p)
        self.assertTrue(any(p[0] > 150.808 for p in visited))


@unittest.skipUnless(NODE, "needs Node.js")
class YardLayerTests(unittest.TestCase):
    def test_separate_local_source_beneath_service_routes(self):
        result = run("""(() => {
          const calls = [];
          map = {addSource:(id,spec)=>calls.push({id,spec}),
                 addLayer:(spec,before)=>calls.push({spec,before})};
          state.basemap = "dark";
          addYardInfrastructure("labels");
          return calls;
        })()""", None)
        self.assertEqual(result[0]["id"], "yard-rossmore")
        self.assertEqual(result[0]["spec"]["data"], "/infrastructure/rossmore.geojson")
        self.assertIn("DCS Spatial Services", result[0]["spec"]["attribution"])
        layer = result[1]["spec"]
        self.assertEqual(layer["minzoom"], 8)
        self.assertEqual(layer["maxzoom"], 17)
        self.assertEqual(layer["paint"]["line-color"], "#a1a1aa")
        self.assertEqual(result[1]["before"], "labels")
        self.assertEqual(layer["paint"]["line-opacity"][-1], 0)
        self.assertIn(0.90, layer["paint"]["line-opacity"])


if __name__ == "__main__":
    unittest.main()
