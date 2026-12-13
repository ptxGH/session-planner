"""Wrap an existing SessionPlanner PyInstaller folder in a desktop window."""
import hashlib
from pathlib import Path
import shutil
import sys
from urllib.request import urlopen
from zipfile import ZipFile

VERSION = "45.7.0"
DIGESTS = {
    "win32-x64": "911cf1d9f6f0af55971f53a3e316b5c22706eaba6c54095f976446932c3cfd82",
    "linux-x64": "12d485d751fd7b301898d7186704f8826e639d9d246be12edc7f3bb0090e768d",
}


def package(folder, target, cache):
    name = f"electron-v{VERSION}-{target}.zip"
    archive = cache / name
    if not archive.exists():
        url = f"https://github.com/electron/electron/releases/download/v{VERSION}/{name}"
        with urlopen(url, timeout=120) as source, archive.open("wb") as dest:
            shutil.copyfileobj(source, dest)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGESTS[target]:
        raise ValueError(f"Incorrect SHA-256 for {name}")
    suffix = ".exe" if target == "win32-x64" else ""
    entry = folder / ("SessionPlanner" + suffix)
    entry.rename(folder / ("PlannerEngine" + suffix))
    with ZipFile(archive) as runtime:
        for item in runtime.infolist():
            if item.filename == "resources/default_app.asar":
                continue
            path = Path(runtime.extract(item, folder))
            if item.external_attr >> 16 & 0o111:
                path.chmod(0o755)
    (folder / ("electron" + suffix)).rename(entry)
    entry.chmod(0o755)
    app = folder / "resources/app"
    app.mkdir(parents=True)
    for filename in ["main.js", "package.json", "icon.png"]:
        shutil.copy(Path(__file__).with_name(filename), app)


if __name__ == "__main__":
    package(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
