from importlib import util
from pathlib import Path

spec = util.spec_from_file_location(
    "backend_main",
    Path(__file__).parent / "backend" / "main.py",
)
backend_main = util.module_from_spec(spec)
spec.loader.exec_module(backend_main)

app = backend_main.app
