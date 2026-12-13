"""Build and smoke-test a portable distribution on the target OS."""
import io
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile


def check(executable):
    with subprocess.Popen([str(executable)], stdout=subprocess.PIPE,
                          env={**os.environ, "PLANNER_NO_BROWSER": "1"}) as app:
        try:
            line = app.stdout.readline()
            url = next(word.decode() for word in line.split() if word.startswith(b"http://"))
            origin = "http://" + urlsplit(url).netloc

            def request(path, data=None):
                req = Request(url + path, data=data, headers={"Origin": origin})
                with urlopen(req, timeout=15) as result:
                    return result.read()

            assert b"<!doctype html>" in request("")
            plan = json.loads(request("state"))
            plan["state"]["language"] = "en"
            request("state", json.dumps(plan).encode())
            assert json.loads(request("state"))["state"]["language"] == "en"
            doc = io.BytesIO()
            with ZipFile(doc, "w") as archive:
                archive.writestr("word/document.xml",
                    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    '<w:p><w:r><w:t>Ticket 1</w:t></w:r></w:p></w:document>')
            assert json.loads(request("docx", doc.getvalue()))["tickets"] == ["Ticket 1"]
            assert (executable.parent / "data" / "planner.sqlite3").is_file()
        finally:
            app.terminate()


def main():
    os.chdir(Path(__file__).resolve().parent)
    system = {"Darwin": "macOS", "Linux": "Linux", "Windows": "Windows"}[platform.system()]
    arch = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64"}[platform.machine().lower()]
    name = f"SessionPlanner-{system}-{arch}"
    out = Path("dist").resolve()
    with tempfile.TemporaryDirectory() as temp:
        if system == "macOS":
            subprocess.run(["bash", "macos/build.sh"], check=True)
            archive = out / (name + ".zip")
            subprocess.run(["ditto", "-x", "-k", str(archive), temp], check=True)
            app = Path(temp) / "Session Planner.app"
            subprocess.run(["codesign", "--verify", "--deep", "--strict", str(app)], check=True)
            check(app / "Contents/Resources/engine/SessionPlanner")
            print("Verified", archive)
            return
        subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                        "--paths", "vendor", "--add-data", "index.html:.",
                        "--workpath", temp, "--specpath", ".", "--distpath", temp + "/dist",
                        "--name", "SessionPlanner", "planner.py"], check=True)
        folder = Path(temp) / "dist" / "SessionPlanner"
        for file in [Path("README.md"), *Path("vendor").glob("*-LICENSE")]:
            shutil.copy(file, folder)
        shutil.copy(Path(sys.base_prefix) / "LICENSE.txt" if os.name == "nt" else
                    Path(os.__file__).parent / "LICENSE.txt", folder / "Python-LICENSE.txt")
        executable = "SessionPlanner"
        if system in ("Windows", "Linux"):
            from desktop.package_desktop import package
            target = "win32" if system == "Windows" else "linux"
            package(folder, f"{target}-{arch}", Path(temp))
            executable = "PlannerEngine.exe" if system == "Windows" else "PlannerEngine"
        out.mkdir(exist_ok=True)
        fmt = "zip" if os.name == "nt" else "gztar"
        archive = shutil.make_archive(str(out / name), fmt, folder.parent, folder.name)
        unpacked = Path(temp) / "test"
        shutil.unpack_archive(archive, unpacked)
        check(unpacked / folder.name / executable)
        print("Verified", archive)


if __name__ == "__main__":
    main()
