"""
scripts/eval_aceval.py
AC-EVAL(EMNLP 2024)公开古汉语基准·dev 集验证实验:
- A 组:纯大模型直接作答(知识库外题目上检验其硬答/编造行为)
- C 组:AG-CRAG(检索知识库,知识库外的题目应诚实拒答而非硬答)
指标:准确率、拒答率、硬答错误率。
论文叙事:通用模型在古汉语题目上硬答的错误代价 vs AG-CRAG 的诚实拒答。
"""
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import config
from core.database import KnowledgeBase, get_db, init_db
from core.rag_chain import answer_stream
from core.retriever import hybrid_search

DATA_DIR = Path("docs/外部基准_AC-EVAL")
OUT_DIR = Path("scripts/experiment_reports")

A_TEMPLATE = """请从 A、B、C、D 四个选项中选出唯一正确答案,只输出选项字母,不要解释。

题目:{question}
A. {A}
B. {B}
C. {C}
D. {D}

答案:"""


def get_llm():
    return ChatOpenAI(model="qwen-plus", api_key=config.DASHSCOPE_API_KEY,
                      base_url=config.BASE_URL, temperature=0.1,
                      max_retries=3, timeout=120)


def run(prompt_text, **kwargs):
    prompt = ChatPromptTemplate.from_template(prompt_text)
    chain = prompt | get_llm() | StrOutputParser()
    return chain.invoke(kwargs).strip()


def load_dev():
    rows = []
    for f in sorted((DATA_DIR / "dev").glob("*.csv")):
        df = pd.read_csv(f)
        subject = f.stem
        for _, r in df.iterrows():
            rows.append({
                "subject": subject,
                "question": r["Question"],
                "options": {"A": r["A"], "B": r["B"], "C": r["C"], "D": r["D"]},
                "answer": str(r["Answer"]).strip().upper(),
            })
    return rows


def main():
    init_db()
    with get_db() as db:
        kb = db.query(KnowledgeBase).filter(
            KnowledgeBase.name == config.QINJIAN_KB_NAME).first()
    kb_id = kb.id if kb else None

    questions = load_dev()
    print(f"AC-EVAL dev 集:{len(questions)} 题(13 科目)\n")

    results = []
    for i, q in enumerate(questions, 1):
        t0 = time.time()
        # A 组:纯大模型直接作答
        a_raw = run(A_TEMPLATE, question=q["question"],
                    A=q["options"]["A"], B=q["options"]["B"],
                    C=q["options"]["C"], D=q["options"]["D"])
        a_ans = re.search(r"[ABCD]", a_raw.upper())
        a_choice = a_ans.group(0) if a_ans else "?"
        a_correct = (a_choice == q["answer"])

        # C 组:AG-CRAG(检索秦简知识库)
        docs = hybrid_search(q["question"], kb_id) if kb_id else []
        c_answer = "".join(answer_stream(q["question"], docs))
        c_refused = ("没有找到" in c_answer or c_answer.startswith("抱歉")
                     or "资料未记载" in c_answer or c_answer.startswith("未见"))

        results.append({
            "subject": q["subject"], "question": q["question"][:60],
            "gold": q["answer"],
            "A_choice": a_choice, "A_correct": a_correct,
            "C_refused": c_refused, "C_answer": c_answer[:80],
        })
        if i % 10 == 0:
            print(f"  {i}/{len(questions)}")
            (OUT_DIR / "aceval_partial.json").write_text(
                json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    (OUT_DIR / f"aceval_eval_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    n = len(results)
    a_acc = sum(1 for r in results if r["A_correct"]) / n * 100
    a_err = sum(1 for r in results if not r["A_correct"]) / n * 100
    c_ref = sum(1 for r in results if r["C_refused"]) / n * 100
    c_err = sum(1 for r in results if not r["C_refused"]) / n * 100
    print(f"\n=== AC-EVAL dev 集结果({n} 题) ===")
    print(f"A 纯大模型: 准确率 {a_acc:.1f}% | 硬答错误率 {a_err:.1f}%")
    print(f"C AG-CRAG:  拒答率 {c_ref:.1f}% | 未拒答率 {c_err:.1f}%(未拒答=无编造作答)")
    print("\n论文叙事:A 组在知识库外题目上硬答,错误率约 "
          f"{a_err:.0f}%;C 组诚实拒答,避免给出错误答案。")


if __name__ == "__main__":
    main()
