import json
from pathlib import Path


class Exporter:
    """Base class: write rows to a file."""

    suffix = ".txt"

    def __init__(self, folder: Path):
        self.folder = folder

    def path_for(self, name: str) -> Path:
        return self.folder / f"{name}{self.suffix}"

    def write(self, name: str, rows: list[dict]) -> Path:
        raise NotImplementedError


class JsonExporter(Exporter):
    suffix = ".json"

    def __init__(self, folder: Path, indent: int = 2):
        super().__init__(folder)
        self.indent = indent

    def write(self, name: str, rows: list[dict]) -> Path:
        path = self.path_for(name)
        path.write_text(json.dumps(rows, indent=self.indent))
        return path


class CsvExporter(Exporter):
    suffix = ".csv"

    def write(self, name: str, rows: list[dict]) -> Path:
        path = self.path_for(name)
        lines = [",".join(rows[0])] + [",".join(str(v) for v in r.values()) for r in rows]
        path.write_text("\n".join(lines) + "\n")
        return path


rows = [{"city": "Delhi", "revenue": 19296.2}, {"city": "Pune", "revenue": 15374.49}]
out = Path("data/exports")
out.mkdir(parents=True, exist_ok=True)
for exporter in [JsonExporter(out), CsvExporter(out)]:
    print(type(exporter).__name__, "->", exporter.write("revenue", rows))
print(isinstance(CsvExporter(out), Exporter))
print((out / "revenue.csv").read_text(), end="")
