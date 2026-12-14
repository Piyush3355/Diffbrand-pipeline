"""Failure highlighter and standalone HTML bug report generator."""

from __future__ import annotations

import base64
import html
import inspect
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from playwright.sync_api import Page

_HIGHLIGHT_JS = """(preferredSelector) => {
  document.querySelectorAll('[data-qa-bug-overlay="true"]').forEach(el => el.remove());

  const isVisible = (el) => {
    if (!el || el === document.body || el === document.documentElement) return false;
    const r = el.getBoundingClientRect();
    const st = getComputedStyle(el);
    return r.width > 4 && r.height > 4 && st.visibility !== 'hidden' && st.display !== 'none';
  };

  const dlg = Array.from(document.querySelectorAll('[role="dialog"]')).pop();
  const scope = dlg && isVisible(dlg) ? dlg : document;

  const candidates = [
    preferredSelector ? document.querySelector(preferredSelector) : null,
    ...scope.querySelectorAll('[aria-invalid="true"], [data-invalid="true"], input:invalid, textarea:invalid'),
    ...document.querySelectorAll('[role="alert"], [data-sonner-toast]'),
    document.activeElement,
    dlg,
  ].filter(isVisible);

  const target = candidates[0];
  if (!target) return null;

  target.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
  const rect = target.getBoundingClientRect();

  // Red circle / oval highlight around the exact field
  const pad = 10;
  const svgNS = 'http://www.w3.org/2000/svg';
  const overlay = document.createElement('div');
  overlay.setAttribute('data-qa-bug-overlay', 'true');
  overlay.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:2147483647;';

  const svg = document.createElementNS(svgNS, 'svg');
  svg.setAttribute('width', String(window.innerWidth));
  svg.setAttribute('height', String(window.innerHeight));
  svg.style.cssText = 'position:fixed;inset:0;pointer-events:none;';

  const ellipse = document.createElementNS(svgNS, 'ellipse');
  ellipse.setAttribute('cx', String(rect.left + rect.width / 2));
  ellipse.setAttribute('cy', String(rect.top + rect.height / 2));
  ellipse.setAttribute('rx', String(Math.max(rect.width / 2 + pad, 24)));
  ellipse.setAttribute('ry', String(Math.max(rect.height / 2 + pad, 20)));
  ellipse.setAttribute('fill', 'rgba(239, 68, 68, 0.10)');
  ellipse.setAttribute('stroke', '#ef4444');
  ellipse.setAttribute('stroke-width', '4');
  svg.appendChild(ellipse);
  overlay.appendChild(svg);

  const badge = document.createElement('div');
  badge.textContent = 'BUG / FAILED FIELD';
  badge.style.cssText = [
    'position:fixed',
    `left:${Math.max(8, rect.left)}px`,
    `top:${Math.max(8, rect.top - 28)}px`,
    'background:#dc2626',
    'color:#ffffff',
    'font:700 11px/1.2 system-ui,sans-serif',
    'padding:4px 8px',
    'border-radius:9999px',
    'box-shadow:0 2px 8px rgba(0,0,0,0.35)',
    'letter-spacing:0.04em',
  ].join(';');
  overlay.appendChild(badge);
  document.body.appendChild(overlay);

  const label = target.getAttribute('aria-label')
    || target.getAttribute('placeholder')
    || target.getAttribute('name')
    || target.tagName.toLowerCase();
  return `${target.tagName.toLowerCase()} (${label})`;
}"""


@dataclass(slots=True)
class BugEntry:
    nodeid: str
    test_name: str
    status: str  # "FAILED" or "XFAIL"
    url: str
    highlighted_field: str
    steps: list[str]
    error_summary: str
    screenshot_b64: str
    timestamp: str


def highlight_bug_target(page: Page) -> str:
    """Draw a red circle + badge around the active/invalid field on the page."""
    try:
        target_desc = page.evaluate(_HIGHLIGHT_JS, getattr(page, "_qa_bug_target_selector", None))
        return str(target_desc) if target_desc else "Full page (no active field)"
    except Exception:
        return "Full page"


def extract_steps_from_item(item: Any) -> list[str]:
    """Extract readable reproduction steps from the test docstring and source."""
    steps: list[str] = []
    fn = getattr(item, "obj", None)
    if fn is None:
        return steps
    doc = inspect.getdoc(fn)
    if doc:
        steps.append(f"Scenario: {doc}")
    try:
        src_lines = inspect.getsource(fn).splitlines()
        for raw in src_lines:
            line = raw.strip()
            if not line or line.startswith(("@", "def ", "->", ")", '"""', "#")):
                continue
            if any(
                token in line
                for token in (
                    ".open(",
                    ".open_",
                    ".safe_fill(",
                    ".safe_click(",
                    ".fill_",
                    ".add_",
                    ".clear_",
                    ".select_",
                    ".create_",
                    ".delete_",
                    ".save_",
                    ".cancel_",
                    ".click(",
                    "keyboard.press(",
                    "assert ",
                    "expect(",
                )
            ):
                steps.append(line)
                if len(steps) >= 12:
                    break
    except Exception:
        pass
    return steps


def record_bug_entry(
    *,
    reports_dir: Path,
    screenshot_path: Path,
    item: Any,
    page: Page,
    status: str,
    error_summary: str,
) -> None:
    """Persist a single failure/xfail JSON entry (safe across xdist workers)."""
    entries_dir = reports_dir / ".entries"
    entries_dir.mkdir(parents=True, exist_ok=True)

    highlighted = highlight_bug_target(page)
    screenshot_path.parent.mkdir(parents=True, exist_ok=True)
    b64 = ""
    try:
        png_bytes = page.screenshot(path=str(screenshot_path), full_page=True)
        b64 = base64.b64encode(png_bytes).decode("ascii")
    except Exception:
        pass

    entry = BugEntry(
        nodeid=str(getattr(item, "nodeid", item.name)),
        test_name=str(item.name),
        status=status,
        url=str(page.url),
        highlighted_field=highlighted,
        steps=extract_steps_from_item(item),
        error_summary=error_summary.strip()[:2000],
        screenshot_b64=b64,
        timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    )
    safe_file = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in item.name)
    (entries_dir / f"{safe_file}.json").write_text(
        json.dumps(asdict(entry), indent=2),
        encoding="utf-8",
    )


def build_html_report(reports_dir: Path) -> Path | None:
    """Aggregate all recorded bug entries into artifacts/reports/bug_report.html."""
    entries_dir = reports_dir / ".entries"
    if not entries_dir.is_dir():
        return None
    json_files = sorted(entries_dir.glob("*.json"))
    if not json_files:
        return None

    entries = [json.loads(p.read_text(encoding="utf-8")) for p in json_files]
    cards_html: list[str] = []
    for idx, entry in enumerate(entries, start=1):
        badge_cls = "badge-fail" if entry["status"] == "FAILED" else "badge-xfail"
        steps_li = "".join(
            f"<li><code>{html.escape(step)}</code></li>" for step in entry["steps"]
        )
        img_tag = (
            f'<img src="data:image/png;base64,{entry["screenshot_b64"]}" '
            f'alt="Screenshot for {html.escape(entry["test_name"])}" />'
            if entry.get("screenshot_b64")
            else "<p><em>No screenshot captured.</em></p>"
        )
        cards_html.append(
            f"""
            <section class="card">
              <div class="card-header">
                <span class="badge {badge_cls}">{html.escape(entry["status"])}</span>
                <h2>#{idx} — {html.escape(entry["test_name"])}</h2>
              </div>
              <div class="meta">
                <div><strong>Test:</strong> <code>{html.escape(entry["nodeid"])}</code></div>
                <div><strong>URL:</strong> <a href="{html.escape(entry["url"])}" target="_blank">{html.escape(entry["url"])}</a></div>
                <div><strong>Highlighted Field:</strong> <span class="field-pill">{html.escape(entry["highlighted_field"])}</span></div>
                <div><strong>Captured:</strong> {html.escape(entry["timestamp"])}</div>
              </div>
              <div class="grid">
                <div class="panel">
                  <h3>Steps to Reproduce</h3>
                  <ol>{steps_li}</ol>
                  <h3>Failure Details</h3>
                  <pre>{html.escape(entry["error_summary"])}</pre>
                </div>
                <div class="panel screenshot">
                  <h3>Red-Highlighted Screenshot</h3>
                  {img_tag}
                </div>
              </div>
            </section>
            """
        )

    out_path = reports_dir / "bug_report.html"
    out_path.write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>DiffBrand QA Bug Report</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 24px; background: #0f172a; color: #e2e8f0; }}
    h1 {{ margin: 0 0 6px; font-size: 24px; }}
    .subtitle {{ color: #94a3b8; margin-bottom: 24px; font-size: 14px; }}
    .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; margin-bottom: 24px; }}
    .card-header {{ display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }}
    .card-header h2 {{ margin: 0; font-size: 18px; color: #f8fafc; }}
    .badge {{ padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }}
    .badge-fail {{ background: #dc2626; color: #fff; }}
    .badge-xfail {{ background: #d97706; color: #fff; }}
    .meta {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 8px; font-size: 13px; color: #cbd5e1; margin-bottom: 16px; }}
    .meta a {{ color: #38bdf8; }}
    .field-pill {{ background: rgba(239,68,68,0.2); border: 1px solid #ef4444; color: #fca5a5; padding: 2px 8px; border-radius: 6px; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1.3fr; gap: 16px; align-items: start; }}
    @media (max-width: 960px) {{ .grid {{ grid-template-columns: 1fr; }} }}
    .panel h3 {{ margin: 0 0 8px; font-size: 14px; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; }}
    ol {{ margin: 0 0 16px; padding-left: 20px; font-size: 12px; line-height: 1.6; }}
    pre {{ background: #0f172a; border: 1px solid #334155; padding: 12px; border-radius: 8px; overflow-x: auto; font-size: 12px; color: #fca5a5; white-space: pre-wrap; }}
    .screenshot img {{ width: 100%; border-radius: 8px; border: 2px solid #ef4444; }}
  </style>
</head>
<body>
  <h1>DiffBrand QA — Failing &amp; Bug Report</h1>
  <div class="subtitle">Total documented issues: {len(entries)} &bull; Generated {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")}</div>
  {"".join(cards_html)}
</body>
</html>
""",
        encoding="utf-8",
    )
    return out_path

