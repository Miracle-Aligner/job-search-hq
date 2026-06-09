"""Generate the synthetic demo board → data/vacancies.sample.json.

Everything here is fabricated — invented companies, no real links, no personal
data. Schedule events are dated *relative to now* so the public demo never shows
permanently-overdue items (GitHub Pages regenerates this on a schedule). One
event carries a short example interview-prep brief so the prep UI has something
to show.

Usage:
    python3 scripts/make_demo.py [out.json]   # default: data/vacancies.sample.json
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

from board import as_document, save_board
from score import compute_score, compute_tier

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "vacancies.sample.json"

# (co, role, platform, status, ss=(tech,comp,level,company,appeal), salary, salNum, loc, extra)
# ss → score/tier are computed; extra carries optional fields.
ROWS = [
    ("Nimbus Robotics", "Senior AI Engineer, Voice", "DOU", "to_apply", (88, 72, 80, 78, 90), "est. $4–6k/mo", 5000, "Remote (EU)",
     dict(voice=True, isNew=True, plus=["Voice/ASR core to the product", "Strong async-Python culture"], minus=["Comp band not stated"],
          summary="Build low-latency voice agents for warehouse robotics.",
          cv=dict(variant="VOICE", verdict="light", changes=[{"x": "Lead with the dissertation NLP framing.", "t": "add"}, {"x": "Trim the RAG section to one line.", "t": "cut"}],
                  snippet={"label": "Summary line", "text": "Voice-AI engineer — real-time ASR/TTS, sub-300ms agent loops."}),
          altLinks=[{"platform": "LinkedIn", "url": "https://example.com/linkedin/nimbus-voice", "label": "Same role on LinkedIn"}])),
    ("Globex Analytics", "LLM Platform Engineer", "Djinni", "applied", (85, 75, 78, 70, 74), "$5–7k/mo", 6000, "Remote",
     dict(statusDetail="Applied via Djinni. Awaiting recruiter reply.", plus=["Multi-provider LLM orchestration", "Open-source observability stack"], minus=["Series A — runway risk"],
          summary="Own the orchestration layer behind a multi-model agent product.",
          cv=dict(variant="LLM", verdict="asis", changes=[{"x": "Send as-is — the stack matches cleanly."}]))),
    ("Initech Cloud", "Machine Learning Engineer", "LinkedIn", "hr_screen", (74, 68, 72, 72, 66), "est. $4–5k/mo", 4500, "Hybrid (Kyiv)",
     dict(statusDetail="HR screen booked. Recruiter friendly; comp still TBD.", chat="https://example.com/chat/initech",
          plus=["Recognizable brand"], minus=["Classic ML / ranking focus — a known gap"], _event="hr")),
    ("Umbrella Health AI", "NLP Engineer", "DOU", "tech_interview", (86, 74, 80, 80, 80), "$6–8k/mo", 7000, "Remote",
     dict(voice=True, statusDetail="Passed HR. Tech interview next — system design + live coding.",
          plus=["Clinical NLP — high impact", "Strong engineering brand"], minus=["Healthcare compliance overhead"],
          cv=dict(variant="VOICE", verdict="real", changes=[{"x": "Move the clinical-NLP project to the top.", "t": "add"}, {"x": "Quantify latency wins (ms, p95).", "t": "add"}]),
          _event="tech")),
    ("Hooli Search", "Senior ML Engineer, Ranking", "LinkedIn", "rejected", (55, 80, 62, 85, 50), "$8–10k/mo", 9000, "Remote (US hours)",
     dict(statusDetail="Rejected after HR — wanted 5+ yrs ranking experience.", plus=["Top brand, excellent comp"], minus=["Ranking / recsys — core gap", "US time zone"])),
    ("Pied Piper", "Founding AI Engineer", "Djinni", "to_apply", (82, 65, 78, 62, 88), "equity-heavy", None, "Remote",
     dict(isNew=True, plus=["Greenfield agentic product", "High autonomy"], minus=["Early-stage comp risk"], summary="Own the agent stack end-to-end for a seed-stage startup.")),
    ("Stark Data", "AI Engineer (RAG)", "DOU", "to_apply", (80, 70, 72, 68, 70), "est. $4–6k/mo", 5000, "Remote",
     dict(plus=["RAG + pgvector — direct match"], minus=["Services shop, not a product company"],
          cv=dict(variant="LLM", verdict="light", changes=[{"x": "Foreground the ChromaDB / pgvector work."}]))),
    ("Wonka Labs", "Conversational AI Engineer", "Djinni", "watch", (76, 66, 70, 66, 74), "est. $4–5k/mo", 4500, "Remote (EU)",
     dict(voice=True, statusDetail="Interesting, but the role opens in Q3. Watching.", plus=["Voice-bot product"], minus=["Role not open yet"])),
    ("Cyberdyne", "Backend Engineer (Go)", "LinkedIn", "disliked", (40, 72, 60, 70, 35), "$6–8k/mo", 7000, "Remote",
     dict(plus=["Good comp"], minus=["Go backend — outside focus", "No AI work"])),
    ("Acme AI", "LLM Evaluation Engineer", "DOU", "to_apply", (88, 70, 78, 72, 82), "est. $5–7k/mo", 6000, "Remote",
     dict(isNew=True, plus=["LLM-as-judge evaluation — perfect match"], minus=["Small team"],
          coverLetter="A short, specific cover-letter placeholder for the eval role — used to demo the cover-letter card.", _event="takehome")),
    ("Soylent Systems", "Applied Scientist, GenAI", "LinkedIn", "to_apply", (78, 82, 70, 78, 72), "$7–9k/mo", 8000, "Remote (EU)",
     dict(plus=["Generous comp", "Real research budget"], minus=["Publication expectations"])),
    ("Tyrell Corp", "Senior AI Engineer", "Djinni", "applied", (84, 76, 80, 74, 78), "$6–8k/mo", 7000, "Remote",
     dict(statusDetail="Applied via Djinni; test task expected.", plus=["Agentic product", "Senior scope"], minus=["Slow process reported"])),
    ("Massive Dynamic", "ML Engineer, Recsys", "LinkedIn", "to_apply", (52, 78, 66, 80, 48), "$7–9k/mo", 8000, "Remote (US hours)",
     dict(plus=["Strong brand"], minus=["Recsys focus — gap", "US hours"])),
    ("Aperture Science", "Voice AI Engineer", "DOU", "to_apply", (87, 68, 76, 64, 86), "est. $4–6k/mo", 5000, "Remote",
     dict(voice=True, isNew=True, plus=["End-to-end voice ownership"], minus=["Tiny team, lots of hats"],
          cv=dict(variant="VOICE", verdict="light", changes=[{"x": "Lead with TTS latency work."}]))),
    ("Black Mesa", "LLM Research Engineer", "Djinni", "to_apply", (83, 72, 74, 70, 84), "est. $5–7k/mo", 6000, "Remote",
     dict(plus=["Frontier-model tinkering"], minus=["Ambiguous roadmap"])),
    ("Vandelay Industries", "AI Engineer", "Other", "closed", (70, 66, 70, 60, 68), "est. $4–5k/mo", 4500, "Remote",
     dict(statusDetail="Posting removed on a status recheck.", plus=["Broad AI scope"], minus=["Posting closed"])),
    ("Gringotts Data", "MLOps Engineer", "LinkedIn", "to_apply", (60, 74, 70, 76, 58), "$6–8k/mo", 7000, "Remote (EU)",
     dict(plus=["Solid platform team"], minus=["Heavy AWS-native ops — partial gap"])),
    ("Oscorp", "Senior LLM Engineer", "Djinni", "final", (85, 78, 82, 76, 80), "$7–9k/mo", 8000, "Remote",
     dict(statusDetail="Final round scheduled — meet the founders.", plus=["Strong comp + scope"], minus=["High bar on system design"], _event="final")),
    ("Wernham Hogg AI", "Conversational Designer + Eng", "DOU", "watch", (66, 60, 66, 58, 72), "est. $3–5k/mo", 4000, "Remote",
     dict(voice=True, plus=["Voice + design blend"], minus=["Lower comp band"])),
    ("Monsters Inc Labs", "AI Engineer, Agents", "Djinni", "to_apply", (84, 70, 76, 68, 86), "est. $5–7k/mo", 6000, "Remote",
     dict(isNew=True, plus=["Agent tooling, MCP"], minus=["Crowded space"],
          cv=dict(variant="LLM", verdict="asis", changes=[{"x": "Send as-is."}]))),
    ("Hooli XYZ", "Staff ML Engineer", "LinkedIn", "to_apply", (58, 84, 58, 82, 60), "$9–12k/mo", 10000, "Remote (US hours)",
     dict(plus=["Top-of-market comp"], minus=["Staff bar = 5+ yrs", "US hours"])),
    ("Initrode", "Junior→Mid AI Engineer", "DOU", "to_apply", (72, 58, 64, 60, 70), "est. $3–4k/mo", 3500, "Remote (EU)",
     dict(plus=["Room to grow"], minus=["Lower band", "Less mentorship"])),
]


def _ev(now: datetime, days: float, hour: int, kind: str, title: str, via: str, dur: int, prep: str | None = None) -> dict:
    at = (now + timedelta(days=days)).replace(hour=hour, minute=0, second=0, microsecond=0)
    ev = {"id": f"ev-{kind}-{int(days*10)}", "kind": kind, "at": at.strftime("%Y-%m-%dT%H:%M"),
          "durationMin": dur, "title": title}
    if via:  # only real meetings get a join link
        ev["via"] = via
        ev["meetingUrl"] = "https://example.com/meet/demo"
    if prep:
        ev["prep"] = prep
    return ev


PREP = """\
## Initech Cloud — HR screen prep

**Company:** mid-size cloud-infra vendor; ML platform team (~12). Recently shipped a managed feature store.

**Role / stage:** Machine Learning Engineer · 30-min recruiter screen (comp + motivation + timeline).

**Likely questions**
- Why this role / why now?
- Salary expectations → anchor: $4.5–5k/mo, flexible on equity.
- Walk me through a recent ML system you built end-to-end.

**Talking points (mapped to CV)**
- LLM-as-judge eval harness → shows production rigor.
- RAG over internal KB → pragmatic ML, not just notebooks.

**Gap to defend:** classic ranking/recsys — frame as "fast to ramp, strong fundamentals".

**Ask them:** team's biggest ML pain right now? on-call expectations? comp band for this level?

**Logistics:** Google Meet · keep it to 30 min · have salary number ready.
"""

EVENT_PLANS = {
    "hr": lambda now: [_ev(now, 1, 13, "interview", "HR screen", "Meet", 30, PREP)],            # tomorrow + prep
    "tech": lambda now: [_ev(now, 4, 15, "interview", "Tech interview", "Zoom", 60)],            # this week
    "final": lambda now: [_ev(now, 9, 11, "interview", "Final round", "Teams", 90)],             # next week
    "takehome": lambda now: [_ev(now, 2, 18, "take_home_due", "Take-home due", "", 0)],          # in 2 days
}


def build(now: datetime) -> list:
    out = []
    for i, (co, role, platform, status, ss, salary, sal_num, loc, extra) in enumerate(ROWS, 1):
        score = compute_score(*ss)
        v = {
            "id": f"demo-{i:03d}", "co": co, "role": role,
            "url": f"https://example.com/jobs/{co.lower().replace(' ', '-')}-{i}",
            "platform": platform, "status": status,
            "score": score, "tier": compute_tier(score),
            "ss": {"tech": ss[0], "comp": ss[1], "level": ss[2], "company": ss[3], "appeal": ss[4]},
            "salary": salary, "loc": loc,
        }
        if sal_num is not None:
            v["salNum"] = sal_num
        extra = dict(extra)
        plan = extra.pop("_event", None)
        v.update(extra)
        if plan:
            v["events"] = EVENT_PLANS[plan](now)
        out.append(v)
    return out


def main(argv: list[str] | None = None) -> int:
    out = Path(argv[0]) if argv else OUT
    now = datetime.now()
    save_board(as_document(build(now)), out)
    print(f"demo: {len(ROWS)} synthetic entries (evergreen as of {now:%Y-%m-%d}) → {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
