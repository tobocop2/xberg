"""Run the formula matrix with the built CLI and print one ROW per cell of the expected table.

usage: accept.py <xberg binary> <pdf dir> <work dir> <mode: base|head>
Exit 1 when any row is RED for the chosen mode. At the base the rows that the item changes are
expected RED, so the workflow records the rows rather than trusting the exit code.
"""
import json
import subprocess
import sys

BIN, PDFS, WORK, MODE = sys.argv[1:5]
ORACLE = json.load(open(f"{PDFS}/oracle.json"))

CFG = """force_ocr = true
[ocr]
backend = "paddle-ocr"
[acceleration]
provider = "cpu"
[layout]
formula_model = "latex_ocr"
[layout.acceleration]
provider = "{provider}"
"""

# setting -> (latex expected, warning expected) at the head. cpu keeps its base value.
HEAD = {"auto": (True, True), "cpu": (True, False)}
INFO_ONLY = {"coreml"}


def run(pdf, provider):
    cfg = f"{WORK}/cfg-{provider}.toml"
    open(cfg, "w").write(CFG.format(provider=provider))
    proc = subprocess.run(
        [BIN, "extract", pdf, "--config", cfg, "--format", "json", "--no-cache", "true"],
        capture_output=True, text=True, timeout=900,
    )
    try:
        doc = json.loads(proc.stdout)
    except ValueError:
        return {"rc": proc.returncode, "json": False, "err": proc.stderr[-300:].replace("\n", " ")}
    if isinstance(doc, list):
        doc = doc[0]
    blob = json.dumps(doc)
    warns = [w for w in (doc.get("processing_warnings") or [])]
    return {"rc": proc.returncode, "json": True, "blob": blob, "warns": warns,
            "err": proc.stderr[-300:].replace("\n", " ")}


def main():
    red = 0
    for name, entry in sorted(ORACLE.items()):
        for provider in ("auto", "cpu", "coreml"):
            res = run(f"{PDFS}/{name}.pdf", provider)
            if not res["json"]:
                print(f"ROW input={name} setting={provider} result=ERROR rc={res['rc']} err={res['err']}")
                red += provider not in INFO_ONLY
                continue
            latex = any(k in res["blob"].replace("\\\\", "\\") for k in entry["keys"])
            formula_warns = [w for w in res["warns"] if "formula" in json.dumps(w).lower()]
            line = (f"ROW input={name} setting={provider} latex={'yes' if latex else 'no'} "
                    f"formula_warning={'yes' if formula_warns else 'no'} n_warnings={len(res['warns'])} rc={res['rc']}")
            if provider in INFO_ONLY:
                print(line + " expected=OPEN(owner question) verdict=INFO")
                continue
            want_latex, want_warn = HEAD[provider]
            ok = latex == want_latex and bool(formula_warns) == want_warn
            red += not ok
            print(f"{line} expected_head=latex:{want_latex},warning:{want_warn} verdict={'GREEN' if ok else 'RED'}")
    print(f"SUMMARY mode={MODE} red_rows={red}")
    sys.exit(1 if red else 0)


main()
