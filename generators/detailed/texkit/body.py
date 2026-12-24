"""Loads the shared lowpoly_kit with another body section, before anything else imports it:
    import body; body.load("../e231-1000/lowpoly_kit.py", HALF=[...], FLOOR=1.13, END0=0.25, END1=19.75)
Every name must be one of the kit's own settings (a line that starts with NAME = ...)."""
import re, sys, types
def load(path, **new):
    src = open(path).read()
    for k, v in new.items():
        pat = re.compile(rf"^{k} = \[.*?\][^\n]*$" if isinstance(v, list) else rf"^{k} = [^\n]*$", re.M | re.S)
        if k in ("END0", "END1"):
            src, n = re.subn(r"^END0, END1, CARLEN = (.*?), (.*?), (.*?)$", lambda m: f"END0, END1, CARLEN = {v if k == 'END0' else m[1]}, {v if k == 'END1' else m[2]}, {m[3]}", src, flags=re.M)
        else: src, n = pat.subn(lambda m: f"{k} = {v!r}", src, count=1)
        if n != 1: raise NameError(f"lowpoly_kit has no setting {k}")
    m = types.ModuleType("lowpoly_kit"); m.__file__ = path; sys.modules["lowpoly_kit"] = m; exec(compile(src, path, "exec"), m.__dict__); return m
