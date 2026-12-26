# -*- coding: utf-8 -*-
"""B 실험 그림 만들기(색상 벡터와 텍스트의 비교). ComfyUI 2.1(포트 8189)을 켜 둔 채 다른 창에서 실행한다.
  python run_make.py --test    시험: 한 이미지(545 시아)를 모든 조건으로 만들고 멈춤
  python run_make.py --respond 작동 확인: 반대되는 색을 시켜 모델이 색 지시를 따르는지 봄(25장)
  python run_make.py --respond2 작동 확인 2: 색 낱말을 뺀 글로 다시 확인(24장, 필요하면 8장 더)
  python run_make.py --night   2×2 비교 1,176장(언제 멈춰도 이어짐)
  python run_make.py           전체: 시험을 통과한 뒤에만 돈다. Y를 눌러야 시작하고, 꺼졌다가 다시 실행하면 이어진다"""
import argparse, collections, csv, hashlib, io, json, mimetypes, os, sys, time, urllib.error, urllib.parse, urllib.request, uuid, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(HERE, *a)
BASE = os.environ.get("COMFY_URL", "http://127.0.0.1:8189"); OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434"); COMFY_DIR = os.environ.get("COMFY21", r"I:\AI\ComfyUI_21")
UNET, CLIPS, VAE = "qwen_image_2.1_int8_convrot.safetensors", ("qwen3vl_8b_int8_convrot.safetensors", "qwen3vl_8b_w4a8.safetensors", "qwen3vl_8b_bf16.safetensors"), "qwen_image_2.1_vae_bf16.safetensors"
STEPS, MID, MIDCOND = 25, (3, 6, 10, 15), ("N", "T5", "V5"); CONDS = ("N", "T5", "V1", "V3", "V5", "V10", "R3", "K"); TESTID = "src_545_sia"; WAIT = float(os.environ.get("BMAKE_WAIT", 1))
class Stop(Exception): pass
class Down(Exception): pass
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
    return h.hexdigest()
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def req(url, data=None, head=None, timeout=60):
    try:
        with OP.open(urllib.request.Request(url, data, head or {}), timeout=timeout) as r: return r.read()
    except urllib.error.HTTPError as e: raise RuntimeError(f"HTTP {e.code}: " + e.read().decode("utf-8", "replace")[:900])
    except (urllib.error.URLError, OSError) as e: raise Down(str(e))
def js(path, obj=None, base=None, timeout=60): return json.loads(req((base or BASE) + path, None if obj is None else json.dumps(obj).encode(), {"Content-Type": "application/json"}, timeout))
def opts(node, field):
    try: i = js("/object_info/" + node)
    except RuntimeError: return None
    if node not in i: return None
    s = {**i[node]["input"].get("required", {}), **i[node]["input"].get("optional", {})}.get(field)
    return [] if not s else s[0] if isinstance(s[0], list) else (s[1].get("options", []) if len(s) > 1 and isinstance(s[1], dict) else [])
def ready():
    try: st = js("/system_stats", timeout=8)
    except Down: raise Stop("ComfyUI 2.1에 연결할 수 없습니다. 다른 Anaconda Prompt 창에서 먼저 켜 주세요.\n  conda activate D:\\users\\mrobo\\comfyui21\n  cd /d I:\\AI\\ComfyUI_21\n  python main.py --listen 127.0.0.1 --port 8189")
    bad = []; clip = next((c for c in CLIPS if c in (opts("CLIPLoader", "clip_name") or [])), None)
    if opts("TextEncodeQwenImage21", "prompt") is None: bad.append("TextEncodeQwenImage21 노드가 없음")
    if UNET not in (opts("UNETLoader", "unet_name") or []): bad.append(UNET + " 없음")
    if not clip: bad.append(CLIPS[0] + " 없음")
    if VAE not in (opts("VAELoader", "vae_name") or []): bad.append(VAE + " 없음")
    if bad: raise Stop("준비가 덜 됐습니다: " + " / ".join(bad))
    mid = all(opts(n, f) is not None for n, f in (("SamplerCustomAdvanced", "noise"), ("SplitSigmas", "step"), ("BasicScheduler", "steps"), ("CFGGuider", "cfg"), ("RandomNoise", "noise_seed"), ("DisableNoise", "x"), ("KSamplerSelect", "sampler_name")))
    try:
        for m in js("/api/ps", base=OLLAMA, timeout=4).get("models", []): js("/api/generate", dict(model=m["name"], keep_alive=0), base=OLLAMA, timeout=30); print(f"[준비] Ollama 모델 {m['name']}을 그래픽 메모리에서 내렸습니다.")
    except (Down, RuntimeError, ValueError, KeyError): pass
    return st, dict(clip=clip, cache=opts("QwenImage21Cache", "device") is not None, mid=mid)
UP = {}
def upload(rel):
    if rel in UP: return UP[rel]
    b = "----b" + uuid.uuid4().hex; name = "bmake_" + rel.replace("/", "_"); body = b""
    for k, v in (("overwrite", "true"), ("type", "input")): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: {mimetypes.guess_type(name)[0] or "image/png"}\r\n\r\n'.encode() + open(P(rel), "rb").read() + f"\r\n--{b}--\r\n".encode()
    r = json.loads(req(BASE + "/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b})); UP[rel] = (r["subfolder"] + "/" if r.get("subfolder") else "") + r["name"]; return UP[rel]
def flow(j, E, staged, save_mid):
    N = lambda t, **i: dict(class_type=t, inputs=i)
    w = {"1": N("UNETLoader", unet_name=UNET, weight_dtype="default"), "3": N("CLIPLoader", clip_name=E["clip"], type="qwen_image", device="default"), "4": N("VAELoader", vae_name=VAE),
         "5": N("TextEncodeQwenImage21", clip=["3", 0], prompt=j["prompt"], negative_prompt="", resolution=1024, vae=["4", 0]), "6": N("EmptyLatentImage", width=j["w"], height=j["h"], batch_size=1)}
    m = ["1", 0]
    if E["cache"]: w["2"] = N("QwenImage21Cache", model=["1", 0], device="auto", dtype="default"); m = ["2", 0]
    for i, r in enumerate(j["refs"], 1): w[str(20 + i)] = N("LoadImage", image=upload(r)); w["5"]["inputs"][f"images.image_{i}"] = [str(20 + i), 0]
    out = {}
    if not staged: w["9"] = N("KSampler", model=m, positive=["5", 0], negative=["5", 1], latent_image=["6", 0], seed=j["seed"], steps=STEPS, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0); last = ["9", 0]
    else:
        w["30"] = N("BasicScheduler", model=m, scheduler="simple", steps=STEPS, denoise=1.0); w["31"] = N("CFGGuider", model=m, positive=["5", 0], negative=["5", 1], cfg=1.0); w["32"] = N("KSamplerSelect", sampler_name="euler"); w["33"] = N("RandomNoise", noise_seed=j["seed"]); w["34"] = N("DisableNoise")
        sig, last, prev = ["30", 0], ["6", 0], 0
        for n, s in enumerate(MID):
            a, b = str(40 + n), str(50 + n); w[a] = N("SplitSigmas", sigmas=sig, step=s - prev); w[b] = N("SamplerCustomAdvanced", noise=["33" if n == 0 else "34", 0], guider=["31", 0], sampler=["32", 0], sigmas=[a, 0], latent_image=last); last, sig, prev = [b, 0], [a, 1], s
            if save_mid: w[str(60 + n)] = N("VAEDecode", samples=[b, 1], vae=["4", 0]); w[str(70 + n)] = N("PreviewImage", images=[str(60 + n), 0]); out[str(70 + n)] = s
        w["58"] = N("SamplerCustomAdvanced", noise=["34", 0], guider=["31", 0], sampler=["32", 0], sigmas=sig, latent_image=last); last = ["58", 0]
    w["10"] = N("VAEDecode", samples=last, vae=["4", 0]); w["11"] = N("PreviewImage", images=["10", 0]); out["11"] = STEPS
    return w, out
def make(j, E, staged, save_mid, timeout=1200):
    w, out = flow(j, E, staged, save_mid); t0 = time.time(); r = js("/prompt", dict(prompt=w, client_id="bmake"))
    if r.get("node_errors"): raise RuntimeError("요청 오류 " + json.dumps(r["node_errors"], ensure_ascii=False)[:900])
    while True:
        time.sleep(WAIT); h = js("/history/" + r["prompt_id"])
        if r["prompt_id"] in h:
            h = h[r["prompt_id"]]; s = h.get("status", {})
            if s.get("status_str") == "error": raise RuntimeError("실행 오류 " + next((m[1].get("exception_message", "") for m in s.get("messages", []) if m and m[0] == "execution_error"), "")[:700])
            if s.get("completed") or "11" in h.get("outputs", {}): break
        if time.time() - t0 > timeout: raise RuntimeError(f"{timeout}초가 지나도 끝나지 않음")
    sec = time.time() - t0; res = {}
    for nid, step in out.items():
        im = h.get("outputs", {}).get(nid, {}).get("images", [])
        if not im: raise RuntimeError(f"결과 그림이 없음(단계 {step})")
        res[step] = req(BASE + "/view?" + urllib.parse.urlencode(dict(filename=im[0]["filename"], subfolder=im[0].get("subfolder", ""), type=im[0].get("type", "temp"))), timeout=120)
    return res, sec, w
def arr(b):
    import cv2
    return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
def color(a, b):
    """갤러리와 같은 색감 원점수: 색상 18 × 채도 8 분포가 겹치는 넓이 × 100"""
    import cv2
    H = []
    for m in (a, b):
        h, w = m.shape[:2]; x = cv2.calcHist([cv2.cvtColor(cv2.resize(m, (128, round(128 * h / w)), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)], [0, 1], None, [18, 8], [0, 180, 0, 256]); H.append(cv2.normalize(x, x, 1, 0, cv2.NORM_L1))
    return float(cv2.compareHist(H[0], H[1], cv2.HISTCMP_INTERSECT)) * 100
def atomic(path, b):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".part", "wb") as f: f.write(b)
    os.replace(path + ".part", path)
def store(j, res, folder):
    import cv2
    atomic(P(folder, "final", j["key"] + ".png"), res[STEPS])
    for s, b in res.items():
        if s != STEPS: m = arr(b); ok, e = cv2.imencode(".webp", cv2.resize(m, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 95]); atomic(P(folder, "mid", f"{j['key']}_s{s:02d}.webp"), e.tobytes())
def load():
    F = json.load(open(P("files.json"), encoding="utf-8")); bad = [f for f, h in F.items() if not os.path.exists(P(f)) or sha(P(f)) != h]
    if bad: raise Stop(f"파일이 없거나 바뀌었습니다({len(bad)}개): {bad[:3]}  압축을 새 폴더에 다시 풀어 주세요.")
    J = [json.loads(l) for l in open(P("jobs.jsonl"), encoding="utf-8")]; print(f"[준비] 파일 지문 일치 {len(F)}/{len(F)}  작업 {len(J)}장"); return J
def test(J):
    import cv2
    st, E = ready(); T = [j for j in J if j["id"] == TESTID]; org = cv2.imread(P(T[0]["original"])); D = "test"; info = dict(system=st, engine=E, steps=STEPS, cfg=1.0, sampler="euler", scheduler="simple", mid=list(MID))
    mf = {k: os.path.join(COMFY_DIR, "models", d, f) for k, d, f in (("unet", "diffusion_models", UNET), ("clip", "text_encoders", E["clip"]), ("vae", "vae", VAE))}
    print("[준비] 모델 파일 지문을 계산합니다(몇 분 걸릴 수 있음)."); info["models"] = {k: dict(file=os.path.basename(f), sha256=sha(f) if os.path.exists(f) else None) for k, f in mf.items()}
    t5 = next(j for j in T if j["cond"] == "T5"); print("[시험 1] 보통 방식으로 한 장(모델을 올리느라 처음은 오래 걸림)"); a, s, _ = make(t5, E, False, False); a2, s0, _ = make(dict(t5, seed=t5["seed"] + 1), E, False, False); print(f"  첫 장 {s:.0f}초, 둘째 장 {s0:.0f}초"); staged = False
    if E["mid"]:
        try:
            b, s1, _ = make(t5, E, True, True); d = float(np.abs(arr(a[STEPS]).astype(int) - arr(b[STEPS]).astype(int)).mean()); d2 = float(np.abs(arr(a[STEPS]).astype(int) - arr(a2[STEPS]).astype(int)).mean()); staged = d <= 2.0
            info["mid_check"] = dict(diff=d, other_seed_diff=d2, sec=s1); print(f"[시험 2] 중간 결과 저장 방식 {s1:.0f}초  보통 방식과의 차이 {d:.2f} (시드가 다를 때 {d2:.1f}) → " + ("같은 그림, 중간 결과를 저장합니다" if staged else "그림이 달라져 중간 결과는 저장하지 않습니다"))
        except RuntimeError as e: info["mid_error"] = str(e); print("[시험 2] 중간 결과 저장을 쓸 수 없습니다:", str(e)[:300])
    else: print("[시험 2] 필요한 노드가 없어 중간 결과는 저장하지 않습니다")
    first = (b, s1) if staged else (a, s0)   # 같은 요청을 다시 보내면 ComfyUI가 저장해 둔 답을 돌려주어 시간이 0초가 되므로 다시 쓴다
    info["staged"] = staged; ims = [("original", org)]; sec = {}; rows = []
    for j in T:
        if j["cond"] == "T5": (res, sec["T5"]), w = first, flow(j, E, staged, staged)[0]
        else: res, sec[j["cond"]], w = make(j, E, staged, staged and j["cond"] in MIDCOND)
        store(j, res, D); m = arr(res[STEPS]); ims.append((j["cond"], m)); c = {k: color(org, arr(v)) for k, v in sorted(res.items())}; rows.append(dict(key=j["key"], sec=round(sec[j["cond"]], 1), color={str(k): round(v, 1) for k, v in c.items()}))
        print(f"  {j['cond']:<4}{sec[j['cond']]:5.0f}초  색감 원점수 {c[STEPS]:.1f}" + ("  중간 " + " ".join(f"{k}단계 {v:.0f}" for k, v in c.items() if k != STEPS) if len(c) > 1 else ""), flush=True)
        json.dump(w, open(P(D, f"workflow_{j['cond']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    H = 600; line = []
    for n, m in ims: m = cv2.resize(m, (round(m.shape[1] * H / m.shape[0]), H), interpolation=cv2.INTER_AREA); m = cv2.copyMakeBorder(m, 40, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255)); cv2.putText(m, n, (8, 28), 0, .9, (0, 0, 0), 2); line.append(m)
    cv2.imencode(".jpg", np.hstack(line))[1].tofile(P(D, "sheet.jpg")); n = collections.Counter(j["cond"] for j in J); hr = sum(n[c] * sec[c] for c in n) / 3600; info.update(rows=rows, hours=round(hr, 1), jobs_sha=sha(P("jobs.jsonl"))); json.dump(info, open(P(D, "test.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with zipfile.ZipFile(P("B_make_test.zip"), "w", zipfile.ZIP_STORED) as z:
        for d, _, fs in os.walk(P(D)):
            for f in fs: z.write(os.path.join(d, f), os.path.relpath(os.path.join(d, f), HERE))
    print(f"\n시험이 끝났습니다. 전체는 약 {hr:.1f}시간으로 어림합니다.\n보낼 파일: {P('B_make_test.zip')}\n그림을 확인하기 전에는 전체를 돌리지 마세요.")
def respond():
    """작동 확인: 원본과 반대되는 색을 텍스트(XT)와 벡터(XV)로 시켰을 때 그림의 색이 그쪽으로 움직이는지 잰다. 원본 색을 쓰는 본 비교는 하지 않는다."""
    import cv2
    if not os.path.exists(P("test", "test.json")): raise Stop("시험을 먼저 해 주세요.  python run_make.py --test")
    I = json.load(open(P("test", "test.json"), encoding="utf-8")); T = [json.loads(l) for l in open(P("jobs_respond.jsonl"), encoding="utf-8")]; st, E = ready(); D = "respond"; os.makedirs(P(D), exist_ok=True); t0 = time.time(); n = 0
    ab = lambda m: cv2.cvtColor(cv2.resize(m, (96, 128), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_BGR2Lab).reshape(-1, 3)[:, 1:].mean(0)
    for i, j in enumerate(T, 1):
        if os.path.exists(P(D, "final", j["key"] + ".png")): continue
        res, s, _ = make(j, E, I["staged"], I["staged"] and j["cond"] == "T5"); store(j, res, D); n += 1; print(f"  {i}/{len(T)} {j['key']:<18}{s:4.0f}초  남은 시간 약 {(time.time() - t0) / n * (len(T) - i) / 60:.0f}분", flush=True)
    img = lambda k: cv2.imdecode(np.fromfile(P(D, "final", k + ".png"), np.uint8), cv2.IMREAD_COLOR); rows = []; line = []
    for j in T:
        if j["cond"] != "N": continue
        k = j["key"][2:]; A, B, C = img("N_" + k), img("XT_" + k), img("XV_" + k); t = np.uint8([[[int(h[a:a + 2], 16) for a in (5, 3, 1)] for h in j["target"]]]); w = np.array(j["share"]) / sum(j["share"]); tg = (cv2.cvtColor(t.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)[0][:, 1:] * w[:, None]).sum(0); d = tg - ab(A); r = [float((ab(x) - ab(A)) @ d / (d @ d)) for x in (B, C)]
        rows.append(dict(key=k, text=round(r[0], 3), vector=round(r[1], 3))); h = [cv2.resize(x, (240, 350)) for x in (A, B, C)]; q = np.full((350, 40, 3), 255, np.uint8)
        for u in range(5): q[u * 70:u * 70 + 66] = t[0, u]
        line.append(np.hstack(h + [q])); print(f"  {k:<14} 시킨 색 쪽으로 움직인 정도  텍스트 {r[0] * 100:4.0f}%  벡터 {r[1] * 100:4.0f}%")
    if len(line) % 2: line.append(np.full_like(line[0], 255))
    cv2.imencode(".jpg", np.vstack([np.hstack(line[a:a + 2]) for a in range(0, len(line), 2)]))[1].tofile(P(D, "sheet.jpg")); json.dump(rows, open(P(D, "respond.json"), "w"), indent=0)
    ok = [sum(r[c] >= .2 for r in rows) for c in ("text", "vector")]; print(f"\n20% 넘게 움직인 이미지: 텍스트 {ok[0]}/{len(rows)}  벡터 {ok[1]}/{len(rows)}  (6장 이상이면 지시가 작동한다고 봄)")
    with zipfile.ZipFile(P("B_make_respond.zip"), "w", zipfile.ZIP_STORED) as z:
        for d, _, fs in os.walk(P(D)):
            for f in fs: z.write(os.path.join(d, f), os.path.relpath(os.path.join(d, f), HERE))
    print(f"보낼 파일: {P('B_make_respond.zip')}")
def respond2():
    """작동 확인 2: 의상·배경 등에서 색 낱말을 모두 빼고 같은 이미지에 반대 색을 다시 시킨다. 텍스트와 벡터가 둘 다 안 되면 색 견본 그림(XS)을 이어서 시험한다."""
    import cv2
    if not os.path.exists(P("test", "test.json")): raise Stop("test 폴더가 없습니다. 지난 시험을 한 B_make 폴더에 덮어 풀어 주세요.")
    I = json.load(open(P("test", "test.json"), encoding="utf-8")); T = [json.loads(l) for l in open(P("jobs_respond2.jsonl"), encoding="utf-8")]; st, E = ready(); D = "respond2"; os.makedirs(P(D), exist_ok=True)
    ab = lambda m: cv2.cvtColor(cv2.resize(m, (96, 128), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_BGR2Lab).reshape(-1, 3)[:, 1:].mean(0)
    img = lambda k: cv2.imdecode(np.fromfile(P(D, "final", k + ".png"), np.uint8), cv2.IMREAD_COLOR); NM = dict(XT="텍스트", XV="벡터", XS="견본 그림"); res = collections.defaultdict(dict)
    def draw(L, tag):
        t0 = time.time(); n = 0; todo = [j for j in L if not os.path.exists(P(D, "final", j["key"] + ".png"))]; print(f"[{tag}] {len(L)}장 중 남은 것 {len(todo)}장", flush=True)
        for j in todo: r, s, _ = make(j, E, I["staged"], False); store(j, r, D); n += 1; print(f"  {n}/{len(todo)} {j['key']:<18}{s:4.0f}초  남은 시간 약 {(time.time() - t0) / n * (len(todo) - n) / 60:.0f}분", flush=True)
    def measure(c):
        for j in T:
            if j["cond"] != c: continue
            k = j["key"][3:]; A = img("N_" + k); t = np.uint8([[[int(h[a:a + 2], 16) for a in (5, 3, 1)] for h in j["target"]]]); w = np.array(j["share"]) / sum(j["share"]); d = (cv2.cvtColor(t.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)[0][:, 1:] * w[:, None]).sum(0) - ab(A); res[k][c] = round(float((ab(img(j["key"])) - ab(A)) @ d / (d @ d)), 3)
        n = sum(v[c] >= .2 for v in res.values()); print(f"  {NM[c]}: 시킨 색 쪽으로 20% 넘게 움직인 이미지 {n}/8   " + "  ".join(f"{v[c] * 100:.0f}%" for v in res.values())); return n
    draw([j for j in T if j["cond"] != "XS"], "1단계 색 낱말을 뺀 글"); n = {c: measure(c) for c in ("XT", "XV")}
    if max(n.values()) < 6: print("\n텍스트와 벡터가 모두 기준(6장)에 못 미쳐 색 견본 그림을 이어서 시험합니다."); draw([j for j in T if j["cond"] == "XS"], "2단계 색 견본 그림"); n["XS"] = measure("XS")
    line = []
    for j in T:
        if j["cond"] == "N": k = j["key"][2:]; q = np.full((350, 40, 3), 255, np.uint8); [q.__setitem__(slice(u * 70, u * 70 + 66), [int(j["target"][u][a:a + 2], 16) for a in (5, 3, 1)]) for u in range(5)]; line.append(np.hstack([cv2.resize(img(c + "_" + k), (240, 350)) for c in ["N"] + list(n)] + [q]))
    cv2.imencode(".jpg", np.vstack([np.hstack(line[a:a + 2]) for a in range(0, 8, 2)]))[1].tofile(P(D, "sheet.jpg")); json.dump(dict(shift=res, passed=n, rule="20% 이상 6/8"), open(P(D, "respond2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with zipfile.ZipFile(P("B_make_respond2.zip"), "w", zipfile.ZIP_STORED) as z:
        for d, _, fs in os.walk(P(D)):
            for f in fs: z.write(os.path.join(d, f), os.path.relpath(os.path.join(d, f), HERE))
    print(f"\n끝났습니다. 보낼 파일: {P('B_make_respond2.zip')}")
def night():
    """2×2 비교: 색 문장(없음 N, 색 이름 T5, 색 코드 V5) × 의상·배경의 색 낱말(on 있음, off 뺌). 한 이미지의 6장을 이어 그리므로 언제 멈춰도 짝이 맞는다."""
    if not os.path.exists(P("test", "test.json")): raise Stop("test 폴더가 없습니다. 지난 시험을 한 B_make 폴더에 덮어 풀어 주세요.")
    I = json.load(open(P("test", "test.json"), encoding="utf-8")); T = [json.loads(l) for l in open(P("jobs_2x2.jsonl"), encoding="utf-8")]; st, E = ready(); D = "out2x2"
    if E["clip"] != I["engine"]["clip"] or E["cache"] != I["engine"]["cache"] or st.get("system", {}).get("comfyui_version") != I["system"].get("system", {}).get("comfyui_version"): raise Stop("시험할 때와 ComfyUI 판이나 모델이 다릅니다. 섞이지 않게 멈췄습니다.")
    try:
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); print("[준비] 도는 동안 컴퓨터가 저절로 절전되지 않게 했습니다(화면은 꺼져도 됩니다).")
    except AttributeError: pass
    import shutil
    todo = [j for j in T if not os.path.exists(P(D, "final", j["key"] + ".png"))]; free = shutil.disk_usage(HERE).free / 2 ** 30; print(f"[2×2] 끝난 것 {len(T) - len(todo)}/{len(T)}  남은 것 {len(todo)}장  약 {len(todo) * 110 / 3600:.0f}시간  디스크 빈 자리 {free:.0f}GB\n언제든 Ctrl+C로 멈춰도 되고, 같은 명령을 다시 치면 이어집니다.", flush=True)
    if free < 5: raise Stop("디스크 빈 자리가 5GB보다 적습니다.")
    os.makedirs(P(D), exist_ok=True); lp = P(D, "log.csv"); new = not os.path.exists(lp); t0 = time.time(); fail = done = 0
    with open(lp, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new: w.writerow("time key cond id seed width height seconds sha256 status".split())
        for j in todo:
            for k in range(3):
                try: res, s, _ = make(j, E, I["staged"], I["staged"]); store(j, res, D); h = hashlib.sha256(res[STEPS]).hexdigest(); stt = "ok" if arr(res[STEPS]).std() > 3 else "blank"; break
                except Down as e: h, s, stt = "", 0, "연결 끊김"; print("  ComfyUI 연결이 끊겨 1분 기다립니다", flush=True); UP.clear(); time.sleep(60 * WAIT)
                except RuntimeError as e: h, s, stt = "", 0, str(e)[:300]; print(f"  {j['key']} 실패({k + 1}/3): {stt[:160]}", flush=True); UP.clear(); time.sleep(10 * WAIT)
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), j["key"], j["cond"], j["id"], j["seed"], j["w"], j["h"], round(s, 1), h, stt]); f.flush(); done += 1; fail = 0 if h else fail + 1
            if fail >= 3: raise Stop("세 장이 이어서 실패했습니다. ComfyUI 창을 확인한 뒤 같은 명령을 다시 실행하면 이어집니다.")
            if done % 6 == 0 or done == len(todo): print(f"  {time.strftime('%H:%M')}  {len(T) - len(todo) + done}/{len(T)}  한 장 {(time.time() - t0) / done:.0f}초  남은 시간 약 {(time.time() - t0) / done * (len(todo) - done) / 3600:.1f}시간", flush=True)
    print(f"\n끝났습니다. 그림은 {P(D)} 폴더에 있습니다.")
def full(J, yes):
    raise Stop("지금 작업 목록에는 의상과 배경에 색 낱말이 남아 있어 전체 실행을 막아 두었습니다. 작동 확인 2의 결과를 본 뒤 새 꾸러미로 돌립니다.")
    if not os.path.exists(P("test", "test.json")): raise Stop("시험을 먼저 해 주세요.  python run_make.py --test")
    if not os.path.exists(P("respond", "respond.json")): raise Stop("작동 확인을 먼저 해 주세요.  python run_make.py --respond")
    I = json.load(open(P("test", "test.json"), encoding="utf-8"))
    if I["jobs_sha"] != sha(P("jobs.jsonl")): raise Stop("시험한 뒤 작업 목록이 바뀌었습니다. 시험을 다시 해 주세요.")
    todo = [j for j in J if not os.path.exists(P("out", "final", j["key"] + ".png"))]; print(f"[전체] 끝난 것 {len(J) - len(todo)}/{len(J)}  남은 것 {len(todo)}장  약 {I['hours'] * len(todo) / len(J):.1f}시간")
    if not todo: return pack(J)
    if not yes and input("시작하려면 Y를 누르고 Enter: ").strip().upper() != "Y": print("시작하지 않았습니다."); return
    st, E = ready(); staged = I["staged"]
    if E["clip"] != I["engine"]["clip"] or E["cache"] != I["engine"]["cache"] or st.get("system", {}).get("comfyui_version") != I["system"].get("system", {}).get("comfyui_version"): raise Stop("시험할 때와 ComfyUI 판이나 모델이 다릅니다. 섞이지 않게 멈췄습니다.")
    os.makedirs(P("out"), exist_ok=True); lp = P("out", "log.csv"); new = not os.path.exists(lp); t0 = time.time(); fail = done = 0
    with open(lp, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new: w.writerow("time key cond id seed width height staged seconds sha256 status".split())
        for j in todo:
            for k in range(3):
                try: res, s, _ = make(j, E, staged, staged and j["cond"] in MIDCOND); store(j, res, "out"); h = hashlib.sha256(res[STEPS]).hexdigest(); stt = "ok" if arr(res[STEPS]).std() > 3 else "blank"; break
                except Down as e:
                    h, s, stt = "", 0, "연결 끊김"; print("  ComfyUI 연결이 끊겨 기다립니다:", str(e)[:80]); UP.clear(); time.sleep(60 * WAIT)
                except RuntimeError as e: h, s, stt = "", 0, str(e)[:300]; print(f"  {j['key']} 실패({k + 1}/3): {stt[:160]}"); time.sleep(5 * WAIT)
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), j["key"], j["cond"], j["id"], j["seed"], j["w"], j["h"], staged, round(s, 1), h, stt]); f.flush(); done += 1; fail = 0 if h else fail + 1
            if fail >= 3: raise Stop("세 장이 이어서 실패했습니다. ComfyUI 창을 확인한 뒤 같은 명령을 다시 실행하면 이어집니다.")
            if done % 10 == 0 or done == len(todo): print(f"  {len(J) - len(todo) + done}/{len(J)}  남은 시간 약 {(time.time() - t0) / done * (len(todo) - done) / 3600:.1f}시간", flush=True)
    pack(J)
def pack(J):
    miss = [j["key"] for j in J if not os.path.exists(P("out", "final", j["key"] + ".png"))]
    print(f"\n끝났습니다. 만든 그림 {len(J) - len(miss)}/{len(J)}" + (f"  빠진 것 {miss[:5]} - 같은 명령을 다시 실행하면 빠진 것만 만듭니다" if miss else "") + f"\n그림은 {P('out')} 폴더에 있습니다. 채점은 다음 꾸러미로 이 컴퓨터에서 합니다.")
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("--test", action="store_true"); A.add_argument("--respond", action="store_true"); A.add_argument("--respond2", action="store_true"); A.add_argument("--night", action="store_true"); A.add_argument("--yes", action="store_true", help=argparse.SUPPRESS); a = A.parse_args()
    try: J = load(); test(J) if a.test else respond() if a.respond else respond2() if a.respond2 else night() if a.night else full(J, a.yes)
    except Stop as e: print("\n멈춤: " + str(e)); sys.exit(1)
    except Down as e: print("\n멈춤: ComfyUI와 연결이 끊겼습니다. ComfyUI 창을 확인하고 다시 실행해 주세요. " + str(e)[:200]); sys.exit(1)
    except RuntimeError as e: print("\n멈춤: " + str(e)); sys.exit(1)
    except KeyboardInterrupt: print("\n멈췄습니다. 같은 명령을 다시 실행하면 이어집니다."); sys.exit(130)
