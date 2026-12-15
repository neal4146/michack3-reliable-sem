"""One command from the SEM images of a region to its carbide area fraction, the accept /
request / abstain decision of the stop rule (PREREGISTRATION.md section 6, as run in E4) and
a region card.

A region of the dataset (demonstration; the outer model of its specimen never saw it):

    python -m ours.measure --roi AsCast_Detail_Nital [--seed 0] [--arm bse_low bse_high]
        [--level B100] [--from-cache] [--evaluate] [--out results/cards]

Image files of a new region (2-D grayscale PNG, TIFF or .npy, 8 or 16 bit):

    python -m ours.measure path/to/bse_low.png [--high path/to/bse_high.png]
        [--se path/to/se_low.png] --fold outer_AsCast [--seed 0] [--arm ...]

The decision is ours.policy.run_rule, unchanged, with its Replay-gated access
(ours.policy.Acquisition) and the fold's frozen E3 risk models (ours.policy.load_risk_models).
A single region is its own fold for the high-dwell cap (ours.policy.FoldBudget with one
region): the cap is 1 at B100, so it does not bind, and 0 at B25 and B50 (rounded down, as in
section 8).

Maps: without --from-cache the outer model runs on each view the rule requests, with the code
of ours.predict (z-score over the image, the 8 test-time transforms, mean of the sigmoid maps
stored as float16, member fractions from the float32 member maps). With --from-cache the
cached map and meta.json entry of the view are used, checked as E4 checks them, and torch is
never imported. Image files: if the rule requests a view that was not supplied, the decision
is REQUEST <view> and nothing is guessed.

Labels: read only with --evaluate (dataset regions only), and only after the decision log is
written.

Writes into --out: <name>.png (the region card of ours.card), <name>_overlay.png (the final
mask on bse_low) and one appended row per step in decision_log.csv (the E4 decision-log
columns, then arm, maps_from, images, time_utc).
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from reliable_sem.core import Dataset

from . import card, fuse, policy
from . import reliability as rel
from .common import LeakageError, cache_dir, index_sha256, normalise_whole, now_stamps, run_dir, sha256_file
from .evaluate import check_e3_entries, check_meta, outer_folds, region_truth, view_cost

DEFAULT_ARM = ("bse_low", "bse_high")  # deviation D1: the arm without an SE image
TOLERANCE_PP = policy.TOLERANCE_PP
FILE_FLAG = {"bse_low": "the image argument", "bse_high": "--high", "se_low": "--se"}
MIN_SIDE = 2 * fuse.MAX_SHIFT + 1  # the fusion searches +-32 px, so each side must exceed 64 px
MAX_SIDE = 2048  # never run larger; the outer models were run on 1024 x 1024 crops
TESTED_SHAPE = (1024, 1024)
EXTRA_FIELDS = ("arm", "maps_from", "images", "time_utc")
LOG_FIELDS = (*policy.DECISION_FIELDS, *EXTRA_FIELDS)
CROP_NOTE = card.CROP_NOTE
BOUND_WORDS = "largest cross-fitted error seen at this state on the training specimens"
OUTSIDE = ("The risk models were fitted for the training specimens of {fold} ({specimens}); an image from a "
           "different material or microscope is outside what was tested.")


# -------------------------------------------------------------------- maps


class ModelPredictor:
    """One outer model predicting one image at a time with the code path of ours.predict:
    z-score over the whole image (common.normalise_whole), the 8 test-time transforms
    (predict.tta_member_probs, batch 4, float16 autocast on CUDA), the mean of the sigmoid
    maps stored as float16, member_fraction_p50 = mean(p > 0.5) of each float32 member map.
    torch is imported here only, never on the --from-cache path."""

    def __init__(self, final_path, fold: str, seed: int, device: str = "cuda", tta_batch: int = 4):
        import torch

        from . import predict

        final_path = Path(final_path)
        if not final_path.is_file():
            raise SystemExit(f"no trained model at {final_path}")
        self._torch, self._predict = torch, predict
        use_cuda = device.startswith("cuda") and torch.cuda.is_available()
        self.device = torch.device(device if use_cuda else "cpu")
        self._amp = use_cuda
        self.model, ck = predict.load_model(final_path, self.device)
        if ck.get("fold") != fold or ck.get("seed") != seed:
            raise SystemExit(f"{final_path} is fold {ck.get('fold')} seed {ck.get('seed')}, not {fold} seed {seed}")
        self.training_rois = tuple(ck["config"]["training_rois"])
        self.path, self.tta_batch = final_path, tta_batch
        self.sha256 = sha256_file(final_path)

    def _logits(self, x):
        with self._torch.autocast(device_type=self.device.type, dtype=self._torch.float16, enabled=self._amp):
            return self.model(x)

    def __call__(self, image) -> tuple[np.ndarray, dict]:
        """(float16 map, meta.json-style entry) of one 2-D image, as ours.predict caches a view."""
        torch = self._torch
        with torch.inference_mode():
            x = torch.from_numpy(normalise_whole(image))[None, None].to(self.device)
            members = self._predict.tta_member_probs(self._logits, x, self.tta_batch)[:, 0]  # (8, H, W)
            fused16 = members.mean(0).cpu().numpy().astype(np.float16)
            member_fractions = [float((m > 0.5).float().mean()) for m in members]
            del x, members
        stored = fused16.astype(np.float32)
        entry = {"shape": list(fused16.shape), "member_fraction_p50": member_fractions,
                 **{f"fraction_p{int(t * 100)}": float((stored > t).mean()) for t in self._predict.THRESHOLDS}}
        return fused16, entry

    def close(self) -> None:
        """Free the model and the GPU memory it held."""
        self.model = None
        if self.device.type == "cuda":
            self._torch.cuda.empty_cache()


class PredictedSource:
    """Image loader of one region's Replay, the counterpart of ours.policy.RegionSource: the
    model runs on a view only when the Replay asks for it, i.e. only for views the rule
    requests; the image, map and entry are kept."""

    def __init__(self, roi: str, read_image, predictor):
        self.roi, self._read, self._predict = roi, read_image, predictor
        self.images, self._maps, self._entries = {}, {}, {}

    def load(self, roi: str, view: str) -> np.ndarray:
        if roi != self.roi:
            raise LeakageError(f"the source of {self.roi} was asked for {roi}")
        if view not in self._maps:
            self.images[view] = self._read(view)
            self._maps[view], self._entries[view] = self._predict(self.images[view])
        return self._maps[view]

    def entry(self, view: str) -> dict:
        return self._entries[view]


def read_image_file(path, view: str) -> np.ndarray:
    """A 2-D grayscale image, 8 or 16 bit, from an image file or .npy; anything else is refused."""
    import cv2

    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"{view} ({FILE_FLAG[view]}): {p} not found")
    if p.suffix.lower() == ".npy":
        try:
            a = np.load(p, allow_pickle=False)
        except ValueError as err:
            raise SystemExit(f"refusing {p}: not a plain numpy array ({err})")
    else:
        a = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
        if a is None:
            raise SystemExit(f"refusing {p}: could not be read as an image")
    if a.ndim != 2:
        raise SystemExit(f"refusing {p}: not a 2-D grayscale image (array shape {a.shape}); save it with one grey "
                         "channel, 8 or 16 bit")
    if a.dtype not in (np.uint8, np.uint16):
        raise SystemExit(f"refusing {p}: pixel type {a.dtype}; expected 8- or 16-bit unsigned grey values")
    h, w = a.shape
    if min(h, w) < MIN_SIDE or max(h, w) > MAX_SIDE:
        raise SystemExit(f"refusing {p}: {h} x {w} px; this tool needs each side between {MIN_SIDE} and {MAX_SIDE} px "
                         f"(the fusion searches +-{fuse.MAX_SHIFT} px; larger images were never run: crop them, the "
                         "models were run on 1024 x 1024 crops)")
    return a


# -------------------------------------------------------------------- rule


class ViewNotSupplied(Exception):
    def __init__(self, view: str):
        super().__init__(view)
        self.view = view


class FileBudget(policy.FoldBudget):
    """The budget of one region whose views are image files. policy.run_rule logs a
    'request <view>' step, then charges the budget, then acquires the view; for a view that
    was not supplied the charge stops the rule there, so nothing is acquired or guessed."""

    def __init__(self, level: str, supplied):
        super().__init__(level, 1)
        self.supplied = frozenset(supplied)

    def charge(self, view: str) -> None:
        if view not in self.supplied:
            raise ViewNotSupplied(view)
        super().charge(view)


def steps_logged_before(stop: ViewNotSupplied) -> list[dict]:
    """The steps policy.run_rule had logged when FileBudget stopped it. run_rule has no way
    to stop at a request, so its own list (the local `steps`) is read from its frame in the
    traceback; every step in it was made by run_rule itself."""
    tb = stop.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code is policy.run_rule.__code__:
            return list(tb.tb_frame.f_locals["steps"])
        tb = tb.tb_next
    raise RuntimeError("policy.run_rule is not in the traceback of the stopped rule")


def run_rule(region: dict, source, models: dict, arm, budget) -> tuple:
    """policy.run_rule on one region: (acquisition, steps, view requested but not supplied)."""
    acq = policy.Acquisition(region, source)
    try:
        return acq, policy.run_rule(acq, models, arm, budget, {}), None
    except ViewNotSupplied as stop:
        steps = steps_logged_before(stop)
        if not steps or steps[-1]["decision"] != f"request {stop.view}":
            raise RuntimeError(f"the rule stopped for {stop.view} without logging its request")
        return acq, steps, stop.view


def state_bounds(path, fold: str, arm) -> dict:
    """PREREGISTRATION.md section 9's plain bound per state of the arm: the largest
    cross-fitted error (error_pp) over the fold's calibration rows at that state in
    results/e3/calibration.csv, with the number of rows."""
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"refusing to run: calibration table {p} not found (written by python -m ours.evaluate e3)")
    with p.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("fold") == fold]
    out = {}
    for state in policy.arm_states(arm):
        name = rel.state_name(state)
        errors = [float(r["error_pp"]) for r in rows if r.get("state") == name]
        if not errors:
            raise SystemExit(f"refusing to run: {p} has no calibration row of fold {fold} at state {name}")
        out[name] = (max(errors), len(errors))
    return out


def log_rows(seed: int, level: str, fold: str, region: dict, budget, steps, models: dict, extra: dict,
             costs_known: bool) -> list[dict]:
    """policy.decision_log's rows for this one region, so the columns and number formats are
    E4's (it is given a one-region run at one level), then the extra columns. Cost columns are
    empty when the dwell is unknown."""
    run = SimpleNamespace(evaluated=[seed], folds=[(fold, region["specimen"], [], [region])])
    outcome = {"position": 1, "high_cap": budget.cap, "steps": steps}
    ours = {lv: {fold: [outcome] if lv == level else []} for lv in policy.LEVELS}
    rows = policy.decision_log(run, {"seeds": {seed: {"ours": ours}}}, {fold: models})
    for r in rows:
        r.update(extra)
        if not costs_known:
            r["cost_charged_so_far"] = r["cost_se_free_so_far"] = None
    return rows


def append_log(path: Path, rows: list[dict]) -> None:
    new = not path.is_file() or path.stat().st_size == 0
    if not new:
        with path.open(encoding="utf-8", newline="") as f:
            header = tuple(next(csv.reader(f), []))
        if header != LOG_FIELDS:
            raise SystemExit(f"{path} has other columns than this tool writes; choose another --out")
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(LOG_FIELDS))
        if new:
            writer.writeheader()
        writer.writerows(rows)


# ------------------------------------------------------------------ outputs


def save_card(path: Path, dpi: int, **kw) -> None:
    """ours.card.card_figure saved at dpi (card.render_card saves at card.DPI). At a dpi other
    than card.DPI, font hinting is off while the card is laid out and saved, so text keeps the
    proportions card.py measured (hinted small text crowds its columns)."""
    import contextlib

    import matplotlib

    unhinted = matplotlib.rc_context({"text.hinting": "none"}) if dpi != card.DPI else contextlib.nullcontext()
    with unhinted:
        card.card_figure(**kw).savefig(path, dpi=dpi, facecolor="white")


def save_overlay(path: Path, image, mask, label=None, max_px: int = 0) -> None:
    """ours.card.render_overlay, optionally area-downscaled to max_px on the longest side, then
    the PNG recompressed losslessly (OpenCV writes it with its fastest compression)."""
    import cv2
    from PIL import Image

    image = np.asarray(image)
    h, w = image.shape
    if max_px and max(h, w) > max_px:
        s = max_px / max(h, w)
        size = (max(1, round(w * s)), max(1, round(h * s)))

        def small(a):
            return cv2.resize(np.asarray(a, dtype=np.float32), size, interpolation=cv2.INTER_AREA)

        image = small(image)
        mask = small(mask) > 0.5
        label = None if label is None else small(label) > 0.5
    card.render_overlay(path, image, mask, label=label)
    with Image.open(path) as im:
        pixels = im.copy()
    pixels.save(path, format="PNG", optimize=True)


def decision_words(decision: str) -> str:
    words = decision.split()
    return " ".join([words[0].upper(), *words[1:]])


def finish(job) -> dict:
    """Decision log first, then (with --evaluate) the label, then the card, overlay and console."""
    steps, a = job.steps, job.steps[-1]["assessment"]
    final = tuple(job.steps[-1]["state"])
    name = rel.state_name(final)
    bound, n_bound = job.bounds[name]
    low = view_cost(job.region, fuse.REFERENCE) if job.costs_known else None
    out = Path(job.out)
    out.mkdir(parents=True, exist_ok=True)
    extra = {"arm": " -> ".join(job.arm), "maps_from": job.maps_from, "images": job.images_col,
             "time_utc": now_stamps()["utc"]}
    rows = log_rows(job.seed, job.level, job.fold, job.region, job.budget, steps, job.models, extra, job.costs_known)
    append_log(out / "decision_log.csv", rows)

    label = reference = error = None
    if job.evaluate:  # only now, after the decision is logged
        label, reference = region_truth(job.region, {job.region["roi"]: job.dataset.label(job.region["roi"])})
        error = abs(a.fraction - reference) * 100

    maps = {v: job.acq.map(v) for v in final}
    images = {v: job.read_image(v) for v in final}
    card_steps = [card.Step(tuple(s["state"]), s["assessment"].fraction, s["assessment"].predicted_error_pp,
                            s["decision"], s["reason"], s["cost_charged"] / low if low else float("nan"))
                  for s in steps]
    view_costs = {v: view_cost(job.region, v) / low for v in job.arm} if low else None
    card_path, overlay_path = out / f"{job.name}.png", out / f"{job.name}_overlay.png"
    save_card(card_path, job.dpi, roi=job.title, images=images, maps=maps, steps=card_steps,
              tolerance_pp=TOLERANCE_PP, reference_fraction=reference, label=label,
              notes=job.notes.format(bound=bound, n=n_bound), view_costs=view_costs, arm=tuple(job.arm))
    fusion = fuse.fuse_views(maps)
    if fusion.fused_map is not None:
        mask, overlay_note = fusion.fused_map > fuse.THRESHOLD, None
    else:
        mask = np.asarray(maps[fuse.REFERENCE], dtype=np.float32) > fuse.THRESHOLD
        overlay_note = ("overlay: an alignment failed, so there is no fused mask; it shows the bse_low mask "
                        "(the estimate is the mean of the views' own fractions)")
    save_overlay(overlay_path, images[fuse.REFERENCE], mask, label, job.overlay_px)

    decision = steps[-1]["decision"]
    kind = decision.split()[0]
    lines = list(job.header)
    for s in steps:
        x = s["assessment"]
        lines.append(f"step {s['step']}  {rel.state_name(s['state']):<24s} {100 * x.fraction:5.1f} %  "
                     f"predicted error {x.predicted_error_pp:5.1f} pp  {decision_words(s['decision'])}")
    lines.append("views used: " + " + ".join(final) + job.views_note(final))
    lines.append(f"carbide area fraction {100 * a.fraction:.1f} %" + ("" if kind == "accept" else " (not accepted)"))
    lines.append(f"predicted error {a.predicted_error_pp:.1f} pp (tolerance {TOLERANCE_PP:g} pp)")
    lines.append(f"decision: {decision_words(decision)}")
    lines.append(f"reason: {steps[-1]['reason']}")
    if job.missing:
        lines.append(f"{decision_words(decision)}: {job.missing} was not supplied; acquire it and run again with "
                     f"{FILE_FLAG[job.missing]}")
    if low:
        charged, se_free = steps[-1]["cost_charged"] / low, steps[-1]["cost_se_free"] / low
        cost = f"cost so far: {charged:.1f} low-view units (1 = one bse_low image of this region)"
        if abs(se_free - charged) > 1e-9:
            cost += f"; {se_free:.1f} if an SE image is free with the BSE image of the same dwell"
        lines.append(cost)
    else:
        charged = se_free = None
        lines.append("cost: not reported (dwell unknown; give --dwell VIEW=SECONDS for every view of the arm)")
    lines.append(f"{BOUND_WORDS}: {bound:.1f} pp ({n_bound} regions)")
    lines += job.tail
    if overlay_note:
        lines.append(overlay_note)
    if job.evaluate:
        lines.append(f"evaluation: label fraction {100 * reference:.1f} %, actual error {error:.1f} pp; "
                     f"{card._verdict(kind, error, TOLERANCE_PP)}")
    lines.append(f"wrote {card_path.as_posix()}, {overlay_path.as_posix()}, {len(rows)} row(s) appended to "
                 f"{(out / 'decision_log.csv').as_posix()}")
    lines.append(CROP_NOTE)
    print("\n".join(lines))
    return {
        "name": job.name, "roi": job.title, "fold": job.fold, "seed": job.seed, "arm": tuple(job.arm),
        "level": job.level, "final_state": name, "stage": len(steps), "decision": decision,
        "accepted": decision == "accept", "estimate": a.fraction, "mode": a.mode,
        "predicted_error_pp": a.predicted_error_pp, "missing_view": job.missing, "bound_pp": bound,
        "cost_low_units": charged, "cost_se_free_low_units": se_free, "steps": rows, "card": card_path,
        "overlay": overlay_path, "reference_fraction": reference, "error_pp": error, "lines": lines,
    }


# -------------------------------------------------------------------- modes


def run_region(a) -> dict:
    """Mode (a): a region of the dataset with the outer model of its specimen."""
    dataset = Dataset(a.data)  # index.json; images are read only for requested views, labels only with --evaluate
    region = next((r for r in dataset.regions if r["roi"] == a.roi), None)
    if region is None:
        raise SystemExit(f"unknown region {a.roi!r}; regions: {', '.join(r['roi'] for r in dataset.regions)}")
    fold = f"outer_{region['specimen']}"
    if a.fold and a.fold != fold:
        raise SystemExit(f"--fold {a.fold}: {a.roi} is held out only in {fold}; every other model trained on it")
    _, held, train, test = next(f for f in outer_folds(dataset) if f[0] == fold)
    arm = policy.parse_arm(a.arm)
    models = policy.load_risk_models(a.risk_models, [fold], arm)[2][fold]
    bounds = state_bounds(a.calibration, fold, arm)
    trained_on = ", ".join(sorted({r["specimen"] for r in train}))
    predictor = None
    if a.from_cache:
        d = cache_dir(a.cache_root, fold, a.seed)
        if not (d / "meta.json").is_file():
            raise SystemExit(f"no cached maps at {d} (run without --from-cache to use the model)")
        meta = check_meta(d / "meta.json", fold, a.seed, train, test, index_sha256(a.data))
        check_e3_entries(meta, d, [a.roi], arm)
        source = policy.RegionSource(d, region, meta["entries"])
        read_image = lambda v: dataset.image(a.roi, v)  # noqa: E731
        maps_from = f"cache {d.as_posix()}"
        maps_line = f"maps: cached outer maps in {d.as_posix()} (--from-cache; the model is not run)"
        maps_note = "maps from the cache of that model"
    else:
        final_path = run_dir(a.runs, fold, a.seed) / "final.pt"
        predictor = ModelPredictor(final_path, fold, a.seed, a.device)
        if a.roi in predictor.training_rois:
            raise SystemExit(f"refusing: {final_path} was trained on {a.roi}")
        source = PredictedSource(a.roi, lambda v: dataset.image(a.roi, v), predictor)
        read_image = lambda v: source.images[v]  # noqa: E731
        maps_from = f"model {final_path.as_posix()} sha256 {predictor.sha256[:12]}"
        maps_line = f"maps: computed now by the model {final_path.as_posix()} on {predictor.device}"
        maps_note = "maps computed by that model"
    budget = policy.FoldBudget(a.level, 1)
    try:
        acq, steps, missing = run_rule(region, source, models, arm, budget)
    finally:
        if predictor is not None:
            predictor.close()
    notes = (f"Outer model {fold}, seed {a.seed}: trained on {trained_on} only, never saw {held}. Arm "
             f"{' -> '.join(arm)}, budget {a.level}; {maps_note}. {BOUND_WORDS[0].upper()}{BOUND_WORDS[1:]}: "
             "{bound:.1f} pp ({n} regions).")
    return finish(SimpleNamespace(
        name=a.name or a.roi, title=a.roi, fold=fold, seed=a.seed, arm=arm, level=a.level, region=region,
        models=models, budget=budget, acq=acq, steps=steps, missing=missing, bounds=bounds, costs_known=True,
        read_image=read_image, maps_from=maps_from, images_col=f"dataset {Path(a.data).as_posix()}",
        evaluate=a.evaluate, dataset=dataset, out=a.out, dpi=a.dpi, overlay_px=a.overlay_px, notes=notes,
        views_note=lambda final: "", tail=[],
        header=[f"region {a.roi} (specimen {held}; outer model {fold} seed {a.seed} was trained on {trained_on} only)",
                maps_line,
                f"arm {' -> '.join(arm)}; budget level {a.level} (this region is its own fold: high-dwell cap "
                f"{budget.cap})"]))


def parse_dwell(items, arm) -> dict:
    if not items:
        return {}
    dwell = {}
    for item in items:
        view, sep, value = item.partition("=")
        try:
            seconds = float(value)
        except ValueError:
            seconds = float("nan")
        if not sep or view not in arm or not (np.isfinite(seconds) and seconds > 0):
            raise SystemExit(f"--dwell {item!r}: expected VIEW=SECONDS with a view of the arm {list(arm)} and a "
                             "positive dwell per pixel, e.g. bse_low=3e-7")
        dwell[view] = seconds
    missing = [v for v in arm if v not in dwell]
    if missing:
        raise SystemExit(f"--dwell: give the dwell of every view of the arm (missing {missing})")
    return dwell


def run_files(a) -> dict:
    """Mode (b): image files of a new region with the model and risk models of --fold."""
    arm = policy.parse_arm(a.arm)
    other = [v for v in arm if v not in FILE_FLAG]
    if other:
        raise SystemExit(f"--arm: image files can supply bse_low, bse_high (--high) and se_low (--se), not {other}")
    fold = a.fold
    if not fold.startswith("outer_"):
        raise SystemExit(f"--fold {fold}: risk models exist for outer folds only, e.g. outer_AsCast")
    doc, _, models = policy.load_risk_models(a.risk_models, [fold], arm)
    models = models[fold]
    bounds = state_bounds(a.calibration, fold, arm)
    paths = {v: p for v, p in (("bse_low", a.image), ("bse_high", a.high), ("se_low", a.se)) if p}
    images = {v: read_image_file(p, v) for v, p in paths.items()}
    shape = images[fuse.REFERENCE].shape
    differ = {v: im.shape for v, im in images.items() if im.shape != shape}
    if differ:
        raise SystemExit(f"refusing: every view must have the size of the bse_low image {shape} (registered views "
                         f"of one region); got {differ}")
    dwell = parse_dwell(a.dwell, arm)
    name = a.name or Path(a.image).stem
    if Path(name).name != name:
        raise SystemExit(f"--name {name!r}: a file name stem, not a path")
    inputs = {Path(p).resolve() for p in paths.values()}
    for target in (Path(a.out) / f"{name}.png", Path(a.out) / f"{name}_overlay.png", Path(a.out) / "decision_log.csv"):
        if target.resolve() in inputs:
            raise SystemExit(f"refusing: writing {target} would overwrite an input image; give another --out or --name")
    region = {"roi": name, "specimen": "", "crop_yxhw": [0, 0, int(shape[0]), int(shape[1])],
              "views": {v: {"dwell_s": dwell.get(v, 1.0)} for v in arm}}  # 1.0: placeholder, cost not reported
    trained = (doc.get("folds", {}).get(fold, {}).get("training_specimens")
               or [f"the training specimens of {fold}"])
    final_path = run_dir(a.runs, fold, a.seed) / "final.pt"
    predictor = ModelPredictor(final_path, fold, a.seed, a.device)
    source = PredictedSource(name, images.__getitem__, predictor)
    budget = FileBudget(a.level, paths)
    try:
        acq, steps, missing = run_rule(region, source, models, arm, budget)
    finally:
        predictor.close()
    outside = OUTSIDE.format(fold=fold, specimens=", ".join(trained))
    tail = [outside]
    if tuple(shape) != TESTED_SHAPE:
        tail.append(f"note: the models and risk models were used on 1024 x 1024 crops; a {shape[0]} x {shape[1]} "
                    "image is outside what was tested.")
    ignored = [v for v in paths if v not in arm]
    if ignored:
        tail.append(f"note: {', '.join(ignored)} supplied but not in the arm; not used")

    def views_note(final):
        unused = [v for v in paths if v in arm and v not in final]
        return f" (supplied, not needed: {', '.join(unused)})" if unused else ""

    cost_note = "" if dwell else " Cost not reported: dwell unknown."
    notes = (f"Model {fold}, seed {a.seed}, on image files. {outside} {BOUND_WORDS[0].upper()}{BOUND_WORDS[1:]}: "
             "{bound:.1f} pp ({n} regions)." + cost_note)
    return finish(SimpleNamespace(
        name=name, title=name, fold=fold, seed=a.seed, arm=arm, level=a.level, region=region, models=models,
        budget=budget, acq=acq, steps=steps, missing=missing, bounds=bounds, costs_known=bool(dwell),
        read_image=images.__getitem__, maps_from=f"model {final_path.as_posix()} sha256 {predictor.sha256[:12]}",
        images_col="; ".join(f"{v}={Path(p).as_posix()}" for v, p in paths.items()), evaluate=False, dataset=None,
        out=a.out, dpi=a.dpi, overlay_px=a.overlay_px, notes=notes, views_note=views_note, tail=tail,
        header=[f"file {Path(a.image).as_posix()} ({shape[0]} x {shape[1]} px; supplied: {', '.join(paths)})",
                f"maps: computed now by the model {final_path.as_posix()} on {predictor.device}",
                f"arm {' -> '.join(arm)}; budget level {a.level} (this region is its own fold: high-dwell cap "
                f"{budget.cap})"]))


# ---------------------------------------------------------------------- cli


def parse_args(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ours.measure", description=__doc__.split("\n\n")[0])
    ap.add_argument("image", nargs="?", help="bse_low image file of a new region (image-file mode)")
    ap.add_argument("--roi", help="a region of the dataset, e.g. AsCast_Detail_Nital (dataset mode)")
    ap.add_argument("--high", help="bse_high image file (image-file mode)")
    ap.add_argument("--se", help="se_low image file (image-file mode)")
    ap.add_argument("--fold", help="model and risk models for image files, e.g. outer_AsCast; a dataset region "
                                   "always uses outer_<its specimen>")
    ap.add_argument("--seed", type=int, default=0, help="outer model seed (0, 1 or 2)")
    ap.add_argument("--arm", nargs="+", default=list(DEFAULT_ARM),
                    help="ordered views, bse_low first (default bse_low bse_high; the preregistered order is "
                         "bse_low se_low bse_high)")
    ap.add_argument("--level", default="B100", choices=policy.LEVELS,
                    help="budget level; one region is its own fold, so the high-dwell cap is 1 at B100, 0 at B25/B50")
    ap.add_argument("--from-cache", action="store_true",
                    help="use the cached outer maps instead of running the model (dataset mode; torch not imported)")
    ap.add_argument("--evaluate", action="store_true",
                    help="dataset mode only: after the decision is logged, read the label and make an evaluation card")
    ap.add_argument("--out", default="results/cards")
    ap.add_argument("--name", help="file name stem of the card and overlay (default: the region or image name)")
    ap.add_argument("--dwell", nargs="+", default=[], metavar="VIEW=SECONDS",
                    help="image-file mode: dwell per pixel of every view of the arm, to report cost")
    ap.add_argument("--data", default="data/processed")
    ap.add_argument("--cache-root", default="cache/probs")
    ap.add_argument("--runs", default="runs", help="where <fold>/seed<k>/final.pt is")
    ap.add_argument("--risk-models", default="results/e3/risk_models.json")
    ap.add_argument("--calibration", default="results/e3/calibration.csv")
    ap.add_argument("--device", default="cuda", help="cuda if available, else cpu")
    ap.add_argument("--dpi", type=int, default=card.DPI,
                    help=f"card resolution ({card.DPI} gives {card.WIDTH} x {card.HEIGHT} px)")
    ap.add_argument("--overlay-px", type=int, default=0,
                    help="longest side of the overlay in pixels (0 = the image's own size)")
    return ap.parse_args(argv)


def run(argv=None) -> dict:
    a = parse_args(argv)
    if (a.roi is None) == (a.image is None):
        raise SystemExit("give either --roi <region> (a dataset region) or a bse_low image file, not both")
    if a.roi is not None:
        for flag, value in (("--high", a.high), ("--se", a.se), ("--dwell", a.dwell)):
            if value:
                raise SystemExit(f"{flag} is for image files; a dataset region uses its own views and dwell")
        return run_region(a)
    if a.evaluate:
        raise SystemExit("--evaluate needs a dataset region (--roi): image files have no label")
    if a.from_cache:
        raise SystemExit("--from-cache needs a dataset region (--roi): image files have no cached map")
    if not a.fold:
        raise SystemExit("--fold is required with image files, e.g. --fold outer_AsCast")
    return run_files(a)


def main(argv=None) -> int:
    run(argv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
