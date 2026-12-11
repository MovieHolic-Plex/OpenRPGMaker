import json, os, subprocess, sys
from PIL import Image

QPATH = "tiledata/ogv2-cull-remake/gold-v2/queue.json"
done_id, provider = sys.argv[1], sys.argv[2]
q = json.load(open(QPATH))

b = next(x for x in q["batches"] if x["batchId"] == done_id)
bdoc = json.load(open(b["batchFile"]))
pdir = bdoc["piecesDir"]
out_dir = b["batchFile"].replace(".json", "_out")
miss = [it["id"] for it in bdoc["items"] if not os.path.exists(os.path.join(pdir, f"{it['id']}.png"))]
bad = [it["id"] for it in bdoc["items"] if os.path.exists(os.path.join(pdir, f"{it['id']}.png")) and Image.open(os.path.join(pdir, f"{it['id']}.png")).size != (it["w"]*16, it["h"]*16)]
env = os.environ.copy(); env["PYTHONPATH"] = "harness/object-gen-v2"
proc = subprocess.run(["python3", "-m", "objectgen_v2.cli", "verify", out_dir, "--palette", b["paletteAbs"], "--no-pure-black"], capture_output=True, text=True, env=env)
ok = (proc.returncode == 0 and not miss and not bad)
b["status"] = "done" if ok else "failed"
print(f"Verified {done_id}: ok={ok} miss={len(miss)} bad={len(bad)}")

nxt = next((x for x in q["batches"] if x["status"] == "pending"), None)
if nxt:
    nxt["status"] = "running"
    nxt["provider"] = provider
    ndoc = json.load(open(nxt["batchFile"]))
    print(f"NEXT|{nxt['batchId']}|{nxt['tileset']}|{nxt['count']}|{nxt['paletteAbs']}|{nxt['batchFile']}|{ndoc['scriptPath']}|{ndoc['piecesDir']}|{ndoc['qaDir']}|{provider}")
else:
    print("NEXT|NONE")
done_batches = sum(1 for x in q["batches"] if x["status"] == "done")
done_items = q["preSeededPilot"] + sum(x["count"] for x in q["batches"] if x["status"] == "done")
running = [x["batchId"] for x in q["batches"] if x["status"] == "running"]
print(f"PROGRESS: {done_batches}/{len(q['batches'])} batches, {done_items}/{q['totalItems']} items | active={running}")
json.dump(q, open(QPATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
