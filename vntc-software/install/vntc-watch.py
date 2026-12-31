#!/usr/bin/env python3
"""VNTC camera helper: timelapse, and pausing a print that has failed.

Runs beside Moonraker with the lowest priority. Settings come from the touchscreen (CAMERA_SET).
The failure model is Obico's (The Spaghetti Detective, AGPL-3.0). The way single looks are weighed
over time follows Obico's published method and its numbers; the code here is our own.
  vntc-watch.py --test [picture.jpg]    time one look, and print what it found
"""
import asyncio, base64, io, json, os, re, shutil, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("VNTC_DATA", Path.home() / "printer_data"))
MODEL = Path(os.environ.get("VNTC_MODEL", HERE / "model.onnx"))
MOONRAKER = os.environ.get("VNTC_MOONRAKER", "ws://127.0.0.1:7125/websocket")
SNAPSHOT = os.environ.get("VNTC_SNAPSHOT", "http://127.0.0.1:8080/snapshot")
PACE = float(os.environ.get("VNTC_PACE", 10))       # seconds between looks, at least
STEP = float(os.environ.get("VNTC_STEP", 30))       # seconds between pictures if the slicer sends no layers
FRAMES, VIDEOS = DATA / "vntc-frames", DATA / "gcodes" / "Timelapse"
STATE = DATA / "vntc-watch.json"
SPAN, SHORT, LONG, SAFE = 12, 310, 7200, 30         # looks
LOW, HIGH, MULTIPLE, ESCALATE = 0.38, 0.78, 3.8, 1.75
STAYS = 30                                          # looks: odd for this long counts as failed (our own rule)
MIN_FREE = 3e9


# ---------- looking at one picture (own process, so a crash or a slow computer can't stop the rest) ----------
def load_model():
    import onnxruntime as ort
    o = ort.SessionOptions()
    o.intra_op_num_threads = o.inter_op_num_threads = 1
    o.enable_cpu_mem_arena = False
    return ort.InferenceSession(str(MODEL), o, providers=["CPUExecutionProvider"])


def look(net, jpeg, least=0.08, overlap=0.45):
    """[(confidence, x1, y1, x2, y2)], positions from 0 to 1"""
    import numpy as np
    from PIL import Image
    i = net.get_inputs()[0]
    im = Image.open(io.BytesIO(jpeg)).convert("RGB").resize((i.shape[3], i.shape[2]), Image.BILINEAR)
    a = np.asarray(im, dtype=np.float32).transpose(2, 0, 1)[None] / 255
    boxes, conf = net.run(None, {i.name: a})
    boxes, conf = boxes.reshape(-1, 4), conf.reshape(-1)
    out = []
    for k in np.argsort(-conf):
        if conf[k] < least:
            break
        b = [float(v) for v in boxes[k]]
        if all(iou(b, o[1:]) <= overlap for o in out):
            out.append((float(conf[k]), *b))
    return out


def iou(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0
    return w * h / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - w * h)


def looker():
    """Child process: a line with the length, then the picture. Answers with one line of JSON."""
    try:
        os.sched_setscheduler(0, os.SCHED_IDLE, os.sched_param(0))
    except OSError:
        os.nice(19)
    net = load_model()
    print("ready", flush=True)
    while line := sys.stdin.buffer.readline():
        jpeg, t = sys.stdin.buffer.read(int(line)), time.monotonic()
        try:
            found = look(net, jpeg)
        except Exception as e:
            print(json.dumps({"error": str(e)}), flush=True)
            continue
        print(json.dumps({"found": found, "took": time.monotonic() - t}), flush=True)


class Judge:
    """Weighs many looks, so that one odd picture never stops a print."""

    def __init__(self, base=0.0, count=0):
        self.base, self.count = base, max(count, 300)   # what this printer looks like when all is well
        self.restart()

    def restart(self):
        self.n, self.now, self.short, self.odd = 0, 0.0, 0.0, 0

    def add(self, found):
        p = sum(f[0] for f in found)
        self.n += 1
        self.count += 1
        self.now += (p - self.now) * 2 / (SPAN + 1)
        self.short += (p - self.short) / min(self.n + 1, SHORT)
        self.base += (min(p, LOW) - self.base) / min(self.count + 1, LONG)
        self.odd = self.odd + 1 if self.n >= SAFE and self._bad(1) else 0

    def level(self):
        """0 fine, 1 warn, 2 pause"""
        if self.n < SAFE:
            return 0
        return 2 if self._bad(ESCALATE) or self.odd >= STAYS else 1 if self._bad(1) else 0

    def _bad(self, by):
        v = (self.now - self.base) / by
        return v >= LOW and (v > HIGH or v > (self.short - self.base) * MULTIPLE)

    def score(self):
        return max(0.0, min(1.0, (self.now - self.base) / (HIGH * ESCALATE)))


# ---------- the service ----------
def log(*a):
    print(*a, flush=True)


def snapshot():
    with urllib.request.urlopen(SNAPSHOT, timeout=5) as r:
        if r.headers.get("X-UStreamer-Online", "true") != "true":
            raise OSError("camera unplugged")
        d = r.read()
    if d[:2] != b"\xff\xd8":
        raise OSError("not a picture")
    return d


class Service:
    def __init__(self):
        self.ws, self.st, self.ids, self.wait = None, {}, 0, {}
        self.camera = False
        self.job, self.dir, self.count, self.layers, self.last_shot = None, None, 0, False, 0
        self.child, self.child_error, self.took = None, "", 0
        self.alert, self.picture, self.quiet_until = None, None, 0
        self.renders, self.rendering, self.video = asyncio.Queue(), "", ""
        try:
            s = json.loads(STATE.read_text())
            self.judge = Judge(float(s["base"]), int(s["count"]))
        except (OSError, ValueError, KeyError, TypeError):
            self.judge = Judge()

    # Moonraker
    async def call(self, method, **params):
        self.ids += 1
        i, f = self.ids, asyncio.get_running_loop().create_future()
        self.wait[i] = f
        try:
            await self.ws.send(json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": i}))
            return await asyncio.wait_for(f, 30)
        finally:
            self.wait.pop(i, None)

    async def connect(self):
        import websockets
        while True:
            try:
                async with websockets.connect(MOONRAKER, max_size=None) as ws:
                    self.ws = ws
                    hello = asyncio.create_task(self.hello())
                    try:
                        async for m in ws:
                            self.heard(json.loads(m))
                    finally:
                        hello.cancel()
            except (OSError, websockets.WebSocketException) as e:
                log("Moonraker:", e)
            self.ws = None
            await asyncio.sleep(5)

    async def hello(self):
        await self.call("server.connection.identify", client_name="vntc-camera", version="1", type="agent", url="local")
        while True:
            try:
                r = await self.call("printer.objects.subscribe", objects={
                    "print_stats": None, "save_variables": None, "gcode_macro VNTC_LAYER": None})
                self.merge(r["status"])
                return
            except (RuntimeError, asyncio.TimeoutError):
                await asyncio.sleep(3)              # Klipper isn't up yet

    def heard(self, m):
        if m.get("id") in self.wait and "method" not in m:
            f = self.wait[m["id"]]
            if not f.done():
                if "error" in m:
                    f.set_exception(RuntimeError(m["error"].get("message", "error")))
                else:
                    f.set_result(m.get("result"))
        elif m.get("method") == "notify_status_update":
            self.merge(m["params"][0])
        elif m.get("method") == "notify_klippy_ready":
            spawn(self.hello_again())
        elif "id" in m and "method" in m:
            spawn(self.answer(m))

    async def hello_again(self):
        r = await self.call("printer.objects.subscribe", objects={
            "print_stats": None, "save_variables": None, "gcode_macro VNTC_LAYER": None})
        self.merge(r["status"])

    async def answer(self, m):
        a = {"jsonrpc": "2.0", "id": m["id"]}
        if m["method"] == "status":
            a["result"] = self.status()
        elif m["method"] == "picture":
            a["result"] = {"jpeg": self.picture}
        elif m["method"] == "fine":                 # the person looked: not a failure
            self.alert = None
            self.judge.base = max(self.judge.base, self.judge.now)
            self.judge.restart()
            self.save()
            self.quiet_until = time.time() + 600
            a["result"] = self.status()
        else:
            a["error"] = {"code": -32601, "message": "Unknown method"}
        await self.ws.send(json.dumps(a))

    def status(self):
        return {"camera": self.camera, "watching": self.child is not None and self.child.returncode is None,
                "learning": self.judge.n < SAFE, "score": round(self.judge.score(), 2), "took": round(self.took, 1),
                "problem": self.child_error, "alert": self.alert, "frames": self.count, "rendering": self.rendering,
                "video": self.video}

    def merge(self, s):
        frame = lambda: self.st.get("gcode_macro VNTC_LAYER", {}).get("frame")
        before = frame()
        for k, v in s.items():
            self.st.setdefault(k, {}).update(v)
        self.follow()
        if self.job and before is not None and frame() != before:
            spawn(self.shot(layer=True))

    def option(self, name, default):
        return int(self.st.get("save_variables", {}).get("variables", {}).get(name, default))

    def printing(self):
        return self.st.get("print_stats", {}).get("state") == "printing"

    def follow(self):
        p = self.st.get("print_stats", {})
        s, name = p.get("state"), p.get("filename") or ""
        busy = s in ("printing", "paused") and bool(name)
        if self.job and (not busy or name != self.job):
            log("Print ended:", self.job, s)
            if self.dir:
                self.renders.put_nowait(self.dir)
            self.job = self.dir = None
            self.alert = None if s == "complete" else self.alert
            self.save()
        if busy and not self.job:
            log("Print started:", name)
            self.job, self.count, self.layers, self.last_shot = name, 0, False, time.monotonic()
            self.alert, self.picture, self.quiet_until, self.video, self.child_error = None, None, 0, "", ""
            self.judge.restart()
            stem = re.sub(r"[^\w .()-]", "_", Path(name).stem)[:80]
            self.dir = FRAMES / f"{stem} {time.strftime('%Y-%m-%d %H.%M')}"

    def save(self):
        t = STATE.with_suffix(".part")
        t.write_text(json.dumps({"base": self.judge.base, "count": self.judge.count}))
        t.replace(STATE)

    # timelapse
    async def shot(self, layer=False):
        d = self.dir
        if not d or not self.option("timelapse", 1) or not self.printing():
            return
        self.last_shot = time.monotonic()
        if layer and not self.layers:
            self.layers = True                      # from now on one picture a layer
            self.count = 0
            shutil.rmtree(d, ignore_errors=True)
        try:
            jpeg = await asyncio.to_thread(snapshot)
            self.camera = True
        except OSError:
            self.camera = False
            return
        if self.dir != d:
            return
        d.mkdir(parents=True, exist_ok=True)
        if shutil.disk_usage(d).free < MIN_FREE:
            return
        (d / f"{self.count:06d}.jpg").write_bytes(jpeg)
        self.count += 1

    async def render(self):
        FRAMES.mkdir(parents=True, exist_ok=True)
        await asyncio.sleep(20 if STEP > 10 else 1)
        for d in sorted(FRAMES.iterdir()):          # left over from a power cut
            if d.is_dir() and d != self.dir:
                self.renders.put_nowait(d)
        while True:
            d = await self.renders.get()
            n = len(list(d.glob("*.jpg"))) if d.is_dir() else 0
            if n < 10:
                shutil.rmtree(d, ignore_errors=True)
                continue
            self.rendering = d.name
            fps, part = max(10, min(60 if n > 1800 else 30, n // 8)), d / "video.mp4"
            log("Video:", d.name, n, "pictures at", fps)
            p = await asyncio.create_subprocess_exec(
                "nice", "-n", "19", "ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(d / "%06d.jpg"),
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2,tpad=stop_mode=clone:stop_duration=2,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "1", "-movflags", "+faststart", str(part))
            if await p.wait() == 0:
                VIDEOS.mkdir(parents=True, exist_ok=True)
                shutil.move(part, VIDEOS / f"{d.name}.mp4")
                shutil.rmtree(d, ignore_errors=True)
                self.video = f"{d.name}.mp4"
            else:
                log("Video failed, pictures kept in", d)
            self.rendering = ""

    async def ticks(self):
        while True:
            await asyncio.sleep(1)
            if self.printing() and self.job:
                if not self.layers and time.monotonic() - self.last_shot >= STEP:
                    await self.shot()
            else:
                await asyncio.sleep(4)
                try:
                    await asyncio.to_thread(snapshot)
                    self.camera = True
                except OSError:
                    self.camera = False

    # watching
    async def start_child(self):
        self.child = await asyncio.create_subprocess_exec(
            sys.executable, str(Path(__file__).resolve()), "--look", stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE)
        line = await asyncio.wait_for(self.child.stdout.readline(), 180)
        if line.strip() != b"ready":
            raise RuntimeError("The watcher can't run on this computer")

    async def stop_child(self):
        c, self.child = self.child, None
        if c and c.returncode is None:
            c.kill()
            await c.wait()

    async def watch(self):
        while True:
            await asyncio.sleep(1)
            if not (self.printing() and self.job and self.option("cam_watch", 2)) or self.child_error:
                if self.child and not (self.job and self.option("cam_watch", 2) and not self.child_error):
                    await self.stop_child()         # gives its memory back
                continue
            try:
                try:
                    jpeg = await asyncio.to_thread(snapshot)
                    self.camera = True
                except OSError:
                    self.camera = False
                    await asyncio.sleep(10)
                    continue
                if not self.child:
                    await self.start_child()
                self.child.stdin.write(b"%d\n" % len(jpeg) + jpeg)
                await self.child.stdin.drain()
                line = await asyncio.wait_for(self.child.stdout.readline(), 120)
                if not line:
                    raise RuntimeError("The watcher stopped")
                r = json.loads(line)
            except (RuntimeError, OSError, asyncio.TimeoutError) as e:
                self.child_error = str(e) or "This computer is too slow for watching"
                log("Watching is off for this print:", self.child_error)
                await self.stop_child()
                continue
            if "found" in r and self.printing():
                self.took = r["took"]
                if time.time() >= self.quiet_until:
                    self.judge.add(r["found"])
                    await self.decide(jpeg, r["found"])
            await asyncio.sleep(max(PACE, 4 * self.took))     # at most a fifth of one core

    async def decide(self, jpeg, found):
        level = self.judge.level()
        if not level or self.alert and self.alert["level"] >= level:
            return
        pause = level == 2 and self.option("cam_watch", 2) == 2
        self.picture = await asyncio.to_thread(marked, jpeg, found)
        self.alert = {"level": level, "paused": pause, "at": time.time()}
        log("This print looks", "failed" if level == 2 else "odd", self.job)
        if pause:
            try:
                await self.call("printer.print.pause")
            except (RuntimeError, asyncio.TimeoutError) as e:
                self.alert["paused"] = False
                log("Pause:", e)
        self.save()


def marked(jpeg, found):
    from PIL import Image, ImageDraw
    im = Image.open(io.BytesIO(jpeg)).convert("RGB")
    im.thumbnail((960, 960))
    d = ImageDraw.Draw(im)
    for f in found:
        if f[0] >= 0.2:
            x1, y1, x2, y2 = (max(0, min(1, v)) for v in f[1:])
            d.rectangle([x1 * im.width, y1 * im.height, max(x1, x2) * im.width, max(y1, y2) * im.height], outline=(255, 90, 60), width=4)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=80)
    return base64.b64encode(b.getvalue()).decode()


tasks = set()


def spawn(c):
    t = asyncio.create_task(c)
    tasks.add(t)

    def done(t):
        tasks.discard(t)
        if not t.cancelled() and t.exception():
            log("Error:", repr(t.exception()))
    t.add_done_callback(done)


async def main():
    s = Service()
    await asyncio.gather(s.connect(), s.ticks(), s.watch(), s.render())


if __name__ == "__main__":
    if "--look" in sys.argv:
        looker()
    elif "--test" in sys.argv:
        rest = sys.argv[sys.argv.index("--test") + 1:]
        if rest:
            jpeg = Path(rest[0]).read_bytes()
        else:
            from PIL import Image
            b = io.BytesIO()
            Image.new("RGB", (1920, 1080), (90, 90, 90)).save(b, "JPEG")
            jpeg = b.getvalue()
        net = load_model()
        t = time.monotonic()
        found = look(net, jpeg)
        t = time.monotonic() - t
        print(f"{t:.1f} seconds a picture, so one look every {max(PACE, 4 * t) + t:.0f} seconds.")
        for f in found:
            print("found, confidence %.2f, at %.2f %.2f %.2f %.2f" % f)
        if t > 30:
            print("That is too slow to be useful. Choose Off under Settings, Camera; the timelapse still works.")
    else:
        asyncio.run(main())
