r"""Apaga de golpe la VM con más cámaras y mide cuánto tardan en volver a procesarse. Neon solo lectura.

Uso (con el .venv del repo): python caida_vm.py
"""
import json
import subprocess
import sys
import time

from azure_comun import HERE, load_nodes, ssh
import workers_azure as w

nodes, user = load_nodes()
c = w.read_only_connection()
leases = dict(c.execute("SELECT source_id, worker_id FROM camera_leases WHERE expires_at > now()").fetchall())
counts = {}
for camera, worker in leases.items():
    counts[worker] = counts.get(worker, 0) + 1
victim = max(counts, key=counts.get)
affected = sorted(s for s, x in leases.items() if x == victim)
node = next(n for n in nodes if "sx-" + n["name"] == victim)
before = {s: json.loads(p).get("windows_processed", 0) for s, p in c.execute("SELECT source_id, status_json FROM source_status").fetchall()}
print(f"VM a apagar: {victim} con {len(affected)} cámaras: {affected}; reparto {counts}", flush=True)
t0 = time.time()
ssh(user, node, "sudo sh -c 'echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger'", check=False, timeout=15) if False else None
try:
    ssh(user, node, "sudo poweroff -f", check=False, timeout=12)
except subprocess.TimeoutExpired:
    pass
recovered, timeline, down_seen = {}, [], None
while time.time() - t0 < 300 and len(recovered) < len(affected):
    now = time.time() - t0
    current = dict(c.execute("SELECT source_id, worker_id FROM camera_leases WHERE expires_at > now()").fetchall())
    status = {s: (x, json.loads(p)) for s, x, p in c.execute("SELECT source_id, worker_id, status_json FROM source_status").fetchall()}
    for camera in affected:
        if camera in recovered:
            continue
        owner = current.get(camera)
        row = status.get(camera)
        if owner and owner != victim and row and row[0] == owner and row[1].get("status") == "receiving" and row[1].get("windows_processed", 0) > 0:
            recovered[camera] = {"s": round(now, 1), "nuevo": owner}
            print(f"{now:.1f}s {camera} -> {owner}", flush=True)
    time.sleep(1)
others = sorted(set(leases) - set(affected))
final = dict(c.execute("SELECT source_id, worker_id FROM camera_leases WHERE expires_at > now()").fetchall())
c.close()
result = {"vm": victim, "afectadas": affected, "recuperadas": recovered, "tiempo_ultima_s": max((r["s"] for r in recovered.values()), default=None),
          "no_recuperadas": sorted(set(affected) - set(recovered)), "otras_camaras": len(others), "reparto_final": dict(sorted((x, sum(1 for v in final.values() if v == x)) for x in set(final.values())))}
(HERE / "resultados_hibrido").mkdir(exist_ok=True)
(HERE / "resultados_hibrido" / "caida.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False), flush=True)
print("VMs:", w.az_vms(), flush=True)
print("calentando 20 s", flush=True)
time.sleep(20)
subprocess.run([sys.executable, "medir_etapa.py", "EF", "120"], check=True)
print("VMs al final:", w.az_vms(), flush=True)
