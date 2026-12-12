import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent))
from bounty_scout.tools_core import extract_facts, score_feasibility
from bounty_scout.agent import run_offline
def test_extract():
    f=extract_facts("Win $500 or $1,150 total. Deadline December 18, 2026. Public repository required, demo video.")
    assert f["max_prize_usd"]==1150 and f["dates"]==["2026-12-18"]
    assert f["signals"]["open_source_required"] and f["signals"]["video_required"]
def test_score_fee_penalty():
    f=extract_facts("Entry fee of $50. Win $500.")
    assert score_feasibility(f,7)["verdict"]=="SKIP"
def test_offline(tmp_path):
    r=run_offline("X","Win $500. Deadline December 18, 2026.",7,str(tmp_path/"b.md"))
    assert "Verdict" in r["brief"] and (tmp_path/"b.md").exists()
