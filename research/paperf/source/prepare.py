"""Unpacks Funnel Sans for build.py. Needs macOS: the system decodes the WOFF2 file. Run once.

    python3 -I source/prepare.py <path to the compiled paperftool>
"""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfnt
tool, src = sys.argv[1], os.path.join(HERE, "funnel", "FunnelSans-wght-latin.woff2")
tmp = tempfile.mkdtemp()
subprocess.run([tool, "tables", src, tmp], check=True, stdout=subprocess.DEVNULL)
tables = {}
for f in os.listdir(tmp):
    tag = f[:-4].replace("_", "/")
    tables[tag + " " * (4 - len(tag))] = open(os.path.join(tmp, f), "rb").read()
print("FunnelSans-wght-latin.ttf", sfnt.write(tables, os.path.join(HERE, "funnel", "FunnelSans-wght-latin.ttf")), "bytes")
for w in (300, 800):
    out = subprocess.run([tool, "dump", src, str(w)], check=True, capture_output=True).stdout
    open(os.path.join(HERE, "funnel", "master-%d.json" % w), "wb").write(out)
