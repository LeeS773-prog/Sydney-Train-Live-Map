"""Run functions from public/app.js in Node, without a browser."""
import json
import shutil
import subprocess
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "public/app.js"
NODE = shutil.which("node")

RUNNER = """
const fs = require("fs"), vm = require("vm");
const {app, vehicles} = JSON.parse(fs.readFileSync(0, "utf8"));
const start = app.lastIndexOf("main();");
if (start < 0) throw new Error("app.js no longer ends by calling main()");
const element = new Proxy(function () {}, {get: () => element, apply: () => element, set: () => true});
const context = vm.createContext({
  URLSearchParams, URL, console, vehicles, document: element, window: element,
  location: {search: "", hash: "", href: "http://localhost/"},
  localStorage: {getItem: () => null, setItem() {}},
});
vm.runInContext(app.slice(0, start), context);
console.log(JSON.stringify(vm.runInContext("vehicles.map(fleetOf)", context)));
"""


def fleets(vehicles):
    """The filter group app.js gives each vehicle."""
    result = subprocess.run([NODE, "-e", RUNNER], check=True, capture_output=True, encoding="utf-8",
                            input=json.dumps({"app": APP.read_text(encoding="utf-8"), "vehicles": vehicles}))
    return json.loads(result.stdout)
