import json
from html import escape
from pathlib import Path

BASE = Path(__file__).resolve().parent
raw = (BASE / 'data.js').read_text(encoding='utf-8')
banks = json.loads(raw[raw.find('=') + 1:raw.rfind(';')].strip())
bank = next(b for b in banks if b['id'] == 'statistics-docx2')
questions = {q['number']: q for q in bank['questions']}


def q(n):
    return questions[n]


def ex(n, note):
    item = q(n)
    answer = '、'.join(item['answerKeys'])
    answer_text = '；'.join(item.get('answerText') or [])
    return (
        '<div class="example avoid">'
        '<div class="example-q"><span class="tag">题库第' + str(n) + '题</span> '
        + escape(item['question']) + '</div>'
        '<div class="example-a">正确答案：<b>' + escape(answer) + '</b>'
        + (' · ' + escape(answer_text) if answer_text else '') + '</div>'
        '<div class="example-note">' + note + '</div></div>'
    )


def normal_svg():
    return '''<svg viewBox="0 0 640 240" role="img" aria-label="正态分布与95%参考范围">
      <defs>
        <linearGradient id="curveFill" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0" stop-color="#1f7a68" stop-opacity=".28"/>
          <stop offset="1" stop-color="#1f7a68" stop-opacity=".04"/>
        </linearGradient>
      </defs>
      <rect x="12" y="12" width="616" height="206" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <path d="M48 190 H596" stroke="#697386" stroke-width="1.4"/>
      <path d="M320 196 V42" stroke="#bf5b2c" stroke-width="2" stroke-dasharray="5 4"/>
      <path d="M214 196 V92 M426 196 V92" stroke="#1f7a68" stroke-width="2" stroke-dasharray="5 4"/>
      <path d="M214 190 C230 166 250 142 268 112 C286 82 302 54 320 42 C338 54 354 82 372 112 C390 142 410 166 426 190 Z" fill="url(#curveFill)"/>
      <path d="M48 190 C90 188 132 174 176 152 C214 132 246 104 272 74 C292 52 306 44 320 42 C334 44 348 52 368 74 C394 104 426 132 464 152 C508 174 550 188 596 190" fill="none" stroke="#1f7a68" stroke-width="3"/>
      <text x="320" y="34" text-anchor="middle" font-size="15" fill="#1f2933">μ（均数）</text>
      <text x="214" y="208" text-anchor="middle" font-size="13" fill="#1f7a68">μ−1.96s</text>
      <text x="426" y="208" text-anchor="middle" font-size="13" fill="#1f7a68">μ+1.96s</text>
      <text x="320" y="224" text-anchor="middle" font-size="13" fill="#697386">中间约95%个体值：均数 ± 1.96 × 标准差</text>
    </svg>'''


def se_svg():
    return '''<svg viewBox="0 0 640 240" role="img" aria-label="样本量与标准误">
      <rect x="12" y="12" width="616" height="206" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <path d="M66 42 V188 H596" stroke="#697386" stroke-width="1.4" fill="none"/>
      <path d="M100 52 C150 80 220 112 300 142 C390 168 490 182 590 188" fill="none" stroke="#bf5b2c" stroke-width="3"/>
      <path d="M100 52 C150 80 220 112 300 142 C390 168 490 182 590 188 L590 188 L100 188 Z" fill="#bf5b2c" opacity=".08"/>
      <circle cx="154" cy="80" r="5" fill="#1f7a68"/><circle cx="264" cy="119" r="5" fill="#1f7a68"/><circle cx="446" cy="169" r="5" fill="#1f7a68"/>
      <text x="154" y="100" text-anchor="middle" font-size="13" fill="#1f2933">n=4</text>
      <text x="264" y="139" text-anchor="middle" font-size="13" fill="#1f2933">n=16</text>
      <text x="446" y="189" text-anchor="middle" font-size="13" fill="#1f2933">n=64</text>
      <text x="72" y="32" font-size="14" fill="#1f2933">标准误 SE = s / √n</text>
      <text x="360" y="218" text-anchor="middle" font-size="13" fill="#697386">样本量越大，均数的抽样波动越小；样本量变为4倍，SE约减半</text>
    </svg>'''


def flow_svg():
    return '''<svg viewBox="0 0 640 150" role="img" aria-label="统计工作步骤">
      <rect x="12" y="12" width="616" height="126" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <g font-size="15" text-anchor="middle">
        <rect x="42" y="52" width="112" height="48" rx="8" fill="#ddefe8" stroke="#1f7a68"/>
        <rect x="190" y="52" width="112" height="48" rx="8" fill="#ddefe8" stroke="#1f7a68"/>
        <rect x="338" y="52" width="112" height="48" rx="8" fill="#ddefe8" stroke="#1f7a68"/>
        <rect x="486" y="52" width="112" height="48" rx="8" fill="#ddefe8" stroke="#1f7a68"/>
        <text x="98" y="82" fill="#12594d">1 研究设计</text>
        <text x="246" y="82" fill="#12594d">2 搜集资料</text>
        <text x="394" y="82" fill="#12594d">3 整理资料</text>
        <text x="542" y="82" fill="#12594d">4 分析资料</text>
        <path d="M156 76 H184 M304 76 H332 M452 76 H480" stroke="#1f7a68" stroke-width="2" marker-end="url(#arrow)"/>
      </g>
      <defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#1f7a68"/></marker></defs>
      <text x="320" y="126" text-anchor="middle" font-size="13" fill="#697386">先设计，再收集；先整理，再分析。设计决定资料与方法。</text>
    </svg>'''


def skew_svg():
    return '''<svg viewBox="0 0 640 230" role="img" aria-label="对称分布与偏态分布">
      <rect x="12" y="12" width="616" height="206" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <path d="M54 184 H286 M354 184 H586" stroke="#697386"/>
      <path d="M170 184 C126 170 112 126 140 82 C154 60 168 46 182 42 C196 46 210 60 224 82 C252 126 238 170 194 184" fill="none" stroke="#1f7a68" stroke-width="3"/>
      <path d="M438 184 C402 174 396 150 416 112 C436 74 462 46 488 40 C514 46 536 80 548 122 C560 162 574 178 586 184" fill="none" stroke="#bf5b2c" stroke-width="3"/>
      <path d="M182 184 V42 M462 184 V40 M500 184 V80" stroke="#697386" stroke-dasharray="4 4"/>
      <text x="182" y="32" text-anchor="middle" font-size="13" fill="#1f2933">均数≈中位数</text>
      <text x="462" y="32" text-anchor="middle" font-size="13" fill="#697386">中位数</text>
      <text x="500" y="98" text-anchor="middle" font-size="13" fill="#bf5b2c">均数被长尾拉大</text>
      <text x="170" y="208" text-anchor="middle" font-size="13" fill="#697386">对称/近正态：均数、中位数、几何均数按资料特点选</text>
      <text x="470" y="208" text-anchor="middle" font-size="13" fill="#697386">右偏态：中位数和四分位数更稳健</text>
    </svg>'''


def survival_svg():
    return '''<svg viewBox="0 0 640 220" role="img" aria-label="生存曲线与删失">
      <rect x="12" y="12" width="616" height="196" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <path d="M58 36 V176 H592" fill="none" stroke="#697386" stroke-width="1.4"/>
      <path d="M60 176 H160 V150 H246 V124 H336 V98 H432 V72 H592" fill="none" stroke="#1f7a68" stroke-width="3"/>
      <g stroke="#bf5b2c" stroke-width="2">
        <path d="M180 138 l12 12 M192 138 l-12 12 M180 138 l12 12 M192 138 l-12 12" transform="translate(-6 -6)"/>
        <path d="M352 86 l12 12 M364 86 l-12 12 M352 86 l12 12 M364 86 l-12 12" transform="translate(-6 -6)"/>
        <path d="M492 60 l12 12 M504 60 l-12 12 M492 60 l12 12 M504 60 l-12 12" transform="translate(-6 -6)"/>
      </g>
      <text x="74" y="30" font-size="14" fill="#1f2933">生存率</text>
      <text x="186" y="164" font-size="13" fill="#bf5b2c">失访/退出</text>
      <text x="358" y="112" font-size="13" fill="#bf5b2c">其他原因删失</text>
      <text x="498" y="86" font-size="13" fill="#bf5b2c">观察结束仍存活</text>
      <text x="322" y="204" text-anchor="middle" font-size="13" fill="#697386">死于本病是结局事件，不属于删失；失访、其他死因、改用他法、到期存活均可删失</text>
    </svg>'''


CSS = r'''
@page { size: A4; margin: 13mm 12mm 14mm; }
* { box-sizing: border-box; }
html { font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", sans-serif; color: #1f2933; }
body { margin: 0; font-size: 11.2pt; line-height: 1.68; background: #fbfaf6; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1, h2, h3, h4, p { margin-top: 0; }
h1 { font-size: 27pt; line-height: 1.15; letter-spacing: .02em; margin-bottom: 8px; color: #12594d; }
h2 { font-size: 17pt; margin: 0 0 12px; padding-bottom: 8px; border-bottom: 2px solid #1f7a68; color: #12594d; }
h3 { font-size: 12.5pt; margin: 0 0 6px; color: #12594d; }
p { margin: 0 0 9px; }
.small { font-size: 9pt; color: #697386; }
.tiny { font-size: 8pt; color: #697386; }
.cover { padding-top: 14mm; }
.cover h1 { font-size: 30pt; }
.cover .lead { font-size: 13pt; color: #40505c; margin-bottom: 18px; }
.badge { display: inline-block; padding: 4px 10px; border-radius: 999px; background: #ddefe8; color: #12594d; font-size: 9pt; font-weight: 700; margin: 0 5px 6px 0; }
.section { page-break-after: always; }
.section:last-child { page-break-after: auto; }
.toc { display: grid; grid-template-columns: 1fr 1fr; gap: 7px 18px; margin: 12px 0 18px; }
.toc div { padding: 6px 10px; border-left: 3px solid #1f7a68; background: #f3f7f1; }
.card { border: 1px solid #dfd9cb; border-radius: 9px; background: rgba(255,255,255,.88); padding: 12px 14px; margin: 0 0 11px; box-shadow: 0 4px 14px rgba(31,41,51,.06); }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.formula { font-family: "Cambria Math", "Times New Roman", serif; font-size: 12pt; background: #f3f7f1; border-left: 3px solid #1f7a68; padding: 7px 10px; margin: 7px 0; color: #173d35; }
.def { color: #12594d; font-weight: 700; }
.note, .tip, .warn { border-radius: 8px; padding: 9px 11px; margin: 8px 0; }
.note { background: #eef6f0; border: 1px solid #cde4d3; }
.tip { background: #fff7e8; border: 1px solid #ecd6ad; }
.warn { background: #fbebed; border: 1px solid #eec4c6; }
.example { border: 1px solid #d8e4dc; border-radius: 8px; padding: 9px 11px; margin: 8px 0; background: #f8fbf8; }
.example-q { color: #334155; }
.example-a { color: #17603a; margin-top: 4px; }
.example-note { margin-top: 5px; color: #40505c; }
.tag { display: inline-block; padding: 1px 6px; border-radius: 4px; background: #1f7a68; color: #fff; font-size: 8pt; font-weight: 700; margin-right: 6px; }
.figure { margin: 10px 0 12px; page-break-inside: avoid; }
.figure svg { width: 100%; height: auto; display: block; }
.avoid { page-break-inside: avoid; }
table { width: 100%; border-collapse: collapse; margin: 8px 0 12px; font-size: 9.5pt; }
th, td { border: 1px solid #d9e0d8; padding: 5px 7px; text-align: left; vertical-align: top; }
th { background: #eaf4ed; color: #12594d; }
td { background: rgba(255,255,255,.9); }
.center { text-align: center; }
.answer { color: #17603a; font-weight: 700; }
hr { border: 0; border-top: 1px solid #dfd9cb; margin: 12px 0; }
.footer-note { border-top: 1px solid #dfd9cb; padding-top: 8px; margin-top: 14px; font-size: 8.5pt; color: #697386; }
.no-break { page-break-inside: avoid; }
.kicker { font-size: 9pt; letter-spacing: .08em; color: #1f7a68; font-weight: 800; text-transform: uppercase; margin-bottom: 4px; }
'''


def card(title, body):
    return '<div class="card avoid"><h3>' + title + '</h3>' + body + '</div>'


def formula(text):
    return '<div class="formula">' + text + '</div>'


def note(text, kind='note'):
    return '<div class="' + kind + '">' + text + '</div>'


parts = []
parts.append('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>医学统计学入门讲义</title><meta name="author" content="题库整理"><style>' + CSS + '</style></head><body>')

# Cover
parts.append('''<section class="cover section">
  <div class="kicker">MEDICAL STATISTICS · BEGINNER GUIDE</div>
  <h1>医学统计学入门讲义</h1>
  <p class="lead">从题库考点到公式、图示与例题：把“标准差、标准误、参考值范围、置信区间、检验”一次讲清楚。</p>
  <p><span class="badge">零基础可读</span><span class="badge">公式 + 图示</span><span class="badge">题库例题</span><span class="badge">含答案与易错点</span></p>
  <div class="grid-2">
    <div class="figure">''' + normal_svg() + '''</div>
    <div class="figure">''' + se_svg() + '''</div>
  </div>
  <div class="card">
    <h3>怎样使用这份讲义</h3>
    <p>每章按“先用一句话理解概念，再看公式和图，最后做题库例题”的顺序编排。建议第一遍只看加粗结论和图，第二遍遮住解析自测。</p>
    <p class="small">资料来源：医学统计学(2) 249 题及其他统计题库。例题保留题干与标准答案；解析按初学者理解方式重写。第 2 题“变异”的答案已按教材定义修正为 B。</p>
    <p class="small">整理日期：2026-12-09。仅用于课程复习，不替代教材或统计软件计算。</p>
  </div>
</section>''')

# TOC
parts.append('''<section class="section">
  <h2>目录与知识地图</h2>
  <div class="toc">
    <div>01 统计工作步骤与基本概念</div>
    <div>02 集中趋势：均数、几何均数、中位数</div>
    <div>03 离散程度与正态分布</div>
    <div>04 抽样误差与标准误</div>
    <div>05 参数估计：置信区间与参考值范围</div>
    <div>06 假设检验与 t 检验</div>
    <div>07 卡方检验与分类资料</div>
    <div>08 相关、回归、率与生存分析</div>
    <div>09 高频易错点与公式速查</div>
    <div>10 自测题、答案与参考资料</div>
  </div>
  <div class="card">
    <h3>先建立一条主线</h3>
    <p><b>资料类型</b>决定用什么描述方法；<b>分布</b>决定用均数还是中位数；<b>研究问题</b>决定用参数估计还是假设检验；<b>设计</b>决定用独立样本、配对样本还是方差分析。</p>
    <p>最常见混淆是：<b>标准差描述“数据有多散”，标准误描述“均数有多不稳”</b>。参考值范围看个体，置信区间看总体均数。</p>
  </div>
  <div class="figure">''' + flow_svg() + '''</div>
</section>''')

# Section 1
parts.append('<section class="section"><h2>01 统计工作步骤与基本概念</h2>')
parts.append(card('统计工作的四步', '<p>完整流程是：<b>研究设计 → 搜集资料 → 整理资料 → 分析资料</b>。研究设计决定观察对象、样本量、指标和分析方法；整理资料包括审核、分组、编码和制表；最后才进入描述与推断。</p>' + ex(1, 'C 完整包含设计、搜集、整理、分析，顺序也正确。')))
parts.append(card('总体、样本、参数、统计量', '<p><b>总体</b>是研究对象的全部，<b>样本</b>是其中被实际观察到的一部分。总体均数 μ、总体标准差 σ 是参数；样本均数 x̄、样本标准差 s 是统计量。统计推断的目标就是用样本统计量估计总体参数。</p><p><b>定量变量</b>有数值大小和计量意义，如身高、体重、血压；<b>定性变量</b>是类别，如血型、性别、是否患病。连续量常用均数和标准差，分类量常用率、构成比和卡方检验。</p>'))
parts.append(card('变异与概率', '<p><b>变异</b>是同一总体中个体观察值之间的差异，不是抽样人数的差别，也不是样本统计量之间的差别。没有个体差异就没有抽样误差。</p><p>概率 P 表示随机事件发生的可能性，范围是 <b>0 ≤ P ≤ 1</b>。P=0 表示不可能，P=1 表示必然。</p>' + ex(2, 'B。变异是同总体个体观察值之间的差异。') + ex(3, 'E。概率只能在 0 到 1 之间。')))
parts.append(note('<b>易错提醒：</b>“样本统计量的差别”属于抽样误差；“个体观察值的差异”才是变异。计算、测量、仪器未校正造成的误差不是抽样误差。', 'tip'))
parts.append('</section>')

# Section 2
parts.append('<section class="section"><h2>02 集中趋势：均数、几何均数、中位数</h2>')
parts.append('<div class="figure">' + skew_svg() + '</div>')
parts.append(card('三个常用位置指标', '<p><b>算术均数 x̄</b>适合对称或近正态的定量资料；<b>几何均数</b>适合等比、对数正态或倍比变化资料；<b>中位数 M</b>适合偏态、极端值较多或分布不明的资料。四分位数 P25、P50、P75 则同时描述位置与分布。</p>' + formula('算术均数：x̄ = (x₁ + x₂ + … + xₙ) / n')))
parts.append(card('按资料特点选指标', '<p>儿童体重、成人身高这类近似对称资料，平均水平常用算术均数；偏态资料不宜被大值“拉高”，应优先中位数；等比资料（如抗体滴度）常用几何均数。</p>' + ex(8, 'C。正态分布资料用均数和标准差描述。') + ex(9, 'A。儿童体重平均水平常用算术均数。') + ex(12, 'C。等比资料的集中趋势用几何均数。')))
parts.append(card('位置与离散要一起说', '<p>只报“均数”而不报离散程度，无法判断数据是否稳定。正态资料常写“均数 ± 标准差”；偏态资料常写“中位数 ± 四分位数间距”。频数分布表既要看集中趋势，也要看离散趋势和异常值。</p>' + note('<b>记忆：</b>正态看均差，偏态看中位和四分位；等比看几何均数。', 'note')))
parts.append('</section>')

# Section 3
parts.append('<section class="section"><h2>03 离散程度与正态分布</h2>')
parts.append(card('极差、四分位间距、方差、标准差、变异系数', '<p><b>极差 R</b> = 最大值 − 最小值，简单但易受极端值影响。<b>四分位数间距 IQR</b> = P75 − P25，越大表示中间 50% 数据越分散，适合偏态资料。<b>方差 s²</b> 是离均差平方的平均，<b>标准差 s</b> 是其平方根，单位与原变量相同。<b>变异系数 CV</b> = s / x̄ × 100%，是无单位相对指标，便于比较不同量纲或均数相差很大的资料的变异程度。</p>' + ex(10, 'E。偏态资料变异度宜选四分位数间距。') + ex(11, 'D。比较不同年龄身高的变异程度用变异系数。') + ex(16, 'A。“样本量越大，方差越大”不正确，方差主要由个体差异决定。')))
parts.append('<div class="figure">' + normal_svg() + '</div>')
parts.append(card('正态分布的位置、形状和常用面积', '<p>正态曲线由两个参数决定：<b>μ 决定位置</b>，σ 决定离散形状。标准正态分布的方差为 1。常用面积：μ±1σ 约 68.3%，μ±1.96σ 约 95%，μ±2σ 约 95.4%，μ±2.58σ 约 99%，μ±3σ 约 99.7%。</p>' + ex(19, 'B。表示正态曲线位置的是 μ。') + ex(20, 'B。标准正态分布方差为 1。') + ex(83, 'A。收缩压 95% 参考值范围为 116 ± 1.96 × 5。')))
parts.append(note('<b>参考值范围 vs 置信区间：</b>参考值范围描述“正常个体通常落在哪”，用标准差 s；置信区间描述“总体均数可能在哪”，用标准误 s/√n。两者不能混用。', 'tip'))
parts.append('</section>')

# Section 4
parts.append('<section class="section"><h2>04 抽样误差与标准误</h2>')
parts.append('<div class="figure">' + se_svg() + '</div>')
parts.append(card('抽样误差从哪里来', '<p>总体中个体存在变异，而研究只抽取部分个体，因此样本统计量会围绕总体参数随机波动。抽样误差就是这种随机误差，常用<b>标准误</b>衡量。它不是计算错误、测量误差或仪器未校正。</p>' + ex(6, 'C。抽样误差由抽样过程和个体变异造成。')))
parts.append(card('均数的标准误', '<p>均数标准误为 <b>SE = s / √n</b>。样本量越大，样本均数越稳定，SE 越小；样本量变为 4 倍，SE 约减半。标准差 s 描述个体差异，SE 描述均数估计的不确定性。</p>' + ex(167, 'B。样本量增大，样本均数的标准差（标准误）减小。')))
parts.append(note('<b>一句话区分：</b>“标准差看个体散，标准误看均数稳。”算置信区间用标准误，算正常参考值范围用标准差。', 'tip'))
parts.append('</section>')

# Section 5
parts.append('<section class="section"><h2>05 参数估计：置信区间与参考值范围</h2>')
parts.append(card('总体均数的 95% 置信区间', '<p>总体标准差未知时，用 t 分布：<b>x̄ ± t₀.₀₅/₂,ν × s/√n</b>，其中 ν = n − 1。双侧 95% 区间取 α/2 界值；99% 双侧取 0.01/2。总体标准差已知或大样本近似时，可用正态界值代替 t 界值。</p>' + ex(102, 'A。153 ± t₀.₀₅/₂,ν × (12/√40)，ν=39。')))
parts.append(card('两个“95%”不能混', '<table><tr><th>项目</th><th>95% 参考值范围</th><th>95% 置信区间</th></tr><tr><td>关注对象</td><td>正常个体的取值</td><td>总体均数的位置</td></tr><tr><td>公式</td><td>x̄ ± 1.96 × s</td><td>x̄ ± t₀.₀₅/₂,ν × s/√n</td></tr><tr><td>用 s 还是 SE</td><td>标准差 s</td><td>标准误 s/√n</td></tr><tr><td>意义</td><td>约 95% 正常个体落在这里</td><td>估计总体均数的不确定性</td></tr></table>' + note('看到“参考值范围”先想个体，看到“置信区间”先想总体均数；不要因为都有 95% 就共用公式。', 'tip')))
parts.append(note('<b>读题技巧：</b>“95% 置信区间”要同时看界值（双侧 t₀.₀₅/₂）和标准误 s/√n；“95% 参考值范围”直接用 1.96 × 标准差，不除以 √n。', 'note'))
parts.append('</section>')

# Section 6
parts.append('<section class="section"><h2>06 假设检验与 t 检验</h2>')
parts.append(card('假设检验的基本语言', '<p><b>H₀</b> 是待检验的原假设，<b>H₁</b> 是备择假设。检验水准 α 是允许犯第一类错误的概率，常取 0.05。P&lt;α 时在预设 H₀ 下拒绝 H₀；P≥α 时不能拒绝 H₀，表述为“证据不足，不能拒绝”，不要说成证明 H₀ 绝对正确。</p><p>第一类错误是“把真的 H₀ 错拒”，概率为 α；第二类错误是“把假的 H₀ 错留”，概率为 β。增大样本量通常可同时降低两类错误。</p>' + ex(211, 'A。按 H₀“两个总体均数相同”，P<0.05 时拒绝 H₀，认为两总体均数不同。')))
parts.append(card('单样本、配对与多组比较', '<p><b>单样本 t</b>：t = (x̄ − μ₀) / (s/√n)，ν = n − 1。<b>配对 t</b>：先求每对差值 d，再对 d 做单样本 t；用药前减后或后减前只改变 t 的符号，不改变结论。<b>三组及以上</b> 常用方差分析，H₀ 是“各组总体均数相等”，不是样本均数相等或方差相等。</p>' + ex(39, 'D。配对差值方向互换，t 值符号相反，结论相同。') + ex(243, 'B。三组比较的 H₀ 为三组总体均数相等。')))
parts.append(card('常见误用', '<ul><li>把“不能拒绝 H₀”写成“证明两总体相同”。</li><li>把样本均数相等写成 H₀，应写总体均数。</li><li>把配对资料当独立样本，忽略个体内部相关。</li><li>把方差分析 H₀ 写成三组方差相等；方差齐性是条件之一，不是均数假设本身。</li></ul>'))
parts.append('</section>')

# Section 7
parts.append('<section class="section"><h2>07 卡方检验与分类资料</h2>')
parts.append(card('四格表与 χ² 统计量', '<p>卡方检验比较<b>观察频数 O</b>与独立假设下的<b>期望频数 E</b>。四格表可写为 a、b、c、d，N=a+b+c+d。独立时 E = 行合计 × 列合计 / N；χ² = Σ(O−E)²/E，四格表 df=1。χ² 检验为右尾检验，χ² 越大，越偏离独立假设。</p><table class="center"><tr><th></th><th>结局阳性</th><th>结局阴性</th><th>合计</th></tr><tr><td>方法 A</td><td>a</td><td>b</td><td>a+b</td></tr><tr><td>方法 B</td><td>c</td><td>d</td><td>c+d</td></tr><tr><td>合计</td><td>a+c</td><td>b+d</td><td>N</td></tr></table><p class="small">四格表也可用公式 χ² = N(ad−bc)² / [(a+b)(a+c)(b+d)(c+d)]。期望频数过小（尤其 &lt;5）时，应考虑校正或 Fisher 精确检验，不要机械套用 Pearson χ²。</p>'))
parts.append(card('率、构成比、相对比', '<p><b>率</b>描述某现象发生的频率，如发病率、死亡率、患病率；<b>构成比</b>描述内部各部分占总体的比例，各部分合计为 100%；<b>相对比</b>是两个指标之比，例如男性鼻咽癌发病率是女性的 10 倍属于相对比。构成比易获得、易计算，是误把它当率分析的常见原因。</p>' + ex(26, 'E。构成比原始资料较率容易得到，是误把构成比当率分析的常见原因。') + ex(30, 'A。男性发病率是女性的 10 倍，属于相对比。')))
parts.append(card('患病率、发病率与预后', '<p>延长患者生命但不能治愈时，患病人群积累，<b>患病率增加</b>；发病率反映新发生速度，不必然增加。计算患病率时要看某一时点或期间的现患人数，不要把新发病例和现患病例混用。</p>' + ex(94, 'A。延长生命而不治愈会增加该病患病率。')))
parts.append('</section>')

# Section 8
parts.append('<section class="section"><h2>08 相关、回归与生存分析</h2>')
parts.append(card('相关与回归怎么选', '<p><b>Pearson 相关</b>适合两连续变量且近似双变量正态的线性关系；<b>Spearman 等级相关</b>适合等级资料、偏态资料或非线性但单调关系。直线回归可写为 ŷ = a + bx：b 是斜率，a 是截距；决定系数 R² 表示回归模型解释变异的比例，不等于“相关一定为因果”。</p>' + note('先看变量类型和分布，再谈相关；相关不等于因果，等级资料优先 Spearman。', 'note')))
parts.append(card('删失数据与生存曲线', '<p>生存分析观察“到结局发生的时间”。<b>死于本病</b>是结局事件，不属于删失；失访、死于其他原因、观察期结束仍存活、改用其他治疗、退出研究等可形成删失。Kaplan–Meier 曲线按时间下降，删失只影响可观察信息，不应简单当成死亡。</p>' + ex(138, 'A。死于胃癌属于结局事件，不是删失。')))
parts.append('<div class="figure">' + survival_svg() + '</div>')
parts.append(card('队列、病例对照与横断面', '<p><b>队列研究</b>按暴露与非暴露随访，能计算发病率与相对危险度；<b>病例对照研究</b>按患病与未患病分组，常估计比值比 OR；<b>横断面研究</b>看某时点现况，主要描述患病率。设计与可估计指标要对应，不能用横断面数据直接推因果。</p>'))
parts.append('</section>')

# Section 9
parts.append('<section class="section"><h2>09 高频易错点与公式速查</h2>')
parts.append('<table><tr><th>知识点</th><th>公式或结论</th><th>最容易错在哪里</th></tr>'
    '<tr><td>统计工作步骤</td><td>设计 → 搜集 → 整理 → 分析</td><td>漏掉研究设计或整理资料</td></tr>'
    '<tr><td>变异</td><td>同总体个体观察值差异</td><td>误写成抽样人数差别</td></tr>'
    '<tr><td>算术均数</td><td>x̄ = Σx / n</td><td>正态资料误用中位数</td></tr>'
    '<tr><td>几何均数</td><td>等比/对数正态资料</td><td>与算术均数混用</td></tr>'
    '<tr><td>标准差 s</td><td>个体差异大小</td><td>与标准误混淆</td></tr>'
    '<tr><td>变异系数 CV</td><td>s / x̄ × 100%</td><td>比较变异程度时误用标准差</td></tr>'
    '<tr><td>四分位间距 IQR</td><td>P75 − P25</td><td>偏态资料误用标准差描述变异</td></tr>'
    '<tr><td>标准误 SE</td><td>s / √n</td><td>把标准差当标准误</td></tr>'
    '<tr><td>95% 参考值范围</td><td>x̄ ± 1.96s</td><td>误除以 √n</td></tr>'
    '<tr><td>95% 置信区间</td><td>x̄ ± t₀.₀₅/₂,ν × s/√n</td><td>用错界值、忘除 √n</td></tr>'
    '<tr><td>单样本 t</td><td>(x̄ − μ₀)/(s/√n)</td><td>ν = n − 1，不是 n</td></tr>'
    '<tr><td>配对 t</td><td>先算每对差值 d</td><td>方向互换只改符号，不改结论</td></tr>'
    '<tr><td>方差分析 H₀</td><td>各组总体均数相等</td><td>误写成样本均数或方差相等</td></tr>'
    '<tr><td>卡方 df</td><td>(行−1)(列−1)，四格表为 1</td><td>期望频数太小仍硬套 χ²</td></tr>'
    '<tr><td>患病率</td><td>现患人数/观察人数</td><td>与发病率混淆</td></tr>'
    '<tr><td>删失</td><td>失访、其他死因、到期存活、退出</td><td>把死于本病当删失</td></tr></table>')
parts.append(note('<b>最简记忆链：</b>正态看均差，偏态看中位；参考值看个体（s），置信区间看均数（s/√n）；独立样本比分组，配对先求差；分类频数用 χ²，期望太小要校正；死于本病不是删失。', 'tip'))
parts.append('</section>')

# Self test
parts.append('<section class="section"><h2>10 自测题与答案</h2><p>先遮住下方答案，按公式或概念作答。题目均来自统计题库。</p>')
parts.append(card('自测 1–4', '<p><b>1.</b> 统计工作的正确步骤是？<br><b>2.</b> “变异”的准确定义是？<br><b>3.</b> 正态分布中，95% 个体参考值范围怎样写？<br><b>4.</b> 样本量增大时，均数的标准误会怎样？</p><p class="answer">1. 研究设计、搜集资料、整理资料、分析资料。 2. 同一总体个体观察值之间的差异。 3. 均数 ± 1.96 × 标准差。 4. 减小。</p>'))
parts.append(card('自测 5–8', '<p><b>5.</b> 总体标准差未知时，均数 95% 置信区间用什么公式？<br><b>6.</b> 配对 t 检验中，把“用药前−用药后”改成“用药后−用药前”，结论会变吗？<br><b>7.</b> 三组均数比较的 H₀ 应写什么？<br><b>8.</b> 死于胃癌算删失吗？</p><p class="answer">5. x̄ ± t₀.₀₅/₂,ν × s/√n。 6. t 值符号相反，结论相同。 7. 三组总体均数相等。 8. 不算，死于本病是结局事件。</p>'))
parts.append(card('考前 30 秒复盘', '<p>① 步骤有没有“设计”？② 变异是不是同总体个体差异？③ 正态是否用均数和标准差？④ 参考值用 s，置信区间用 s/√n？⑤ 配对先求差值？⑥ 多组 H₀ 写总体均数？⑦ χ² 的期望频数是否足够？⑧ 死于本病是结局而非删失。</p>'))
parts.append('</section>')

# References
parts.append('<section class="section"><h2>参考资料与说明</h2>')
parts.append(card('在线参考资料', '<p>1. NIST/SEMATECH e-Handbook：Confidence Limits for the Mean（均数置信区间公式与示例）<br><span class="tiny">https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm</span></p><p>2. BMJ, Statistics Square One：Statements of probability and confidence intervals（参考值范围）<br><span class="tiny">https://www.bmj.com/about-bmj/resources-readers/publications/statistics-square-one/4-statements-probability-and-confiden</span></p><p>3. Penn State STAT 200：Chi-Square Test of Independence（独立性检验、期望频数与自由度）<br><span class="tiny">https://online.stat.psu.edu/stat200/book/export/html/230</span></p><p>4. OpenStax Introductory Statistics 2e：Test of Independence（χ² 检验与期望频数）<br><span class="tiny">https://openstax.org/books/introductory-statistics-2e/pages/11-3-test-of-independence</span></p><p>5. MedCalc Manual：Reference Interval（参考区间定义与正态近似）<br><span class="tiny">https://www.medcalc.org/en/manual/referenceinterval.php</span></p>'))
parts.append(card('数据与使用说明', '<p>本讲义依据本地医学统计学题库整理，例题来自医学统计学(2)及其余统计题库。正确答案以题库现有答案为准；第 2 题已按教材定义修正为 B。公式用于考试复习，实际研究请结合资料分布、样本量与研究设计，并使用统计软件复核。</p><p class="small">本文件为自包含 HTML 打印版，图示为矢量示意，不代表真实数据分布。参考资料链接用于延伸阅读。</p>'))
parts.append('</section>')

parts.append('</body></html>')
(BASE / 'medical-statistics-guide.html').write_text(''.join(parts), encoding='utf-8')
print('wrote medical-statistics-guide.html')
