"""Physical railway styling is distinct from the service-route overlay."""
import json
import subprocess
import unittest

from app_js import APP, NODE


RUNNER = """
const fs = require("fs"), vm = require("vm");
const {app, expression, input} = JSON.parse(fs.readFileSync(0, "utf8"));
const context = vm.createContext({
  URLSearchParams, URL, console, input,
  location: {search: "", hash: "", href: "http://localhost/"},
  localStorage: {getItem: () => null, setItem() {}},
});
vm.runInContext(app.slice(0, app.lastIndexOf("main();")), context);
console.log(JSON.stringify(vm.runInContext(expression, context)));
"""


def run(expression, data):
    result = subprocess.run([NODE, "-e", RUNNER], check=True, capture_output=True,
                            encoding="utf-8", input=json.dumps({
                                "app": APP.read_text(), "expression": expression, "input": data,
                            }))
    return json.loads(result.stdout)


def rail(id, service=False, **kw):
    filt = ["==", ["get", "class"], "rail"]
    if service:
        filt = ["all", filt, ["has", "service"]]
    return {
        "id": id, "type": "line", "source": "openmaptiles", "source-layer": "transportation",
        "filter": filt, "paint": {"line-color": "#bbb", "line-width": 0.4}, **kw,
    }


@unittest.skipUnless(NODE, "needs Node.js")
class PhysicalRailTests(unittest.TestCase):
    def transform(self, theme, layers):
        style = {"version": 8, "sources": {"openmaptiles": {"type": "vector"}}, "layers": layers}
        result = run("state.basemap = input.theme; prepareBasemap(null, input.style)",
                     {"theme": theme, "style": style})
        self.assertEqual(result["sources"], style["sources"])
        self.assertEqual([l["id"] for l in result["layers"]], [l["id"] for l in layers])
        for a, b in zip(layers, result["layers"]):
            self.assertEqual(a.get("filter"), b.get("filter"))
        return result["layers"]

    def test_streets_existing_tracks_bridges_and_tunnels(self):
        layers = [rail(id) for id in (
            "road_major_rail", "bridge_major_rail", "tunnel_major_rail", "road_transit_rail")]
        layers.append(rail("road_major_rail_hatching"))
        result = self.transform("streets", layers)
        for layer in result[:-1]:
            self.assertEqual(layer["paint"]["line-color"], "#64748b")
            self.assertEqual(layer["paint"]["line-width"][-1], 2.6)
            self.assertEqual(layer["paint"]["line-opacity"][-1], 0.95)
        self.assertEqual(result[2]["paint"]["line-dasharray"], [2, 2])
        self.assertEqual(result[-1]["layout"]["visibility"], "none")

    def test_pale_and_dark_yards_are_visible_two_zoom_levels_earlier(self):
        for theme, id, colour in (
            ("light", "railway_service", "#64748b"), ("dark", "railway_minor", "#a1a1aa")
        ):
            with self.subTest(theme=theme):
                a, b, main = self.transform(theme, [
                    rail(id, True, minzoom=16), rail(id + "_dashline", True, minzoom=16),
                    rail("railway", minzoom=13),
                ])
                self.assertEqual(a["minzoom"], 14)
                self.assertEqual(a["paint"]["line-color"], colour)
                self.assertEqual(b["layout"]["visibility"], "none")
                self.assertEqual(main["minzoom"], 13)

    def test_unrelated_layers_and_hidden_tracks_are_not_repurposed(self):
        layers = [
            rail("rail-overlay", source="lines"),
            rail("railway-park", **{"source-layer": "landcover"}),
            rail("road_primary"),
            rail("railway", layout={"visibility": "none"}),
        ]
        result = self.transform("dark", layers)
        self.assertEqual(result[:3], layers[:3])
        self.assertEqual(result[3]["layout"]["visibility"], "none")

    def test_reported_positions_not_moved_to_service_shape(self):
        # Synthetic GPS observations beyond a terminal or near parallel tracks.
        # These are regression fixtures, not surveyed yard coordinates.
        vehicles = [
            {"id": "yard", "line": "T2", "lon": 150.792, "lat": -33.956, "run": "748G"},
            {"id": "nearby", "line": "T2", "lon": 150.808, "lat": -33.954, "run": "749G"},
            {"id": "untimetabled", "line": "", "lon": 151.042, "lat": -33.845, "run": "999"},
        ]
        collection = run(
            'state.lines.add("T2"); state.vehicles = input; trainCollection()', vehicles)
        self.assertEqual(
            [f["geometry"]["coordinates"] for f in collection["features"]],
            [[v["lon"], v["lat"]] for v in vehicles],
        )


if __name__ == "__main__":
    unittest.main()
