#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""funnel_review.py — v2.0 六层内容漏斗 CSV 诊断 + 跨体裁/朱雀关联观察 + 纯白 HTML 看板"""

from __future__ import annotations

import argparse
import csv
import html
import json
from pathlib import Path
from typing import Dict, List

HEADER_ALIASES = {
    "id": ["id", "编号", "序号", "作品id"],
    "platform": ["platform", "平台", "渠道"],
    "title": ["title", "标题", "作品标题"],
    "hook_type": ["hook_type", "钩子", "钩子类型", "题材"],
    "impressions": ["impressions", "曝光", "曝光量", "展现", "展现量"],
    "clicks": ["clicks", "点击", "点击量", "阅读", "阅读量", "播放量"],
    "stay_3s_rate": ["stay_3s_rate", "前3秒留存", "首屏留存", "3秒完播率"],
    "completion_rate": ["completion_rate", "完播率", "读完率", "完成率"],
    "saves": ["saves", "收藏", "收藏数", "收藏量"],
    "shares": ["shares", "转发", "分享", "转发数", "分享数"],
    "follows": ["follows", "涨粉", "新增关注", "关注"],
    "zhuque_score": ["zhuque_score", "朱雀分", "ai分"],
    "video_comp_rate": ["video_comp_rate", "转视频完播", "跨体裁完播"],
}


def _pick(row: Dict[str, str], field: str, default: str = "") -> str:
    norm_map = {str(k).strip().lower(): v for k, v in row.items() if k is not None}
    for alias in HEADER_ALIASES.get(field, [field]):
        if alias.lower() in norm_map and str(norm_map[alias.lower()]).strip() != "":
            return str(norm_map[alias.lower()]).strip()
    return default


def _to_rate(val: str) -> float:
    raw = str(val or "").strip()
    if not raw:
        return 0.0
    s = raw.replace("%", "")
    try:
        num = float(s)
    except ValueError:
        return 0.0
    if "%" in raw or num > 1.5:
        return num / 100.0
    return num


def _to_int(val: str) -> int:
    s = str(val or "0").strip().replace(",", "")
    try:
        return int(float(s))
    except ValueError:
        return 0


def diagnose_row(r: Dict[str, str]) -> dict:
    imp = max(1, _to_int(_pick(r, "impressions", "0")))
    clk = _to_int(_pick(r, "clicks", "0"))
    stay3 = _to_rate(_pick(r, "stay_3s_rate", ""))
    comp = _to_rate(_pick(r, "completion_rate", ""))
    vcomp_raw = _pick(r, "video_comp_rate", "")
    vcomp = _to_rate(vcomp_raw) if vcomp_raw else None
    saves = _to_int(_pick(r, "saves", "0"))
    shares = _to_int(_pick(r, "shares", "0"))
    follows = _to_int(_pick(r, "follows", "0"))
    zq = _to_int(_pick(r, "zhuque_score", "0"))

    ctr = clk / imp
    eng_rate = (saves + shares) / max(1, clk)
    fol_rate = follows / max(1, clk)

    if ctr < 0.06 and comp >= 0.45:
        bottleneck, action = "好内容被标题埋没", "完播健康但点击弱：只改标题/封面（数字+反差），正文别大动"
    elif ctr >= 0.08 and stay3 > 0 and stay3 < 0.55:
        bottleneck, action = "开头未兑现标题承诺", "点击强但 3 秒掉人：删掉开场铺垫，第 1 帧直接亮标题里的证据"
    elif ctr < 0.06:
        bottleneck, action = "点击率偏低（标题/封面）", "换用「反常识数字 + 普通人痛点」钩子，去掉工程黑话"
    elif stay3 > 0 and stay3 < 0.60:
        bottleneck, action = "前 3 秒/首屏流失", "首帧或首行直接扔真图与冲突，删掉铺垫寒暄"
    elif comp > 0 and comp < 0.40:
        bottleneck, action = "完播/读完率偏弱", "压缩单段至 40–50 字，每 3–4 秒刷新视觉信息"
    elif comp >= 0.45 and eng_rate < 0.12:
        bottleneck, action = "有共鸣缺收藏锚点", "读完了却没转存：补一张可截图对比表或 3 行行动卡"
    elif eng_rate < 0.12:
        bottleneck, action = "收藏转发偏弱", "补充可对照的对比表、清单或能截图的金句卡"
    elif fol_rate < 0.03:
        bottleneck, action = "关注转化偏弱", "文末补一句清晰系列记忆点或下一期预告"
    else:
        bottleneck, action = "六层健康（可复刻）", "沉淀进 winning_hooks.jsonl，优先一鱼多吃复用"

    return {
        "id": _pick(r, "id", "-"),
        "platform": _pick(r, "platform", "-"),
        "title": _pick(r, "title", "(未命名)"),
        "hook_type": _pick(r, "hook_type", "-"),
        "impressions": imp,
        "clicks": clk,
        "ctr_pct": round(ctr * 100, 1),
        "stay_3s_pct": round(stay3 * 100, 1),
        "comp_pct": round(comp * 100, 1),
        "video_comp_pct": round(vcomp * 100, 1) if vcomp is not None else None,
        "eng_pct": round(eng_rate * 100, 1),
        "fol_pct": round(fol_rate * 100, 1),
        "zhuque_score": zq,
        "bottleneck": bottleneck,
        "action": action,
        "winner": ctr >= 0.08 and eng_rate >= 0.20,
    }


def compute_correlations(items: List[dict]) -> dict:
    low_zq = [x["comp_pct"] for x in items if x["zhuque_score"] <= 10 and x["comp_pct"] > 0]
    high_zq = [x["comp_pct"] for x in items if x["zhuque_score"] > 10 and x["comp_pct"] > 0]
    vcomps = [x["video_comp_pct"] for x in items if x["video_comp_pct"] is not None]
    return {
        "low_zq_avg_comp": round(sum(low_zq) / len(low_zq), 1) if low_zq else None,
        "high_zq_avg_comp": round(sum(high_zq) / len(high_zq), 1) if high_zq else None,
        "avg_video_comp": round(sum(vcomps) / len(vcomps), 1) if vcomps else None,
    }


def render_html(items: List[dict]) -> str:
    total_imp = sum(x["impressions"] for x in items)
    total_clk = sum(x["clicks"] for x in items)
    avg_ctr = round(total_clk / max(1, total_imp) * 100, 1)
    winners = sum(1 for x in items if x["winner"])
    avg_zq = round(sum(x["zhuque_score"] for x in items) / max(1, len(items)), 1)
    corr = compute_correlations(items)

    rows = []
    for x in sorted(items, key=lambda d: -d["ctr_pct"]):
        cls = "tag-win" if x["winner"] else "tag-warn"
        bar_w = min(100, int(x["ctr_pct"] * 8))
        vc_txt = f'{x["video_comp_pct"]}%' if x["video_comp_pct"] is not None else "—"
        rows.append(
            f'<tr>'
            f'<td><b>{html.escape(x["id"])}</b><br><span class="sub">{html.escape(x["platform"])}</span></td>'
            f'<td><b>{html.escape(x["title"])}</b><br><span class="sub">钩子：{html.escape(x["hook_type"])} · 朱雀 {x["zhuque_score"]}</span></td>'
            f'<td><b>{x["ctr_pct"]}%</b><div class="bar"><i style="width:{bar_w}%"></i></div></td>'
            f'<td>{x["stay_3s_pct"]}%</td>'
            f'<td>{x["comp_pct"]}%</td>'
            f'<td>{vc_txt}</td>'
            f'<td>{x["eng_pct"]}%</td>'
            f'<td>{x["fol_pct"]}%</td>'
            f'<td><span class="pill {cls}">{html.escape(x["bottleneck"])}</span><br><span class="sub">{html.escape(x["action"])}</span></td>'
            f'</tr>'
        )

    zq_note = (
        f'低 AI 味（≤10 分）平均读完/完播 <b>{corr["low_zq_avg_comp"]}%</b> vs 高 AI 味（&gt;10 分）<b>{corr["high_zq_avg_comp"]}%</b>'
        if corr["low_zq_avg_comp"] is not None and corr["high_zq_avg_comp"] is not None
        else "样本暂不足以分组对比朱雀分与完播率"
    )
    vc_note = (
        f' ｜ 图文转视频平均完播 <b>{corr["avg_video_comp"]}%</b>'
        if corr["avg_video_comp"] is not None
        else ""
    )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>六层内容漏斗复盘看板 · creator-ops-hub</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#FAF9F6;color:#0F1115;font-family:"PingFang SC","HarmonyOS Sans SC","Microsoft YaHei UI",-apple-system,sans-serif;line-height:1.55}}
.wrap{{max-width:1240px;margin:0 auto;padding:34px 28px 60px}}
header{{border-bottom:1.5px solid #0F1115;padding-bottom:16px;display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap}}
.kicker{{font-family:ui-monospace,Consolas,monospace;font-size:11px;font-weight:700;color:#C81E1E;letter-spacing:.14em;margin-bottom:6px}}
h1{{font-family:Georgia,"Noto Serif SC","Songti SC",serif;font-size:28px;font-weight:800;letter-spacing:-.01em}}
.meta{{font-size:12.5px;color:#52525B}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:22px 0 16px}}
.kpi{{background:#FFFFFF;border:1px solid #E5E2DC;border-top:2.5px solid #0F1115;border-radius:4px;padding:18px 20px}}
.kpi.red{{border-top-color:#C81E1E}}
.kpi .lbl{{font-size:11.5px;color:#71717A;font-weight:700;letter-spacing:.06em;text-transform:uppercase}}
.kpi .val{{font-family:Georgia,"Noto Serif SC",serif;font-size:34px;font-weight:800;margin-top:6px;font-variant-numeric:tabular-nums;line-height:1}}
.kpi.red .val{{color:#C81E1E}}
.corr{{background:#FFFFFF;border:1px solid #E5E2DC;border-left:3.5px solid #0F1115;border-radius:4px;padding:11px 16px;font-size:12.5px;color:#3F3F46;margin-bottom:18px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:#FFFFFF;border:1px solid #E5E2DC}}
th,td{{padding:12px 11px;border-bottom:1px solid #F0EDE8;text-align:left;vertical-align:top}}
th{{background:#F4F2EC;color:#3F3F46;font-size:11px;font-weight:800;letter-spacing:.04em;white-space:nowrap}}
.sub{{font-size:11px;color:#71717A}}
.bar{{height:4px;background:#EFECE6;border-radius:99px;margin-top:6px;width:84px;overflow:hidden}}
.bar i{{display:block;height:100%;background:#0F1115}}
.pill{{display:inline-block;padding:2px 8px;border-radius:3px;font-size:11px;font-weight:700;margin-bottom:3px}}
.tag-win{{background:#FEF2F2;color:#C81E1E;border:1px solid #FECACA}}
.tag-warn{{background:#F4F2EC;color:#27272A;border:1px solid #E5E2DC}}
footer{{margin-top:18px;font-size:12px;color:#6B7280}}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="kicker">CREATOR-OPS-HUB · 六层内容漏斗复盘</div>
      <h1>内容表现归因与可复刻爆款看板</h1>
    </div>
    <div class="meta">共诊断 {len(items)} 篇作品 · 支持中英文表头 CSV · 缺失字段不脑补</div>
  </header>
  <section class="kpis">
    <div class="kpi"><div class="lbl">总曝光量</div><div class="val">{total_imp:,}</div></div>
    <div class="kpi"><div class="lbl">综合点击率</div><div class="val">{avg_ctr}%</div></div>
    <div class="kpi red"><div class="lbl">可复刻爆款</div><div class="val">{winners} / {len(items)}</div></div>
    <div class="kpi"><div class="lbl">平均朱雀分</div><div class="val">{avg_zq}</div></div>
  </section>
  <div class="corr">相关性观察：{zq_note}{vc_note}</div>
  <table>
    <thead><tr><th>ID / 平台</th><th>标题与钩子</th><th>点击率</th><th>首屏留存</th><th>完播/读完</th><th>转视频完播</th><th>藏转率</th><th>转粉率</th><th>卡点定位与下一步</th></tr></thead>
    <tbody>{"".join(rows)}</tbody>
  </table>
  <footer>配合 <code>scripts/apply_delta.py</code> 幂等回写高分钩子（重复执行不累加，录错可 <code>--rollback</code> 撤回）。</footer>
</div>
</body>
</html>
"""


def load_csv(path: Path) -> List[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [diagnose_row(r) for r in csv.DictReader(f) if any(str(v or "").strip() for v in r.values())]


def main() -> int:
    ap = argparse.ArgumentParser(description="六层内容漏斗 CSV 诊断（支持中英文表头 + 跨体裁完播）")
    ap.add_argument("csv_path", help="导出的作品数据 CSV 路径")
    ap.add_argument("--html-out", default="out/funnel_report.html", help="输出纯白 HTML 看板路径")
    ap.add_argument("--json-out", default="", help="可选 JSON 输出路径")
    args = ap.parse_args()

    items = load_csv(Path(args.csv_path))
    if not items:
        raise SystemExit("ERROR: CSV 为空或未解析出有效数据行。")
    out = Path(args.html_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_html(items), encoding="utf-8")
    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        payload = {"summary": compute_correlations(items), "items": items}
        Path(args.json_out).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    winners = sum(1 for x in items if x["winner"])
    print(f"[funnel_review] OK -> {out} | rows={len(items)} | winners={winners}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
