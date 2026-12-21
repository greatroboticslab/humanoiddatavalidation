"""Batch reports: output/validation.csv (for Excel) and output/validation.html (a summary table, then every video,
worst first)."""
import csv, html, os, time
from . import config, pipeline
from .checks import subtask_check, verdict
from .sources import youtube


def _tlabel(p):
    i = p.get("task_index")
    return f"T{i + 1}" if isinstance(i, int) else "general"


def rows():
    out = []
    for vid in config.all_ids():
        t, vis, meta = pipeline.load_text(vid), subtask_check.load(vid), youtube.cached_meta(vid)
        if not t and not vis and not (meta or {}).get("error"):
            continue  # not checked yet (a video removed from YouTube has no results, but it was checked: UNAVAILABLE)
        rec = config.load_record(vid)
        out.append({"id": vid, "url": rec.get("url"), "dataset_title": rec.get("title"), "yt_title": (meta or {}).get("title"),
                    "final": verdict.combine(t, vis, meta), "text": (t or {}).get("llm", {}), "flags": (t or {}).get("flags", []),
                    "results": vis or {}})
    order = {k: i for i, k in enumerate(verdict.ORDER)}
    out.sort(key=lambda r: (order.get(r["final"]["verdict"], 99), r["id"]))
    return out


def summary(rs, total):
    """The totals shown at the top of the report. rs: rows(); total: videos in the dataset."""
    videos = {k: sum(1 for r in rs if r["final"]["verdict"] == k) for k in verdict.VERDICTS}
    subs = [s for r in rs if r["final"]["verdict"] not in (None, "UNAVAILABLE")
            for s in r["results"].get("subtasks", []) if "error" not in s]
    wrong = [s for s in subs if s.get("match") != "YES"]
    # same order as output.py: a correct time wins over a corrected text
    new_time = sum(1 for s in wrong if s.get("correct_time"))
    new_text = sum(1 for s in wrong if not s.get("correct_time") and (s.get("correct_task") or "").strip())
    checked = sum(videos.values())
    return {"total": total, "checked": checked, "not_checked": total - checked, "videos": videos,
            "subtasks": len(subs), "match": subtask_check.counts(subs), "wrong": len(wrong),
            "fixes": {"time": new_time, "text": new_text, "none": len(wrong) - new_time - new_text}}


def _summary_html(m):
    hi, lo = f"{verdict.MATCHES_AT:.0%}", f"{verdict.DOES_NOT_MATCH_BELOW:.0%}"

    def group(title, n, unit, rows):
        head = f"<tr class=g><th>{title}</th><th class=n>{n:,}</th><th class=n>{unit}</th><th></th></tr>"
        return head + "".join(f"<tr><td class='k {cls}'>{name}</td><td class=n>{k:,}</td>"
                              f"<td class=n>{f'{k / n:.1%}' if n else '-'}</td><td>{what}</td></tr>"
                              for cls, name, k, what in rows)

    v, c, x = m["videos"], m["match"], m["fixes"]
    return (
        "<table class=sum><thead><tr><th>Result</th><th class=n>Count</th><th class=n>Share</th><th>What it means</th></tr></thead><tbody>"
        + group("Videos checked", m["checked"], "of checked", [
            ("MATCHES", "Matches", v["MATCHES"], f"at least {hi} of the subtasks are correct"),
            ("PARTLY_MATCHES", "Partly matches", v["PARTLY_MATCHES"], f"{lo} to {hi} of the subtasks are correct"),
            ("DOES_NOT_MATCH", "Does not match", v["DOES_NOT_MATCH"],
             f"fewer than {lo} of the subtasks are correct, or the tasks describe a different video"),
            ("UNAVAILABLE", "Unavailable", v["UNAVAILABLE"], "private or removed on YouTube, so it cannot be checked")])
        + group("Subtasks checked", m["subtasks"], "of subtasks", [
            ("MATCHES", "Correct", c["YES"], "the video shows or says it at that time"),
            ("PARTLY_MATCHES", "Partly correct", c["PARTLY"], "a detail is wrong, or only part of it happens at that time"),
            ("DOES_NOT_MATCH", "Wrong", c["NO"], "something else happens at that time")])
        + group("Subtasks to fix", m["wrong"], "of these", [
            ("", "Correct time suggested", x["time"], "the task is said at another time in the video"),
            ("", "Correct text suggested", x["text"], "the task text is rewritten to fit the video"),
            ("", "No suggestion", x["none"], "needs a person to look at it")])
        + "</tbody></table>"
        f"<p class=note>{m['checked']:,} of the {m['total']:,} videos in the dataset are checked; {m['not_checked']:,} are not checked yet. "
        "For a video's result, a partly correct subtask counts as half. "
        f"Judged by the vision LLM, not yet confirmed by a person. Report made {time.strftime('%Y-%m-%d')}.</p>")


def write():
    rs = rows()
    with open(os.path.join(config.OUTPUT_DIR, "validation.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "url", "verdict", "reasons", "precheck_verdict", "content_match", "about_farming", "title_ok",
                    "subtasks_not_matching", "corrected_subtasks", "youtube_info_problems", "flags", "dataset_title", "yt_title"])
        for r in rs:
            fin, t, subs = r["final"], r["text"], r["results"].get("subtasks", [])
            tag = lambda s: f"T{s['task'] + 1}.{s['sub'] + 1}"
            w.writerow([r["id"], r["url"], fin["verdict"] or "not validated", "; ".join(fin.get("reasons", [])),
                        t.get("verdict"), t.get("content_match"), t.get("about_farming"), t.get("dataset_title_matches_video"),
                        ", ".join(tag(s) for s in subs if s.get("match") == "NO"),
                        " | ".join(f"{tag(s)}: {s['correct_task']}" for s in subs if (s.get("correct_task") or "").strip()),
                        " | ".join(f"[{_tlabel(p)}] {p.get('type')}: {p.get('issue')}"
                                   + (f" -> correct: {p['correct_task']}" if p.get("correct_task") else "") for p in t.get("problems", [])),
                        "; ".join(k for k, _ in r["flags"]), r["dataset_title"], r["yt_title"]])
    counts = {}
    for r in rs:
        k = r["final"]["verdict"] or "not validated"
        counts[k] = counts.get(k, 0) + 1
    esc = html.escape
    cards = []
    for r in rs:
        fin = r["final"]
        v = fin["verdict"] or "NOTVALIDATED"
        reasons = "".join(f"<li>{esc(x)}</li>" for x in fin.get("reasons", []))
        sugg = "".join(f"<li>T{s['task'] + 1}.{s['sub'] + 1}: <s>{esc(s['text'])}</s> → {esc(s['correct_task'])}</li>"
                       for s in r["results"].get("subtasks", []) if (s.get("correct_task") or "").strip())
        pre = "" if fin["verdict"] else f" (pre-check: {esc(str(fin.get('precheck')))})"
        cards.append(f"<div class='c {v}'><b>{esc(fin['verdict'] or 'not validated')}</b>{pre} "
                     f"<a href='{esc(r['url'] or '')}'>{esc(r['id'])}</a>"
                     f"<div>dataset: {esc(str(r['dataset_title']))}<br>youtube: {esc(str(r['yt_title']))}</div>"
                     f"<ul>{reasons}</ul>{f'<p><b>Suggested corrections</b></p><ul>{sugg}</ul>' if sugg else ''}</div>")
    with open(os.path.join(config.OUTPUT_DIR, "validation.html"), "w", encoding="utf-8") as f:
        f.write("<meta charset=utf-8><title>Validation report</title><style>body{font:14px system-ui;max-width:900px;margin:2em auto;padding:0 1em}"
                ".c{border-left:5px solid #999;padding:.5em 1em;margin:.7em 0;background:#f6f6f6}.DOES_NOT_MATCH{border-color:#c00}"
                ".UNAVAILABLE{border-color:#555}.PARTLY_MATCHES{border-color:#e90}.MATCHES{border-color:#090}"
                ".sum{border-collapse:collapse;width:100%}.sum th,.sum td{padding:.45em .7em;text-align:left;border-bottom:1px solid #ddd}"
                ".sum .n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.sum thead th{border-bottom:2px solid #333}"
                ".sum .g th{background:#eef1f5}.sum .k{border-left:5px solid #ccc;white-space:nowrap}.sum .k.MATCHES{border-left-color:#090}"
                ".sum .k.PARTLY_MATCHES{border-left-color:#e90}.sum .k.DOES_NOT_MATCH{border-left-color:#c00}"
                ".sum .k.UNAVAILABLE{border-left-color:#555}.note{color:#555}@media print{.c,.sum tr{break-inside:avoid}"
                "*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}</style>"
                "<h1>Validation report</h1><h2>Summary</h2>" + _summary_html(summary(rs, len(config.all_ids())))
                + "<h2>Every video</h2>" + "".join(cards))
    return len(rs), counts
