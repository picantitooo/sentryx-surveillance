r"""Escalamiento horizontal: workers en VMs de Azure, cámaras en el MediaMTX de AWS e inferencia en la GPU del PC.

La API y el servidor de inferencia corren en el PC; la base es un esquema temporal de Neon que se borra al terminar.
Sin clips ni retención. Ejemplos (ver LEEME.md):
  python run_azure.py --name H1 --nodes 1 --cameras 4  --capacity 4
  python run_azure.py --name H3 --nodes 3 --cameras 12 --capacity 4
  python run_azure.py --name H3-caida --nodes 3 --cameras 12 --capacity 6 --kill-node 3 --kill-at 120
  python run_azure.py --name H-alta --nodes 2 --cameras 12 --capacity 4 --join-at 120
"""
import argparse
import csv
import json
import os
import secrets
import shlex
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

from azure_comun import CONTAINER, HERE, IMAGE, REMOTE, load_nodes, scp_from, scp_to, ssh

TI = HERE.parents[1]
sys.path.insert(0, str(TI / "archivo_local" / "experimento_concurrencia"))
from run_experiment import database_url, isolated, request, stop_process  # noqa: E402

API_PORT, INFERENCE_PORT, WORKER_PORT = 8100, 8099, 8101
MEDIAMTX = "100.107.21.15"
CLIP_MB = 16 * 224 * 224 * 3 / 1e6
WINDOW_SECONDS = 64 / 30


def check_streams(paths, user, password):
    """Comprueba desde el PC que cada ruta tenga video. El error no se imprime: la URL podría llevar contraseña."""
    import av
    credentials = f"{user}:{password}@" if password else f"{user}@"
    missing = []
    for path in paths:
        try:
            with av.open(f"rtsp://{credentials}{MEDIAMTX}:8554/{path}",
                         options={"rtsp_transport": "tcp", "timeout": "8000000"}) as stream:
                if not stream.streams.video:
                    missing.append(path)
        except Exception:  # noqa: BLE001
            missing.append(path)
    return missing


def poll_sources(key, out, stop):
    """Guarda cada segundo el estado y dueño de cada cámara: de aquí salen los tiempos de reasignación."""
    with open(out / "fuentes.csv", "w", newline="", encoding="utf-8") as handle:
        rows = csv.writer(handle)
        rows.writerow(["wall", "source_id", "status", "worker_id"])
        while not stop.is_set():
            try:
                now = round(time.time(), 3)
                for source in request(API_PORT, "/sources", key, timeout=5):
                    rows.writerow([now, source["source_id"], source.get("status"), source.get("worker_id")])
                handle.flush()
            except Exception:  # noqa: BLE001 - una consulta perdida no invalida la corrida
                pass
            stop.wait(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--nodes", type=int, default=1, help="nodos que arrancan desde el inicio")
    parser.add_argument("--cameras", type=int, default=4)
    parser.add_argument("--capacity", type=int, default=4, help="SENTRIX_WORKER_CAPACITY de cada worker")
    parser.add_argument("--paths", default="camera01,camera03", help="rutas de MediaMTX; se reparten en ciclo")
    parser.add_argument("--duration", type=int, default=240, help="segundos medidos")
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--memory", default="4g")
    parser.add_argument("--cpus", type=float, default=0, help="límite de CPU por contenedor; 0 = sin límite")
    parser.add_argument("--kill-node", type=int, default=0, help="nodo a matar de golpe (docker kill), 1 = w1")
    parser.add_argument("--kill-at", type=int, default=0, help="segundo de la medición en que se mata")
    parser.add_argument("--join-at", type=int, default=0, help="segundo en que arranca un nodo más")
    parser.add_argument("--max-gb", type=float, default=30, help="tope de tráfico estimado de la corrida")
    parser.add_argument("--backend", default="prueba_inferencia")
    parser.add_argument("--model-root", default=str(TI / "entrega_backend" / "modelo"))
    args = parser.parse_args()

    if bool(args.kill_node) != bool(args.kill_at):
        sys.exit("--kill-node y --kill-at van juntos.")
    all_nodes, user = load_nodes()
    needed = args.nodes + (1 if args.join_at else 0)
    if needed > len(all_nodes):
        sys.exit(f"Se necesitan {needed} nodos y Terraform tiene {len(all_nodes)}.")
    if args.kill_node and not 1 <= args.kill_node <= args.nodes:
        sys.exit("--kill-node debe ser uno de los nodos iniciales.")
    nodes = all_nodes[:needed]
    total_seconds = args.duration + args.warmup + 60
    traffic = args.cameras * CLIP_MB / WINDOW_SECONDS * total_seconds / 1000
    print(f"Tráfico estimado de VMs al PC: {traffic:.1f} GB", flush=True)
    if traffic > args.max_gb:
        sys.exit(f"Supera --max-gb ({args.max_gb:g}); reduce la duración o sube el tope a propósito.")

    paths = [path.strip() for path in args.paths.split(",") if path.strip()]
    rtsp_user, rtsp_password = os.environ.get("SENTRIX_RTSP_USER", "viewer"), os.environ.get("SENTRIX_RTSP_PASSWORD", "")
    missing = check_streams(paths, rtsp_user, rtsp_password)
    if missing:
        sys.exit(f"Sin video en MediaMTX para: {', '.join(missing)}. Pide a Gabriel que publique esas rutas.")
    pc_ip = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True, timeout=20).stdout.split()[0]

    import psycopg
    from psycopg import sql
    backend = TI / "archivo_local" / args.backend / "backend"
    model_root = Path(args.model_root)
    out = HERE / "resultados" / args.name
    out.mkdir(parents=True, exist_ok=True)
    key = secrets.token_urlsafe(24)
    url = database_url()
    schema = "exp_" + datetime.now().strftime("%Y%m%d%H%M%S") + "_" + args.name.lower().replace("-", "_")
    log = open(out / "orquestador.log", "w", encoding="utf-8")

    def note(message):
        line = f"{datetime.now():%H:%M:%S} {message}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    meta = {"name": args.name, "nodes": args.nodes, "cameras": args.cameras, "capacity": args.capacity,
            "paths": paths, "duration": args.duration, "warmup": args.warmup, "memory": args.memory,
            "cpus": args.cpus, "schema": schema, "backend": args.backend, "phases": [], "events": [],
            "clock_offset": {}}
    processes, stop = {}, threading.Event()
    started, gpu = [], None

    with psycopg.connect(url, autocommit=True, connect_timeout=10) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        note(f"Esquema temporal {schema} creado")
        try:
            common = {"SENTRIX_DATABASE_URL": isolated(url, schema), "SENTRIX_PREDICTOR": "videomae",
                      "SENTRIX_VIDEO_TRANSPORT": "rtsp", "SENTRIX_CONTROL_API_KEY": key, "SENTRIX_CLIPS": "0",
                      "SENTRIX_RETENTION_DAYS": "0", "SENTRIX_SOURCE_ID": "cam01", "SENTRIX_STREAM_PATH": paths[0],
                      "SENTRIX_CAMERA_NAME": "cam01", "SENTRIX_RTSP_HOST": MEDIAMTX, "SENTRIX_RTSP_PORT": "8554",
                      "SENTRIX_RTSP_USER": rtsp_user, "SENTRIX_WORKER_CAPACITY": str(args.capacity),
                      "SENTRIX_LEASE_TTL": "15", "SENTRIX_COORDINATION_INTERVAL": "2", "TA2_QUEUE_SIZE": "2",
                      "PYTHONUNBUFFERED": "1"}
            if rtsp_password:
                common["SENTRIX_RTSP_PASSWORD"] = rtsp_password
            host_env = {k: v for k, v in os.environ.items() if not k.startswith(("SENTRIX_", "TA2_"))}
            host_env.update(common)
            host_env.update({"SENTRIX_PROVIDER": "cuda", "EXP_BACKEND": str(backend), "EXP_MODEL_ROOT": str(model_root),
                             "SENTRIX_MODEL_ROOT": str(model_root), "EXP_OUT": str(out),
                             "SENTRIX_INFERENCE_URL": f"http://127.0.0.1:{INFERENCE_PORT}"})
            server = TI / "archivo_local" / "prueba_docker" / "exp_server.py"
            gpu = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,utilization.gpu,memory.used,power.draw",
                                    "--format=csv,noheader,nounits", "-lms", "1000"],
                                   stdout=open(out / "gpu.csv", "w", encoding="utf-8"))

            def launch(role, label, port, extra=None):
                env = {**host_env, "SENTRIX_ROLE": role, "EXP_NAME": label, "EXP_PORT": str(port), **(extra or {})}
                stdout = open(out / f"proceso_{label}.log", "w", encoding="utf-8")
                processes[label] = subprocess.Popen([sys.executable, str(server)], env=env, stdout=stdout,
                                                    stderr=subprocess.STDOUT,
                                                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

            def wait_ready(port, label, timeout=240):
                begin = time.time()
                while time.time() - begin < timeout:
                    if processes[label].poll() is not None:
                        raise RuntimeError(f"{label} terminó al arrancar; ver proceso_{label}.log")
                    try:
                        if request(port, "/health", key, timeout=3).get("status") == "ok":
                            return
                    except Exception:  # noqa: BLE001
                        pass
                    time.sleep(1)
                raise RuntimeError(f"{label} no respondió /health en {timeout} s")

            # Los nodos llegan por Tailscale: el servidor no puede quedar en loopback. Exige la clave aleatoria.
            launch("inference", "inf", INFERENCE_PORT, {"EXP_HOST": "0.0.0.0"})
            launch("api", "api", API_PORT)
            wait_ready(INFERENCE_PORT, "inf")
            wait_ready(API_PORT, "api")
            note("Servidor de inferencia y API listos en el PC")

            probe = ("python3 -c \"import urllib.request as u;"
                     f"print(u.urlopen('http://{pc_ip}:{INFERENCE_PORT}/health',timeout=8).status)\"")
            if ssh(user, nodes[0], probe, check=False, timeout=30).stdout.strip() != "200":
                raise RuntimeError(f"{nodes[0]['name']} no llega a la inferencia en {pc_ip}:{INFERENCE_PORT}: "
                                   "revisa el firewall de Windows (ver LEEME.md)")

            def start_worker(node):
                name = node["name"]
                sent = time.time()
                remote_clock = float(ssh(user, node, "date +%s.%N", timeout=20).stdout.strip())
                meta["clock_offset"][name] = round(remote_clock - (sent + time.time()) / 2, 3)
                worker_env = {**common, "SENTRIX_ROLE": "worker", "SENTRIX_WORKER_ID": name,
                              "SENTRIX_INFERENCE_URL": f"http://{pc_ip}:{INFERENCE_PORT}", "SENTRIX_MODEL_ROOT": "/model",
                              "EXP_BACKEND": "/app", "EXP_MODEL_ROOT": "/model", "EXP_OUT": "/out", "EXP_NAME": name,
                              "EXP_PORT": str(WORKER_PORT), "EXP_HOST": "127.0.0.1"}
                # Los secretos viajan en un archivo temporal por SCP, no en la línea de comandos.
                handle, env_file = tempfile.mkstemp(suffix=".env")
                try:
                    with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as fh:
                        fh.write("\n".join(f"{k}={v}" for k, v in worker_env.items()) + "\n")
                    ssh(user, node, f"sudo docker rm -f {CONTAINER} >/dev/null 2>&1; rm -rf {REMOTE}/out; "
                                    f"mkdir -p {REMOTE}/out; touch {REMOTE}/worker.env; chmod 600 {REMOTE}/worker.env")
                    scp_to(user, node, env_file, f"{REMOTE}/worker.env")
                finally:
                    os.remove(env_file)
                limit = f"--cpus {args.cpus:g} " if args.cpus else ""
                ssh(user, node, f"sudo docker run -d --name {CONTAINER} {limit}--memory {args.memory} "
                                f"--memory-swap {args.memory} --env-file {REMOTE}/worker.env "
                                f"-v {REMOTE}/backend:/app:ro -v {REMOTE}/exp_server.py:/exp/exp_server.py:ro "
                                f"-v {REMOTE}/model:/model:ro -v {REMOTE}/out:/out {IMAGE} >/dev/null")
                ssh(user, node, f"nohup {REMOTE}/muestrear.sh {shlex.quote(f'{REMOTE}/out/recursos_{name}.csv')} "
                                ">/dev/null 2>&1 &")
                started.append(node)
                note(f"Worker {name} lanzado")

            for node in nodes[:args.nodes]:
                start_worker(node)
            threading.Thread(target=poll_sources, daemon=True, args=(key, out, stop)).start()

            cameras = [f"cam{i:02d}" for i in range(1, args.cameras + 1)]
            for index, camera in enumerate(cameras):
                request(API_PORT, "/sources/start", key, "POST",
                        {"source_id": camera, "stream_path": paths[index % len(paths)]})
            expected = min(args.cameras, args.capacity * args.nodes)
            requested = time.time()
            while True:
                sources = request(API_PORT, "/sources", key)
                receiving = sum(1 for source in sources if source.get("status") == "receiving")
                if receiving >= expected:
                    break
                if time.time() - requested > 240:
                    raise RuntimeError(f"Solo {receiving}/{expected} cámaras llegaron a 'receiving' en 240 s")
                time.sleep(1)
            note(f"{receiving} cámaras recibiendo en {time.time() - requested:.1f} s")
            time.sleep(args.warmup)

            events = []
            if args.join_at:
                events.append((args.join_at, "join", nodes[args.nodes]))
            if args.kill_at:
                events.append((args.kill_at, "kill", all_nodes[args.kill_node - 1]))
            events.sort(key=lambda item: item[0])
            active = {node["name"] for node in nodes[:args.nodes]}
            begin = phase_start = time.time()

            def close_phase(label):
                meta["phases"].append({"label": label, "start": phase_start, "end": time.time(), "active": sorted(active),
                                       "expected_cameras": min(args.cameras, args.capacity * len(active))})

            label = f"{len(active)} nodos"
            for offset, kind, node in events:
                time.sleep(max(0, begin + offset - time.time()))
                close_phase(label)
                phase_start = time.time()
                meta["events"].append({"kind": kind, "node": node["name"], "wall": phase_start})
                if kind == "join":
                    start_worker(node)
                    active.add(node["name"])
                    label = f"tras alta de {node['name']}"
                else:
                    ssh(user, node, f"sudo docker kill {CONTAINER}", timeout=30)
                    active.discard(node["name"])
                    label = f"tras caída de {node['name']}"
                note(f"Evento {kind} en {node['name']}")
            time.sleep(max(0, begin + args.duration - time.time()))
            close_phase(label)
            note("Medición terminada; apagando")
        finally:
            stop.set()
            for node in started:
                name = node["name"]
                folder = out / name
                try:
                    logs = ssh(user, node, f"sudo docker logs {CONTAINER} 2>&1", check=False, timeout=60).stdout
                    ssh(user, node, f"sudo docker stop -t 25 {CONTAINER}; sudo docker rm -f {CONTAINER}; "
                                    f"rm -f {REMOTE}/worker.env; sudo chown -R {user} {REMOTE}/out",
                        check=False, timeout=90)
                    folder.mkdir(exist_ok=True)
                    (folder / "contenedor.log").write_text(logs or "", encoding="utf-8")
                    for remote in ssh(user, node, f"ls {REMOTE}/out", timeout=30).stdout.split():
                        scp_from(user, node, f"{REMOTE}/out/{remote}", folder)
                except Exception as error:  # noqa: BLE001 - el resto del cierre debe seguir
                    note(f"No se recuperó todo de {name}: {error}")
            for label_ in reversed(list(processes)):
                stop_process(processes[label_])
            if gpu is not None:
                gpu.terminate()
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
            note(f"Esquema {schema} borrado")
            (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
