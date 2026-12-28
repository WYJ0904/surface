"""Compile the optional capture client against a local Minecraft Java installation."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import os
import subprocess
import tempfile

here = Path(__file__).resolve().parent
mc = Path(os.environ.get('MC_HOME', Path(os.environ['APPDATA']) / '.minecraft'))
version = Path(os.environ.get('MC_INSTANCE', mc / 'versions/26.4.1-Fabric 0.20.1'))
jdk = Path(os.environ.get('MC_JDK', mc / 'runtime/java-runtime-epsilon'))
libraries = json.loads((version / (version.name + '.json')).read_text('utf-8-sig'))['libraries']
classpath = [version / (version.name + '.jar')]
for library in libraries:
    group, name, *rest = library['name'].split(':')
    jar = mc / 'libraries' / group.replace('.', '/') / name / rest[0] / ('-'.join([name, *rest]) + '.jar')
    if jar.is_file():
        classpath.append(jar)
out = here.parent / 'build'
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=out) as folder:
    subprocess.run([jdk / 'bin/javac.exe', '-proc:none', '--release', '25', '-encoding', 'UTF-8',
                    '-cp', os.pathsep.join(map(str, classpath)), '-d', folder,
                    here / 'Run.java', here / 'Surface.java'], check=True)
    with ZipFile(out / 'surface_lab.jar', 'w', ZIP_DEFLATED) as z:
        for path in Path(folder).rglob('*.class'):
            z.write(path, path.relative_to(folder))
        for name in ['fabric.mod.json', 'surface.mixins.json']:
            z.write(here / name, name)
