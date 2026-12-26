# -*- coding: utf-8 -*-
"""B 실험 채점. 기준은 결과를 보기 전에 정했다(2026-12-26).
  python run_score.py --check   준비 확인(1분)
  python run_score.py           전체 채점 → score/ 폴더와 B_score_result.zip (멈춰도 같은 명령으로 이어짐)
주 지표  w2    색 분포의 2-바서슈타인 거리. RGB(0~1), 점 3,000개 무작위. Lobashev 외(NeurIPS 2025). 작을수록 원본에 가깝다.
보조 1   hist  HSV 색상 18 x 채도 8 히스토그램 교집합 x 100. Swain & Ballard(1991). 클수록 가깝다.
보조 2   de00  인물 영역 평균색(CIELAB)의 CIEDE2000 차이. 영역은 isnet-anime 모델로 나눈다. 작을수록 가깝다."""
import argparse, collections, concurrent.futures as cf, csv, hashlib, json, os, sys, time, urllib.request, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(HERE, *a)
MODEL, URL = "isnet-anime.onnx", "https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-anime.onnx"
MSHA = "f15622d853e8260172812b657053460e20806f04b9e05147d49af7bed31a6e99"
CONDS = "Noff T5off V5off Non T5on V5on".split(); METRICS = ("w2", "hist", "de00"); N = 3000
FIELDS = "key cond words id scene who w2 hist de00 person_area original_area sha256".split()
class Stop(Exception): pass
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def read(p):
    import cv2
    m = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
    if m is None: raise Stop(f"그림을 열 수 없습니다: {p}")
    return m
def seed(s): return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16)
# ---------- 지표 ----------
def points(m, s):
    x = m.reshape(-1, 3); return x[np.random.default_rng(s).choice(len(x), N, replace=False)][:, ::-1].astype(np.float64) / 255
def w2(a, b):
    from scipy.optimize import linear_sum_assignment
    c = np.maximum((a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None] - 2 * a @ b.T, 0); i, j = linear_sum_assignment(c); return float(np.sqrt(c[i, j].mean()))
def hist(m):
    import cv2
    h, w = m.shape[:2]; x = cv2.calcHist([cv2.cvtColor(cv2.resize(m, (128, round(128 * h / w)), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)], [0, 1], None, [18, 8], [0, 180, 0, 256]); return x / x.sum()
def lab(m):
    import cv2
    return cv2.cvtColor(m.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)
def de00(p, q):
    (L1, a1, b1), (L2, a2, b2) = map(float, p), map(float, q); cb = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2; G = .5 * (1 - np.sqrt(cb ** 7 / (cb ** 7 + 25. ** 7)))
    A1, A2 = a1 * (1 + G), a2 * (1 + G); C1, C2 = np.hypot(A1, b1), np.hypot(A2, b2); h = lambda b, a: 0. if a == b == 0 else np.degrees(np.arctan2(b, a)) % 360; h1, h2 = h(b1, A1), h(b2, A2)
    dL, dC, dh = L2 - L1, C2 - C1, 0.
    if C1 * C2: dh = (h2 - h1 + 180) % 360 - 180 if abs(h2 - h1) != 180 else h2 - h1
    dH = 2 * np.sqrt(C1 * C2) * np.sin(np.radians(dh / 2)); L, C = (L1 + L2) / 2, (C1 + C2) / 2
    H = h1 + h2 if not C1 * C2 else (h1 + h2) / 2 if abs(h1 - h2) <= 180 else (h1 + h2 + 360) / 2 if h1 + h2 < 360 else (h1 + h2 - 360) / 2
    c = lambda x: np.cos(np.radians(x)); T = 1 - .17 * c(H - 30) + .24 * c(2 * H) + .32 * c(3 * H + 6) - .2 * c(4 * H - 63)
    SL, SC, SH = 1 + .015 * (L - 50) ** 2 / np.sqrt(20 + (L - 50) ** 2), 1 + .045 * C, 1 + .015 * C * T
    R = -2 * np.sqrt(C ** 7 / (C ** 7 + 25. ** 7)) * np.sin(np.radians(60 * np.exp(-((H - 275) / 25) ** 2)))
    return float(np.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + R * dC / SC * dH / SH))
class Mask:
    def __init__(s):
        import onnxruntime as ort
        p = P(MODEL)
        if not os.path.exists(p):
            print("[준비] 인물 분할 모델을 받습니다(176MB, 처음 한 번)", flush=True)
            try: urllib.request.urlretrieve(URL, p + ".part"); os.replace(p + ".part", p)
            except OSError as e: raise Stop(f"모델을 받지 못했습니다: {e}\n브라우저로 {URL} 을 받아 이 폴더에 넣어 주세요.")
        if sha(p) != MSHA: raise Stop(f"{MODEL} 파일이 온전하지 않습니다. 지우고 다시 실행해 주세요.")
        s.s = ort.InferenceSession(p, providers=["CPUExecutionProvider"]); s.n = s.s.get_inputs()[0].name
    def __call__(s, m):
        import cv2
        x = cv2.resize(m, (1024, 1024), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32); x = x / max(x.max(), 1e-6) - np.float32([.485, .456, .406])
        y = s.s.run(None, {s.n: x.transpose(2, 0, 1)[None]})[0][0, 0]; y = (y - y.min()) / max(y.max() - y.min(), 1e-6); return cv2.resize(y, m.shape[1::-1]) > .5
def person(m, k): return lab(m)[k].mean(0) if k.any() else None
# ---------- 통계 ----------
def holm(p):
    o = np.argsort(p); r = np.empty(len(p)); v = 0
    for i, k in enumerate(o): v = max(v, min(1, (len(p) - i) * p[k])); r[k] = v
    return r
def test(d, lab_):
    from scipy import stats as S
    n = len(d); m, sd = d.mean(), d.std(ddof=1); b = d[np.random.default_rng(20261226).integers(0, n, (10000, n))].mean(1); lo, hi = np.percentile(b, [2.5, 97.5]); t = m / (sd / n ** .5) if sd else 0
    return dict(name=lab_, n=n, mean=m, sd=sd, lo=lo, hi=hi, dz=m / sd if sd else 0, p=float(S.wilcoxon(d).pvalue) if np.any(d) else 1., tost=float(max(S.t.sf(t + .5 * n ** .5, n - 1), S.t.cdf(t - .5 * n ** .5, n - 1))), plus=int((d > 0).sum()))
def report(R):
    out = ["B 실험 채점 결과", "값은 같은 장면의 네 캐릭터를 평균한 뒤 장면을 단위로 계산했다.", ""]; rows = []
    names = dict(w2="주 지표: 바서슈타인 거리(작을수록 원본에 가까움)", hist="보조 1: 히스토그램 교집합(클수록 가까움)", de00="보조 2: 인물 영역 CIEDE2000(작을수록 가까움)")
    for q in METRICS:
        A = collections.defaultdict(list); [A[r["scene"], r["cond"]].append(float(r[q])) for r in R if r[q] != ""]
        sc = [s for s in sorted({r["scene"] for r in R}) if all((s, c) in A for c in CONDS)]; X = {c: np.array([np.mean(A[s, c]) for s in sc]) for c in CONDS}
        out += [f"== {names[q]}  장면 {len(sc)}개", "  평균  " + "  ".join(f"{c} {X[c].mean():.4f}" for c in CONDS)]
        T = [test(X["V5off"] - X["T5off"], "가설1  색 코드 - 색 이름 (색 낱말 없음)"), test((X["V5off"] - X["T5off"]) - (X["V5on"] - X["T5on"]), "가설2  위 차이가 색 낱말 유무로 달라지는 정도")]
        for t, a in zip(T, holm([t["p"] for t in T])): t["holm"] = a
        T += [test(X[a] - X[b], f"참고   {a} - {b}") for a, b in (("V5on", "T5on"), ("T5off", "Noff"), ("V5off", "Noff"), ("T5on", "Non"), ("V5on", "Non"), ("Non", "Noff"))]
        for t in T:
            out.append(f"  {t['name']}: {t['mean']:+.4f}  95% [{t['lo']:+.4f}, {t['hi']:+.4f}]  dz {t['dz']:+.2f}  윌콕슨 p {t['p']:.4g}" + (f"  Holm {t['holm']:.4g}" if "holm" in t else "") + f"  동등성 p {t['tost']:.4g}  양수 {t['plus']}/{t['n']}"); rows.append(dict(metric=q, **t))
        out.append("")
    out.append("동등성 p가 0.05보다 작으면 차이가 표준화 효과크기 ±0.5 안에 있다고 본다. 판단은 주 지표로 하고 보조 지표는 방향이 같은지 본다. 참고 비교는 보정하지 않았다.")
    return "\n".join(out), rows
# ---------- 실행 ----------
def sheets(T):
    import cv2
    G = collections.OrderedDict(); [G.setdefault(j["id"], {}).__setitem__(j["cond"], j) for j in T]; ids = list(G); os.makedirs(P("score", "sheets"), exist_ok=True)
    fit = lambda m, h=200, w=150: cv2.copyMakeBorder(x := cv2.resize(m, None, fx=(f := min(h / m.shape[0], w / m.shape[1])), fy=f, interpolation=cv2.INTER_AREA), 0, h - x.shape[0], 0, w - x.shape[1], cv2.BORDER_CONSTANT, value=(120, 120, 120))
    for n in range(0, len(ids), 14):
        L = []
        for i in ids[n:n + 14]:
            r = np.hstack([fit(read(P(G[i]["Noff"]["original"])))] + [fit(read(P("out2x2", "final", G[i][c]["key"] + ".png"))) for c in CONDS]); cv2.putText(r, i[4:], (4, 14), 0, .45, (0, 0, 255), 1); L.append(r)
        cv2.imencode(".jpg", np.vstack(L), [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tofile(P("score", "sheets", f"sheet_{n // 14 + 1:02d}.jpg"))
def main(check):
    try: import cv2, scipy, onnxruntime
    except ImportError as e: raise Stop(f"{e.name} 이(가) 없습니다.  pip install scipy onnxruntime opencv-python")
    for f in ("jobs_2x2.jsonl", "out2x2/log.csv", "original"):
        if not os.path.exists(P(f)): raise Stop(f"{f} 이(가) 없습니다. 이 파일을 B_make 폴더 안에 두고 실행해 주세요.")
    T = [json.loads(l) for l in open(P("jobs_2x2.jsonl"), encoding="utf-8")]; L = {r["key"]: r["sha256"] for r in csv.DictReader(open(P("out2x2", "log.csv"), encoding="utf-8-sig")) if r["status"] == "ok"}
    miss = [j["key"] for j in T if j["key"] not in L or not os.path.exists(P("out2x2", "final", j["key"] + ".png"))]
    if miss: raise Stop(f"그림이 {len(miss)}장 없습니다: {miss[:3]}")
    print(f"[준비] 그림 {len(T)}장, 원본 {len({j['id'] for j in T})}장 확인", flush=True); M = Mask(); os.makedirs(P("score"), exist_ok=True); sp = P("score", "scores.csv"); done = set()
    if os.path.exists(sp):
        R = list(csv.DictReader(open(sp, encoding="utf-8-sig"))); R = [r for r in R if None not in r.values() and len(r["sha256"] or "") == 64]; done = {r["key"] for r in R}
        with open(sp + ".tmp", "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(R)
        os.replace(sp + ".tmp", sp)
    todo = [j for j in T if j["key"] not in done][:6 if check else None]; org = {}; t0 = time.time()
    f = None if check else open(sp, "a", newline="", encoding="utf-8-sig" if not done else "utf-8")
    if f and not done: f.close(); f = open(sp, "w", newline="", encoding="utf-8-sig")
    w = csv.DictWriter(f, FIELDS) if f else None
    if f and not done: w.writeheader()
    nw = max(1, min(6, (os.cpu_count() or 2) - 1)); X = cf.ProcessPoolExecutor(nw); Q = collections.deque(); n = 0
    try:
        for j in todo + [None] * len(todo):
            if j:
                i, p = j["id"], P("out2x2", "final", j["key"] + ".png"); h = sha(p)
                if h != L[j["key"]]: raise Stop(f"{j['key']} 파일이 만들 때와 다릅니다.")
                if i not in org: m = read(P(j["original"])); k = M(m); org = {i: (points(m, seed("o" + i)), hist(m), person(m, k), k.mean())}
                o = org[i]; m = read(p); k = M(m); q = person(m, k)
                Q.append((X.submit(w2, points(m, seed("g" + i)), o[0]), dict(key=j["key"], cond=j["cond"], words=j["words"], id=i, scene=j["scene"], who=j["who"], hist=f"{100 * np.minimum(hist(m), o[1]).sum():.4f}", de00="" if q is None or o[2] is None else f"{de00(q, o[2]):.4f}", person_area=f"{k.mean():.4f}", original_area=f"{o[3]:.4f}", sha256=h)))
                if len(Q) < 2 * nw: continue
            if not Q: break
            d, r = Q.popleft(); r["w2"] = f"{d.result():.6f}"; n += 1
            if f: w.writerow(r); f.flush()
            if check or n % 30 == 0 or n == len(todo): s = (time.time() - t0) / n; print(f"  {time.strftime('%H:%M')}  {len(done) + n}/{len(T)}  한 장 {s:.1f}초  " + (f"{r['key']} 정상" if check else f"남은 시간 약 {s * (len(todo) - n) / 60:.0f}분"), flush=True)
    finally: X.shutdown(wait=False, cancel_futures=True)
    if check: print(f"\n확인 끝. 전체는 약 {(time.time() - t0) / max(len(todo), 1) * len(T) / 60:.0f}분 걸립니다.  python run_score.py"); return
    f.close(); R = list(csv.DictReader(open(sp, encoding="utf-8-sig"))); assert len(R) == len({r["key"] for r in R}) == len(T)
    txt, rows = report(R); open(P("score", "result.txt"), "w", encoding="utf-8").write(txt); json.dump(rows, open(P("score", "result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("\n" + txt); print("\n모아 보기를 만듭니다", flush=True); sheets(T)
    with zipfile.ZipFile(P("B_score_result.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(P("score")): [z.write(os.path.join(d, x), os.path.relpath(os.path.join(d, x), HERE)) for x in fs]
        z.write(P("out2x2", "log.csv"), "score/log.csv"); z.write(os.path.abspath(__file__), "score/run_score.py")
    print("\n끝났습니다. B_score_result.zip 을 보내 주세요.")
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--check", action="store_true"); a = a.parse_args()
    try: main(a.check)
    except Stop as e: print(f"\n멈춤: {e}"); sys.exit(1)
    except KeyboardInterrupt: print("\n멈췄습니다. 같은 명령을 다시 실행하면 이어집니다."); sys.exit(1)
