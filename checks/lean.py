"""Replay the Lean sources."""
import argparse, os, subprocess as sp, re, hashlib, sys, tempfile
from pathlib import Path
root = Path(__file__).resolve().parents[1]
cli = argparse.ArgumentParser()
cli.add_argument("--mathlib", type=Path, default=Path(os.getenv("MATHLIB_DIR",root/"mathlib")))
cli.add_argument("--module")
args = cli.parse_args()
out=root/"evidence"
out.mkdir(exist_ok=True)
def run(cmd,env=None,cwd=root):
    p=sp.run(cmd,env=env,cwd=cwd,encoding="utf-8",stdout=sp.PIPE,stderr=sp.STDOUT)
    if p.returncode:
        print(p.stdout,flush=True)
        raise SystemExit(p.returncode)
    return p.stdout
if not __debug__:
    raise SystemExit("Run Python with assertions enabled.")
lib=args.mathlib.resolve()
rev="d13f23b723b8a846827a245b89c10fc7d3f11612"
assert run(["git","rev-parse","HEAD"],cwd=lib).strip()==rev
prefix=Path(run(["lean","--print-prefix"],cwd=lib).strip())
lean=prefix/"bin"/("lean.exe" if os.name=="nt" else "lean")
paths=[lib/".lake/build/lib/lean",prefix/"lib/lean",*sorted((lib/".lake/packages").glob("*/.lake/build/lib/lean"))]
checker=prefix/"bin"/("leanchecker.exe" if os.name=="nt" else "leanchecker")
scratch=tempfile.TemporaryDirectory(prefix="prime-lean-")
target=Path(scratch.name)
(target/"TensorAiry").mkdir()
env=dict(os.environ,LEAN_PATH=os.pathsep.join(map(str,[target,*paths])),LEAN_NUM_THREADS="3")
version=run([lean,"--version"],env)
assert "version 4.34.1" in version
log=version+"Mathlib "+rev+"\n"
built=[]
for src in sorted((root/"lean").glob("*.lean")):
    if args.module and src.stem!=args.module and not (args.module=='Radial' and src.stem=='Lattice') and not (args.module=='Witness' and src.stem in ('Curvature','Score')): continue
    code=src.read_text(encoding="utf-8")
    assert not re.search(r"\b(sorry|axiom|admit|unsafe|native_decide|sorryAx)\b",code)
    h=hashlib.sha256(src.read_bytes()).hexdigest()
    obj=target/"TensorAiry"/(src.stem+".olean")
    copy=target/"TensorAiry"/src.name
    copy.write_bytes(src.read_bytes())
    txt=run([lean,"-j3","-DwarningAsError=true","-o",obj,copy.relative_to(target)],env,cwd=target)
    assert obj.stat().st_size>0
    built.append("TensorAiry."+src.stem)
    suffix="does not depend on any axioms" if src.stem=="Lattice" else "depends on axioms: [propext, Classical.choice, Quot.sound]"
    rows=[s for s in txt.splitlines() if s.endswith(suffix)]
    assert len(rows)==code.count("#print axioms")>0
    assert "sorryAx" not in txt
    log+=h+"  "+src.name+"\n"+txt
    print(src.name,len(rows),"named declarations passed",flush=True)
assert built
if args.module:
    scratch.cleanup()
    raise SystemExit(0)
print("Replaying project modules in the Lean kernel",flush=True)
replay=run([checker,"--verbose","TensorAiry"],env,cwd=target)
modules=sorted(re.findall(r"^replaying (TensorAiry\.\w+)$", replay, re.M))
assert modules==sorted(built),(modules,built,replay)
(out/"kernel.txt").write_text(version+"Mathlib "+rev+"\nleanchecker --verbose TensorAiry\n"+replay+
    "exit code 0\n",encoding="utf-8")
print("Kernel replay passed",len(modules),"modules",flush=True)
scratch.cleanup()
(out/"lean.txt").write_text(log,encoding="utf-8")
