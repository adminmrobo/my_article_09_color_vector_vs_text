# -*- coding: utf-8 -*-
"""B 실험 추가 분석. 계산법은 계산하기 전에 정했다(2026-12-26). 그림을 새로 그리지 않는다.
  python run_analyze.py --check   준비 확인
  python run_analyze.py           전체 → analyze/ 와 B_analyze_result.zip (멈춰도 같은 명령으로 이어짐)
가설 1 정보 손실: 색 이름과 실제 색의 CIEDE2000 차이(면적 가중) ~ (T5off - V5off) 주 지표 차이, 스피어만 상관
가설 2 변동성  : (T5off - Noff)와 (V5off - Noff)의 분산, Morgan-Pitman 검정의 HC4 보완형(Wilcox, 2015)
가설 3 독립성  : Noff 대비 T5off, V5off의 관절점 유사도 OKS(COCO). 1 - OKS가 클수록 포즈가 많이 바뀜
기술 분석      : 생성 단계 3, 6, 10, 15, 25의 색 거리 / 장면 특징별 결과
부록           : 점 추출 시드 두 개와 CIELAB으로 주 지표 다시 계산 / 같은 시드 그림의 화소 비교
run_score.py 와 같은 폴더(B_make)에 둔다."""
import argparse, collections, concurrent.futures as cf, csv, glob, json, os, sys, time, zipfile
import numpy as np
import run_score as rs
from run_score import P, Stop, read, seed, de00, holm, test
NAMES = json.loads(r'''{"adobe": "#bd6c48", "army green": "#4b5d16", "battleship grey": "#6b7c85", "beige": "#e6daa6", "black": "#000000", "blush": "#f29e8e", "brownish": "#9c6d57", "brownish pink": "#c27e79", "brownish red": "#9e3623", "cadet blue": "#4e7496", "camo": "#7f8f4e", "camo green": "#526525", "carmine": "#9d0216", "charcoal grey": "#3c4142", "chestnut": "#742802", "chocolate": "#3d1c02", "claret": "#680018", "cocoa": "#875f42", "crimson": "#8c000f", "dark": "#1b2431", "dark brown": "#341c02", "dark grey": "#363737", "dark grey blue": "#29465b", "dark mauve": "#874c62", "dark peach": "#de7e5d", "dark purple": "#35063e", "dark salmon": "#c85a53", "dirty pink": "#ca7b80", "dirty purple": "#734a65", "drab": "#828344", "dull pink": "#d5869d", "dull red": "#bb3f3f", "dusk": "#4e5481", "dusky blue": "#475f94", "dusky pink": "#cc7a8b", "dusty lavender": "#ac86a8", "dusty red": "#b9484e", "earth": "#a2653e", "eggplant": "#380835", "faded pink": "#de9dac", "grape": "#6c3461", "green grey": "#77926f", "grey": "#929591", "grey pink": "#c3909b", "grey purple": "#826d8c", "greyish": "#a8a495", "greyish brown": "#7a6a4f", "greyish pink": "#c88d94", "greyish purple": "#887191", "heather": "#a484ac", "khaki": "#aaa662", "light blue": "#95d0fc", "light blue grey": "#b7c9e2", "light brown": "#ad8150", "light lavender": "#dfc5fe", "light mauve": "#c292a1", "light peach": "#ffd8b1", "light periwinkle": "#c1c6fc", "light pink": "#ffd1df", "light plum": "#9d5783", "light rose": "#ffc5cb", "lightblue": "#7bc8f6", "lipstick red": "#c0022f", "marine": "#042e60", "marine blue": "#01386a", "maroon": "#650021", "mauve": "#ae7181", "medium grey": "#7d7f7c", "mud brown": "#60460f", "muddy green": "#657432", "mushroom": "#ba9e88", "muted pink": "#d1768f", "muted purple": "#805b87", "neon blue": "#04d9ff", "off white": "#ffffe4", "old pink": "#c77986", "old rose": "#c87f89", "orangish": "#fc824a", "pale brown": "#b1916e", "pale grey": "#fdfdfe", "pale lavender": "#eecffe", "pale lilac": "#e4cbff", "pale pink": "#ffcfdc", "pale purple": "#b790d4", "pale rose": "#fdc1c5", "pale salmon": "#ffb19a", "pale sky blue": "#bdf6fe", "pastel blue": "#a2bffe", "pastel pink": "#ffbacd", "peach": "#ffb07c", "perrywinkle": "#8f8ce7", "pinkish": "#d46a7e", "pinkish brown": "#b17261", "pinkish grey": "#c8aca9", "pinkish tan": "#d99b82", "powder blue": "#b1d1fc", "purple brown": "#673a3f", "purple grey": "#866f85", "purpley grey": "#947e94", "purplish brown": "#6b4247", "purplish grey": "#7a687f", "red brown": "#8b2e16", "reddish grey": "#997570", "robin's egg blue": "#98eff9", "rose pink": "#f7879a", "rouge": "#ab1239", "rust brown": "#8b3103", "silver": "#c5c9c7", "terra cotta": "#c9643b", "very dark brown": "#1d0200", "very light brown": "#d3b683", "very light pink": "#fff4f2", "warm grey": "#978a84", "white": "#ffffff", "wine red": "#7b0323"}''')
GROUP = json.loads(r'''{"511": "배경과 소품", "512": "배경", "513": "배경", "516": "배경", "518": "배경과 소품", "519": "단순한 바탕", "522": "배경", "525": "배경과 소품", "526": "배경과 소품", "527": "배경과 소품", "529": "배경과 소품", "531": "배경과 소품", "532": "배경과 소품", "534": "배경", "535": "배경", "540": "배경", "541": "배경", "542": "배경과 소품", "543": "배경", "545": "배경", "546": "배경", "547": "배경과 소품", "549": "배경과 소품", "552": "배경", "553": "단순한 바탕", "554": "배경과 소품", "555": "배경과 소품", "556": "배경과 소품", "559": "단순한 바탕", "561": "배경과 소품", "565": "배경", "567": "단순한 바탕", "568": "배경과 소품", "570": "배경과 소품", "572": "배경과 소품", "575": "배경과 소품", "576": "단순한 바탕", "577": "배경", "578": "배경과 소품", "580": "배경과 소품", "581": "배경", "582": "배경", "583": "배경", "584": "배경과 소품", "585": "단순한 바탕", "586": "배경", "588": "배경과 소품", "589": "배경과 소품", "590": "배경과 소품"}''')
CONDS, MID = rs.CONDS, (3, 6, 10, 15); STEPS = MID + (25,); OUT = "analyze"
SIG = np.array([.26, .25, .25, .35, .35, .79, .79, .72, .72, .62, .62, 1.07, 1.07, .87, .87, .89, .89]) / 10
def jobs(): return [json.loads(l) for l in open(P("jobs_2x2.jsonl"), encoding="utf-8")]
def cache(f):
    p = P(OUT, f); D = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            try: r = json.loads(l); D[r["id"]] = r
            except ValueError: pass
        with open(p + ".tmp", "w", encoding="utf-8") as h: h.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in D.values())
        os.replace(p + ".tmp", p)
    return D
def add(f, r):
    with open(P(OUT, f), "a", encoding="utf-8") as h: h.write(json.dumps(r, ensure_ascii=False) + "\n")
# ---------- 색 거리(여러 코어) ----------
def w2(a, b):
    """run_score.py의 w2와 같은 값(정확한 최적해)을 POT 라이브러리로 빠르게 구한다. 다 풀지 못하면 원래 방식으로 구한다."""
    import ot
    c = np.maximum((a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None] - 2 * a @ b.T, 0); u = np.full(len(a), 1 / len(a)); v, g = ot.emd2(u, u, c, numItermax=10 ** 7, numThreads=1, log=True)
    return rs.w2(a, b) if g.get("warning") else float(np.sqrt(v))
def half(m):
    import cv2
    m = cv2.resize(m, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); return cv2.imdecode(cv2.imencode(".webp", m, [cv2.IMWRITE_WEBP_QUALITY, 95])[1], 1)
def labpoints(m, s):
    x = rs.lab(m).reshape(-1, 3); return x[np.random.default_rng(s).choice(len(x), rs.N, replace=False)].astype(np.float64)
PARTS = ("rgb1", "rgb2", "lab") + STEPS
def colors(a):
    """이미지 하나의 한 부분. extra: 부록용 다시 계산, 숫자: 그 단계의 거리"""
    import cv2; cv2.setNumThreads(1)
    i, org, p = a; k = i[4:]; o = read(P(org)); fin = lambda c: read(P("out2x2", "final", f"{c}_{k}.png")); g = seed("g" + i)
    if p == "lab": q = labpoints(o, seed("o" + i)); return i, p, {c: w2(labpoints(fin(c), g), q) for c in CONDS}
    if p in ("rgb1", "rgb2"): q = rs.points(o, seed("o" + p[-1] + i)); return i, p, {c: w2(rs.points(fin(c), seed("g" + p[-1] + i)), q) for c in CONDS}
    q = rs.points(o, seed("o" + i)); E = {c: rs.points(half(fin(c)), g) for c in CONDS}; X = E if p == 25 else {c: rs.points(read(P("out2x2", "mid", f"{c}_{k}_s{p:02d}.webp")), g) for c in CONDS}
    return i, p, dict(orig={c: w2(X[c], q) for c in CONDS}, own=None if p == 25 else {c: w2(X[c], E[c]) for c in CONDS}, vsN={c: w2(X[c], X["Noff" if c.endswith("off") else "Non"]) for c in CONDS if c[0] != "N"})
def merge(i, D):
    return dict(id=i, extra={k: D[k] for k in PARTS[:3]}, orig={s: D[s]["orig"] for s in STEPS}, own={s: D[s]["own"] for s in MID}, vsN={s: D[s]["vsN"] for s in STEPS})
def bar(name, n, tot, t0):
    e = time.time() - t0; left = e / n * (tot - n); f = lambda x: f"{x // 3600:.0f}시간 {x % 3600 // 60:.0f}분" if x >= 3600 else f"{x // 60:.0f}분 {x % 60:.0f}초"
    print(f"\r  [{name}] {'#' * int(24 * n / tot):-<24} {n / tot:6.1%}  {n}/{tot}  지난 {f(e)}  남은 {f(left)}  끝나는 때 {time.strftime('%H:%M', time.localtime(time.time() + left))}   ", end="\n" if n == tot else "", flush=True)
# ---------- 포즈 ----------
class Pose:
    def __init__(s):
        from rtmlib import Body
        s.b = Body(mode="performance", backend="onnxruntime", device="cpu")
    def __call__(s, m):
        kp, sc = s.b(m); kp, sc = np.asarray(kp, float).reshape(-1, 17, 2), np.asarray(sc, float).reshape(-1, 17); best = None
        for k, c in zip(kp, sc):
            v = c > .3
            if v.sum() >= 5:
                a = float(np.ptp(k[v, 0]) * np.ptp(k[v, 1]) * c[v].mean())
                if best is None or a > best[0]: best = (a, k, c)
        return None if best is None else dict(kp=best[1].round(1).tolist(), conf=best[2].round(3).tolist())
def oks(a, b):
    """a 기준. 넓이는 a의 관절점 상자 x 0.53(인물 넓이의 근삿값)."""
    if not a or not b: return None
    A, B = np.array(a["kp"]), np.array(b["kp"]); va = np.array(a["conf"]) > .3; v = va & (np.array(b["conf"]) > .3)
    if v.sum() < 5: return None
    s2 = np.ptp(A[va, 0]) * np.ptp(A[va, 1]) * .53; d2 = ((A - B) ** 2).sum(1)[v]; return float(np.exp(-d2 / (2 * s2 * (2 * SIG[v]) ** 2)).mean())
# ---------- 통계 ----------
def hc4(x, y):
    """X-Y와 X+Y의 상관이 0인지 HC4 표준오차로 검정(Wilcox, 2015). 양수면 x의 분산이 큼."""
    from scipy import stats as S
    z = lambda v: (v - v.mean()) / v.std(ddof=1); u, v = z(x + y), z(x - y); n = len(u); X = np.c_[np.ones(n), u]; I = np.linalg.inv(X.T @ X); b = I @ X.T @ v; e = v - X @ b
    h = np.clip(np.einsum("ij,jk,ik->i", X, I, X), 0, .9999); g = np.minimum(4, n * h / h.sum()); se = np.sqrt((I @ (X.T * (e ** 2 / (1 - h) ** g)) @ X @ I)[1, 1]); t = b[1] / se; return float(b[1]), float(2 * S.t.sf(abs(t), n - 2))
def bmean(d, s=20261226): b = d[np.random.default_rng(s).integers(0, len(d), (10000, len(d)))].mean(1); return d.mean(), *np.percentile(b, [2.5, 97.5])
def main(check):
    try: import cv2, scipy, onnxruntime, rtmlib, ot
    except ImportError as e: raise Stop(f"{e.name} 이(가) 없습니다.  pip install scipy onnxruntime opencv-python rtmlib pot")
    T = jobs(); ids = list(dict.fromkeys(j["id"] for j in T)); org = {j["id"]: j["original"] for j in T}; sc = {j["id"]: j["scene"] for j in T}; os.makedirs(P(OUT), exist_ok=True)
    for f in ("palette.json", "score/scores.csv"):
        if not os.path.exists(P(f)): raise Stop(f"{f} 이(가) 없습니다. B_make 폴더에 넣고 실행해 주세요.")
    miss = [f"{j['key']}_s{s:02d}" for j in T for s in MID if not os.path.exists(P("out2x2", "mid", f"{j['key']}_s{s:02d}.webp"))]
    if miss: raise Stop(f"중간 그림이 {len(miss)}장 없습니다: {miss[:3]}")
    print(f"[준비] 이미지 {len(ids)}개, 완성 {len(T)}장, 중간 {len(T) * len(MID)}장 확인", flush=True)
    # 1) 포즈
    K = cache("pose.jsonl"); todo = [j for j in T if j["words"] == "off" and j["key"] not in K][:3 if check else None]; t0 = time.time()
    if todo:
        B = Pose()
        for n, j in enumerate(todo, 1):
            r = dict(id=j["key"], pose=B(read(P("out2x2", "final", j["key"] + ".png")))); K[j["key"]] = r
            if not check: add("pose.jsonl", r)
            bar("포즈", n, len(todo), t0)
    # 2) 색 거리
    Q = cache("colors.jsonl"); left = [i for i in ids if i not in Q][:1 if check else None]; todo = [(i, org[i], p) for i in left for p in PARTS]; nw = max(1, min(14, (os.cpu_count() or 2) - 2)); G = {}
    if check:
        i = ids[0]; w = {r["key"]: float(r["w2"]) for r in csv.DictReader(open(P("score", "scores.csv"), encoding="utf-8-sig"))}; q = rs.points(read(P(org[i])), seed("o" + i)); e = max(abs(w2(rs.points(read(P("out2x2", "final", f"{c}_{i[4:]}.png")), seed("g" + i)), q) - w[f"{c}_{i[4:]}"]) for c in CONDS)
        print(f"  [대조] 채점 때의 주 지표와 가장 큰 차이 {e:.7f}  {'같은 값입니다' if e < 2e-6 else '다릅니다! 화면을 보내 주세요'}", flush=True)
        if e >= 2e-6: raise Stop("채점 때와 값이 달라 멈췄습니다.")
    if todo:
        X = cf.ProcessPoolExecutor(nw); t0 = time.time(); print(f"  [색 거리] {nw}개를 동시에 계산합니다", flush=True)
        try:
            for n, f in enumerate(cf.as_completed([X.submit(colors, a) for a in todo]), 1):
                i, p, r = f.result(); G.setdefault(i, {})[p] = r; bar("색 거리", n, len(todo), t0)
                if len(G[i]) == len(PARTS): D = G.pop(i); check or add("colors.jsonl", merge(i, D))
        except BaseException:
            for q in list((X._processes or {}).values()): q.terminate()
            if sys.exc_info()[0] is KeyboardInterrupt: print("\n\n멈췄습니다. 같은 명령을 다시 실행하면 이어집니다.", flush=True); os._exit(1)
            raise
        X.shutdown()
    if check: print("\n확인 끝. 정상입니다.  python run_analyze.py"); return
    Q = cache("colors.jsonl"); assert set(Q) == set(ids)
    report(T, ids, sc, K, Q)
def report(T, ids, sc, K, Q):
    R = {(r["id"], r["cond"]): r for r in csv.DictReader(open(P("score", "scores.csv"), encoding="utf-8-sig"))}; pal = json.load(open(P("palette.json"), encoding="utf-8")); S = sorted(set(sc.values())); who = sorted({j["who"] for j in T})
    by = lambda f: np.array([np.mean([f(i) for i in ids if sc[i] == s]) for s in S]); rgb = lambda h: np.float32([[[int(h[a:a + 2], 16) for a in (5, 3, 1)]]])
    lb = lambda h: rs.lab(rgb(h))[0, 0]
    loss = {i: float(np.average([de00(lb(h), lb(NAMES[n])) for h, n in zip(pal[i]["hex"][:5], pal[i]["names"][:5])], weights=pal[i]["share"][:5])) for i in ids}
    O = {(i, c): oks(K[f"Noff_{i[4:]}"]["pose"], K[f"{c}_{i[4:]}"]["pose"]) for i in ids for c in ("T5off", "V5off")}; good = [i for i in ids if O[i, "T5off"] is not None and O[i, "V5off"] is not None]
    from scipy import stats as Z
    def core(val):
        m = {c: by(lambda i: val(i, c)) for c in CONDS}; r, p = Z.spearmanr(by(lambda i: loss[i]), m["T5off"] - m["V5off"]); a, b = m["T5off"] - m["Noff"], m["V5off"] - m["Noff"]; c, q = hc4(a, b); d = m["V5off"] - m["T5off"]; return dict(m=m, e1=(float(r), float(p)), e2=(a.std(ddof=1), b.std(ddof=1), c, q), h1=test(d, ""), h2=test(d - (m["V5on"] - m["T5on"]), ""))
    M = core(lambda i, c: float(R[i, c]["w2"])); L = by(lambda i: loss[i]); g = np.random.default_rng(20261226).integers(0, len(S), (10000, len(S))); dd = M["m"]["T5off"] - M["m"]["V5off"]; a, b = M["m"]["T5off"] - M["m"]["Noff"], M["m"]["V5off"] - M["m"]["Noff"]
    ci1 = np.nanpercentile([Z.spearmanr(L[k], dd[k])[0] for k in g[:4000] if len(set(k)) > 2], [2.5, 97.5]); ci2 = np.nanpercentile(a[g].std(1, ddof=1) / np.maximum(b[g].std(1, ddof=1), 1e-12), [2.5, 97.5])
    SG = [s for s in S if any(sc[i] == s for i in good)]; o = lambda c: np.array([np.mean([1 - O[i, c] for i in good if sc[i] == s]) for s in SG]); e3 = test(o("T5off") - o("V5off"), ""); hp = holm([M["e1"][1], M["e2"][3], e3["p"]])
    out = ["B 실험 추가 분석 결과", f"장면 {len(S)}개를 단위로 계산했다. 세 가설은 Holm 보정을 했다.", "", "== 새 가설",
        f"  1 정보 손실: 색 이름의 오차(평균 {L.mean():.2f}, 최소 {L.min():.2f}, 최대 {L.max():.2f})와 T5off-V5off의 스피어만 상관 {M['e1'][0]:+.3f}  95% [{ci1[0]:+.3f}, {ci1[1]:+.3f}]  p {M['e1'][1]:.4g}  Holm {hp[0]:.4g}  (양수: 오차가 클수록 색 이름이 불리)",
        f"  2 변동성: 효과의 표준편차 색 이름 {M['e2'][0]:.4f}, 색 코드 {M['e2'][1]:.4f}, 비 {M['e2'][0] / M['e2'][1]:.2f}  95% [{ci2[0]:.2f}, {ci2[1]:.2f}]  p {M['e2'][3]:.4g}  Holm {hp[1]:.4g}",
        f"  3 독립성(포즈): 1-OKS 평균 색 이름 {o('T5off').mean():.4f}, 색 코드 {o('V5off').mean():.4f}, 차이 {e3['mean']:+.4f}  95% [{e3['lo']:+.4f}, {e3['hi']:+.4f}]  dz {e3['dz']:+.2f}  p {e3['p']:.4g}  Holm {hp[2]:.4g}  쓴 이미지 {len(good)}/{len(ids)}",
        "     OKS가 0.9보다 낮은 이미지: " + ", ".join(f"{c} {np.mean([O[i, c] < .9 for i in good]):.1%}" for c in ("T5off", "V5off")), "", "== 효과의 변동 나누기(제곱합 비율, 검정하지 않음)"]
    for c in ("T5off", "V5off"):
        Y = np.array([[np.mean([float(R[i, c]["w2"]) - float(R[i, "Noff"]["w2"]) for i in ids if sc[i] == s and i.endswith("_" + w)]) for w in who] for s in S]); t = ((Y - Y.mean()) ** 2).sum(); u = Y.shape[1] * ((Y.mean(1) - Y.mean()) ** 2).sum(); v = Y.shape[0] * ((Y.mean(0) - Y.mean()) ** 2).sum(); out.append(f"  {c}-Noff: 장면 {u / t:.1%}, 캐릭터 {v / t:.1%}, 나머지 {(t - u - v) / t:.1%}, 전체 표준편차 {Y.std(ddof=1):.4f}")
    rows = []; out += ["", "== 생성 과정(평균 [95% 구간], 검정하지 않음)"]
    for k, name in (("orig", "원본과의 색 거리"), ("own", "자기 완성본과의 색 거리"), ("vsN", "색 문장 없는 그림과의 색 거리")):
        out.append(f"  {name}")
        for c in CONDS:
            if k == "vsN" and c[0] == "N": continue
            L_ = []
            for s in STEPS:
                if k == "own" and s == 25: continue
                m, lo, hi = bmean(by(lambda i: Q[i][k][str(s)][c])); rows.append(dict(kind=k, cond=c, step=s, mean=m, lo=lo, hi=hi)); L_.append(f"{s}단계 {m:.4f} [{lo:.4f}, {hi:.4f}]")
            out.append(f"    {c:<6}" + "  ".join(L_))
    out += ["", "== 장면 특징별(주 지표, 평균 [95% 구간], 검정하지 않음)"]; F = []
    for n in ("단순한 바탕", "배경", "배경과 소품"):
        k = np.array([GROUP[s] == n for s in S])
        if not k.any(): continue
        for x, y in (("T5off", "Noff"), ("V5off", "Noff"), ("V5off", "T5off")): m, lo, hi = bmean((M["m"][x] - M["m"][y])[k]); F.append(dict(group=n, scenes=int(k.sum()), a=x, b=y, mean=m, lo=lo, hi=hi)); out.append(f"  {n}({k.sum()}장면) {x}-{y}: {m:+.4f} [{lo:+.4f}, {hi:+.4f}]")
    out += ["", "== 부록: 주 지표를 다르게 계산해도 같은가"]
    for n, f in [("정한 방법", lambda i, c: float(R[i, c]["w2"]))] + [(x, lambda i, c, v=v: Q[i]["extra"][v][c]) for x, v in (("점 추출 시드 1", "rgb1"), ("점 추출 시드 2", "rgb2"), ("CIELAB", "lab"))]:
        m = core(f); out.append(f"  {n}: 처음 가설1 {m['h1']['mean']:+.4f} (p {m['h1']['p']:.3f}) / 처음 가설2 {m['h2']['mean']:+.4f} (p {m['h2']['p']:.3f}) / 새 가설1 {m['e1'][0]:+.3f} (p {m['e1'][1]:.3f}) / 새 가설2 비 {m['e2'][0] / m['e2'][1]:.2f} (p {m['e2'][3]:.4f})")
    out += ["", "== 부록: 같은 시드로 다시 그린 그림의 화소 비교"]; A = {j["key"]: j for j in T}; same = tot = 0; V = []
    for d, w in (("test", "on"), ("respond", "on"), ("respond2", "off")):
        for p in sorted(glob.glob(P(d, "final", "*.png"))):
            c, i = os.path.basename(p)[:-4].split("_", 1); k = f"{c}{w}_{i}"
            if k in A: x, y = read(p), read(P("out2x2", "final", k + ".png")); tot += 1; e = 999. if x.shape != y.shape else float(np.abs(x.astype(int) - y).mean()); same += e == 0; V.append(f"{d}/{k} {e:.3f}")
    out += [f"  화소가 완전히 같은 그림 {same}/{tot}", "  평균 화소 차이(0~255): " + ", ".join(V)]
    txt = "\n".join(out); open(P(OUT, "result.txt"), "w", encoding="utf-8").write(txt); json.dump(dict(process=rows, features=F), open(P(OUT, "tables.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(P(OUT, "per_image.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["id", "scene", "group", "name_error", "oks_T5off", "oks_V5off"] + ["w2_" + c for c in CONDS]); [w.writerow([i, sc[i], GROUP[sc[i]], round(loss[i], 4), O[i, "T5off"], O[i, "V5off"]] + [R[i, c]["w2"] for c in CONDS]) for i in ids]
    with zipfile.ZipFile(P("B_analyze_result.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for x in ("result.txt", "tables.json", "per_image.csv", "pose.jsonl", "colors.jsonl"): z.write(P(OUT, x), "analyze/" + x)
        z.write(os.path.abspath(__file__), "analyze/run_analyze.py")
    print("\n" + txt + "\n\n끝났습니다. B_analyze_result.zip 을 보내 주세요.")
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--check", action="store_true"); a = a.parse_args()
    try:
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    except AttributeError: pass
    try: main(a.check)
    except Stop as e: print(f"\n멈춤: {e}"); sys.exit(1)
    except KeyboardInterrupt: print("\n멈췄습니다. 같은 명령을 다시 실행하면 이어집니다."); sys.exit(1)
