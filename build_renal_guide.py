import json
import re
from html import escape
from pathlib import Path

BASE = Path(__file__).resolve().parent
raw = (BASE / 'data.js').read_text(encoding='utf-8')
banks = json.loads(raw[raw.find('=') + 1:raw.rfind(';')].strip())
bank = next(b for b in banks if b['id'] == 'pathophysiology')
questions = {q['number']: q for q in bank['questions'] if q.get('chapter') == 10}


def q(n):
    return questions[n]


def ex(n, note):
    item = q(n)
    answer = '、'.join(item['answerKeys'])
    answer_text = '；'.join(item.get('answerText') or [])
    return (
        '<div class="example avoid"><div class="example-q"><span class="tag">题库第'
        + str(n) + '题</span> ' + escape(item['question']) + '</div>'
        '<div class="example-a">正确答案：<b>' + escape(answer) + '</b>'
        + (' · ' + escape(answer_text) if answer_text else '') + '</div>'
        '<div class="example-note">' + note + '</div></div>'
    )


def causes_svg():
    return '''<svg viewBox="0 0 680 250" role="img" aria-label="肾衰竭的肾前性、肾性和肾后性分类">
      <rect x="10" y="10" width="660" height="226" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <g font-size="13">
        <rect x="32" y="74" width="154" height="92" rx="10" fill="#e7f1f4" stroke="#6f9fb2"/>
        <text x="109" y="98" text-anchor="middle" font-weight="700" fill="#315d70">肾前性</text>
        <text x="109" y="120" text-anchor="middle" fill="#315d70">有效循环血量↓</text>
        <text x="109" y="140" text-anchor="middle" fill="#315d70">肾灌注↓ / 休克</text>
        <rect x="263" y="74" width="154" height="92" rx="10" fill="#e3f3e9" stroke="#5b9a75"/>
        <text x="340" y="98" text-anchor="middle" font-weight="700" fill="#17603a">肾性</text>
        <text x="340" y="120" text-anchor="middle" fill="#17603a">肾小球 / 肾小管</text>
        <text x="340" y="140" text-anchor="middle" fill="#17603a">间质 / 肾血管</text>
        <rect x="494" y="74" width="154" height="92" rx="10" fill="#fff1e6" stroke="#c98b5a"/>
        <text x="571" y="98" text-anchor="middle" font-weight="700" fill="#8a451f">肾后性</text>
        <text x="571" y="120" text-anchor="middle" fill="#8a451f">尿路梗阻</text>
        <text x="571" y="140" text-anchor="middle" fill="#8a451f">结石 / 前列腺 / 肿瘤</text>
        <path d="M186 120 H255 M417 120 H486" stroke="#1f7a68" stroke-width="2.2" marker-end="url(#arr)"/>
        <text x="340" y="42" text-anchor="middle" font-size="15" font-weight="700" fill="#12594d">肾衰竭按病因分为三类，最终共同通路是 GFR 降低</text>
        <text x="340" y="202" text-anchor="middle" font-size="13" fill="#697386">肾前性：灌注不足，早期肾小管完整；肾性：实质损伤，ATN 最常见；肾后性：梗阻，解除越早恢复越好</text>
      </g>
      <defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#1f7a68"/></marker></defs>
    </svg>'''


def gfr_svg():
    return '''<svg viewBox="0 0 680 260" role="img" aria-label="GFR 的决定因素">
      <rect x="10" y="10" width="660" height="236" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <g font-size="13">
        <circle cx="336" cy="104" r="58" fill="#e3f3e9" stroke="#1f7a68" stroke-width="2"/>
        <circle cx="336" cy="104" r="25" fill="#b9dbc7" stroke="#1f7a68"/>
        <path d="M200 104 H272" stroke="#315d70" stroke-width="3" marker-end="url(#arr2)"/>
        <path d="M400 104 H468" stroke="#1f7a68" stroke-width="3" marker-end="url(#arr2)"/>
        <text x="202" y="92" fill="#315d70">入球小动脉</text>
        <text x="405" y="92" fill="#1f7a68">出球小动脉</text>
        <text x="336" y="108" text-anchor="middle" font-weight="700" fill="#12594d">肾小球</text>
        <text x="336" y="48" text-anchor="middle" font-size="15" font-weight="700" fill="#12594d">GFR = Kf × (PGC − PBC − πGC)</text>
        <text x="147" y="175" fill="#315d70">PGC：肾小球毛细血管压</text>
        <text x="147" y="195" fill="#315d70">PBC：鲍曼囊内压</text>
        <text x="147" y="215" fill="#315d70">πGC：血浆胶体渗透压</text>
        <text x="448" y="175" fill="#8a451f">Kf↓（系膜收缩、内皮损伤）</text>
        <text x="448" y="195" fill="#8a451f">PGC↓（肾血流/灌注压↓）</text>
        <text x="448" y="215" fill="#8a451f">PBC↑（尿路梗阻、管型阻塞）</text>
      </g>
      <defs><marker id="arr2" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#1f7a68"/></marker></defs>
    </svg>'''


def phases_svg():
    return '''<svg viewBox="0 0 680 260" role="img" aria-label="急性肾衰竭少尿期、多尿期和恢复期">
      <rect x="10" y="10" width="660" height="236" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <path d="M60 200 H630" stroke="#697386" stroke-width="1.2"/>
      <path d="M60 200 V40" stroke="#697386" stroke-width="1.2"/>
      <path d="M60 90 C115 90 128 200 185 200 C238 200 248 200 300 198 C360 196 370 120 420 108 C480 94 500 88 540 88 C580 88 600 90 630 90" fill="none" stroke="#bf5b2c" stroke-width="3"/>
      <path d="M60 80 C120 80 150 80 190 80 C230 80 250 168 310 170 C380 173 400 118 450 105 C500 92 540 88 630 86" fill="none" stroke="#1f7a68" stroke-width="2.4" stroke-dasharray="6 4"/>
      <text x="72" y="62" font-size="13" fill="#1f7a68">GFR</text>
      <text x="72" y="82" font-size="13" fill="#bf5b2c">尿量</text>
      <text x="150" y="228" text-anchor="middle" font-size="13" fill="#697386">起始期</text>
      <text x="330" y="228" text-anchor="middle" font-size="13" fill="#697386">少尿期（最危险）</text>
      <text x="520" y="228" text-anchor="middle" font-size="13" fill="#697386">多尿期 / 恢复期</text>
      <text x="330" y="34" text-anchor="middle" font-size="15" font-weight="700" fill="#12594d">少尿期 GFR 最低，多尿期并不意味着肾功能已完全恢复</text>
    </svg>'''


def ckd_svg():
    return '''<svg viewBox="0 0 680 300" role="img" aria-label="慢性肾衰竭的主要并发症">
      <rect x="10" y="10" width="660" height="276" rx="12" fill="#f7faf8" stroke="#dfd9cb"/>
      <circle cx="340" cy="145" r="64" fill="#ddefe8" stroke="#1f7a68" stroke-width="2"/>
      <text x="340" y="138" text-anchor="middle" font-size="15" font-weight="700" fill="#12594d">慢性肾衰竭</text>
      <text x="340" y="160" text-anchor="middle" font-size="12" fill="#315d70">健存肾单位进行性减少</text>
      <g font-size="12" fill="#1f2933">
        <rect x="36" y="36" width="178" height="58" rx="8" fill="#ffffff" stroke="#cde4d3"/>
        <text x="125" y="58" text-anchor="middle" font-weight="700" fill="#17603a">EPO↓ → 肾性贫血</text>
        <text x="125" y="78" text-anchor="middle" fill="#40505c">正细胞正色素性贫血</text>
        <rect x="466" y="36" width="178" height="58" rx="8" fill="#ffffff" stroke="#cde4d3"/>
        <text x="555" y="58" text-anchor="middle" font-weight="700" fill="#17603a">水钠潴留/RAAS → 高血压</text>
        <text x="555" y="78" text-anchor="middle" fill="#40505c">水肿、血容量增加</text>
        <rect x="36" y="206" width="178" height="58" rx="8" fill="#ffffff" stroke="#e6d4bd"/>
        <text x="125" y="228" text-anchor="middle" font-weight="700" fill="#8a451f">磷排泄↓ → 高磷低钙</text>
        <text x="125" y="248" text-anchor="middle" fill="#40505c">PTH↑ → 肾性骨营养不良</text>
        <rect x="466" y="206" width="178" height="58" rx="8" fill="#ffffff" stroke="#e6d4bd"/>
        <text x="555" y="228" text-anchor="middle" font-weight="700" fill="#8a451f">H⁺排泄↓ → AG↑酸中毒</text>
        <text x="555" y="248" text-anchor="middle" fill="#40505c">高钾、快速纠酸可手足搐搦</text>
        <path d="M214 94 L270 118 M466 94 L410 118 M214 206 L270 172 M466 206 L410 172" stroke="#1f7a68" stroke-width="2"/>
        <text x="340" y="266" text-anchor="middle" fill="#697386">尿毒症毒素蓄积：胃肠道症状常最早、最突出；晚期可累及神经、心包和凝血</text>
      </g>
    </svg>'''


CSS = r'''
@page { size: A4; margin: 13mm 12mm 14mm; }
* { box-sizing: border-box; }
html { font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", sans-serif; color: #1f2933; }
body { margin: 0; font-size: 10.8pt; line-height: 1.62; background: #fbfaf6; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1, h2, h3, h4, p { margin-top: 0; }
h1 { font-size: 26pt; line-height: 1.15; letter-spacing: .02em; margin-bottom: 8px; color: #12594d; }
h2 { font-size: 16pt; margin: 0 0 10px; padding-bottom: 7px; border-bottom: 2px solid #1f7a68; color: #12594d; }
h3 { font-size: 12.5pt; margin: 0 0 6px; color: #12594d; }
p { margin: 0 0 9px; }
.small { font-size: 9pt; color: #697386; }
.tiny { font-size: 8pt; color: #697386; }
.cover { padding-top: 12mm; }
.cover h1 { font-size: 29pt; }
.cover .lead { font-size: 13pt; color: #40505c; margin-bottom: 18px; }
.badge { display: inline-block; padding: 4px 10px; border-radius: 999px; background: #ddefe8; color: #12594d; font-size: 9pt; font-weight: 700; margin: 0 5px 6px 0; }
.cover, .toc-page { page-break-after: always; }
.refs { page-break-before: always; }
.section + .section { padding-top: 4mm; }
.section:last-child { page-break-after: auto; }
h2, h3 { page-break-after: avoid; }
.toc { display: grid; grid-template-columns: 1fr 1fr; gap: 7px 18px; margin: 12px 0 18px; }
.toc div { padding: 6px 10px; border-left: 3px solid #1f7a68; background: #f3f7f1; }
.card { border: 1px solid #dfd9cb; border-radius: 9px; background: rgba(255,255,255,.88); padding: 10px 13px; margin: 0 0 9px; box-shadow: 0 4px 14px rgba(31,41,51,.06); }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.formula { font-family: "Cambria Math", "Times New Roman", serif; font-size: 11.2pt; background: #f3f7f1; border-left: 3px solid #1f7a68; padding: 7px 10px; margin: 7px 0; color: #173d35; }
.def { color: #12594d; font-weight: 700; }
.note, .tip, .warn { border-radius: 8px; padding: 9px 11px; margin: 8px 0; }
.note { background: #eef6f0; border: 1px solid #cde4d3; }
.tip { background: #fff7e8; border: 1px solid #ecd6ad; }
.warn { background: #fbebed; border: 1px solid #eec4c6; }
.example { border: 1px solid #d8e4dc; border-radius: 8px; padding: 8px 10px; margin: 7px 0; background: #f8fbf8; page-break-inside: avoid; }
.example-q { color: #334155; }
.example-a { color: #17603a; margin-top: 4px; }
.example-note { margin-top: 5px; color: #40505c; }
.tag { display: inline-block; padding: 1px 6px; border-radius: 4px; background: #1f7a68; color: #fff; font-size: 8pt; font-weight: 700; margin-right: 6px; }
.figure { margin: 8px 0 10px; page-break-inside: avoid; }
.figure svg { width: 100%; height: auto; display: block; }
.avoid { page-break-inside: avoid; }
.card { page-break-inside: auto; }
table { width: 100%; border-collapse: collapse; margin: 8px 0 12px; font-size: 9.5pt; }
th, td { border: 1px solid #d9e0d8; padding: 5px 7px; text-align: left; vertical-align: top; }
tr { page-break-inside: avoid; }
th { background: #eaf4ed; color: #12594d; }
td { background: rgba(255,255,255,.9); }
.center { text-align: center; }
.answer { color: #17603a; font-weight: 700; }
.kicker { font-size: 9pt; letter-spacing: .08em; color: #1f7a68; font-weight: 800; text-transform: uppercase; margin-bottom: 4px; }
ul, ol { margin: 5px 0 9px 20px; padding: 0; }
li { margin-bottom: 3px; }
.footer-note { border-top: 1px solid #dfd9cb; padding-top: 8px; margin-top: 12px; font-size: 8.5pt; color: #697386; }
'''


def card(title, body):
    return '<div class="card"><h3>' + title + '</h3>' + body + '</div>'


def formula(text):
    return '<div class="formula">' + text + '</div>'


def note(text, kind='note'):
    return '<div class="' + kind + '">' + text + '</div>'


parts = []
parts.append('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>病理生理学·肾衰竭入门讲义</title><meta name="author" content="题库整理"><style>' + CSS + '</style></head><body>')

parts.append('''<section class="cover section">
  <div class="kicker">PATHOPHYSIOLOGY · RENAL FAILURE</div>
  <h1>肾衰竭入门讲义</h1>
  <p class="lead">从肾前、肾性、肾后分类到 GFR、少尿期与慢性肾衰并发症：把 80 道肾衰竭题目的核心考点串成一条线。</p>
  <p><span class="badge">零基础可读</span><span class="badge">机制图 + 表格</span><span class="badge">题库例题</span><span class="badge">答案与易错点</span></p>
  <div class="figure">''' + causes_svg() + '''</div>
  <div class="figure">''' + gfr_svg() + '''</div>
  <div class="card"><h3>怎样使用这份讲义</h3><p>先看第一张分类图和 GFR 公式，再按“急性肾衰竭 → 慢性肾衰竭 → 并发症 → 透析”的顺序阅读。每节中的题库例题都保留原题号与标准答案。</p><p class="small">资料来源：本地病理生理学题库肾衰竭章节 80 题；KDIGO、Merck Manual、NIDDK 等公开资料。整理日期：2026-12-09。仅用于课程复习。</p></div>
</section>''')

parts.append('''<section class="section toc-page"><h2>目录与知识地图</h2><div class="toc">
<div>01 肾脏功能与 GFR</div><div>02 急性肾衰竭的定义与分类</div>
<div>03 肾前性 vs 肾性 ATN</div><div>04 急性肾小管坏死机制</div>
<div>05 肾后性肾衰竭</div><div>06 少尿期的水、电解质和酸碱</div>
<div>07 多尿期与恢复期</div><div>08 慢性肾衰竭的发生机制</div>
<div>09 慢性肾衰的并发症</div><div>10 尿毒症与透析指征</div>
<div>11 高频表格与记忆链</div><div>12 题库精选与自测</div>
</div>
<div class="card"><h3>一条主线</h3><p><b>GFR 降低</b>是急、慢性肾衰竭的共同中心环节。肾前性先解决“灌注”，肾性要识别“肾小管坏死”，肾后性先解决“梗阻”；慢性肾衰则是健存肾单位进行性减少，随后出现贫血、高血压、骨病、酸中毒和高钾。</p></div>
<div class="figure">''' + ckd_svg() + '''</div>
</section>''')

parts.append('<section class="section"><h2>01 肾脏功能与 GFR</h2>')
parts.append(card('肾脏的三项工作', '<p>肾脏通过<b>滤过</b>排出代谢废物和多余水电解质，通过<b>重吸收与分泌</b>调节酸碱、钠钾和体液容量，还承担<b>内分泌</b>功能：产生促红细胞生成素 EPO、激活维生素 D、参与肾素-血管紧张素系统。肾衰竭时排泄与内分泌同时受损，所以不只是“尿少”。</p>'))
parts.append(card('GFR 是肾功能的核心指标', '<p>肾小球滤过率 GFR 取决于滤过系数 Kf 和有效滤过压。有效滤过压 = 肾小球毛细血管压 PGC − 鲍曼囊内压 PBC − 血浆胶体渗透压 πGC。</p>' + formula('GFR = Kf × (PGC − PBC − πGC)') + '<p>肾血流减少、入球小动脉收缩、Kf 下降或尿路梗阻使 PBC 升高，都会降低 GFR。GFR 下降是急性与慢性肾衰竭的中心环节。血肌酐升高是 GFR 下降的结果，但肌酐受肌肉量影响，不能只看一次值。</p>' + ex(68, 'C。急性肾衰竭发病的中心环节是 GFR 降低。') + ex(47, 'E。肾前性急性肾衰竭的主要机制是 GFR 显著降低。')))
parts.append(card('肾血流与滤过压', '<p>休克早期，交感神经兴奋使入球小动脉收缩，肾血流量和肾小球毛细血管压下降；同时肾素-血管紧张素-醛固酮系统激活、ADH 增多，水钠重吸收增强，尿量减少。此时肾小管结构尚完整，属于功能性、可逆的肾前性肾衰竭。</p>' + ex(4, 'D。车祸休克少尿的核心是 GFR 降低。') + ex(11, 'D。失血性休克早期肾血流量减少，GFR 降低。')))
parts.append(note('<b>记住：</b>GFR 不是“尿量”的同义词。非少尿型肾衰竭也可有 GFR 明显下降；多尿期尿量增加也不代表 GFR 已完全恢复。', 'tip'))
parts.append('</section>')

parts.append('<section class="section"><h2>02 急性肾衰竭的定义与分类</h2>')
parts.append(card('AKI 的现代定义', '<p>急性肾损伤（AKI）是短时间内肾功能或结构异常。KDIGO 常用三条标准：48 小时内血肌酐升高 ≥0.3 mg/dL（≥26.5 μmol/L）；7 天内血肌酐升至基线 ≥1.5 倍；尿量 <0.5 mL/kg/h 持续 6 小时。符合任一条即可考虑 AKI。</p>' + note('病理生理学题目中常把急性肾衰竭分为<b>肾前性、肾性、肾后性</b>；现代临床多称 AKI。分类的目的不是背名词，而是决定先补液、查肾实质还是解除梗阻。', 'note')))
parts.append(card('三类病因', '<table><tr><th>类型</th><th>核心机制</th><th>典型原因</th><th>早期特点</th></tr><tr><td>肾前性</td><td>肾灌注不足，GFR↓</td><td>休克、失血、脱水、心衰</td><td>肾小管完整，尿浓缩，补液可逆</td></tr><tr><td>肾性</td><td>肾实质损伤</td><td>急性肾小管坏死、肾小球肾炎、间质性肾炎</td><td>ATN 最常见，尿浓缩功能受损</td></tr><tr><td>肾后性</td><td>尿路梗阻，PBC↑</td><td>前列腺肥大、结石、肿瘤、双侧输尿管梗阻</td><td>解除梗阻后可能迅速恢复</td></tr></table>'))
parts.append(card('分类判断的题眼', '<p>看到“休克、失血、脱水、有效循环血量减少”先想肾前性；看到“重金属、氨基糖苷类、造影剂、百草枯、肌红蛋白、挤压伤”先想肾性 ATN；看到“前列腺肥大、双侧结石、盆腔肿瘤、突发无尿”先想肾后性。</p>' + ex(3, 'D。挤压综合征属于肾性，不是肾后性。') + ex(23, 'D。各型休克早期是肾前性急性肾衰竭的常见原因。') + ex(33, 'E。前列腺肥大导致梗阻，属于肾后性急性肾衰竭。') + ex(56, 'E。尿路梗阻属于肾后性，不是肾性病因。')))
parts.append('</section>')

parts.append('<section class="section"><h2>03 肾前性 vs 肾性 ATN</h2>')
parts.append(card('为什么尿液指标能帮助鉴别', '<p>肾前性时肾小管结构完整，低灌注促使肾素-血管紧张素-醛固酮和 ADH 激活，肾小管加强水和钠重吸收，因此尿量少、尿比重高、尿钠低、FENa 低。ATN 时肾小管上皮坏死，浓缩和重吸收能力下降，尿比重低、尿钠高、FENa 高，并可见棕色颗粒管型。</p>' + ex(1, 'D。功能性急性肾衰竭：尿比重高、尿钠低。') + ex(30, 'A。ATN：尿钠增加、尿比重降低。') + ex(49, 'C。ATN 少尿期不会出现尿钠含量低。')))
parts.append(card('实验室鉴别表', '<table><tr><th>指标</th><th>肾前性</th><th>ATN</th></tr><tr><td>尿比重</td><td>&gt;1.020</td><td>≤1.010</td></tr><tr><td>尿钠</td><td>&lt;20 mmol/L</td><td>&gt;40 mmol/L</td></tr><tr><td>FENa</td><td>&lt;1%</td><td>&gt;2%</td></tr><tr><td>BUN/肌酐</td><td>&gt;20:1</td><td>10–15:1</td></tr><tr><td>尿沉渣</td><td>透明管型或正常</td><td>棕色颗粒管型、上皮细胞管型</td></tr></table><p class="small">注意：利尿剂、慢性肾病、非少尿型 ATN 会使 FENa 判断失真，不能只凭一个指标。</p>' + note('记忆：<b>肾前性“省水省钠”</b>——尿浓、钠低；<b>ATN“漏钠漏水”</b>——尿稀、钠高。', 'tip')))
parts.append(card('功能性可转变为器质性', '<p>肾前性低灌注如果持续不纠正，肾小管缺血缺氧加重，可从功能性肾衰竭进展为急性肾小管坏死。因此早期识别、恢复灌注非常重要。</p>' + ex(61, 'A。功能性肾衰竭转为器质性的关键是肾小管坏死。')))
parts.append('</section>')

parts.append('<section class="section"><h2>04 急性肾小管坏死机制</h2>')
parts.append('<p>急性肾小管坏死（ATN）是肾性急性肾衰竭最常见的类型。病因分<b>肾缺血</b>和<b>肾中毒</b>两大类：缺血见于休克、大出血、严重创伤；肾中毒见于重金属、氨基糖苷类抗生素、造影剂、百草枯、肌红蛋白等。</p>')
parts.append(card('四个关键机制', '<ol><li><b>肾小管阻塞：</b>坏死细胞脱落、管型或肌红蛋白堵塞管腔，PBC 升高，有效滤过压下降。</li><li><b>原尿返漏：</b>肾小管上皮坏死脱落，原尿从破损处返漏到间质，间质水肿又压迫肾单位。</li><li><b>管-球反馈失调：</b>远端小管钠感受异常，入球小动脉收缩，GFR 进一步下降。</li><li><b>Kf 降低：</b>系膜细胞收缩、内皮损伤，滤过面积和通透性下降；血栓素 A2 等因子参与。</li></ol>' + ex(8, 'E。肾小球滤过系数升高不是少尿型急性肾衰竭的发生机制。') + ex(20, 'C。原尿返漏由肾小管上皮细胞坏死脱落造成。') + ex(63, 'C。血栓素 A2 可使系膜细胞收缩，降低 Kf。')))
parts.append(card('常见中毒与挤压伤', '<p>重金属、庆大霉素等氨基糖苷类抗生素、造影剂经肾排泄并在小管浓缩，直接损伤上皮；百草枯通过氧化应激损伤肾小管；横纹肌溶解时肌红蛋白在酸性尿中形成管型，堵塞肾小管并产生直接毒性，常伴脱水、休克，少尿机制以管型阻塞为核心。</p>' + ex(5, 'C。重金属中毒是急性肾小管上皮细胞坏死的肾毒性原因。') + ex(6, 'C。百草枯主要造成肾小管坏死。') + ex(7, 'A。肾性急性肾衰竭最常见的病因是急性肾小管坏死。') + ex(2, 'B。马拉松后酱油色尿提示肌红蛋白管型堵塞肾小管。') + ex(65, 'A。挤压综合征的核心机制是肾小管阻塞。')))
parts.append(note('<b>易错：</b>挤压综合征不是肾后性；它是横纹肌溶解释放肌红蛋白造成的肾性 ATN。肾后性必须有尿路梗阻。', 'tip'))
parts.append('</section>')

parts.append('<section class="section"><h2>05 肾后性肾衰竭</h2>')
parts.append(card('梗阻为什么能把 GFR 拉低', '<p>尿液排出受阻后，肾小管和鲍曼囊内压升高，有效滤过压 = PGC − PBC − πGC 中的 PBC 增大，GFR 下降。梗阻可位于肾盂、输尿管、膀胱或尿道；前列腺肥大、盆腔肿瘤、双侧结石、双侧输尿管结石是常见原因。</p>' + ex(15, 'A。输尿管结石时 PBC 升高，GFR 下降。') + ex(38, 'B。肾结石突发腰痛、少尿，考虑急性肾后性肾衰竭。') + ex(33, 'E。前列腺肥大导致无尿、高钾、氮质血症，属于肾后性。')))
parts.append(card('处理原则', '<p>尽快解除梗阻是关键：导尿、输尿管支架或肾造瘘。梗阻时间越短，肾功能恢复可能性越大；若已造成严重感染、高钾或酸中毒，还需同时处理并发症。单侧梗阻通常对总 GFR 影响较小，双侧梗阻或孤立肾梗阻才会明显少尿。</p>'))
parts.append(note('<b>题眼：</b>“突发无尿”“腰痛+结石”“前列腺肥大”“盆腔肿瘤”都要先排查梗阻，不要只盯着补液。', 'tip'))
parts.append('</section>')

parts.append('<section class="section"><h2>06 少尿期的水、电解质和酸碱</h2>')
parts.append('<div class="figure">' + phases_svg() + '</div>')
parts.append(card('少尿期的定义和核心改变', '<p>少尿期尿量通常 <b>&lt;400 mL/d</b>；无尿常指 &lt;100 mL/d。GFR 显著下降导致含氮废物排出障碍（氮质血症）、酸性产物潴留、钾排出减少。少尿期是急性肾衰竭最危险的阶段。</p>' + ex(10, 'D。高血钠症不是少尿期的典型改变；少尿期常为稀释性低钠血症。') + ex(64, 'C。急性肾衰竭最常见的临床表现是少尿。') + ex(66, 'E。少尿型急性肾衰竭最危险的阶段是少尿期。')))
parts.append(card('水过多与稀释性低钠', '<p>尿量减少而水分摄入未限制，细胞外液被稀释，出现稀释性低钠血症；输入大量葡萄糖溶液会加重水中毒，严重时肺水肿、脑水肿。因此少尿期要严格控制补液量和速度。</p>' + ex(16, 'B。输入大量葡萄糖溶液可导致水中毒。') + ex(19, 'A。少尿期水中毒的根本原因是尿量减少。') + ex(46, 'A。少尿期水电解质紊乱的主要表现是水中毒。') + ex(79, 'A。严格控制补液量和速度是为了防止水中毒。')))
parts.append(card('高钾、酸中毒、氮质血症', '<p>钾排出减少、组织分解增强、酸中毒使钾外移，形成<b>高钾血症</b>，是少尿期最危险的电解质紊乱，可诱发心室纤颤。酸性代谢产物潴留、肾小管泌氢产氨能力下降，导致<b>代谢性酸中毒</b>；含氮废物蓄积造成氮质血症。</p>' + ex(13, 'A。少尿期最常见酸碱失衡是代谢性酸中毒。') + ex(48, 'D。最危险的电解质紊乱是高钾血症。') + ex(53, 'E。少尿期最常见的电解质紊乱是高钾血症。') + ex(55, 'E。无尿后心室纤颤，最可能死于高钾血症。')))
parts.append(note('<b>第14题辨析：</b>急性少尿期最突出的是水钠潴留、酸中毒和高钾；高磷低钙更典型于慢性肾衰竭/肾性骨营养不良，所以题目把“高磷低钙血症”排除在急性肾衰竭典型表现之外。', 'note'))
parts.append('</section>')

parts.append('<section class="section"><h2>07 多尿期与恢复期</h2>')
parts.append(card('多尿期不是“已经痊愈”', '<p>多尿期肾小管上皮开始再生，但浓缩功能仍差，出现渗透性利尿和排尿增多。此阶段易脱水、低钾、低钠，氮质血症改善需要时间；不能因为尿量增多就快速停掉监测和补液。</p>' + ex(18, 'A。非少尿型 ARF 尿量相对较多，机制是尿浓缩功能障碍。') + ex(24, 'D。多尿期机制不包括抗利尿激素分泌减少；主要是小管再生、浓缩功能未恢复和渗透性利尿。') + ex(26, 'E。多尿期易发生水中毒是错误的；此期更需警惕脱水。') + ex(70, 'E。多尿期尿量增多不能迅速纠正少尿期造成的氮质血症。') + ex(27, 'A。ATN 恢复最慢的是肾小管浓缩功能。')))
parts.append(card('恢复期', '<p>肾小管浓缩和稀释功能逐渐恢复，尿量、尿比重和血肌酐趋于正常。部分重症患者可遗留肾功能下降或慢性化。恢复期仍需避免肾毒性药物和脱水。</p>'))
parts.append('</section>')

parts.append('<section class="section"><h2>08 慢性肾衰竭的发生机制</h2>')
parts.append(card('健存肾单位学说', '<p>慢性肾衰竭是各种慢性肾脏病进行性发展的结果。肾单位大量破坏后，剩余健存肾单位代偿性高滤过、高灌注；长期高滤过造成肾小球硬化和进一步丢失，形成“健存肾单位进行性减少”的恶性循环。糖尿病肾病和高血压肾病最终也通过广泛肾单位破坏进入同一通路。</p>' + ex(21, 'D。慢性肾衰竭的主要机制是健存肾单位进行性减少。') + ex(78, 'C。糖尿病肾病和高血压肾病的共同环节是肾单位广泛破坏。') + ex(62, 'D。我国慢性肾衰竭最常见的原因是慢性肾小球肾炎。')))
parts.append(card('尿液变化的早晚期', '<p>慢性肾衰早期肾小管浓缩功能下降，出现<b>多尿、夜尿</b>；晚期肾单位大量减少，出现<b>少尿</b>。浓缩和稀释功能都丧失时，尿比重固定在 1.010 左右，称为<b>等渗尿</b>，提示肾功能进一步恶化。</p>' + ex(40, 'A。慢性肾衰早期多尿、夜尿，晚期少尿。') + ex(35, 'B。等渗尿提示慢性肾衰竭病情加重。') + ex(67, 'B。等渗尿标志肾小管浓缩和稀释功能均丧失。')))
parts.append(card('早期低钾与晚期高钾', '<p>慢性肾衰早期多尿、呕吐或利尿剂使用可导致低钾；晚期健存肾单位过少、酸中毒和组织分解增强，则以高钾为主。</p>' + ex(71, 'A。慢性肾功能不全早期容易发生低钾血症。') + ex(44, 'B。慢性肾衰合并高钾血症主要因为健存肾单位过少。')))
parts.append('</section>')

parts.append('<section class="section"><h2>09 慢性肾衰的并发症</h2>')
parts.append('<div class="figure">' + ckd_svg() + '</div>')
parts.append(card('肾性贫血：EPO 减少是核心', '<p>肾脏产生 EPO 减少，骨髓红细胞生成下降，出现正细胞正色素性贫血。铁缺乏、失血、尿毒症毒素抑制骨髓、红细胞寿命缩短也可参与，但最主要机制是 EPO 减少；“毒性物质导致凝血”不是贫血原因。</p>' + ex(36, 'C。肾性贫血的主要原因是 EPO 减少。') + ex(37, 'D。毒性物质导致凝血不是肾性贫血原因。')))
parts.append(card('肾性高血压：水钠潴留与 RAAS', '<p>肾单位破坏导致水钠潴留、血容量增加，同时肾素-血管紧张素-醛固酮系统激活、交感兴奋，外周阻力增加。EPO 增加和血液黏稠度增加不是肾性高血压的主要机制。水肿+高血压+蛋白尿+肌酐升高，首选容量依赖机制解释。</p>' + ex(22, 'A。EPO 增加不是肾性高血压机制。') + ex(58, 'E。血液黏稠度增加不是肾性高血压主要机制。') + ex(60, 'A。慢性肾炎患者高血压主要因水钠潴留、血容量增加。')))
parts.append(card('肾性骨营养不良：高磷低钙与 PTH', '<p>GFR 下降使磷排泄减少，出现高磷血症；高磷与低钙刺激甲状旁腺，PTH 继发性升高，PTH 溶骨、1,25-(OH)₂D₃ 生成不足，导致骨质疏松、骨痛和骨折。PTH 是升高而不是减少；甲基胍、BUN 不是主要溶骨机制。</p>' + ex(43, 'E。高磷低钙的始发机制是 GFR 降低导致排磷减少。') + ex(76, 'C。肾性骨营养不良多因高血磷、低血钙。') + ex(77, 'B。继发性 PTH 分泌过多的始动原因是低钙血症。') + ex(17, 'B。PTH 溶骨是骨病变的主要机制。') + ex(32, 'B。甲基胍增多不是肾性骨营养不良机制。') + ex(42, 'E。BUN 加速溶骨与发病机制无关。')))
parts.append(card('代谢性酸中毒与高钾', '<p>肾小管泌氢、产氨减少，酸性代谢产物潴留，出现高阴离子间隙（AG）代谢性酸中毒。高钾血症不是酸中毒的原因，反而酸中毒会加重高钾。快速纠正酸中毒时，血中游离钙下降，可发生手足搐搦。</p>' + ex(34, 'C。严重肾功能不全易出现 AG 增高型代谢性酸中毒。') + ex(39, 'A。慢性肾衰晚期常发生 AG 增高型代谢性酸中毒。') + ex(54, 'D。高钾血症不是慢性肾衰代谢性酸中毒的机制。') + ex(80, 'D。快速纠酸后手足搐搦，因游离钙降低。')))
parts.append(card('出血、尿毒症与其他', '<p>慢性肾衰出血倾向主要与血小板功能异常有关，而不是单纯凝血因子减少。尿毒症最早、最突出的表现常为胃肠道症状（食欲减退、恶心、呕吐）。心脏骤停、高钙血症不是慢性肾衰的典型并发症；晚期常见高钾、低钙、高磷。</p>' + ex(9, 'B。心脏骤停不是慢性肾衰的典型并发症。') + ex(59, 'D。胃肠道出血倾向主要因血小板功能异常。') + ex(51, 'E。尿毒症最早、最突出的表现是胃肠道表现。') + ex(45, 'C。高钙血症不是慢性肾衰的临床表现。') + ex(57, 'E。慢性肾衰常出现血磷升高、血钙降低。') + ex(28, 'C。慢性肾衰晚期血钾↑、血钙↓。')))
parts.append('</section>')

parts.append('<section class="section"><h2>10 尿毒症与透析指征</h2>')
parts.append(card('尿毒症是什么', '<p>尿毒症是肾功能严重衰竭时，代谢废物、毒素和水电解质紊乱造成的全身综合征。常见表现包括食欲减退、恶心呕吐、乏力、瘙痒、注意力下降、周围神经病变、心包炎和出血倾向。胃肠道症状常最早、最突出。</p>'))
parts.append(card('透析的 AEIOU 记忆', '<table><tr><th>字母</th><th>含义</th><th>常见触发</th></tr><tr><td>A</td><td>Acidosis 酸中毒</td><td>严重且难纠正的代谢性酸中毒</td></tr><tr><td>E</td><td>Electrolytes 电解质</td><td>难控制的高钾，尤其伴心电图改变</td></tr><tr><td>I</td><td>Ingestions 中毒</td><td>可透析的毒物/药物</td></tr><tr><td>O</td><td>Overload 容量过负荷</td><td>利尿剂难以控制的肺水肿</td></tr><tr><td>U</td><td>Uremia 尿毒症</td><td>心包炎、脑病、难治性呕吐、出血等</td></tr></table><p>透析决策依据症状、体征、容量、电解质和酸碱，而不是单看 BUN 或肌酐数值。尿毒症症状明显时，即使 GFR 不是极低也应考虑肾脏替代治疗。</p>' + note('AEIOU 是临床沟通工具，不是机械清单；急性肾损伤的透析时机要结合病因、可逆性和整体病情。', 'note')))
parts.append(card('治疗原则', '<p>肾前性：恢复有效循环血量、纠正休克；肾性 ATN：去除肾毒性因素、支持治疗、必要时透析；肾后性：解除梗阻。少尿期限水限钠、控制钾和磷、纠正酸中毒；多尿期防脱水和低钾；慢性肾衰还要控制血压、贫血、骨病和蛋白尿，保护残余肾功能。</p>'))
parts.append('</section>')

parts.append('<section class="section"><h2>11 高频表格与记忆链</h2>')
parts.append('<table><tr><th>考点</th><th>结论</th><th>易错点</th></tr>'
'<tr><td>肾衰竭中心环节</td><td>GFR 降低</td><td>把尿量当作唯一标准</td></tr>'
'<tr><td>肾前性尿液</td><td>尿比重高、尿钠低、FENa 低</td><td>与 ATN 记反</td></tr>'
'<tr><td>ATN 尿液</td><td>尿钠高、尿比重低、FENa 高</td><td>ATN 被误认为尿钠低</td></tr>'
'<tr><td>肾后性</td><td>梗阻 → PBC 升高 → GFR 下降</td><td>把挤压综合征当肾后性</td></tr>'
'<tr><td>少尿期</td><td>&lt;400 mL/d，高钾最危险，稀释性低钠</td><td>误认为高钠、水中毒可输入大量葡萄糖</td></tr>'
'<tr><td>多尿期</td><td>小管再生、浓缩差、易脱水低钾</td><td>误认为肾功能已恢复</td></tr>'
'<tr><td>CKD 机制</td><td>健存肾单位进行性减少</td><td>只记“肾小球肾炎”</td></tr>'
'<tr><td>肾性贫血</td><td>EPO 减少</td><td>误记凝血异常或 PTH 减少</td></tr>'
'<tr><td>肾性高血压</td><td>水钠潴留/RAAS</td><td>误记 EPO 增加或血黏度</td></tr>'
'<tr><td>肾性骨营养不良</td><td>高磷低钙 → PTH↑ → 骨吸收</td><td>误记 PTH 减少、BUN 溶骨</td></tr>'
'<tr><td>肾性酸中毒</td><td>AG 增高型代谢性酸中毒</td><td>误记高钾是原因</td></tr>'
'<tr><td>快速纠酸</td><td>游离钙↓ → 手足搐搦</td><td>误认为总钙不变就安全</td></tr>'
'<tr><td>尿毒症</td><td>胃肠道症状最早最突出</td><td>把心脏骤停、高钙当典型</td></tr>'
'<tr><td>透析</td><td>AEIOU：酸、电解质、中毒、容量、尿毒症</td><td>只凭 BUN/肌酐决定</td></tr></table>')
parts.append(note('<b>记忆链：</b>肾前省钠尿浓缩，ATN 漏钠尿变稀；少尿高钾最危险，多尿脱水别大意；CKD 贫血压骨酸，EPO 少、PTH 高、AG 增；尿毒症胃肠先报警，AEIOU 记透析。', 'tip'))
parts.append('</section>')

parts.append('<section class="section"><h2>12 题库精选与自测</h2><p>以下例题覆盖分类、机制、少尿期和慢性并发症。先看题干尝试作答，再看答案与一句话解释。</p>')
parts.append(card('精选 1–6', ex(1, '肾前性：肾小管完整，水钠重吸收增强。') + ex(7, '肾性急性肾衰竭最常见 ATN。') + ex(15, '梗阻使鲍曼囊内压升高。') + ex(20, '上皮坏死脱落导致原尿返漏。') + ex(47, '肾前性核心是 GFR 显著降低。') + ex(61, '持续缺血使功能性转为器质性 ATN。')))
parts.append(card('精选 7–12', ex(13, '少尿期酸性产物潴留，代谢性酸中毒。') + ex(48, '高钾可致致命心律失常。') + ex(53, '少尿期最常见电解质紊乱是高钾。') + ex(16, '大量葡萄糖加重稀释性低钠/水中毒。') + ex(18, '非少尿型因浓缩功能障碍。') + ex(27, '浓缩功能恢复最慢。')))
parts.append(card('精选 13–18', ex(21, '健存肾单位进行性减少。') + ex(36, 'EPO 减少是肾性贫血核心。') + ex(43, 'GFR 降低导致排磷减少是始动环节。') + ex(44, '健存肾单位过少导致高钾。') + ex(60, '水钠潴留、血容量增加导致高血压。') + ex(80, '快速纠酸使游离钙降低。')))
parts.append(card('自测 1–6', '<p><b>1.</b> 肾前性与 ATN 的尿钠、尿比重有何不同？<br><b>2.</b> 挤压综合征为什么属于肾性而不是肾后性？<br><b>3.</b> 少尿期最危险的电解质紊乱是什么？<br><b>4.</b> 慢性肾衰贫血的主要机制？<br><b>5.</b> 肾性骨营养不良的始动环节？<br><b>6.</b> 透析 AEIOU 分别代表什么？</p><p class="answer">1. 肾前性尿钠低、尿比重高；ATN 尿钠高、尿比重低。 2. 肌红蛋白管型堵塞肾小管并损伤上皮，属于肾实质损伤。 3. 高钾血症。 4. EPO 减少。 5. GFR 降低导致排磷减少，继而高磷低钙、PTH 升高。 6. 酸中毒、电解质紊乱、中毒、容量过负荷、尿毒症。</p>'))
parts.append('</section>')

parts.append('<section class="section"><h2>参考资料与说明</h2>')
parts.append(card('在线参考资料', '<p>1. KDIGO Clinical Practice Guideline for Acute Kidney Injury（AKI 定义、分期）<br><span class="tiny">https://kdigo.org/wp-content/uploads/2016/10/KDIGO-2012-AKI-Guideline-English.pdf</span></p><p>2. Merck Manual Professional：Acute Kidney Injury（AKI 定义、少尿期、透析指征）<br><span class="tiny">https://www.merckmanuals.com/professional/genitourinary-disorders/acute-kidney-injury/acute-kidney-injury-aki</span></p><p>3. Merck Manual Professional：Acute Tubular Necrosis（肾前性 vs ATN 尿液指标）<br><span class="tiny">https://www.merckmanuals.com/professional/nephrology/tubulointerstitial-diseases/acute-tubular-necrosis-atn</span></p><p>4. NIDDK：Anemia in Chronic Kidney Disease（EPO 与肾性贫血）<br><span class="tiny">https://www.niddk.nih.gov/health-information/kidney-disease/anemia</span></p><p>5. NIDDK：Mineral &amp; Bone Disorder in Chronic Kidney Disease（高磷低钙、PTH、肾性骨营养不良）<br><span class="tiny">https://www.niddk.nih.gov/health-information/kidney-disease/mineral-bone-disorder</span></p><p>6. KDIGO 2024 CKD Guideline（CKD 并发症、酸中毒、高钾、透析时机）<br><span class="tiny">https://www.kidney-international.org/article/S0085-2538(23)00766-4/fulltext</span></p><p>7. UCSF Hospital Handbook：Indications for Dialysis（AEIOU）<br><span class="tiny">https://hospitalhandbook.ucsf.edu/07-indications-dialysis/07-indications-dialysis</span></p>'))
parts.append(card('数据与使用说明', '<p>本讲义依据本地病理生理学题库肾衰竭章节 80 题整理，例题保留题干、题号和标准答案；解析按初学者理解方式重写。部分题目按题库标准答案保留，若与其他教材表述有差异，以课程教材和教师要求为准。</p><p class="small">本文件为自包含 HTML 打印版，图示为机制示意，不表示真实测量数据。仅用于课程复习，不替代临床诊疗。</p>'))
parts.append('</section>')

parts.append('</body></html>')
html = ''.join(parts)
html = re.sub(r'<table>(<tr><th>.*?</tr>)', r'<table><thead>\1</thead><tbody>', html, flags=re.S)
html = html.replace('</table>', '</tbody></table>')
(BASE / 'renal-failure-guide.html').write_text(html, encoding='utf-8')
print('wrote renal-failure-guide.html', len(''.join(parts)))
