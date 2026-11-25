"""
scripts/apply_application_final.py
申报书定稿:研究内容图文并茂重写(做法+公式+图直接插入对应位置)。
基于 申报书终稿初稿.docx,重写表格2(课题设计论证)为图文并茂版。
"""
import shutil
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = "申报书终稿初稿.docx"
DST = "docs/申报书_定稿_图文并茂版.docx"


def set_font(run, size=10.5, bold=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = "宋体"
    rPr = run._element.get_or_add_rPr()
    rPr.get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")


def add_para(cell, text, size=10.5, bold=False, align=None, indent=True):
    p = cell.add_paragraph()
    r = p.add_run(text)
    set_font(r, size, bold)
    if align is not None:
        p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Pt(size * 2)
    return p


def add_fig(cell, img_path, caption, width=13.5):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(img_path, width=Cm(width))
    c = cell.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(c.add_run(caption), 9, bold=True)


def add_formula(cell, formula, number):
    """公式:居中加粗,编号右对齐。"""
    from docx.enum.text import WD_TAB_ALIGNMENT as TA
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.tab_stops.add_tab_stop(Pt(230), TA.CENTER)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(460), TA.RIGHT)
    r = p.add_run(f"{formula}\t({number})")
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.name = "Times New Roman"
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")


def main():
    shutil.copy(SRC, DST)
    doc = Document(DST)

    # ============ 重写表格2 ============
    cell = doc.tables[1].rows[0].cells[0]
    for p in list(cell.paragraphs):
        p._element.getparent().remove(p._element)

    add_para(cell, "本表参照以下提纲撰写，突出目标导向、问题意识、学科视角，要求逻辑清晰，层次分明，内容翔实，排版规范，限填4000字。", size=9, indent=False)
    add_para(cell, "1. 选题依据", bold=True, indent=False)
    add_para(cell, "（一）研究背景与研究目的", bold=True, indent=False)
    add_para(cell, "国家文化数字化战略推动出土文献由载体数字化走向语义数据化，通用大模型因缺乏领域约束，进入残损、异体、低资源的简牍语料时失实风险被放大。里耶秦简以简号、纪年、层位、职官地名为结构骨架，简面多残损；模型回答涉及简号的问题时会编造简号、误缀残简、混淆职官纪年。简号是简牍学引用的基本依据，一旦编造即无法回溯核对，释文校核与数字化展示将沿用错误信息。本项目拟以结构信号为领域锚点，把检索证据与图谱关联路径共同作为生成约束，形成“锚点检索—图谱补证—证据核对”的整体思路。")
    add_para(cell, "（二）研究意义", bold=True, indent=False)
    add_para(cell, "1.国家文化数字化战略与中华优秀传统文化传承发展要求出土文献数字资源不仅可访问、更要可核查。本项目建立智能问答失实校验机制，降低错误信息进入公共数字资源的可能，服务文化遗产数字保护的社会公信力。")
    add_para(cell, "2.AI与文化遗产数字保护交叉领域中，通用检索增强生成面向开放域设计，缺少出土文献的结构校验信号，普遍存在“检索到了却答错”。本项目把结构信号转化为可计算校验依据，为古籍、简牍类智能体提供可复用的可信度约束路径。")
    add_para(cell, "3.落到里耶秦简细分场景与AI幻觉抑制主题：痛点是编造简号、误缀残简、混淆职官纪年；改进方式是以锚点做程序化集合校验、以图谱受约束路径替代自由补全，把回答依据锚定到释文原文；落地价值是释文校核与缀合辅助流程、可复用评估协议及数字化展示问答原型。")
    add_para(cell, "（三）国内外研究现状及发展趋势", bold=True, indent=False)
    add_para(cell, "1. 文化遗产数字保护研究")
    add_para(cell, "傅倬淞等采用技术综述法归纳简牍数智化三类任务，得到任务链路图谱，结论是残损与异体字仍是主要瓶颈[1]；本项目借鉴其任务划分，把边界限定在释文问答。刘铭等以《里耶秦简牍》为语料构建分词方案，经人工标注与规则校验得到简帛分词规范，结论是古汉语切分需结合语境[2]；本项目借鉴其语境约束思想用于锚点切分。")
    add_para(cell, "2. AI在文化遗产保护中的应用")
    add_para(cell, "陈涛等以《永乐大典》“儿”字册为对象，采用智能体技能驱动的知识库构建法实现古籍问答，结果表明技能化组织降低生成随意性，本项目借鉴其“智能体只调用工具、不自由生成”的组织方式[3]。赵学东等在数学古籍领域用知识图谱与检索增强协同构建智能体并对比单一检索，结果显示事实性幻觉减少、结论是图谱约束有效，本项目借鉴其协同框架并把证据落地为释文原文[4]。")
    add_para(cell, "3. AI幻觉抑制技术")
    add_para(cell, "刘泽垣等以分类综述法归纳幻觉成因，结论是推理期知识约束比模型自省稳定，本项目据此选检索期约束[5]。王星臣等梳理RAG检索器、生成器与评测维度，指出检索质量决定忠实度，本项目借其评测维度[6]。Asai等用反思令牌自评检索与生成，减少开放域无依据回答但依赖模型自省，本项目借其分级思想改由锚点判定证据充分度[7]。Malin等以综述对比法评估忠实度指标，结论是声明级验证与人工判定一致性最高，本项目据此采用声明级失实率[8]。袁乐等综述RAG优化技术，指出评估器分级是近年主线，本项目借鉴其分级触发机制[9]。")
    add_para(cell, "4. 里耶秦简细分场景")
    add_para(cell, "Liu等以红外图像构建简牍字符基准，用检测与识别基线做验证，结果显示识别精度不足以直接充当释文依据且语料以甘肃汉简为主，本项目借鉴其域差异结论，把识别输出降为候选证据[10]。")
    add_para(cell, "文献综述：现有研究已分别解决任务划分、古籍知识组织、检索增强与幻觉评测，但仍有三处空白：其一，残损简牍问答尚无把简号、纪年、层位作为可计算校验信号的工作；其二，检索与图谱多为单路使用，缺少二者协同控制错误率的验证；其三，缺少区分有无锚点的差异化对照实验，无法判定抑制效果来自哪一环节。本项目据此展开。")
    add_para(cell, "（四）项目应用前景和学术价值", bold=True, indent=False)
    add_para(cell, "定性：本项目属于对现有方法的优化与改进，而非领域空白补齐——检索增强生成、知识图谱约束与多智能体组织均已存在，但不适用于残损简牍的低资源、强校验场景。解决的领域问题是专业史料问答“检索到了却答错”；学术增量是以程序化集合校验替代模型自省，使失实抑制可计算、可复核；应用前景为释文校核与缀合辅助原型、可复用评估协议，并可迁移至湖南古籍数字资源建设。")

    add_para(cell, "2. 研究内容", bold=True, indent=False)
    add_para(cell, "（一）研究对象与目标", bold=True, indent=False)
    add_para(cell, "研究对象为里耶秦简残损简牍的释文文本及其结构化信息，包括简号、纪年、层位、职官地名四类信号与由此派生的释文问答任务；不含图像字符识别模型本身，图像结果仅作候选证据。目标是形成锚点检索与图谱协同的失实抑制方法，并建立可复用评估协议。总体方法框架由检索、图谱、视觉三个领域智能体与协调器智能体构成。")
    add_fig(cell, "docs/图1_AGCRAG框架.png", "图 1 AG-CRAG 总体框架（三智能体+协调器）")
    add_para(cell, "（二）研究内容", bold=True, indent=False)
    add_para(cell, "1. 面向残损简牍的检索算法优化", bold=True, indent=False)
    add_para(cell, "做法：古汉语异体、通假致召回不足，本项目把简号、纪年、层位作为原子检索词，与向量路、关键词路做倒数排序融合，融合公式为")
    add_formula(cell, "RRF(d) = Σ(r∈{v,k}) 1 / (k + rank_r(d))", 1)
    add_para(cell, "按证据充分度分级，不足时以锚点构造定向查询二次检索，仍无证据则拒答。核心为简号硬校验：设回答简号集合 S_a、检索片段简号集合 S_d，要求")
    add_formula(cell, "S_a ⊆ S_d", 2)
    add_para(cell, "不满足则保守模板重生成，再次不满足即拒答。该校验不依赖模型判断，用于阻断编造简号，流程如下。")
    add_fig(cell, "docs/图3_简号硬校验流程.png", "图 2 简号硬校验流程（编造简号必被拦截）")

    add_para(cell, "2. 知识图谱搭建与优化", bold=True, indent=False)
    add_para(cell, "做法：围绕层位、纪年、职官、地名构建可追溯子图，边分共现、缀合、行政语境三类，每条边锚定来源简号。图谱不生成文本，只输出受约束关联路径：")
    add_formula(cell, "P(e) = { (e, x, s) | R_co(e, x, s) ∈ E }", 3)
    add_para(cell, "把路径所涉简号映射回释文原文后注入上下文，使残简补全依据落在可核查原文上。优化方向为边的来源核验与路径长度控制，避免把弱关联当作缀合证据。子图结构如下。")
    add_fig(cell, "docs/图4_可追溯子图示意.png", "图 3 可追溯子图结构（三类关系边均锚定简号）")

    add_para(cell, "3. 差异化对照实验与核对方式", bold=True, indent=False)
    add_para(cell, "做法：以有无领域锚点、有无图谱约束、有无简号硬校验为变量构建差异化对照，与已知释文库逐条核对。指标采用声明级失实率：设回答声明集合为 A、其中与资料矛盾或编造具体信息者为 A_u，则")
    add_formula(cell, "H(a) = |A_u| / |A|", 4)
    add_para(cell, "拒答视为无失实。该指标与人工判定配合，确认抑制效果来自锚点校验还是图谱补证。前期实验结果如下。")
    add_fig(cell, "docs/图5_失实率对照.png", "图 4 不同方法失实率对照（44.92% → 4.48%）")
    add_fig(cell, "docs/图6_消融实验.png", "图 5 消融实验（简号硬校验为核心组件）")

    add_para(cell, "（三）拟解决的关键问题", bold=True, indent=False)
    add_para(cell, "核心科学问题：锚点检索与知识图谱如何协同，才能有效控制残损简牍问答的错误率。分解为三个关键点：1.检索算法在残损简牍语境下的适配，解决异体、通假导致的证据召回不足；2.知识图谱的搭建与优化，解决残简补全缺乏可核查依据；3.构建高效差异化对照实验，剥离各组件贡献、验证协同机制能否降低错误率。数据筛选、清洗等常规流程属成熟方法，不列为关键问题。")
    add_para(cell, "（四）研究方法与技术路线", bold=True, indent=False)
    add_para(cell, "整体思路：以“问题—方法—成果”一一对应的链路组织研究，先由结构锚点界定可校验范围，再由检索与图谱两路证据约束生成，最后以声明级对照实验检验协同效果。")
    add_fig(cell, "docs/技术路线链路图.png", "图 6 技术路线链路图（关键科学问题—研究方法—研究成果）")
    add_para(cell, "问题1.检索召回不足→方法：锚点混合检索＋证据分级＋简号硬校验→成果：检索模块与判定规则")
    add_para(cell, "问题2.残简补全不可核查→方法：三类关系子图＋路径落地释文原文→成果：可追溯图谱证据集")
    add_para(cell, "问题3.协同效果缺少验证→方法：差异化对照＋声明级失实率＋人工核对→成果：评估协议与对照结论")
    add_para(cell, "（五）研究进度安排", bold=True, indent=False)
    add_para(cell, "第1—3月：复核释文库与测试题、界定锚点与判定细则；成果为《领域锚点体系与失实判定细则》及测试题清单。")
    add_para(cell, "第4—8月：实现检索模块与可追溯子图、完成两路证据约束注入；成果为检索模块、图谱证据集与联调原型各1套。")
    add_para(cell, "第9—13月：开展差异化对照实验与人工核对、统计声明级失实率；成果为实验记录、评估协议与阶段分析报告。")
    add_para(cell, "第14—18月：整理结论、撰写论文与报告、形成演示材料；成果为学术论文、研究报告与展示材料，并办理结题。")
    add_para(cell, "（六）可行性分析", bold=True, indent=False)
    add_para(cell, "1.现有实验数据：已积累释文1,105条（人工核对532条）、分层测试题313题、跨域对照题262题、人工评估表200题，可支撑对照与逐条核对。")
    add_para(cell, "2.文献理论支撑：近3年幻觉综述、RAG优化综述、忠实度评测与古籍智能体研究已给出方法边界与评测范式，锚点校验与图谱约束在其结论范围内。")
    add_para(cell, "3.前期已开展研究：已完成数据收集与人工核对、数据集授权与环境核查、子图搭建、原型部署与三组对照实验，初步结果显示锚点校验与图谱约束均有正向作用（见图4、图5）。")
    add_para(cell, "4.技术可行性：混合检索、倒数排序融合、子图搜索与分级模板均有开源实现，公开数据集以CC BY 4.0开放；算力与数据规模在本科生项目可承担范围内。")
    add_para(cell, "3. 创新之处", bold=True, indent=False)
    add_para(cell, "定性：本项目属于对现有检索增强生成与知识图谱协同方法的优化与改进；应用场景为里耶秦简残损简牍释文问答与校核，应用领域为AI与文化遗产数字保护交叉方向。创新点逐条如下：")
    add_para(cell, "1.把简号、纪年、层位形式化为领域锚点，以程序化集合校验替代模型自省，改进通用RAG在专业领域“检索到了却答错”的问题。")
    add_para(cell, "2.图谱只输出受约束关联路径并落地释文原文，改进残简补全依赖自由生成、依据不可回溯的问题。")
    add_para(cell, "3.把“证据冲突”与“证据缺失”并列处理，改进现有方法只覆盖证据不足、不覆盖证据矛盾的问题。")
    add_para(cell, "4.建立以有无锚点为变量的差异化对照实验与声明级失实率指标，改进现有研究缺少组件贡献剥离、结论难以复核的问题。")
    add_para(cell, "4. 预期成果", bold=True, indent=False)
    add_para(cell, "（1）学术论文1—2篇（省级以上期刊）；（2）2万字以上研究报告1部；（3）可运行原型1套与测试题、评估表等数据成果；（4）数字化展示材料与决策咨询建议1篇。成果对应数据表“论文＋研究报告”，满足学生项目结题条件之一；所有成果按通知标注资助字样与项目编号，负责人为第一作者，第一署名单位按通知执行。")
    add_para(cell, "5. 参考文献", bold=True, indent=False)
    for ref in [
        "[1] 傅倬淞, 廖柏林, 李建锋, 等. 简牍数智化技术进展与展望: 里耶秦简的数智化探索[J]. 吉首大学学报(自然科学版), 2025, 46(6): 83-89.",
        "[2] 刘铭, 冯慧敏, 陈镱文. 数字人文视域下简帛文献的分词研究——以《里耶秦简牍》为例[J]. 语言文字应用, 2024(3): 132-144.",
        "[3] 陈涛, 张佳瑶, 林志坚. 智能体技能驱动的古籍知识库构建——以《永乐大典》“儿”字册为例[J]. 图书馆论坛, 2026, 46(9): 147-160.",
        "[4] 赵学东, 林民, 唐邦洋, 等. KG和RAG协同知识增强的数学古籍领域智能体[J]. 计算机工程与应用, 2026, 62(4): 124-136.",
        "[5] 刘泽垣, 王鹏江, 宋晓斌, 等. 大语言模型的幻觉问题研究综述[J]. 软件学报, 2025, 36(3): 1152-1185.",
        "[6] 王星臣, 田夫蓉, 孙琼巍, 等. 检索增强生成的概念、核心技术与面临的挑战[J]. 计算机应用, 2025, 45(S2): 7-13.",
        "[7] Asai A, Wu Z Q, Wang Y Z, et al. Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection[C]//ICLR. 2024.",
        "[8] Malin B, Kalganova T, Boulgouris N. A review of faithfulness metrics for hallucination assessment in Large Language Models[J]. IEEE Journal of Selected Topics in Signal Processing, 2025, 19(7): 1362-1375.",
        "[9] 袁乐, 刘绍华, 王禹, 等. 大语言模型检索增强生成优化技术研究综述[J]. 计算机学报, 2026, 49(2): 383-422.",
        "[10] Liu Y, Zhang Q, Qi Y, et al. DeepJiandu Dataset for Character Detection and Recognition on Jiandu Manuscript[J]. Scientific Data, 2025, 12(1): 398.",
    ]:
        add_para(cell, ref, size=9.5, indent=False)

    # ============ 表格3:补申请人信息 ============
    cell3 = doc.tables[2].rows[0].cells[0]
    text3 = cell3.text
    text3 = text3.replace(
        "【待补：申请人姓名、学院与年级、专业方向、参与本课题起始时间与承担模块、相关课程与工具基础。】",
        "申请人邓铭，吉首大学计算机科学与工程学院大数据专业2025级本科生，自2026年起参与本课题，承担数据整理、方法论证与实验核对模块；已修数据结构、数据库原理、Python程序设计等课程，掌握Python、SQL与Streamlit等工具。")
    for p in cell3.paragraphs:
        for run in list(p.runs):
            run._element.getparent().remove(run._element)
    cell3.paragraphs[0].add_run(text3)
    for p in cell3.paragraphs:
        for run in p.runs:
            set_font(run)

    doc.save(DST)
    print(f"[完成] {DST}")


if __name__ == "__main__":
    main()
