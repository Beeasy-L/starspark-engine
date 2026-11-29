/* ============================================================================
   星火PPT · 设计令牌 design-tokens.js
   ----------------------------------------------------------------------------
   由 design-miner 从本机 dsh-ppt-maker skill 的设计系统资料中抠出，每个数字都带 src。
   资料根目录：
     C:\Users\saucc\.dsh\profiles\desktop\node_modules\dsh-ppt-maker\skills\ppt-maker\reference\

   引用代号（src 字段用的就是这些）：
     PW = design_system/academic/paper-white-courseware/design.md
     TG = design_system/academic/teal-green-academic-defense/design.md
     BL = design_system/academic/blue-line-courseware/design.md
     ID = design_system/consulting/indigo-due-diligence/design.md
     MB = design_system/consulting/marine-blue-research/design.md
     LB = design_system/finance/lake-blue-memo/design.md
     BG = design_system/finance/black-gold-ledger/design.md
     SY = design_system/promotion/silk-yellow-magazine/design.md
     SG = design_system/promotion/silver-gray-luxury-magazine/design.md
     CC = design_system/promotion/cream-collage/design.md
     SW = design_system/work/sky-blue-wayfinding/design.md
     WJ = design_system/work/warm-jade-annual-report/design.md
     CAT= slides_categories.md
     MR = slides_categories/management-report.md
     BP = slides_categories/business-plan.md
     AD = slides_categories/analysis-decision.md
     AR = slides_categories/academic-research.md
     ET = slides_categories/education-training.md
     TE = slides_categories/tech-engineering.md
     BC = slides_categories/brand-creative.md
     GP = general-poster.md
     FT = fonts.md
     LF = local-fonts.md
     AT = animation-tokens.md

   单位约定：画布 960×540（16:9），cqw = 画布宽度的 1% = 9.6px。
   px 值 = 各设计系统在 960×540 上明示的 pt/px 值；cqw = px / 9.6。
   ========================================================================== */
window.XH_DESIGN = {

  meta: {
    version: '1.0.0',
    canvas: [960, 540],
    unit: 'cqw',
    pxPerCqw: 9.6,
    readFiles: 24,
    readDesignSystems: 12,
    familiesCovered: ['academic x3', 'consulting x2', 'finance x2', 'promotion x3', 'work x2'],
    readScenarioSpecs: 7,
    remainingUnread: 'design_system 下另有 18 套 design.md 未精读（共 30 套）；shapes.md / pptd.md 未读；general-poster.md 只读了 L1-116 与 L211-240'
  },

  /* ==========================================================================
     一、字号层级
     基准：body = 1.0。倍率取自 12 套设计系统的实测值，标题中位数 ≈2.0-2.3。
     各源原始实测值（body = 1x）：
       PW  1x=11.5pt -> title 25pt=2.2x / info 15-17pt=1.3-1.5x / 大数字 40-48pt=3.5-4.2x / 章节号 105pt=9x / 页脚 8pt=0.7x
       TG  1x=8.52pt -> title 13.63pt=1.60x / 章节 23.55pt=2.76x / 脚注 5.68pt=0.67x / 小标 9.46pt / 横幅 11.36pt
       BL  1x=20pt   -> title 46pt=2.3x / 节封面 80-87pt=4-4.4x / 大数字 60-70pt=3-3.5x / 页眉 18pt=0.9x / 脚注 14pt=0.7x
       ID  1x        -> title 1.8-2.2x / 副标题 1.1-1.25x / 大数字 1.4-1.8x / 脚注 0.55-0.65x
       MB  1x=9-10pt -> title 16pt=1.6x / 短章节题 12pt / 大数字 16pt / 脚注 8pt=0.8x
       LB  1x=10pt   -> title 38pt=3.8x / 图表与出处 8pt=0.8x / 模块题与引语 18-20pt=1.8-2x / 节题与大号 58pt=5.8x / 封面 85pt=8.5x
       BG  1x=9-10pt -> 页标题 21pt=2.1-2.4x / 封面 36pt=3x / KPI 2.8-3.5x / 图表标签 0.8-0.9x / 脚注 0.7x
       SY  1x=20pt   -> 模块题与数据句 30pt=1.5x / 引语 27pt=1.35x / 大数字 50pt=2.5x / 章节展示题 200pt=10x / 页脚 12pt=0.6x / tab 0.95x
       SG  1x=12-14pt -> title 20pt=1.5-1.7x / 里程碑数字 28pt=2-2.3x / 页码与脚注 8-10pt=0.65-0.75x / 图表内 7-10pt
       CC  1x        -> title 2.2-2.8x / 大数字 3.8-4.5x / 脚注与页码 0.65-0.75x
       SW  1x=8-9pt  -> title 18pt=2x / 关键数字 12-14pt=1.5-1.8x / 脚注 6pt=0.7x / 节卡题 28pt / 稀疏叙事 11-12pt
       WJ  1x=8pt    -> title 36-40pt=4.5-5x / 模块题 8-12pt / 大数字 24-28pt=3-3.5x / 脚注 6pt=0.75x / 封面 75pt
     16:9(960x540) 明文建议：PW 正文 16-18pt、标题 34-40pt、大数字 56-72pt；
       BL 正文 18-22pt、标题 42-54pt、节题 72-84pt；
       LB 正文 16-18px、图注 13-15px、出处 11-13px、引语 28-34px、页标题 56-64px、节题 84-96px
     ★ 取值的两条来源，逐条可查：
       (1) 直接落在 16:9 明文区间内：body 18（PW/LB 16-18）、note/caption 12.5/15（LB 11-13 / 13-15）、title 38（PW 34-40）、hero 63（PW 56-72）、coverTitle 72 与 sectionNum 79（BL 节题 72-84）
       (2) 由倍率算得、倍率本身有出处：subtitle 1.17（ID 1.1-1.25）、heading 1.5（SY 1.5x 逐字）
     ========================================================================== */
  type: {
    body:       { ratio: 1.0,  px: 18,   cqw: 1.875,  weight: 400, lineHeight: 1.45, letterSpacing: '0',
                  src: 'PW:52 16:9 body 16-18pt；LB:55 16-18px；BL:55 18-22pt（取交集上界 18）。行高：AR:23/115 body line spacing 1.3-1.45；BC-暴走报 L132 1.25-1.4' },
    note:       { ratio: 0.7,  px: 12.5, cqw: 1.302,  weight: 400, lineHeight: 1.5,  letterSpacing: '0.02em',
                  src: 'PW:52 footer 8pt=0.7x；TG:58 脚注 5.68pt=0.67x；BL:55 脚注 14pt=0.7x；BG:49 脚注 0.7x；LB:55 出处 11-13px' },
    caption:    { ratio: 0.85, px: 15,   cqw: 1.5625, weight: 500, lineHeight: 1.5,  letterSpacing: '0.01em',
                  src: 'BG:49 chart labels 0.8-0.9x；LB:55 图注 13-15px；SW:55 脚注 6pt=0.7x 而关键数字 12-14pt=1.5-1.8x' },
    subtitle:   { ratio: 1.17, px: 21,   cqw: 2.1875, weight: 500, lineHeight: 1.4,  letterSpacing: '0.01em',
                  src: 'ID:52 副标题 1.1-1.25x；BG:49 subtitle basis line（次级灰）；MB:56 短章节题 12pt vs body 9-10pt' },
    heading:    { ratio: 1.5,  px: 27,   cqw: 2.8125, weight: 650, lineHeight: 1.35, letterSpacing: '0.01em',
                  src: 'SY:56 模块题与数据句 30pt vs body 20pt = 1.5x（直接采用）；LB:55 模块题与引语 18-20pt vs body 10pt=1.8-2x；BG:49 节标题 600-700 字重；WJ:52 模块题 8-12pt' },
    title:      { ratio: 2.11, px: 38,   cqw: 3.9583, weight: 700, lineHeight: 1.3,  letterSpacing: '0.01em',
                  src: 'PW:52 title 25pt=2.2x 且 16:9 明文 34-40pt；TG:58 1.60x；BL:55 2.3x 且 16:9 明文 42-54pt；BG:49 2.1-2.4x；CC:58 2.2-2.8x；SW:55 2x。取 38px 落在 PW 明文区间内' },
    hero:       { ratio: 3.5,  px: 63,   cqw: 6.5625, weight: 850, lineHeight: 1.05, letterSpacing: '-0.01em',
                  src: 'PW:52 大数字 40-48pt=3.5-4.2x（相对其 11.5pt 正文），16:9 明文大数字 56-72pt。18px x 3.5 = 63px 落在该明文区间内；BG:49 KPI 2.8-3.5x；WJ:52 大数字 24-28pt=3-3.5x' },
    coverTitle: { ratio: 4.0,  px: 72,   cqw: 7.5,    weight: 900, lineHeight: 1.15, letterSpacing: '0.02em',
                  src: 'BL:55 节封面 80-87pt=4-4.4x（相对其 20pt 正文），16:9 明文节题 72-84px，72px 为下界；CC:58 大数字 3.8-4.5x；BC-KleinBlue L46 cover 112-136pt' },
    sectionNum: { ratio: 4.4,  px: 79,   cqw: 8.2292, weight: 300, lineHeight: 1.0,  letterSpacing: '0.02em',
                  src: 'BL:55 节封面 80-87pt=4-4.4x 取上界，16:9 明文节题 72-84px，79px 落在区间内；PW:52 章节号 105pt=9x 与 SY:56 章节展示题 10x 说明章节号本身可远大于正文' }
  },

  /* ==========================================================================
     二、间距阶梯
     ★ 规范里没有 8px 网格这个词；这里是把各源以百分比给出的边距折算到 960×540 后
       取整到 8 的倍数（折算依据见 documentedAnchors）。阶梯本身是本地综合，不是原文条款。
     ========================================================================== */
  space: [4, 8, 12, 16, 24, 32, 48, 64],
  spaceCqw: { 4: 0.4167, 8: 0.8333, 12: 1.25, 16: 1.6667, 24: 2.5, 32: 3.3333, 48: 5.0, 64: 6.6667 },

  spaceRoles: {
    lineGap: 8, itemGap: 16, moduleGap: 24, columnGap: 32, titleToBody: 48, sectionGap: 64,
    note: '8=模块内行距/图标与文字间隙；16=列表项之间/小标题与正文之间；24=模块之间；32=栏间距下限（对应 LB 的 4% gutter=38px 向下取整）；48=标题到正文；64=分节之间'
  },

  documentedAnchors: [
    { item: '页面安全边距', value: '5%-8%（多数 5.5-8）', src: 'CC:55 约 80px(8%)@960；BG:42 左右各约 5.5%（约 52pt）、内容跨度约 89%；LB:52 左右正文边距约 54pt（612pt 宽）=8.8%，16:9 迁移保留约 5.5%；PW:50 标准边距约 48pt（612pt 宽）=7.8%；BL:52 左右边距约 80pt（1190.55pt 宽）=6.7%；BC-KleinBlue L52 左右边距=画布宽 5%；BC-暴走报 L137 边距 3.5%-4%；WJ:50 标题距左 0.5in（13.333in 宽）=3.75%' },
    { item: '标题带顶部位置', value: '9.3%-15%（多数 12%）', src: 'TG:58 标题距顶约 12%；SG:51 叙事页标题上左内缩 2%-3%；WJ:50 主标题距左 0.5in、距顶 0.7-1.1in（7.5in 高）=9.3%-14.7%；PW:60 标题带 15%；LB:52 16:9 迁移为正文上方 15%-22% 的标题带；SW:52 正文页标题固定在约 34pt 处' },
    { item: '正文起始位置', value: '20%-26%', src: 'TG:58 正文起于画布高约 26%；BG:43 正文约从页面高度 1/5（20%）开始；LB:52 标题带 15%-22% 之后接正文' },
    { item: '底部页脚带', value: '页面底部约 4-10%', src: 'SW:55 脚注占底部边界内 1-3 行；SG:51 数据页上下各 1pt 黑线、页码在下线内右侧；WJ:50 页码左下、机构/报告文本右下；ID:50 底部细线下方左侧脚注、右侧机构+页码' },
    { item: '栏间距 gutter', value: '4%（LB 明文）', src: 'LB:52 正文常用 48% | 4% gutter | 48% 两栏栅格' },
    { item: '分隔线粗细', value: '1px / 1pt / 2pt / 0.5pt-5pt 分级', src: 'WJ:50 约 1px 竖线分隔与横向表线；BG:42 白页顶线约 2pt 满宽；BC-KleinBlue L54 只用 0.5pt 细线和 4pt 粗线；BC-暴走报 L139 线分 0.5/1/3/5pt 四级' },
    { item: '列数', value: '12 列基准，按内容合成 2-4 栏', src: 'BG:42 栅格归为 12 列，按内容合成三等分、约 2:1、约 1:1 或五列表，整体非对称；SY:53 用 12 列基准，多解为 4/4/4 或 4/8、8/4；AR:53 沿十二列栅格横向推进；BC-KleinBlue L52 十二列栅格' },
    { item: '非对称分栏比例（明文）', value: '3:9 / 4:8 / 5:7 / 2:8 / 3:7 / 45:55 / 38-45:45-52 / 64-72:28-36 / 55-65:35-45 / 60:40', src: 'AR:53 常用 3:9、4:8 或整页主图；AR:116 常用 4:8 或 5:7 不等宽；BC-KleinBlue L53 主构图 2:8、3:7；PW:50 16:9 改两栏约 45:55；TG:58 左 38-45%、右 45-52%；ID:50 左证据 64-72% + 右判断栏 28-36%；SW:52 左 55-65% 数据、右 35-45% 解释' },
    { item: '行高', value: '正文 1.2-1.45；标题 1.25-1.35', src: 'AR:23 合适行距约 1.2；AR:115 正文行距 1.3-1.45；BC-暴走报 L132 正文行距 1.25-1.4。★ 规范里没有任何一条给出 CJK 正文 1.6+ 的行高，本文件的 1.45 已取原区间上界' },
    { item: '密度下限（硬约束）', value: '正文页主内容区 >=60% 被有意义图文占据；规划 100px 的区域不许只放 70px', src: 'ET:57 约 60% 或以上的主内容区应被有意义的文字/图/表/流程/练习占据；AR:24 严禁规划 100px 只放 70px' }
  ],

  /* ==========================================================================
     三、页面骨架（960×540，全部以百分比表达，与容器尺寸无关）
     ========================================================================== */
  frame: {
    safeMargin:  { x: '6%', y: '5%', px: { x: 57.6, y: 27 },
                   src: '各家 5%-8% 的中值偏保守：BG:42 5.5% / LB:52 5.5%(16:9) / BL:52 6.7% / PW:50 7.8% / CC:55 8%' },
    titleBand:   { top: '11.5%', bottom: '26%', height: '14.5%',
                   src: 'TG:58 12% 距顶 + 正文 26% 起；WJ:50 9.3%-14.7%；PW:60 15%；LB:52 15%-22%（取 11.5% + 14.5% 高，落在各家区间内）' },
    bodyTop:     { value: '26%', src: 'TG:58 正文起于画布高约 26%（本库唯一明文给出正文起点者，直接采用）' },
    bodyBottom:  { value: '90%', src: 'SW:55 脚注在底部边界内 1-3 行；上下各留约 10% 给页眉与页脚' },
    footerBand:  { top: '90%', bottom: '96%', left: 'source/basis 行', right: '页码 n / N',
                   src: 'ID:50 底部细线下左脚注、右机构+页码；MB:53 左下来源、右下页码；BG:43 左 basis/source、右 n / N，且每一页都必须在；SW:52 页码固定在左下小位置；WJ:50 页码左下、机构右下；SG:51 数据页页码在底线内右、脚注沿底线左' },
    contentSpan: { value: '88%', src: 'BG:42 内容跨度约 89%' },
    grid:        { columns: 12, gutter: '4%', alignment: '一切左对齐，非对称分栏；禁居中',
                   src: 'BG:42 12 列；SY:53 12 列；AR:53 十二列；LB:52 48%|4%|48%；BG:83 禁止居中版式与对称标题：一切左对齐、非对称分栏' },
    zones: { note: '每个规划区域必须有真实内容（禁留空）。例外：PW:66 允许标题下、插图周围、页脚上方保留连续纸白，但绝不允许预留空容器' }
  },

  /* ==========================================================================
     四、色彩角色
     ========================================================================== */
  colors: {
    roles: [
      { id: 'bg',       desc: '背景（占绝大多数面积）', rule: '内容页用白/近白，或以背景本身承载；近白仅用于特殊模块',
        src: 'PW:48 #FDFAF5 满幅；TG:50 #FFFFFF，近白 #F7F7F4 仅章节框内；ID:48 #FFFFFF，灰 #E5E6E5 仅目录右半/右判断栏' },
      { id: 'ink',      desc: '正文文字', rule: '长文用深灰而非纯黑（PW）；纯黑仅留给高对比标题/线稿',
        src: 'PW:48 正文 #56687A 用于所有长文、代替纯黑；BL:49 正文与线稿 #202124 保留给高对比文字；BG:29 正文暖深灰 #3D3C3A' },
      { id: 'title',    desc: '标题/栏头', rule: '可与 ink 同色（WJ/SG），也可独立成轴（LB 葡萄紫、MB 藏青）',
        src: 'WJ:48 标题同色；SG:49 标题遵循同一规则、无独立标题色；LB:49 标题色 #490E5A 仅用于节名/引语/证据结论、绝不作为正文底色' },
      { id: 'accent',   desc: '结构强调（唯一主强调色）', rule: '★有面积上限，见 caps',
        src: 'PW:48 主强调 #F5987E 只用于短分隔线、章节号、步骤号、关键数字；BG:36 主金 #D6A000 单一强强调锚' },
      { id: 'support',  desc: '辅助色（同色系浅阶/中性阶）', rule: '只做填充、交替行、次要序列；不得升级为第二强调色',
        src: 'PW:48 支持绿 #D7EBCE / 支持粉 #F9DED8 只作为列表项、表行或标题面板的填充；BG:31-35 灰阶承载数据层级；SG:49 #A6A6A6/#E7E6E6 承载次要序列与结构' },
      { id: 'status',   desc: '状态色（绿/琥珀/红）', rule: '★只表示状态，绝不做装饰；正负不得由红绿承载（部分流派）',
        src: 'SW:49 green/amber/red indicate status only ... never use status colors decoratively；WJ:48 不以红绿表示正负，用符号、箭头与黑灰阶；BG:39 No red/green up-down system；PW:48 正负都用 #F5987E，靠上下箭头与文字表示方向' },
      { id: 'series',   desc: '图表序列色', rule: '固定映射，按语义分配，不得当彩虹调色板；图例不得替代直接标注',
        src: 'PW:48 图表系列固定为 #44712E、#F5987E 及其浅阶；TG:50 图表系列用 #1F77B4 等；WJ:48 图表系列固定为琥珀+黑+深灰+浅灰，按语义分配而不是当彩虹变化；MB:64 图例不得取代放在柱、点、线端上的直接标注' },
      { id: 'positive', desc: '正向值', rule: '整套 deck 固定一种，且只表达金融/业务含义',
        src: 'BG:36 金标当前值与关键阈值、铜棕标退出/风险，其余全部退入中性灰阶；LB:49 正 #5CA712 / 负 #ED1C24 只表达方向性判断' },
      { id: 'negative', desc: '负向值', rule: '括号/负号/箭头优先于颜色',
        src: 'SW:49 用 #001142、括号或向下柱表示负值；SG:49 默认 #252525，靠正负号或括号解读；WJ:48 符号+箭头+黑灰阶' }
    ],
    caps: [
      { rule: '一页最多用 2 个色族', src: 'PW:48 每页最多两个色族（绿+珊瑚），绝不用强调色淹没整页' },
      { rule: '一页最多 3-4 个结构色相', src: 'TG:50 每页用 3-4 个结构色相；BL:49 每页不超过 4 个色相；WJ:48 一页通常不超过 3-4 个色相；SW:49 一般不超过三个彩色' },
      { rule: '强调色面积 <=10%-15%（视流派）', src: 'TG:50 主强调 #009682 覆盖任一张幻灯片不超过 10%；WJ:48 琥珀任何单个色块不超过内容区约 15%；SG:49 铜棕不超过约 15%；AR:79 校色在正文页保持 3%-8%；BC-KleinBlue L40 Klein 蓝正文页 5%-12%、节页 30%-40%' },
      { rule: '一页一个焦点，金色 <3% 面积', src: 'BG:36 主金任一页面面积 3% 以下，一页一个金色焦点，不做深浅双金' },
      { rule: '绝不用强调色做整页底色', src: 'PW:48 绝不用强调色淹没整页；SW:49 绝不用 #007ACC 做整页填充；WJ:64 不得把琥珀扩成整页背景或连续多页的主背景；LB:64 不得把紫或蓝扩成大块内容容器' },
      { rule: '不用强调色排长段正文', src: 'PW:58 不得把珊瑚橙用于长段正文或整页背景；SW:49 避免用蓝色排长文阅读' },
      { rule: '暗底页占比 <=1/4 且位置固定', src: 'BG:80 暗底页约 1/4，固定在总结页与收尾行动页；BG:79 不得把暗底散落到分析页' }
    ],
    forbidden: [
      { rule: '禁止蓝紫渐变 / 青紫霓虹 / 彩虹光晕 / 玻璃卡片 / 发光描边', src: 'CAT:18 + 12 套 design.md 的 Global Prohibitions 第 3 条（逐字一致）' },
      { rule: '一页不许聚齐红、紫、黄、绿', src: 'CAT:18 it is strictly forbidden to use the AI color scheme where red, purple, yellow, and green are all gathered on one page' },
      { rule: '禁止 Office 默认配色 / 彩虹图表 / 渐变填充', src: 'BG:77 No pies, donuts, radars, stacked areas, 3D, shadows, gradients, glows, or default Office chart styles；ET:183 默认 Office 图表、SmartArt、彩虹调色板、粗黑表框、未调校的项目符号必须重做' },
      { rule: '禁止用大块深色底 + 反白正文排内容页', src: 'LB:64 Do not use large dark backgrounds with reversed body text on content pages；TE:154 审阅、印刷与长文阅读通常用浅底' },
      { rule: '禁止红绿涨跌配对（黑金/暖玉/天蓝三家明确废弃）', src: 'BG:39、BG:76；WJ:48、WJ:65；SW:49' },
      { rule: '禁止把状态色用于装饰', src: 'SW:49；WJ:48' },
      { rule: '禁止高饱和预制色罩压在叙事照片上', src: 'SG:59 不要给叙事照片叠高饱和预制色罩，靠影像亮度和黑白字造对比' },
      { rule: '禁止状态仅靠颜色表达（必须同时用文字/形状/位置/图标）', src: 'ET:172 every color carries a fixed meaning ... always also encode with text, shape, position, or icons alongside color；ET:125 meaning must never ride on color alone' }
    ]
  },

  /* ==========================================================================
     五、装饰词汇表（这是星火PPT 现在最缺的部分）
     deco 不是背景色，而是有语义、有面积上限、有出现次数上限的图形元件。
     ========================================================================== */
  deco: [
    { id: 'rule', desc: '细规则线 / 发丝线（横向分隔、标题下短线、表线）',
      when: '标题下短横线（PW 珊瑚短规则，宽度约为标题字高 2 倍，一页一次）；段落与模块之间用发丝线分组；表格只用横线不用竖线、不用斑马纹',
      avoid: '不要围成框（SG 明文：一页 1-3 条，绝不闭合成框）；不要用粗边框代替留白',
      src: 'PW:56 Coral short rule 标题下用一次、宽度约标题字高 2 倍；BG:43 细黑顶线约 2pt 满宽（白页固定装置）；BG:60 表格主要由横线规整，无斑马纹、无密集竖线；SG:57 发丝横线一页 1-3 条、绝不闭合成框；WJ:60 约 1px 竖线分隔 + 同色横向表线' },
    { id: 'title-rule', desc: '标题轴线 + 固定标题位（不是装饰，是骨架）',
      when: '每页标题必须在同一坐标；配合页眉短线/节导航',
      avoid: '不要让标题位置随版式游走；不要居中内容页大标题',
      src: 'AD:29 header/footer 必须稳定：节导航常显、固定 Source 行+页码，每个元素逐页同一坐标，翻页时不许跳动；LB:64 不要居中内容页大标题；AR:70 禁止居中标题；BC-KleinBlue L72 禁止居中标题；BG:83 禁止居中版式与对称标题' },
    { id: 'edge-geometry', desc: '贴边几何簇（条纹圆、四分之一圆、直角矩形、胶囊、三角、菱形、斜切色块）',
      when: '贴在画布边缘或四角；一页最多 1 组；用于封面/章节/收尾，或给正文页一个视觉锚点；必须触边',
      avoid: '不得平铺成背景；不得盖住正文；不得散成彩色小图标；装饰集中在角落与边缘',
      src: 'BL:52 封面用拱形/圆角照片叠条纹圆与黑色胶囊，底部角落几何锚点；BL:68 几何锚点簇（条纹圆、四分之一圆、灰圆/方块、黑胶囊/三角）每页不超过 1 组、只附在边缘或角落，且不得把条纹圆/四分之一圆平铺成背景；CC:64 对角红块出血到边缘、标准页不超过 1 个，粉方块与绿菱形只作封面偶发装饰且必须触边；BC-Memphis L183 每页一个破框几何形状、占画面 20%-40%，L184 装饰集中在角落与边缘、绝不覆盖正文' },
    { id: 'numbered-badge', desc: '编号圆 / 编号带 / 大号浅灰数字 01 02 / 三细线菜单记',
      when: '放在标题最左侧（ID，1 页 1 个）；流程图的灰色编号带（TG）；暗底要点页的大号浅灰数字（BG）；页面左上固定标记（WJ 三细线，1 页 1 次）',
      avoid: '不得当纯装饰重复；编号语义必须真实存在（顺序/步骤/章节）',
      src: 'ID:56 标题最左放编号圆（#041C2C 填充白字），通常每页 1 个；TG:62 流程图用细黑描边、灰色编号带、单向箭头；BG:71 大号浅灰数字仅在暗色要点页、从 01 编号、配加粗白色断言；WJ:60 三细线菜单记固定在左上、每页不超过一次、只作导航锚点' },
    { id: 'edge-nav', desc: '贴边导航轨（左右镜像章节导航、顶部节轨、底部点进度）',
      when: '多章节长 deck；顶部浅蓝横幅叠短节名（SW，正文页顶部一次）；左右镜像竖排章节/层级导航（SY，紧贴左右边不出血正文）；底部节名+点进度（TG，标准内容页例外为章节封面/矩阵开篇/致谢）',
      avoid: '短材料不要强加目录与章节封面（TE:78）；不要覆盖正文',
      src: 'SY:62 镜像边缘导航同时显示章节与页级、只贴左右页边、不覆盖正文；SW:61 页眉节轨在正文页顶部放一次浅蓝横幅叠短标签；TG:69 标准内容页不得省略导航页脚（章节封面、矩阵开篇、致谢例外）；TE:78 章节转场只在真正需要换节奏时出现、短材料不强加目录与章节封面' },
    { id: 'field-block', desc: '色场区块（浅色扇形/底色带，承载图表或并列内容，方角无描边）',
      when: '只用于图表底场（PW 浅绿/浅粉场）、当期列高亮（SW #D6F1FF/#C2E6FF）、结论带（BG 浅灰判定带）、引语带（LB 无边框紫引语）、区块化并列内容（CC 红/蓝硬边面板 3-4 个/页）',
      avoid: '★不得泛化成无语义功能的卡片网格（PW 明文）；不得做成浮动玻璃卡或带阴影容器（SG）；不得整页大面积填充',
      src: 'PW:56 浅色列表面板只用于并列步骤、对比行或工具项，一页 3-6 个——这是 PART A 禁卡片的一处窄例外；PW:58 不得把浅绿/浅粉面板泛化成无信息功能的卡片网格；SW:63 当期高亮用 #D6F1FF/#C2E6FF 配细 #007ACC 规则；BG:70 浅灰判定带（白页满宽、用一个加粗判断收口）；SG:57 雾白直角横带一页不超过 4 条；SG:59 不得把雾白横带做成浮动玻璃卡或带阴影容器；CC:64 硬边红/蓝面板承载并列内容、方角无描边、一页 3-4 个' },
    { id: 'verdict-band', desc: '结论带 / 收束带（把证据折成一句 takeaway 的满宽条）',
      when: '大多数页面底部（ID 明文：多数页面以底部综合条收口）；白页底部浅灰判定带；暗底行动页的全宽浅色卡',
      avoid: '一页只一条；不得成为装饰',
      src: 'ID:55 Conclude most slides with a synthesis bar at the bottom，converts the evidence above into a single takeaway；MB:62 so-what strip 翻译结论而非充当装饰；BG:70 浅灰判定带；BG:82 圆角卡片墙或均分卡片网格禁止，浅色满宽卡只作为暗底行动页的形式存在' },
    { id: 'kpi-rail', desc: '大数字专列 / KPI 竖轨',
      when: '封面或暗底要点页；右侧竖轨用一条竖线与主区分隔，大数字与灰色说明交替；金色只给最关键的 1-2 个数字',
      avoid: '横向均分的大数字行要避免变成等宽卡片（星火 kpi-row 就踩这条）；单位要缩到 50%-70% 与大数字同行，依据放下一行',
      src: 'BG:59 KPI big-number column 右侧竖轨或封面横向排、金色只给最关键的一两个数字；BG:49 大数字与单位同行、单位缩到 50%-70%、依据放下一行；BG:67 右栏 KPI 轨用一条竖线与主区隔开、大数字与灰色说明交替' },
    { id: 'watermark-type', desc: '超大浅色水印字（年份 / 机构首字母）',
      when: '封面与收尾页右侧；浅灰面板色，字号 >正文 10 倍；低频使用',
      avoid: '★不得把机构徽章放大成巨型水印（学术明确禁止）；不得当填充空白的工具',
      src: 'BG:68 Oversized light-gray watermark type 面板灰、字号超正文十倍、承载年份或机构首字母置于封面/收尾右侧、低频；AR:70 禁止把机构徽章放大成巨型水印；AR:100 禁止把徽章放大填白、半透明徽章水印' },
    { id: 'tick-marks', desc: '页边刻度线 / 章节短色线 / 页眉细线',
      when: '沿页面边缘的细刻度短线、章节色短线、固定标题基线、页码、图注；作为整套 deck 的重复母题',
      avoid: '不要每页重复大色带（AR:100 明文禁止）；母题要变体复用而非复制粘贴',
      src: 'AR:68 recurring motif 非对称实色块、章节号、页码、注释、参考文献脚注标记、沿页边的细刻度线；AR:98 recurring motif 校色短线、固定标题基线、章节名、页码、图注、参考文献脚注标记；AR:100 禁止每页重复大色带；MR:28 母题贯穿全篇：建立 1-2 个视觉母题（编号徽章、连接虚线、装饰形状），跨页型复用其变体；当页面缺少视觉锚点时先复用母题而不是引入新元素' },
    { id: 'pull-quote', desc: '引语块（无边框大字引语 + 超大引号）',
      when: '从长文中抽一条判断句放在栏底或栏侧；一页 <=1 次，绝不与图表重叠（LB）；右侧超大蓝色引号 + 细青色线（MB）；蓝色引语面板一页 <=1（BL）',
      avoid: '不得变成第二个主图；不得用色块遮住数据',
      src: 'LB:61 Borderless purple pull quote 一页最多 1 次、绝不与图表重叠；MB:62 访谈摘录总在右侧、配超大蓝色引号 + 细青色线；BL:68 蓝色引语面板每页不超过 1 个、配大白色引号与短引文' },
    { id: 'metric-capsule', desc: '指标胶囊（CAGR / 份额 / 倍数的小胶囊，紧贴图表）',
      when: '紧贴在图表旁边；细边框椭圆胶囊，每个指标最多一次',
      avoid: '不要变成第二个强调色的载体；不要满页撒胶囊',
      src: 'MB:62 Metric capsules 含 CAGR/份额/倍数、紧贴图表旁；ID:56 用细边框椭圆胶囊承载百分比/CAGR、每个指标不超过一次' },
    { id: 'caption-anchor', desc: '图注 / 直接标注 / 引线（把结论钉在图上）',
      when: '数据标签直接放柱顶/柱端/点旁（BG/MB 明文：绝不依赖图例）；拐点用引线/椭圆/圆点标出；每条图表配一句同页结论（PW）',
      avoid: '不得让图例承担结论；不得只放图不说明看图要看出什么',
      src: 'BG:60 Universal discipline 所有数据标签直接放置（柱顶/柱端/节点旁）、绝不依赖图例；MB:64 图例不得取代放在柱、点、线端上的直接标注；ID:54 用引线/椭圆/圆点标出关键点；PW:54 每张图表配同页一句规则；ET:187 每张图必须说明看什么、为什么需要看' },
    { id: 'diagram-grammar', desc: '结构图形语法（流程 / 层级 / 对比 / 因果 / 拓扑 / 状态机）',
      when: '★当关系本身才是核心信息时必须用；关系决定图形（见 relationMap）；连线必须终止在节点边缘、绝不穿过文字；扁平结构图占足够面积并参与整页构图',
      avoid: '★不得退化成一排圆角框 + 通用图标 + 细箭头；不要为了可编辑而降级；不要为显得丰富而加地图/时间轴/矩阵',
      src: 'GP:88 不得让它退化成一排圆角框、通用图标与细箭头，只是为了可编辑；GP:86 只有关系本身是核心时才用结构图、不要为显得丰富而加地图/时间轴/路线/流程图/矩阵/索引；TE:111 连接线终止于节点边缘、绝不穿过文字，交叉过多时重排/分层/拆页；GP:88 结构图应占据足够面积并参与整页构图' },
    { id: 'photo', desc: '照片 / 实拍影像（★硬需求，7 套设计系统明示）',
      when: '封面、目录、章节转场、案例开头、叙事页；整幅出血或占一半；配 9-10pt 图注与来源；先用真实可用素材',
      avoid: '★不得当文字背景或叠蒙版压字；不得铺满普通正文页；不得用插画/抽象渐变/图库图冒充；不得把高清素材缩成卡内小圆图；AI 图不得冒充历史档案/科学证据/真实数据',
      src: 'PW:56 Photography is a hard requirement，整套至少一张真人情境照片、只作满宽顶带或独立矩形；LB:61 Photography is a hard constraint，封面用一张满幅浅景深自然微距照片，内容页不得用照片替代数据证据；SG:57 Photography is a hard requirement on narrative slides，只用建筑/材料/工艺/人物/现场的高级纪实影像；SW:64 Photography is a hard requirement，但只出现在封面/章节转场/问答附录分隔页或正文页右侧约 30-45% 的图列；SY:62 Photography is a hard constraint，案例页必须有真实纪实照片或视频帧、占 1/3、2/3 或满幅，无真实素材时可将已有证据图做半调处理，但禁止图库图与通用 AI 插画；WJ:60 Photography is a hard constraint，封面与章节开篇保留满幅或右半幅实拍；MB:62 灰度静物摄影是硬需求；GP:216 不要把高质量素材缩成卡内小圆图或装饰缩略图；GP:219-220 素材来源与 AI 标注' },
    { id: 'halftone', desc: '半调 / 双色套印影像处理',
      when: '把实拍转成高对比黑白再上单色半调（SY 双色半调；BC 模板印刷风蓝+粉网点，允许 2-4px 套印偏移）；每页从满幅/有机边/圆半圆/硬矩形里只选一种裁剪，一个主逻辑',
      avoid: '不得直接放全彩照片进模板印刷风；网点尺寸要一致',
      src: 'SY:62 Two-tone halftone imagery 作背景、主视觉或栏分隔，每页从满幅/有机边/圆半圆/硬矩形里只选一种裁剪、一个主逻辑；BC-Stencil L99-102 所有照片先转高对比黑白再上蓝或粉半调、网点尺寸保持一致、允许 2-4 像素套印不准、绝不直接放全彩照片' },
    { id: 'chart-field', desc: '图表底场与去默认化（透明底 + 直接标注 + 无框）',
      when: '图表底与页面底同色（透明）；去掉默认外框、3D、渐变、重网格线、无意义图例；主轴/单位/样本定义/来源保留；实际 vs 预测用实线 vs 虚线/浅底区分并标注',
      avoid: '★不得保留默认图表样式；不得截断 y 轴夸大差异；不得让图表只能靠图例读懂',
      src: 'PW:40 Keep chart backgrounds transparent，且 PW:29 不要截断 y 轴夸大差异、明确区分相关与因果；BG:78 No y-axes, gridlines, or chart frames（坐标轴只保留基线），no chart that can only be read via its legend；BG:60 图表底与页面同色；ET:189 图表保留必要的单位、时间范围、图例、关键标签、测量口径与来源，删掉非必要的网格线、外框与装饰；LB:29 预测与历史必须视觉可分（虚线/浅底/斜纹带）并标注口径' },
    { id: 'action-close', desc: '收尾页：决策/立场 + 下一步（不是谢谢）',
      when: '每套 deck 最后一页；列出需管理层决策与支持的事项及延迟后果；或明示请求动作（批准/否决/有条件批准）与时间表',
      avoid: '★禁止以谢谢页收尾（finance/work/promotion/tech 四族明确点名）',
      src: 'SW:27 the deck must end with items requiring management decisions and support，list each item with the consequence of delay，never close with a thank-you page；LB:27 Do not end with a thank-you page；SY:26 同义；TE:79 End by returning to the decision，never replace the conclusion with a lone thank-you；BG:45 the deck closes on a decision or stance, with next actions and a timeline' }
  ],

  relationMap: [
    { relation: '时间演进 / 阶段变化', graphic: '时间轴、里程碑、前后状态', src: 'GP:92；SY:59 时间线用黑基线 + 等距圆节点，日期在上、标签在下' },
    { relation: '路径 / 传播 / 迁移', graphic: '地图、路线、流、网络', src: 'GP:93' },
    { relation: '步骤 / 机制 / 方法', graphic: '流程、泳道、输入-处理-输出', src: 'GP:94；TG:62 横向流程 + 顶部灰色编号带 + 单向箭头' },
    { relation: '对象或观点之间的差异', graphic: '并置对比、矩阵、尺度轴', src: 'GP:95；ID:63 热度表/评分矩阵' },
    { relation: '层级 / 构成 / 系统', graphic: '树形层级、架构图、分层剖面', src: 'GP:96；TE:97 嵌套或并排直角区域承载系统范围与信任/失败边界' },
    { relation: '实体 / 产品 / 纸本方法细节', graphic: '对象标注、局部放大、视觉解剖', src: 'GP:97' },
    { relation: '多事实 / 多样本', graphic: '图像矩阵、分类图、数据场', src: 'GP:98' },
    { relation: '情绪 / 观点 / 态度', graphic: '单张强影像、纯字体构图、抽象形态', src: 'GP:99' },
    { relation: '多元目标 / 阶段验收', graphic: '目标横幅 + 四列网格 + 左侧竖栏', src: 'TG:67' },
    { relation: '变化归因 / 桥接', graphic: '瀑布图/桥图（灰基线-强调增量-深色终值，虚线连接）', src: 'MB:59；SW:58' },
    { relation: '部署与失败域', graphic: '拓扑图', src: 'TE:100' },
    { relation: '状态迁移', graphic: '状态机', src: 'TE:101' },
    { relation: '验证覆盖', graphic: '分层矩阵或映射图', src: 'TE:104' }
  ],

  /* ==========================================================================
     六、分场景页序（6 个方向，对齐星火PPT 的 SKILLS）
     ========================================================================== */
  flows: {
    report: {
      label: '职场报告（汇报 / 述职 / 经营复盘）',
      src: 'SW:66-74 PART A 执行结构 + SW:75-81 页面型；WJ:54-58 同构；MR:5-9 页面纪律',
      pages: [
        { n: 'P1 结论页（封面即结论，不做通用封面语）', must: '一句话总体达成率 + 3-5 个头条指标的目标/实际/达成率；红黄绿总览或最大缺口', src: 'SW:19 第一页永远是结论；WJ:19 一句话总体达成 + 3-5 个头条指标的目标/实际；MR:6 翻开第一页就知道这一期整体怎么样' },
        { n: 'P2 核心指标 vs 目标', must: '每个指标必须同时给目标、实际、达成率；只有实际没有目标算缺陷', src: 'SW:20；WJ:20' },
        { n: 'P3 收入 / 结构分析', must: '堆叠柱+占比、当期列浅蓝高亮、合计放柱顶、CAGR 胶囊贴图', src: 'SW:79 表+图两栏页：表 55-65%、图/说明 35-45%；MB:59 堆叠柱直接标注' },
        { n: 'P4 差异归因', must: '把缺口拆成命名原因，金额之和 = 总缺口；不允许未解释残差', src: 'SW:21；WJ:21' },
        { n: 'P5 项目状态（红黄绿）', must: '完整三元组：状态灯 + 证据（进度%/里程碑）+ 纠偏动作（含责任人与日期）；红项无恢复计划算缺陷', src: 'SW:22；WJ:22；SW:78 项目进度弧轨页（左 25-30% 标题+4 条元数据，右 70-75% 三到四段引线叙事）' },
        { n: 'P6 成本与效率', must: '每个数字带单位、期间、口径；估计值标注为内部定义样例', src: 'SW:26；WJ:26' },
        { n: 'P7 下期行动（承诺而非愿望）', must: '每条含责任人、时点、预期量化影响', src: 'SW:23；WJ:23' },
        { n: 'P8 需决策与支持事项', must: '逐条列出并写明延迟的后果；★不许以谢谢收尾', src: 'SW:27；WJ:27；SW:65 不要给正文页加装饰性页脚条' }
      ],
      bannedLayouts: ['通用封面文案占位', '只有数字没有所以呢', '垂直堆叠的相同项目符号列表页', '装饰性页脚条']
    },

    business: {
      label: '商业计划（BP / 路演 / 招商）',
      src: 'BP:7 情绪曲线 + BP:17-20 节奏与章节页 + BP:3 主张被标记 + CAT:29 商业提案的读者任务',
      pages: [
        { n: 'P1 命题/宣言封面', must: '整份 deck 的最重要一句话享有被标记的特权；显示体要有海报级张力，极端对比字号/字重/字距', src: 'BP:6；BP:29' },
        { n: 'P2 痛点（不安）', must: '用一个真实问题或场景，不要大口号', src: 'BP:7 from unease (the pain point)；ET:34 用一个真实问题或场景，而不是宏大口号' },
        { n: 'P3 解决方案（希望）', must: '把结构从信息关系里拆出来：序列/对比/循环/因果，优先用结构图而非文字描述', src: 'BP:7；BP:15' },
        { n: 'P4 证据（信任）', must: '数据必须真实并有来源；每页一个主张 + 一步证据；只有最重要的那句被标记', src: 'BP:7；BP:9' },
        { n: 'P5 商业模式', must: '用命名框架（每页一个，不是松散拼贴）；序列/对比/循环/因果优先可视化', src: 'ID:21 每页用一个具名分析框架，绝不松散拼贴' },
        { n: 'P6 里程碑 / 节奏（一级公民）', must: '每一波/季/阶段都有具名节拍与阶段指标；没有节奏页的营销 deck 是不完整的', src: 'SY:21；CC:21；BP:31 轮转页型序列，绝不连续两页同一骨架' },
        { n: 'P7 结果（输出 vs 结果分开）', must: '输出（曝光、内容量）与结果（搜索提升、新客占比、售罄率）分开，结果在视觉层级上高于输出', src: 'SY:23；CC:23' },
        { n: 'P8 诉求与行动（urge）', must: '落到明确请求；★不许以谢谢收尾', src: 'BP:7；SY:26' }
      ],
      bannedLayouts: ['连续两页同一骨架', '把结构关系只写成文字', '平台截图直接用（必须重画）', '无测量语境的虚荣数字']
    },

    education: {
      label: '教育课件（教学 / 讲义 / 培训）',
      src: 'ET:31 默认学习路径 + ET:143-155 页面骨架 + ET:52-60 密度',
      pages: [
        { n: 'P1 学习路线页', must: '学习问题、章节顺序、出口能力；用短句与路径，不要长目录', src: 'ET:147' },
        { n: 'P2 概念页', must: '一个可复述的定义 + 边界/构成 + 一个直观示例或结构图；新术语不得只出现在图注里', src: 'ET:148；ET:35' },
        { n: 'P3 方法地图', must: '整体框架 + 当前步/当前模块 + 下一步展开提示', src: 'ET:149' },
        { n: 'P4 演示页', must: '输入材料 + 中间判断 + 选择依据 + 结果；把易错岔口放在同一条阅读路径上', src: 'ET:150；ET:36 展示过程与中间判断，不只是最终答案' },
        { n: 'P5 案例证据页', must: '案例角色标签（示范/对比/诊断/迁移）+ 事实材料 + 解读 + 可迁移判断 + 来源', src: 'ET:151；ET:78' },
        { n: 'P6 对比/易错页', must: '两种做法或两种状态放在同一骨架上并置 + 判断标准 + 常见错误', src: 'ET:152' },
        { n: 'P7 练习页', must: '任务说明 + 输入/场景 + 工作区 + 完成标准；答案不得藏在同一页', src: 'ET:153；ET:37 练习场景可以虚构，但必须标注为练习场景/示例材料' },
        { n: 'P8 反馈页', must: '参考答案 + 理由 + 错误定位 + 下次怎么查；答案页与题目页必须一眼可分', src: 'ET:154；ET:38' },
        { n: 'P9 迁移页', must: '清单、模板、工作辅助卡、资源、下一步动作；不要用一句口号代替迁移', src: 'ET:155；ET:39' }
      ],
      bannedLayouts: ['为了高级感把正文做成海报或留白集', '连续多页一句话 + 大留白', '用极小字号塞内容', '装饰性图片挤占主学习对象'],
      density: '正文页主内容区 >=60% 被有意义内容占据（ET:57）；正文页至少三层：学习问题/结论标题 -> 一个主展示物 -> 一层解释/任务/检查/来源（ET:56）'
    },

    activity: {
      label: '活动方案（策划 / 执行 / 营销复盘）',
      src: 'SY:8-10 PART A 创意结构 + SY:21-26 一级公民与固定字段 + CC 同构 + BC 页面语法',
      pages: [
        { n: 'P1 命题封面', must: '整年/整案单一主张；视觉母题确立（MR:28 后续复用变体）', src: 'SY:8 one annual/campaign proposition；MR:28 母题贯穿' },
        { n: 'P2 受众与市场证据', must: '受众页用漏斗、分层或受众条；人口统计必须绑定行为与价值，绝不只放裸百分比', src: 'SY:22；SY:24' },
        { n: 'P3 大创意展开（波次/章节）', must: '一章一色，一页不混两章色', src: 'SY:8；SY:65 Do not mix two chapter colors on one page' },
        { n: 'P4 节奏/排期页（一级公民）', must: '每一波/季/阶段有具名节拍 + 阶段指标；没有排期页的营销 deck 不完整', src: 'SY:21；CC:73 单线时间轴 7 节点、日期在上标签在下、红/蓝只标少数选中节点' },
        { n: 'P5 渠道与内容体系', must: '用真实影像与创意形状（撕边、拼贴、异形裁剪、签名形状）；平矩形是最后手段不是默认', src: 'SY:28；SY:30' },
        { n: 'P6 案例深潜（固定字段）', must: '语境 -> 动作 -> 数字证据 -> 结论；并行案例必须用一致、可比的字段', src: 'SY:25；CC:24' },
        { n: 'P7 结果（输出 vs 结果）', must: '结果在视觉上高于输出；每个数字带平台、时段、样本口径', src: 'SY:23；SY:20' },
        { n: 'P8 预算与分配 + 下一年方向 + 测量框架', must: '落到明年主题、总预算与分配、测量框架；★只写谢谢的收尾页算缺陷', src: 'SY:26；SY:27' }
      ],
      bannedLayouts: ['无测量语境的流量数字', '直接用第三方平台截图（必须重画）', '一页混用两个章节色', '一页超过 2 套装饰语言'],
      density: '一页一个主张；内容页连续正文不超过 3 行（SY:30）'
    },

    study: {
      label: '学习笔记（知识梳理 / 文献笔记 / 读书记录）',
      src: 'AR:124-134 学术专著式页面语法 + ET:113-118 Direction A 编辑式学习手册',
      pages: [
        { n: 'P1 封面（专著题名页式）', must: '配 35%-50% 的档案/地图/图像细节；同时放作者、机构、日期、卷期式元数据', src: 'AR:125' },
        { n: 'P2 研究问题/导读页', must: '三到五行摘要式导入；边注列地点、日期、主题、材料范围', src: 'AR:126' },
        { n: 'P3 文献综述页', must: '按时间或观点分歧组织，用细线连接学者、论点与回应/商榷关系；不要搭作者卡片墙', src: 'AR:127' },
        { n: 'P4 原始证据页', must: '左侧大图原文，右侧依次是转录、翻译、解读、出处；用同一编号连接原件与分析', src: 'AR:128' },
        { n: 'P5 实证分析页', must: '主图表占三分之二；另一侧放结论、变量描述与局限', src: 'AR:129' },
        { n: 'P6 地图与时间页', must: '一张主地图或一条主时间线；强调色只标与论证相关的地点与事件', src: 'AR:130' },
        { n: 'P7 论证页', must: '顶部一句清晰判断；下方按文本证据、视觉证据、研究者解读依次排列', src: 'AR:131' },
        { n: 'P8 结论页', must: '用连续编号的短段回答研究问题，每条附对应档案号、图号或章节号', src: 'AR:132' }
      ],
      palette: '背景用档案纸 #F1E9DA，正文墨黑 #27231F，辅助旧纸灰 #9B9489；按主题选一个强调色：批注朱 #8C3B36 或装帧墨绿 #355C52，整份只选一个，正文页面积控制 3%-8%（AR:109-110）',
      type: '封面题 48-68pt、页题 34-44pt、正文 17-20pt、长引文 21-28pt、图注脚注 9-11pt；正文行距 1.3-1.45（AR:115）',
      grid: '常用 4:8 或 5:7 不等宽，留一条窄边给日期、关键词、文号或批注；靠留白与细线组织，不用复古花边、不用卡片（AR:116）',
      bannedLayouts: ['随意倾斜的剪贴画', '低对比正文', '把档案材料当背景纹理', '历史照片无出处']
    },

    general: {
      label: '通用（任何内容）',
      src: 'TE:68 默认骨架 + AD:5-7 阅读型 deck 立场 + CAT:5-14 总纲通用规则',
      pages: [
        { n: 'P1 决策摘要 / 结论', must: '结论先行；读者 30 秒内能扫完', src: 'TE:68 当没有更好的结构时，从决策摘要 -> 目标与约束 -> 现状/问题 -> 机制/架构 -> 关键证据 -> 备选与取舍 -> 实施/验证 -> 风险与下一步开始，再按场景裁剪；SW:6 每一页必须 30 秒可扫' },
        { n: 'P2 目标与约束', must: '写清边界、依赖、成功判定标准', src: 'TE:68；TE:32-36' },
        { n: 'P3 现状 / 问题', must: '区分现状、目标态、候选方案、假设推断与已验证结果', src: 'TE:68；TE:43' },
        { n: 'P4 机制 / 架构 / 关键证据', must: '先整体后逐层展开，沿稳定坐标；不要每页重画同一张架构图', src: 'TE:74' },
        { n: 'P5 备选与取舍', must: '同一尺度、同一维度、同一坐标对比；写出收益对应的代价（性能/成本/复杂度/团队能力/厂商锁定/可观测性/迁移风险）', src: 'TE:85；TE:41' },
        { n: 'P6 实施 / 验证', must: '按真实关系排布阶段、依赖、门禁与回滚点', src: 'TE:88' },
        { n: 'P7 风险与下一步', must: '风险与缓解成对出现（风险 -> 概率/影响 -> 缓解 -> 责任人/状态）；只有风险没有缓解的页面算缺陷', src: 'TE:68；LB:23' },
        { n: 'P8 附录 / 来源', must: '可以更密，但必须靠分栏、编号与稳定行距保持可扫读', src: 'TE:89' }
      ],
      bannedLayouts: ['空洞的高可用/高性能（必须写出指标、环境、边界、依赖、取舍、失败条件与恢复路径）', '制造高潮的大字口号', '把某一份 Sample 整篇复刻', '以谢谢收尾'],
      rhythm: '交替说明页与证据页；避免连续堆叠结构相同的项目符号列表（TE:73）'
    }
  },

  /* ==========================================================================
     七、禁止项总表（按能一次判死的粒度拆开，每条带 src）
     ========================================================================== */
  forbid: [
    { id: 'F1',  group: 'A · AI 默认套路', rule: '用圆角矩形/直角卡片搭建层级与对齐（卡片的定义：不承载真实信息功能的容器）',
      ok: '状态指示、假设框、引语框、图表底场等功能性容器不算卡片；浅色列表面板是窄例外（PW:56，3-6 个/页）',
      src: 'CAT:18；PW:37；TG:37；BL:37；ID:37；MB:37；LB:37；BG:18；SY:38；SG:38；CC:38；SW:37；WJ:37；MR:17；BP:24；AD:21；AR:38；ET:24；TE:21；BC:24' },
    { id: 'F2',  group: 'A · AI 默认套路', rule: '均分构图：默认三等分、四等分、2x2 矩阵，含三栏+标题+结论这类公式化套路',
      ok: '内容结构本身要求时才可用（三个情景天然三列；正文里明确点名的框架豁免）',
      src: 'CAT:18；12 套 design.md Global Prohibitions 第 2 条；MR:19；BP:25；AD:23；AR:39；ET:25；TE:22；BC:25' },
    { id: 'F3',  group: 'A · AI 默认套路', rule: '无根据的 AI 配色：蓝紫渐变、青紫霓虹、彩虹光晕、玻璃卡片、发光描边',
      ok: '正文里明确给出的机构专属配色豁免',
      src: 'CAT:18；12 套 design.md Global Prohibitions 第 3 条；ET:26；AR:40；TE:23；BC:26' },
    { id: 'F4',  group: 'A · AI 默认套路', rule: '一页聚齐红、紫、黄、绿',
      src: 'CAT:18 it is strictly forbidden to use the AI color scheme where red, purple, yellow, and green are all gathered on one page' },
    { id: 'F5',  group: 'A · AI 默认套路', rule: '引入与整体风格冲突的元素（锐角体系里塞圆角图标或圆角矩形）',
      src: 'PW:40；TG:40；BL:40；ID:40；MB:40；LB:40；BG:18；SY:41；SG:41；CC:41；SW:40；WJ:40（12 套 design.md Global Prohibitions 第 4 条）' },
    { id: 'F6',  group: 'A · AI 默认套路', rule: '图表背景不透明、依赖默认外框/3D/渐变/重网格线/无意义图例',
      src: '12 套 design.md Global Prohibitions 第 5 条；ET:190；BG:78' },
    { id: 'F7',  group: 'A · AI 默认套路', rule: '规划区域留空（最严重的粗糙形式）',
      ok: 'PW:66 允许标题下、插图周围、页脚上方保留连续纸白，但绝不允许预留一个空容器',
      src: '12 套 design.md Global Prohibitions 第 6 条；AR:42；ET:58' },

    { id: 'F8',  group: 'B · 装饰与材质', rule: '渐变作为装饰；3D、弥散阴影、发光、玻璃拟态',
      src: 'PW:16/40 do not use 3D effects, shadows, or gradients as decoration；TG:74；BL:71 No gradients, neon, luminous borders, 3D charts, or diffuse shadows；BG:77；SY:65；SG:59；CC:67；TE:168 no noise, particles, grid-light effects, glassmorphism, or meaningless gradients' },
    { id: 'F9',  group: 'B · 装饰与材质', rule: '把照片当文字背景或叠蒙版压字；把背景照片铺满普通正文页',
      src: 'PW:58；SW:68；LB:64；SG:59' },
    { id: 'F10', group: 'B · 装饰与材质', rule: '把浅色面板/灰色面板泛化成无信息功能的卡片网格或全页卡片墙',
      src: 'PW:58；ID:58；SG:59' },
    { id: 'F11', group: 'B · 装饰与材质', rule: '散落彩色图标；图标必须落在白色圆形槽内或绑定列表项；图标不是填白的万能药',
      src: 'PW:58；AR:14 图标也不是补白的万能药，只在加图标带来明确收益时才用' },
    { id: 'F12', group: 'B · 装饰与材质', rule: '内嵌界面/截图的固有色溢出到全局配色',
      src: 'PW:58' },
    { id: 'F13', group: 'B · 装饰与材质', rule: '把条纹圆/四分之一圆/同心弧/破框几何平铺成背景或当通用装饰',
      src: 'BL:71；SW:71 Do not use concentric arcs as general decoration; the arc rail should not appear outside a project-status narrative slide' },
    { id: 'F14', group: 'B · 装饰与材质', rule: '把机构徽章/logo 放大成巨型水印、半透明水印，或凭记忆写校色、伪造机构色',
      src: 'AR:70/100 faking the school color from memory, enlarging the emblem to fill whitespace, semi-transparent emblem watermarks；BG:81 No photos, illustrations, colored icons, large textures, or logo dependence' },
    { id: 'F15', group: 'B · 装饰与材质', rule: '生成的水印、保密戳、版权行、logo 占位符',
      src: 'ID:25；MB:25 Generated decks must never include watermarks, confidentiality notices/stamps, copyright lines, or logo placeholders' },
    { id: 'F16', group: 'B · 装饰与材质', rule: '同一页混用两套以上装饰语言；或让平面矩形/圆角成为默认',
      src: 'SY:30 use one decorative language throughout, without mixing more than two decorative systems；SY:65 Rounded corners are reserved for the upper-left tab and frames around genuine vertical media，evidence panels always use square corners；CC:67；SG:28' },
    { id: 'F17', group: 'B · 装饰与材质', rule: '把高清素材缩成卡片内的小圆图或装饰缩略图',
      src: 'GP:216' },
    { id: 'F18', group: 'B · 装饰与材质', rule: '结构图退化成一排圆角框 + 通用图标 + 细箭头；用默认流程框/装饰几何冒充内容',
      src: 'GP:88；GP:217 do not pass off generic icons, default process boxes, or decorative geometry as content' },

    { id: 'F19', group: 'C · 版式与栅格', rule: '内容页大标题居中；对称式展示标题',
      ok: '封面/章节页允许居中（WJ:50 封面只有满幅照片与居中白色标题；SG:51 封面主题句与日期居中）',
      src: 'LB:64 Do not center large content-page titles；BG:83 No centered layouts or symmetric display titles: everything left-aligned, asymmetric columns；AR:70；BC-KleinBlue L72' },
    { id: 'F20', group: 'C · 版式与栅格', rule: '页眉/页脚/标题/页码逐页跳动；省略固定的来源行或页码',
      src: 'AD:29；ID:25 Fixed three-part slide furniture: source and footnote lines at bottom left, page number at bottom right; never omit these；BG:72 present on every page of the deck' },
    { id: 'F21', group: 'C · 版式与栅格', rule: '为了塞内容而把字号压到极小；用缩小字号掩盖内容过多',
      src: 'AR:41 No overly small font sizes；TE:159 先把文字压缩、拆页、调图文比，最后才小幅缩字号；ET:227；GP:113' },
    { id: 'F22', group: 'C · 版式与栅格', rule: '区域内部留白（规划 100px 只放 70px）；只填文本框不算，截图里看得到才算',
      src: 'AR:24 严禁规划 100px 的区域最后只放了 70px 内容；AR:42' },
    { id: 'F23', group: 'C · 版式与栅格', rule: '连续多页一句话 + 大留白；用留白掩盖内容不足',
      src: 'ET:58；ET:59；ET:246' },
    { id: 'F24', group: 'C · 版式与栅格', rule: '把正文做成海报或留白集；连续堆叠结构相同的项目符号列表页',
      src: 'ET:5 不要为了高级感把正文内容做成海报或留白专辑；TE:73' },
    { id: 'F25', group: 'C · 版式与栅格', rule: '密集多期表格里所有列同权重黑白处理（当期列必须用浅色列/蓝线或同等强度的定位器）',
      src: 'SW:72' },
    { id: 'F26', group: 'C · 版式与栅格', rule: '厚外框、彩虹表头、粗黑表框、斑马纹；大面积红绿填充',
      src: 'TE:130；ET:183；BG:60 tables are ruled primarily by horizontal lines，no zebra striping, no dense vertical lines' },
    { id: 'F27', group: 'C · 版式与栅格', rule: '一页塞入多个无关问题/主题，或一个基本图表占掉半幅以上宽度',
      src: 'AD:22 A single basic chart must not occupy half or more of the width; encourage laying out multiple charts or other content on one page；LB:72 not suitable for packing multiple unrelated questions onto one page' },
    { id: 'F28', group: 'C · 版式与栅格', rule: '一个数字没有单位、期间、口径；只有实际值没有目标值；只给数字不给所以呢',
      src: 'SW:20 an actual without a target is a defect；SW:29 every metric must include a So what；LB:20；BG:14' },

    { id: 'F29', group: 'D · 色彩语义', rule: '用红绿承载正负涨跌（黑金/暖玉/天蓝三家明确废弃）',
      src: 'BG:39/76；WJ:48/65；SW:49' },
    { id: 'F30', group: 'D · 色彩语义', rule: '用状态色（绿/琥珀/红）做装饰',
      src: 'SW:49；WJ:48' },
    { id: 'F31', group: 'D · 色彩语义', rule: '用强调色做整页底色；大面积强调色填充；连续多页用强调色当主背景',
      src: 'PW:48/58；SW:73；WJ:64；CC:68；BG:84 No large-area gold fills or full pages of gold type (<3% per page, one focus per page)' },
    { id: 'F32', group: 'D · 色彩语义', rule: '同一页把多个高饱和强调色并排；让次要色与主色争夺标准指标页',
      src: 'TG:78 Do not place multiple high-saturation accent colors side by side; yellow marks only one focal point, red marks only errors/risks；SW:73' },
    { id: 'F33', group: 'D · 色彩语义', rule: '内容页用大块深底 + 反白正文；把暗底散落到分析页（暗底约 1/4 且固定在总结与行动页）',
      src: 'LB:64；BG:79/80；TE:154' },
    { id: 'F34', group: 'D · 色彩语义', rule: '暗底页放复杂数据网格（暗底只承载阶段判断、执行摘要与决策请求）',
      src: 'BG:79' },
    { id: 'F35', group: 'D · 色彩语义', rule: '只用颜色表达状态而不配文字/形状/位置/图标',
      src: 'ET:172；ET:125；TE:156 关键状态必须用文字、线型或形状额外区分' },
    { id: 'F36', group: 'D · 色彩语义', rule: '把附录专用的交替色带、小字密度、衬线表字体带进正文叙事页',
      src: 'SG:59 Do not bring #CCEDFF table bands, small-type appendix density, or Times New Roman into primary narrative slides' },

    { id: 'F37', group: 'E · 内容与证据', rule: '编造数据、引用、客户案例、实验结果或来源；缺材料时不标注占位/假设/待补',
      src: 'CAT:17；LB:22；TE:51；GP:114' },
    { id: 'F38', group: 'E · 内容与证据', rule: '数字脱离单位/时点/口径；无出处的数字放在主视觉区',
      src: 'LB:20/29；SW:26；BG:14' },
    { id: 'F39', group: 'E · 内容与证据', rule: '只有图例没有直接标注；图表无法脱离正文读懂',
      src: 'MB:64；ID:23/54；BG:60；LB:26' },
    { id: 'F40', group: 'E · 内容与证据', rule: '截断 y 轴夸大差异；不区分相关与因果',
      src: 'PW:29；TG:29；BL:29' },
    { id: 'F41', group: 'E · 内容与证据', rule: '以谢谢页收尾（四族明确点名）；或用大字口号制造高潮',
      src: 'SW:27；LB:27；SY:26；TE:79；TE:77' },
    { id: 'F42', group: 'E · 内容与证据', rule: '用单点 IRR 代替情景区间；估值页没有敏感性表；没有锚点（可比公司/先例交易/DCF 交叉验证）',
      src: 'LB:21；BG:14' },
    { id: 'F43', group: 'E · 内容与证据', rule: '只有风险没有缓解；差异页有未解释的残差；红项没有恢复计划',
      src: 'LB:23；SW:21/22；WJ:21/22' },
    { id: 'F44', group: 'E · 内容与证据', rule: '虚荣数字没有测量语境（平台、时段、样本范围）',
      src: 'SY:20；CC:20' },
    { id: 'F45', group: 'E · 内容与证据', rule: 'AI 生成的图冒充历史档案、科学证据或真实数据；为档案感伪造统计、坐标、期号、出版信息',
      src: 'GP:220 AI images must not pose as historical archives, scientific evidence, or real data. Label them AI-generated illustration when necessary；GP:114' },
    { id: 'F46', group: 'E · 内容与证据', rule: '把档案材料当背景纹理；历史照片没有出处',
      src: 'AR:136' },

    { id: 'F47', group: 'F · 字体', rule: '字体名不精确一致（大小写与空格不同），导致模型无法正确命中',
      src: 'FT:8 make sure font names are exactly identical, including capitalization and spaces；LF 全表给出规范名到实装名的映射' },
    { id: 'F48', group: 'F · 字体', rule: '为了模仿某份样本强塞不支持中文的字体',
      src: 'ET:165 Do not force in a font that does not support Chinese just to imitate a sample' },
    { id: 'F49', group: 'F · 字体', rule: '一套 deck 混用超过 2 个正文字族；或混入衬线/手写/装饰展示字（模板已明确单一无衬线时）',
      src: 'TE:158 one deck usually uses no more than two body-type families；SY:65 Do not add serif, handwritten, or decorative display type' },
    { id: 'F50', group: 'F · 字体', rule: '只用单一无衬线通篇（暖玉模板明确要求正文保留衬线阅读层）',
      src: 'WJ:63 Do not use only sans-serif type throughout the deck; body paragraphs must retain a Cambria-style serif reading layer' },
    { id: 'F51', group: 'F · 字体', rule: '把 Noto Sans SC 当默认中文首选',
      src: 'FT:31 Noto Sans SC ... Because it is so widely used, use it as little as possible；FT:30 推荐 MiSans' },
    { id: 'F52', group: 'F · 字体', rule: '用极小字号塞满信息',
      src: 'AR:41；GP:113' },

    { id: 'F53', group: 'G · 动画', rule: '默认给整套 deck 加动画；同一元素连续叠多个强调效果；用强调效果装饰全页',
      src: 'AT:107 默认不加动画：Page.animations 省略是常态，用户明确要求或现场演示才加，每页保持 1-3 个点击组；AT:111 强调效果用于指出重点、不用于装饰全页，同一元素不连续叠多个强调效果' },
    { id: 'F54', group: 'G · 动画', rule: '一个点击推进多个主张/学习步骤；核心指标、当前状态、待确认项因动画而被隐藏',
      src: 'MR:9；BP:8 each click should advance only one claim or evidence step；ET:33；AD:9；TE:76' },

    { id: 'F55', group: 'H · 模板使用纪律', rule: '整篇复刻某一份 Sample；把参考样本当默认模板',
      src: 'TE:172 Samples are only for extracting mechanisms; wholesale replication is forbidden；TE:195；GP:5；ET:5' },
    { id: 'F56', group: 'H · 模板使用纪律', rule: '把多个样本的母题、字体、卡片、配色缝在一起',
      src: 'ET:95 Form one main system plus several page-type variants; do not stitch together the motifs, fonts, cards, and colors of multiple samples；ET:181' },
    { id: 'F57', group: 'H · 模板使用纪律', rule: '继承样本的品牌、照片、人物、具体文案、专有颜色值与专属母题',
      src: 'ET:104 Objects that cannot be inherited: the sample brands, photos, characters, specific copy, proprietary color values, and decorative motifs' },
    { id: 'F58', group: 'H · 模板使用纪律', rule: '一份样本借用超过 2-3 个互相兼容的特征；借用后不给颜色与组件重新命名语义',
      src: 'ET:107' }
  ],

  /* ==========================================================================
     八、字体落地建议（设计选型读 FT，本地命中读 LF）
     ========================================================================== */
  fonts: {
    note: 'fonts.md 给规范名，local-fonts.md 给实装名；导出必须写实装名。',
    roles: [
      { role: '中文正文/标签（默认）', spec: 'MiSans', install: 'MiSans', src: 'FT:30 MiSans 干净现代、可变字重、屏幕渲染极佳；LF:14 默认中文首选' },
      { role: '中文正文（避免）', spec: 'Noto Sans SC', install: 'Noto Sans SC / 思源黑体 CN', src: 'FT:31 use it as little as possible' },
      { role: '中文标题（衬线）', spec: '思源宋体', install: '思源宋体 CN', src: 'FT:32；LF:16 别名 Noto Serif SC' },
      { role: '拉丁正文/数字', spec: 'Liter', install: 'Liter', src: 'FT:16 科技、产品；LF:36' },
      { role: '拉丁标题（衬线）', spec: 'Unna / Oranienbaum', install: 'Unna / Oranienbaum', src: 'FT:21 文学、出版、学术；FT:18 文化、艺术、时尚' },
      { role: '结构/图表标签', spec: 'QuattrocentoSans', install: 'Quattrocento Sans', src: 'FT:19 学术、企业、教育，小字号仍清晰' },
      { role: '代码/等宽（需 customFonts 引入）', spec: 'JetBrains Mono', install: 'JetBrains Mono', src: 'FT:51 内置列表没有等宽，通过 customFonts 引入 JetBrains Mono；TE:158；TG:58' },
      { role: '中文回退', spec: '—', install: 'Microsoft YaHei / SimHei / SimSun', src: 'LF:51' }
    ],
    sparkCurrentProblem: {
      rule: '星火PPT 现有 --serif 三层回退在 Windows 上大概率全部落空',
      detail: 'index.html L16 的 --serif 依次是 Noto Serif SC、Songti SC、STSong，这三个名字都是 Noto/macOS 字体名。Windows 上通常未安装，衬线标题实际会落到浏览器默认衬线（多半是宋体或 Times New Roman）。',
      fix: '补上 LF:16 的实装名：思源宋体 CN / SimSun / Microsoft YaHei，并按 F47 保持名字精确一致。'
    }
  },

  /* ==========================================================================
     九、与星火PPT 现状的冲突清单（★这块是给主公看的最重要产出）
     核对面：static/index.html 的 TPL / SKILLS / LAYOUTS / .page CSS / theme-t1..t12 / DESIGN_RULES_JS
     ========================================================================== */
  conflicts: [
    { id: 'X1', severity: '致命', topic: '整套 deck 没有任何图形装饰词汇，也没有图片来源',
      now: '12 套模板的视觉差异只有 4 个变量：背景渐变、标题字族/字重/字距、列表标记几何（5 种）、装饰条（rule/hairline/block/none）。全站没有 image 字段、没有 img 标签、没有图表绘制、没有几何簇/编号圆/色场/引线。',
      spec: '7 套设计系统把影像写成 hard requirement：PW:56 整套至少一张真人情境照片；LB:61 封面必须一张满幅浅景深照片；SG:57 叙事页必须用建筑/材料/人物/现场纪实影像；SW:64、SY:62、WJ:60、MB:62 同义。deco 词表另有 16 类非影像装饰元件。',
      fix: '先补 deco 词表（design-tokens.js 的 deco 数组），再补照片槽位与图表绘制；这两件是图样的全部来源。',
      src: '对照 index.html L177-182、L569-660、L102-108、L527-538；规范 PW:56 / LB:61 / SG:57 / SW:64 / SY:62 / WJ:60 / MB:62' },
    { id: 'X2', severity: '高', topic: 't5 紫雾星海 = 被点名禁止的紫蓝渐变',
      now: 'index.html L181：.theme-t5 背景 linear-gradient(160deg,#2a1b3d,#3d235e 55%,#241637)，.sw5 同色系。',
      spec: 'CAT:18 与 12 套 design.md 的 Global Prohibitions 第 3 条逐字禁止 blue-purple gradients（蓝紫渐变）。',
      fix: '把 t5 换掉，或至少去掉紫蓝渐变、改成实色底 + 一个强调色。',
      src: 'index.html L181/L107；CAT:18' },
    { id: 'X3', severity: '高', topic: '12/12 模板用整页线性渐变当身份；8/12 是深底反白正文',
      now: 'L177-L182 + L569-L660：t1/t3/t4/t5/t6/t7/t8/t10 共 8 套是深底，且内容页用反白正文；12 套的主题背景全部是 linear-gradient；标题装饰条也用了 linear-gradient（L251）。',
      spec: 'LB:64 Do not use large dark backgrounds with reversed body text on content pages；BG:79/80 暗底页约 1/4、固定在总结与收尾行动页、不得散落到分析页；TE:154 审阅、印刷与长文阅读通常用浅底；BL:71 禁止渐变（背景渐变属装饰性渐变，与 PW:40 不得用渐变作为装饰冲突）。',
      fix: '深底模板压到 <=1/4 并只用于总结/收尾页；普通内容页改浅底；身份靠 deco 母题而不是整页渐变。',
      src: 'index.html L177-182、L569-660、L251；LB:64；BG:79-80；TE:154；BL:71；PW:40' },
    { id: 'X4', severity: '高', topic: '12 个版式里 4 个是均分构图，且提示词自己禁止均分',
      now: 'L279 .twocol-body 用 1fr 1fr；L289 .lgrid 用 repeat(auto-fit,minmax(190px,1fr))；L295 .kpi-row 用 repeat(auto-fit,minmax(150px,1fr))；L318 .cmp 用 1fr 1px 1fr。同时 DESIGN_RULES_JS L1091 写着不要用每页都三张等宽卡片这种形式、L1092 写着少用均分——提示词禁的东西，引擎自己的版式就是那个东西。',
      spec: 'CAT:18 与全部 12 套 design.md 禁止默认均分；规范明文的非对称比例：45:55（PW）、38-45:45-52（TG）、64-72:28-36（ID）、55-65:35-45（SW）、3:9/4:8/5:7（AR）、2:8/3:7（BC）。',
      fix: '把 two_col 改成 45:55 或 4:8，cmp 改成 4:6 或 5:7，kpi-row 改成非等宽（首个或末个大 1.3-1.5 倍），lgrid 至少给两种列宽变体。',
      src: 'index.html L279/289/295/318/L1091-1092；CAT:18；PW:50；TG:58；ID:50；SW:52；AR:53/116；BC-KleinBlue L53' },
    { id: 'X5', severity: '高', topic: '没有 12 列栅格，标题是 max-width:88% 的自由宽度，标题位随版式游走',
      now: 'L187 只定义了 --gutter:7.368cqw；L250 .pt 用 max-width:88%；各版式自己定 grid-template-columns。没有栏基准，标题与正文不共用左轴。',
      spec: 'BG:42 栅格归为 12 列；SY:53 12 列基准；AR:53 十二列栅格；BC-KleinBlue L52 十二列；AD:29 每个元素逐页同一坐标、翻页时不许跳动；LB:64 内容页标题不得居中（要左对齐轴线）。',
      fix: '引入 12 列 + 4% gutter（LB:52），标题左轴与正文左轴共用同一列线；标题宽度改成跨列（如 8/12 或 10/12），不要用 88% 拍脑袋。',
      src: 'index.html L187/250；BG:42；SY:53；AR:53；AD:29；LB:52' },
    { id: 'X6', severity: '高', topic: '模块小标题与正文几乎同号，层级只剩字重',
      now: '以 960px 折算（1cqw=9.6px）：--ts-body=1.974cqw=19px；.tc-col h4=2.105cqw=20.2px（1.06x）；.zz-h=2.105cqw=20.2px（1.06x）；.step-t=1.974cqw=19px（1.00x）；.tl-h=1.974cqw=19px（1.00x）；.lcell p=1.842cqw=17.7px（0.93x，正文比它还大）。',
      spec: '规范给模块小标题的区间是 1.5-2x：SY:56 模块题与数据句 30pt vs body 20pt = 1.5x；LB:55 模块题与引语 18-20pt vs body 10pt = 1.8-2x；WJ:52 模块题 8-12pt vs 正文 8pt。indigo 另有 1.1-1.25x 的副标题层。',
      fix: '按 design-tokens.js 的 type.heading（1.5x）与 type.subtitle（1.17x）新建两层；正文统一到 18px（1.875cqw）。',
      src: 'index.html L187/285/291/306/314/336；LB:55；SY:56；WJ:52；ID:52' },
    { id: 'X7', severity: '高', topic: '内容页没有副标题/口径行——规范要求每页都有',
      now: '幻灯片级只有 title + content + note；没有 subtitle 槽位（只有 deck 级 subtitle）。内容页正文直接从标题跳到条目。',
      spec: 'ID:19 Every content slide title must be a complete assertion, followed by a one-line scope/method subtitle explaining what the slide covers and how to read it；MB:19 同义；LB:19 同义；ID:52 副标题 1.1-1.25x。',
      fix: '给幻灯片对象加 subtitle 槽位，并在内容页固定渲染为标题下的口径行（type.subtitle，1.17x，次级灰）。',
      src: 'index.html L3840（state.slides 构造）与 DESIGN_RULES_JS L1079-1099；ID:19/52；MB:19；LB:19' },
    { id: 'X8', severity: '中', topic: '没有来源/依据页脚；只有页码',
      now: 'L249 .pno 只有右下页码；.pnote 是收束句不是来源行。',
      spec: 'ID:25 source and footnote lines at bottom left, page number at bottom right; never omit these；MB:25 同义；BG:72 present on every page of the deck；SW:55 脚注 1-3 行；WJ:50；SG:51；LB:29 把数据来源、口径与日期范围放在每页底部小灰字。',
      fix: '新增 footerLeft 槽位（来源/口径/期间，type.note，次级灰），与 .pno 组成 footer band（design-tokens.js 的 frame.footerBand）。',
      src: 'index.html L249/L252；ID:25；MB:25；BG:72；SW:55；WJ:50；SG:51；LB:29' },
    { id: 'X9', severity: '中', topic: '封面/金句/封底居中，与内容页禁居中的边界没划清',
      now: 'L257 .page.cover 居中；L264 .page.closing 居中；L268 .page.quote 居中。',
      spec: '封面与章节页的居中是被允许的（WJ:50 封面只有满幅照片与居中白标题；SG:51 封面主题句与日期居中）；但内容页大标题必须左对齐、非对称（LB:64；BG:83；AR:70；BC L72）。',
      fix: '规则改成仅 cover / closing / quote / 章节页允许居中，其余版式标题强制左对齐且共享同一左轴。',
      src: 'index.html L257/264/268；WJ:50；SG:51；LB:64；BG:83；AR:70；BC-KleinBlue L72' },
    { id: 'X10', severity: '中', topic: '负空间不受控：.pnote 用 margin-top:auto 顶到底，正文区可能中空',
      now: 'L252 .pnote 用 margin-top:auto，正文页内容少时会在正文与收束句之间形成一个大连通空洞（验收官渲染出的 8 页就是这个观感）。',
      spec: 'F7 禁止规划区域留空（12 套 Global Prohibitions 第 6 条）；AR:24 规划 100px 只放 70px；ET:57 主内容区 >=60% 被有意义内容占据；PW:66 只允许标题下/插图周围/页脚上方有连续纸白，且绝不允许预留空容器。',
      fix: '正文容器改成 flex:1 且内容按 bodyTop 到 bodyBottom（26%-90%）分布；内容不足时按 ET:60 加可复述定义/例子/检查问题/下一步，而不是留白。',
      src: 'index.html L252；CAT:18；AR:24；ET:57/60；PW:66' },
    { id: 'X11', severity: '中', topic: '--serif 三层回退在 Windows 上全部落空',
      now: 'L16 --serif 依次是 Noto Serif SC、Songti SC、STSong，三个名字都是 Noto/macOS 字体名。',
      spec: 'LF:16 中文本体实装名是思源宋体 CN（别名 Noto Serif SC）；LF:51 中文回退建议 Microsoft YaHei / SimHei / SimSun。',
      fix: '补实装名：思源宋体 CN、SimSun、Microsoft YaHei，最后 serif。',
      src: 'index.html L16；LF:16/51' },
    { id: 'X12', severity: '低', topic: '默认中文字体选了规范明确说尽量少用的 Noto Sans SC',
      now: 'L17 --sans 首选 Noto Sans SC。',
      spec: 'FT:31 Noto Sans SC ... Because it is so widely used, use it as little as possible；FT:30 推荐 MiSans 作默认中文首选。',
      fix: '改成 MiSans、Microsoft YaHei 打头，把 Noto Sans SC 降为回退。',
      src: 'index.html L17；FT:30/31' },
    { id: 'X13', severity: '低', topic: '标题短线与时间轴圆点用了渐变/阴影',
      now: 'L251 .phr 与 L260 .cover .cb 用 linear-gradient(90deg,var(--tk),transparent)；L305 .tl-item::before 用 box-shadow 光圈。',
      spec: 'PW:40 / BL:71 / BG:77 / SY:65 / CC:67 / TE:168 禁渐变装饰与弥散阴影（4px 光圈属轻量阴影）。',
      fix: '短线改实色，圆点改 1px 描边环或直接去掉光环。',
      src: 'index.html L251/260/305；BL:71；BG:77；TE:168' },
    { id: 'X14', severity: '合规（不用改）', topic: '星火PPT 的版式已经不用圆角卡片——这条是对的，别误伤',
      now: 'L280 .tc-col、L290 .lcell、L296 .kpi-cell、L319 .cmp-col 都是 background:none + border-top:2px solid；L455 --mk-radius:0；L488 --deco-r:0。源码注释 L288 也写了细线 + 序号 + 留白（取代圆角卡片）。',
      spec: 'F1 禁止用圆角卡片搭层级；替代方案正是线、留白、字号、字重差（CAT:18）。',
      fix: '无需修改。后续新增 deco 时保持方角（PW:40 / BG:83 / SG:59 / CC:67 都要求方角与无阴影）。',
      src: 'index.html L280/290/296/319/L455/L488/L288；CAT:18；PW:40；BG:83；SG:59；CC:67' }
  ],

  /* ==========================================================================
     十、密度底线（每页模块数的可执行区间）
     ========================================================================== */
  density: [
    { pageType: '论证/说明页', range: '3-5 个证据或解释模块（源为竖版，16:9 新稿取 2-4）', src: 'PW:66 竖版论证页通常 3-5 个模块，新 16:9 稿每页 2-4 个模块、每块约 40-90 字当量' },
    { pageType: '列表/工具页', range: '3-6 个同级步骤；每项 2-4 条子弹、每条 8-22 字当量', src: 'PW:56/62；TG:90' },
    { pageType: '图表页', range: '0-1 张主图（复杂页最多再 +1-2 张微图）；不给每根柱都加标签', src: 'PW:66 多数页 0-1 张主图、绝不做多图仪表盘；BL:81；LB:75' },
    { pageType: '表格页', range: '1 张主表 + 不超过 1 张辅助图；表 15-30 行属于附录页', src: 'SW:84 表页用 1 张主表 + 不超过 1 张辅助图' },
    { pageType: '矩阵页', range: '固定四列 + 4-5 状态行；每格 1-2 句短陈述或 1 个状态符', src: 'TG:90' },
    { pageType: '流程页', range: '1 条主流 + 3-6 个节点 + 0-1 个注记', src: 'TG:90；ID:52 flow 3-6 节点' },
    { pageType: '经营结论页', range: '2 个主区域 + 4-8 个独立证据块', src: 'SW:84' },
    { pageType: '工作/BP 内容页', range: '1 个主题 + 2-4 个支撑模块；结论 5 秒内可见', src: 'SW:29；WJ:29' },
    { pageType: '课件正文页', range: '主内容区 >=60% 被有意义内容占据；三层结构', src: 'ET:57/56' },
    { pageType: '促销内容页', range: '每页只传达一个主张；连续正文不超过 3 行；0 或 1 张图', src: 'SY:30 continuous body copy on content slides must not exceed 3 lines；SY:74 源 deck 常规图表数为 0' }
  ]
};
