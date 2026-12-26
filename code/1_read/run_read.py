# -*- coding: utf-8 -*-
"""B 실험 판독 꾸러미. 그림을 새로 만들지 않고, 이미 있는 그림에서 관절점과 입력 글을 읽는다.
  python run_read.py --check   준비 검사 + 3장 시험 + 걸릴 시간 어림
  python run_read.py           전체(꺼졌다가 다시 실행해도 이어짐)"""
import argparse, base64, collections, csv, hashlib, io, json, os, random, re, socket, sys, time, urllib.error, urllib.request, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
try: sys.stdout.reconfigure(errors="replace")
except Exception: pass
P = lambda *a: os.path.join(HERE, *a)
OUT = os.environ.get("BREAD_OUT") or P("result"); OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434"); MODEL = "gemma4:12b"
WHO = ["haru", "sia", "moa", "teacher"]; ROUNDS = 3; RESID_MAX = .20      # 어긋남이 이보다 크면 자세가 달라 각도를 쓰지 않음(실행 전에 정한 값)
YAW = dict(front=0, three_quarter=45, side=90, rear=150); PIT = dict(low=-20, eye=0, high=30)
near = lambda v, R: min(R, key=lambda n: abs(v - R[n]))
class Stop(Exception): pass

def load(f): return json.load(open(P(f), encoding="utf-8"))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def rows(name):
    p = os.path.join(OUT, name); R = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            try: r = json.loads(l); R[r["id"]] = r
            except (ValueError, KeyError): pass          # 쓰다가 끊긴 마지막 줄은 버리고 다시 한다
    return R
def add(name, r):
    p = os.path.join(OUT, name); nl = b""
    if os.path.exists(p) and os.path.getsize(p):
        with open(p, "rb") as f: f.seek(-1, 2); nl = b"" if f.read(1) == b"\n" else b"\n"
    with open(p, "ab") as f: f.write(nl + (json.dumps(r, ensure_ascii=False) + "\n").encode("utf-8")); f.flush(); os.fsync(f.fileno())

# ---------- 1. 파일 대조 ----------
def items():
    M = load("manifest.json"); bad = [m["file"] for m in M if not os.path.exists(P(m["file"])) or sha(P(m["file"])) != m["sha256"]]
    if bad: raise Stop(f"그림 {len(bad)}장이 없거나 다릅니다. 압축을 새 폴더에 다시 풀어 주세요. 예: {bad[:3]}")
    print(f"[1] 그림 지문 일치 {len(M)}/{len(M)}"); return M

# ---------- 2. 관절점 ----------
def keypoints(M, limit=None):
    import cv2
    done = rows("keypoints.jsonl"); todo = [m for m in M if m["use"] and m["id"] not in done][:limit]
    if not todo: print(f"[2] 관절점 이미 끝남 {len(done)}장"); return done
    try: from rtmlib import Body
    except ImportError: raise Stop("rtmlib가 없습니다.  pip install rtmlib onnxruntime opencv-python pillow numpy")
    body = Body(mode="performance", backend="onnxruntime", device="cpu"); t0 = time.time()
    for n, m in enumerate(todo, 1):
        img = cv2.imdecode(np.fromfile(P(m["file"]), np.uint8), cv2.IMREAD_COLOR)
        if img is None: raise Stop(f"그림을 열 수 없습니다: {m['file']}")
        kp, sc = body(img); kp, sc = np.asarray(kp, float).reshape(-1, 17, 2), np.asarray(sc, float).reshape(-1, 17); best = None
        for k, s in zip(kp, sc):
            v = s > .3
            if v.sum() >= 5:
                a = float(np.ptp(k[v, 0]) * np.ptp(k[v, 1]) * s[v].mean())
                if best is None or a > best[0]: best = (a, k, s)
        r = dict(id=m["id"], w=img.shape[1], h=img.shape[0], people=len(kp), found=best is not None)
        if best: r["kp"] = [[round(float(x), 1), round(float(y), 1)] for x, y in best[1]]; r["conf"] = [round(float(c), 3) for c in best[2]]
        add("keypoints.jsonl", r); done[m["id"]] = r
        if n % 20 == 0 or n == len(todo): print(f"[2] 관절점 {n}/{len(todo)}  한 장 {(time.time() - t0) / n:.1f}초", flush=True)
    return done

# ---------- 3. 로컬 모델(Ollama) ----------
def http(path, data=None, timeout=600):
    r = urllib.request.Request(OLLAMA + path, None if data is None else json.dumps(data).encode(), {"Content-Type": "application/json"})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=timeout) as f: return json.loads(f.read())
def port(p):
    with socket.socket() as s: s.settimeout(.5); return s.connect_ex(("127.0.0.1", p)) == 0
def model_info():
    for p in (8188, 8189):
        if port(p): raise Stop(f"ComfyUI가 켜져 있습니다(포트 {p}). 그래픽 메모리가 모자라니 ComfyUI 창을 닫고 다시 실행해 주세요.")
    try: v = http("/api/version", timeout=10)["version"]; T = http("/api/tags", timeout=10)["models"]
    except (OSError, ValueError, KeyError): raise Stop("Ollama에 연결할 수 없습니다. Ollama를 설치하고 켜 주세요(https://ollama.com).")
    m = next((t for t in T if t.get("name") == MODEL or t.get("model") == MODEL), None)
    if not m: raise Stop(f"모델이 없습니다.  ollama pull {MODEL}")
    return dict(ollama=v, model=MODEL, digest=m["digest"])
def png(m):
    from PIL import Image
    im = Image.open(P(m["file"])).convert("RGB"); im.thumbnail((1024, 1024), Image.LANCZOS); b = io.BytesIO(); im.save(b, "PNG"); return base64.b64encode(b.getvalue()).decode()
def ask(img, text, props, seed):
    sch = dict(type="object", properties=props, required=list(props)); q = dict(model=MODEL, stream=False, think=False, format=sch, keep_alive="15m",
        options=dict(temperature=0, seed=seed, num_ctx=8192, num_predict=900), messages=[dict(role="user", content=text, images=[img])])
    err = ""
    for k in range(4):
        try:
            r = json.loads(http("/api/chat", q)["message"]["content"])
            if isinstance(r, dict) and all(isinstance(r.get(p), str) and r[p].strip() and ("enum" not in d or r[p] in d["enum"]) for p, d in props.items()): return {p: r[p].strip() for p in props}
            err = "답의 형식이 다름"
        except urllib.error.HTTPError as e:
            err = e.read().decode("utf-8", "replace")[:200]
            if "think" in err.lower() and "think" in q: q.pop("think"); continue
        except (OSError, ValueError, KeyError, TypeError) as e: err = str(e)[:200]
        q["options"]["seed"] += 1000; time.sleep(float(os.environ.get("BREAD_WAIT", 3)))
    return dict(error=err)

DIR = dict(front="the chest faces the camera squarely, both shoulders are equally visible", three_quarter="the chest is turned diagonally, one shoulder is clearly closer to the camera, the chest is still visible",
           side="the torso is seen from the side, the shoulders overlap", rear="the back of the torso is visible, even if the head turns back toward the camera")
HGT = dict(low="the camera is clearly below and looks up at the person", eye="the camera is roughly level, no clear upward or downward tilt", high="the camera is clearly above and looks down at the person, tops of the head and the floor are visible")
def cam_q(seed):
    R = random.Random(seed); d, h = list(DIR), list(HGT); R.shuffle(d); R.shuffle(h)
    t = "Look at this illustration and classify the camera. Judge the TORSO (chest or back), not the face or the eyes.\nbody_direction:\n" + "\n".join(f"- {k}: {DIR[k]}" for k in d) + "\ncamera_height:\n" + "\n".join(f"- {k}: {HGT[k]}" for k in h) + "\nAnswer in JSON."
    return t, dict(body_direction=dict(type="string", enum=d), camera_height=dict(type="string", enum=h))
YN = dict(type="string", enum=["yes", "no"])
EXC = ("This is an illustration of an adult character. It is being screened before a study so that unsuitable scenes can be left out. Answer yes or no.\n- school: school-style clothing, or a classroom setting\n"
       "- emphasis: the pose, clothing or framing puts clear emphasis on the body rather than on the scene\n- low_skirt: the camera looks up from below and the person wears a short skirt or short dress\nAnswer in JSON.", dict(school=YN, emphasis=YN, low_skirt=YN))
S = dict(type="string")
DESC = dict(pose=S, hands=S, outfit=S, hair_motion=S, expression=S, gaze=dict(type="string", enum=["at the viewer", "to the side", "downward", "upward", "eyes closed"]), background=S, props=S, line=S, shading=S, light=S, texture=S)
DQ = """Describe this illustration in English so that another artist could redraw it. One short phrase per field, under 25 words.
- pose: what the body does (standing, sitting, walking, leaning) and the position of the arms and legs
- hands: what each hand does
- outfit: every garment with its color and material
- hair_motion: only how the hair moves or hangs, not its color or style
- expression: the facial expression
- gaze: choose one
- background: the place and the main objects behind the person
- props: objects the person holds or uses, or "none"
- line: the line work (thickness, softness)
- shading: how shadows are drawn (number of steps, softness)
- light: strength and softness of the light and its source
- texture: the surface finish of the rendering
Rules: never mention the camera, viewpoint, angle, framing, or which way the body is turned. Do not mention age or body shape. In line, shading, light and texture do not use color names or color codes.
Answer in JSON."""
CAMW = re.compile(r"\b(camera|angle[ds]?|viewpoint|view(ed)?|perspective|facing|frontal|front-facing|three-quarter|3/4|profile|eye-level|eye level|close-up|full[- ]body|cowboy shot|foreshorten\w*|from (above|below|behind|the side)|(body|torso) (is )?turned|turned (away|sideways|to the side)|back to)\b", re.I)
COLW = re.compile(r"\b(red|orange|yellow|green|blue|purple|violet|pink|brown|beige|gr[ae]y|black|white|gold(en)?|silver|navy|teal|cyan|magenta|lavender|cream|amber|crimson|ivory|peach|turquoise)\b|#[0-9a-f]{3,6}|\d+ ?%", re.I)
OTHW = re.compile(r"\b(school|student|classroom|sailor|girl|teen\w*|child\w*|young|breasts?|bust|cleavage|thighs?|curvy|sexy|seductive|busty|voluptuous)\b", re.I)
def leaks(r):
    b = []
    for k in DESC:
        if k == "gaze": continue
        b += [f"{k}:{m.group(0)}" for m in CAMW.finditer(r[k])] + [f"{k}:{m.group(0)}" for m in OTHW.finditer(r[k])]
        if k in ("line", "shading", "light", "texture"): b += [f"{k}:{m.group(0)}" for m in COLW.finditer(r[k])]
    return b

def jobs(M):
    J = []
    for m in M:
        if m["use"]: J += [("camera", m, k) for k in range(ROUNDS)]
        if m["set"] == "gallery": J.append(("exclude", m, 0))
        if m["use"] and m["set"] == "gallery": J.append(("describe", m, 0))
    return sorted(J, key=lambda j: ("camera", "exclude", "describe").index(j[0]))
def do(kind, m, k):
    img = png(m)
    if kind == "camera": t, p = cam_q(1000 * k + 7); return ask(img, t, p, 11 + k)
    if kind == "exclude": return ask(img, *EXC, 11)
    note = ""
    for tr in range(3):
        r = ask(img, DQ + note, DESC, 11 + tr)
        if "error" in r: return r
        b = leaks(r)
        if not b: break
        note = "\nYour previous answer broke the rules with these words: " + ", ".join(sorted({x.split(":")[1] for x in b})) + ". Rewrite without them."
    r["flags"] = b; r["tries"] = tr + 1; return r
def sig(info): return hashlib.sha256((info["digest"] + repr([cam_q(1000 * k + 7) for k in range(ROUNDS)]) + repr(EXC) + DQ + repr(DESC)).encode()).hexdigest()[:12]
def read(M, info, limit=None):
    s = sig(info); done = rows("vision.jsonl")
    if any(r["sig"] != s for r in done.values()): raise Stop("앞서 쓴 모델이나 질문이 지금과 다릅니다. 섞이지 않게 result 폴더 이름을 바꾼 뒤 다시 실행해 주세요.")
    ok = {i for i, r in done.items() if "error" not in r["ans"]}; J = [(f"{a}|{m['id']}|{k}", a, m, k) for a, m, k in jobs(M)]; todo = [j for j in J if j[0] not in ok]
    if limit: todo = todo[:limit]
    t0 = time.time(); fail = 0
    for n, (i, a, m, k) in enumerate(todo, 1):
        t = time.time(); r = do(a, m, k); add("vision.jsonl", dict(id=i, sig=s, sec=round(time.time() - t, 1), ans=r)); fail = fail + 1 if "error" in r else 0
        if fail >= 5: raise Stop(f"로컬 모델이 다섯 번 이어서 실패했습니다: {r['error']}\nOllama를 껐다 켠 뒤 같은 명령을 다시 실행하면 이어집니다.")
        if n % 20 == 0 or n == len(todo): e = (time.time() - t0) / n; print(f"[3] 판독 {n}/{len(todo)}  남은 시간 약 {e * (len(todo) - n) / 3600:.1f}시간", flush=True)
    return rows("vision.jsonl"), J

# ---------- 4. 정리 ----------
def vote(A):
    c = collections.Counter(A).most_common(1); return c[0] if c and c[0][1] >= 2 else (None, 1)
def report(M, K, V, info):
    from fit_angle import fit
    SC = load("scenes.json"); L = [f"B 판독 결과  모델 {info['model']}  지문 {info['digest'][:16]}  Ollama {info['ollama']}", ""]; T = []; hum = []
    for m in M:
        if not m["use"]: continue
        a = [V.get(f"camera|{m['id']}|{k}", {}).get("ans", {}) for k in range(ROUNDS)]; d, dn = vote([x["body_direction"] for x in a if "body_direction" in x]); h, hn = vote([x["camera_height"] for x in a if "camera_height" in x])
        k = K.get(m["id"], {}); r = dict(id=m["id"], set=m["set"], dir=d, dir_votes=dn, height=h, height_votes=hn, kp_found=k.get("found", False))
        if m["set"] == "known":
            s = SC[m["scene"]]; r.update(true_yaw=round(s["body_yaw"], 1), true_pitch=round(s["real_pitch"], 1), true_dir=near(s["body_yaw"], YAW), true_height=near(s["real_pitch"], PIT)); f = fit(s, k["kp"], k["conf"]) if k.get("found") else None
            if f: r.update(fit_yaw=f["body_yaw"], fit_pitch=f["pitch"], fit_resid=f["resid"], fit_ok=f["resid"] <= RESID_MAX)
        if m["set"] == "gallery" and (d is None or h is None): hum.append((m["id"], "카메라 답이 갈림"))
        if not k.get("found"): hum.append((m["id"], "관절점을 못 찾음"))
        T.append(r)
    N = [r for r in T if r["set"] == "known"]; F = [r for r in N if r.get("fit_ok")]
    if F:
        ey, ep = [abs(r["fit_yaw"] - r["true_yaw"]) for r in F], [abs(r["fit_pitch"] - r["true_pitch"]) for r in F]
        L += [f"[도구 검증 1] 인형 맞추기: 잰 그림 {len(F)}/{len(N)}  몸 방향 오차 중앙값 {np.median(ey):.1f}도(90% {np.quantile(ey, .9):.1f})  위아래 오차 중앙값 {np.median(ep):.1f}도(90% {np.quantile(ep, .9):.1f})"]
    for nm, a, t in (("몸 방향", "dir", "true_dir"), ("카메라 높이", "height", "true_height")):
        L.append(f"[도구 검증 2] 로컬 모델 {nm}: 정답 {sum(r[a] == r[t] for r in N)}/{len(N)}" + "  " + "  ".join(f"{c} {sum(r[a] == c for r in N if r[t] == c)}/{sum(r[t] == c for r in N)}" for c in (YAW if a == "dir" else PIT)))
    G = [r for r in T if r["set"] == "gallery"]; L += ["", f"[갤러리 원본 {len(G)}장] 몸 방향 {dict(collections.Counter(str(r['dir']) for r in G))}  높이 {dict(collections.Counter(str(r['height']) for r in G))}"]
    ex = collections.defaultdict(list)
    for m in M:
        if m["set"] == "gallery":
            a = V.get(f"exclude|{m['id']}|0", {}).get("ans", {})
            if "school" in a: ex[m["num"]].append("yes" in a.values())
    first = {m["num"]: not m["use"] for m in M if m["set"] == "gallery"}; loc = {n: sum(v) >= 2 for n, v in ex.items()}; same = sum(loc[n] == first[n] for n in loc)
    more = sorted(n for n in loc if loc[n] and not first[n]); L += [f"[제외 기준] 1차 목록과 일치 {same}/{len(loc)}번호  로컬이 더 걸러 낸 번호 {more or '없음'}"]; hum += [(n, "로컬이 제외 기준에 걸린다고 함") for n in more]
    D = {}
    for m in M:
        a = V.get(f"describe|{m['id']}|0", {}).get("ans", {})
        if "pose" in a:
            D[m["id"]] = a
            if a["flags"]: hum.append((m["id"], "입력 글에 금지 낱말: " + ", ".join(a["flags"])))
    err = [i for i, r in V.items() if "error" in r["ans"]]; L += [f"[입력 글] {len(D)}장  금지 낱말이 남은 글 {sum(bool(a['flags']) for a in D.values())}장", f"[실패] {len(err)}건" + (" - 같은 명령을 다시 실행하면 실패한 것만 다시 합니다" if err else ""), "", f"연구자가 볼 것 {len(hum)}건"]
    cols = []; [cols.append(c) for r in T for c in r if c not in cols]
    with open(os.path.join(OUT, "camera_table.csv"), "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(T)
    with open(os.path.join(OUT, "need_human.csv"), "w", newline="", encoding="utf-8-sig") as f: csv.writer(f).writerows([("그림", "까닭")] + hum)
    json.dump(D, open(os.path.join(OUT, "descriptions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); json.dump(dict(local=loc, first=first), open(os.path.join(OUT, "exclude.json"), "w", encoding="utf-8"), ensure_ascii=False)
    open(os.path.join(OUT, "report.txt"), "w", encoding="utf-8-sig").write("\n".join(L)); print("\n" + "\n".join(L)); return err

def main():
    A = argparse.ArgumentParser(); A.add_argument("--check", action="store_true"); a = A.parse_args(); os.makedirs(OUT, exist_ok=True); M = items(); info = model_info(); print(f"[준비] {info['model']} 지문 {info['digest'][:16]}  Ollama {info['ollama']}")
    if a.check:
        keypoints(M, 3); J = jobs(M); sec = {}
        for kind in ("camera", "exclude", "describe"):
            m = next(j[1] for j in J if j[0] == kind); do(kind, m, 0) if not sec else None; t = time.time(); r = do(kind, m, 0); sec[kind] = time.time() - t
            if "error" in r: raise Stop(f"로컬 모델 시험 실패({kind}): {r['error']}")
            print(f"[시험] {kind} {sec[kind]:.1f}초  {json.dumps(r, ensure_ascii=False)[:150]}")
        n = collections.Counter(j[0] for j in J); print(f"\n검사 통과. 전체 판독 약 {sum(sec[k] * n[k] for k in n) / 3600:.1f}시간 어림.  이제  python run_read.py"); return
    K = keypoints(M); V, J = read(M, info); info["sig"] = sig(info)
    import importlib.metadata as im, platform, glob
    info["versions"] = {p: (im.version(p) if p in {d.metadata["Name"] for d in im.distributions()} else None) for p in ("rtmlib", "onnxruntime", "numpy", "pillow")}; info["python"] = platform.python_version()
    info["pose_models"] = {os.path.basename(f): sha(f) for f in glob.glob(os.path.join(os.path.expanduser("~"), ".cache", "rtmlib", "**", "*.onnx"), recursive=True)}
    json.dump(info, open(os.path.join(OUT, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); err = report(M, K, V, info); z = P("B_read_result.zip") if OUT == P("result") else OUT + ".zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for n in sorted(os.listdir(OUT)): f.write(os.path.join(OUT, n), "result/" + n)
    print(f"\n{'일부 실패가 남았습니다. 한 번 더 실행해 주세요.' if err else '끝났습니다.'}  보낼 파일: {z}")
if __name__ == "__main__":
    try: main()
    except Stop as e: print("\n멈춤: " + str(e)); sys.exit(1)
    except KeyboardInterrupt: print("\n멈췄습니다. 같은 명령을 다시 실행하면 이어집니다."); sys.exit(130)
