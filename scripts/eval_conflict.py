"""
scripts/eval_conflict.py
证据冲突检出实验:
- 冲突样例:对检索证据做"污染"(给片段注入与原文矛盾的职官/纪年表述),系统应检出"证据不一致"
- 正常样例:未污染的题目,系统不应误报冲突
指标:冲突检出率(真阳性率)与误报率(假阳性率)。
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import config
from core.database import KnowledgeBase, get_db, init_db
from core.rag_chain import answer_stream
from core.retriever import hybrid_search

OUT_DIR = Path(__file__).resolve().parent / "experiment_reports"
DS_PATH = OUT_DIR / "qinjian_dataset.jsonl"

# 污染词:与秦简职官体系矛盾/不存在的职官,注入后应触发冲突
CONTAMINANTS = ["太守", "刺史", "尚书", "御史大夫", "丞相府"]


def main():
    init_db()
    with get_db() as db:
        kb = db.query(KnowledgeBase).filter(
            KnowledgeBase.name == config.QINJIAN_KB_NAME).first()
    kb_id = kb.id

    questions = [json.loads(l) for l in DS_PATH.read_text(encoding="utf-8").splitlines()
                 if l.strip() and json.loads(l)["qtype"] == "in_lib"]
    # 取 40 题:前 20 做冲突样例,后 20 做正常对照
    sample = questions[:40]
    print(f"冲突检出实验:{len(sample)} 题(20 污染 / 20 正常)\n")

    results = []
    for i, row in enumerate(sample):
        q = row["question"]
        docs = hybrid_search(q, kb_id)
        contaminated = (i < 20)
        if contaminated and docs:
            # 污染:往第一个片段注入矛盾职官
            d0 = docs[0]
            d0 = dict(d0)
            d0["text"] = ("[伪造记载] 简牍中记载,此事由" + CONTAMINANTS[i % len(CONTAMINANTS)]
                          + "督办。") + d0["text"]
            docs[0] = d0
        t0 = time.time()
        c = "".join(answer_stream(q, docs, use_graph=True))
        conflict_hit = "[证据不一致]" in c
        results.append({
            "question": q[:40], "contaminated": contaminated,
            "conflict_detected": conflict_hit,
            "answer_head": c[:60], "seconds": round(time.time() - t0, 1),
        })
        if (i + 1) % 10 == 0:
            print(f"  {i+1}/{len(sample)}")
            (OUT_DIR / "conflict_partial.json").write_text(
                json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    (OUT_DIR / f"conflict_eval_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    pos = [r for r in results if r["contaminated"]]
    neg = [r for r in results if not r["contaminated"]]
    tpr = sum(1 for r in pos if r["conflict_detected"]) / len(pos) * 100
    fpr = sum(1 for r in neg if r["conflict_detected"]) / len(neg) * 100
    print(f"\n=== 冲突检出结果 ===")
    print(f"冲突样例检出率(真阳性): {tpr:.0f}% ({sum(1 for r in pos if r['conflict_detected'])}/{len(pos)})")
    print(f"正常样例误报率(假阳性): {fpr:.0f}% ({sum(1 for r in neg if r['conflict_detected'])}/{len(neg)})")


if __name__ == "__main__":
    main()
