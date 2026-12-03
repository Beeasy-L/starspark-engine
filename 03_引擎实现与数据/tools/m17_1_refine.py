# -*- coding: utf-8 -*-
"""M17.1 长课内容与舞台字号整备：只改文案、演员字号与少量图内标签，不改时间线。

⚠️ 一次性补丁，非幂等：重跑会把演员字号二次放大。
⚠️ 最终版另含手工修订（二次 s2 轨迹图、牛顿 s3 五字段拆分、牛顿 s6 四行对照），
   这些修订不在本脚本内；如需重跑，必须先回退三份 IR 到 v3.0-m17.0-animation。
"""
import json, pathlib, copy

ROOT = pathlib.Path(__file__).resolve().parents[1]
SAMPLES = ROOT / 'samples' / 'm12'

PATCHES = {
    'm12_pythagoras_long.ir.json': {
        's1': {
            'variant': {
                'coverLead': '从一根 12 结绳，到 a²+b²=c²；今天不只背公式，要能证明、能判断、能用。',
                'coverTags': ['20 页', '6 段', '3 个实验', '可离线'],
            }
        },
        's3': {
            'variant': {
                'heading': '先做三件事：折、拼、判',
                'lead': '折出直角，拼出面积，判断一个三角形是不是直角。',
                'points': [
                    {'title': '折一次', 'body': '12 个等距结，拉成 3-4-5；最长边对面就是 90°。'},
                    {'title': '拼一次', 'body': '两个小正方形拆成 4 个三角形，刚好填进 c²。'},
                    {'title': '判一次', 'body': '量三边算 a²+b²；等于 c² 才是直角，差 1% 也要警惕。'},
                ],
                'aside': '先动手，再解释；每一步都要能复述给别人听。',
            }
        },
        's4': {
            'variant': {
                'heading': '三个问题，先猜再证',
                'lead': '为什么平方？为什么是这两条？反过来一定成立吗？',
                'points': [
                    {'title': '为什么平方', 'body': '长度放大 2 倍，面积放大 4 倍；平方量的是面积，不是长度。'},
                    {'title': '为什么是这两条', 'body': '直角边围出两个小正方形；斜边正方形必须由它们拼满。'},
                    {'title': '反过来呢', 'body': '5-12-13 满足平方和，它一定是直角；2-3-4 不满足，就不是。'},
                ],
                'aside': '先写下你的猜测，再用下一段动画打脸或点头。',
            }
        },
        's8': {
            'variant': {
                'heading': '3、4、5 之外，还有哪些整数组',
                'stageTitle': '先看放大，再找本原组',
                'lead': '3-4-5 乘整数能造出一串；5-12-13 不是任何组的整数倍。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 种子组', 'text': '3-4-5：9+16=25，最小本原组。'},
                    {'at': 1400, 'kicker': '02 · 整体放大', 'text': '每条边乘 2：6-8-10；乘 3：9-12-15。'},
                    {'at': 2200, 'kicker': '03 · 换一颗种子', 'text': '6-8-10 只是放大；5-12-13 才是新组。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 本原组', 'position': 'center', 'compact': True,
                    'formula': '3-4-5 / 5-12-13 / 8-15-17 / 7-24-25',
                    'takeaway': '整体放大只复制旧组；互素的种子才造出新组。',
                },
                'caption': '6-8-10 是 3-4-5 的影子；5-12-13 才是新朋友。',
            }
        },
        's9': {
            'variant': {
                'heading': '工匠量直角：6 和 8，斜边该多长',
                'stageTitle': '平方、相加、开方',
                'lead': '把 6 m、8 m 当两条直角边；斜边算出来是 10 m，量到 10.2 m 就要返工。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 认边', 'text': '两条直角边 6 m、8 m，斜边是 c。'},
                    {'at': 900, 'kicker': '02 · 平方', 'text': '6²=36，8²=64；单位是平方米。'},
                    {'at': 2200, 'kicker': '03 · 相加', 'text': '36+64=100，正好是斜边正方形面积。'},
                    {'at': 2800, 'kicker': '04 · 开方', 'text': '√100=10；现场量到 10.2 m，说明角没成 90°。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 求斜边', 'position': 'center', 'compact': True,
                    'formula': 'c = √(6²+8²) = 10 m',
                    'takeaway': '平方和算的是面积；开方才回到长度。',
                },
                'caption': '会算 10 不够，还要知道 10.2 意味着什么。',
            }
        },
        's10': {
            'variant': {
                'heading': '已知斜边 15，另一直角边怎么求',
                'stageTitle': '从斜边正方形里减',
                'lead': '脚手架斜撑长 15 m，一端离地 9 m；求另一端到墙的距离。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 认边', 'text': '斜边 15 m，直角边 9 m，求 b。'},
                    {'at': 900, 'kicker': '02 · 先减', 'text': '15²=225，9²=81；225−81=144。'},
                    {'at': 2100, 'kicker': '03 · 剩下', 'text': '144 是 b²，不是 b；别停在 144。'},
                    {'at': 3000, 'kicker': '04 · 开方', 'text': 'b=√144=12 m；距墙 12 m。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 求直角边', 'position': 'center', 'compact': True,
                    'formula': 'b = √(15²−9²) = 12 m',
                    'takeaway': '已知斜边求直角边用减；最后一步必须开方。',
                },
                'caption': '9-12-15 是 3-4-5 放大 3 倍；现场尺寸也按同一关系。',
            }
        },
        's13': {
            'variant': {
                'heading': '三组数据，先别急着下结论',
                'stageTitle': '三组都成立，但还不是证明',
                'lead': '3-4-5、6-8-10、5-12-13 都满足；数据只能支持，不能代替证明。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 种子', 'text': '3-4-5：9+16=25。'},
                    {'at': 900, 'kicker': '02 · 放大', 'text': '6-8-10：36+64=100，是上一组乘 4。'},
                    {'at': 1800, 'kicker': '03 · 新种子', 'text': '5-12-13：25+144=169。'},
                    {'at': 3000, 'kicker': '04 · 定格', 'text': '再测 100 组也只是一百个样本；面积拼图才是证明。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 数据与证明', 'position': 'center', 'compact': True,
                    'formula': 'a²+b²=c²',
                    'takeaway': '数据给你信心，面积给你理由。',
                },
            }
        },
        's15': {
            'variant': {
                'heading': '一张纸，带走勾股定理',
                'formulaKicker': '一句话 + 一个例子',
                'formula': 'a² + b² = c²',
                'formulaNote': 'c 是直角对面的斜边；已知斜边求直角边，用减法。',
                'points': [
                    {'title': '条件', 'body': '先有 90°；没有直角，平方和没有资格出场。'},
                    {'title': '理由', 'body': '大正方形 (a+b)² 减去 4 个 ½ab，剩下 c²。'},
                    {'title': '算法', 'body': '求斜边相加，求直角边相减；最后一步都开方。'},
                ],
                'closing': '能判断，才算会用。',
                'workedLabel': '例题 · 加与减',
                'worked': '6、8 → c=√(36+64)=10；15、9 → b=√(225−81)=12。',
                'caption': '公式只有一行，条件、证明、用法各一条。',
            }
        },
        's16': {
            'variant': {
                'heading': '把证明讲给同桌听',
                'lead': '不许说“书上就是这么写的”；按三步讲，每步都要有图。',
                'figure': 'area',
                'points': [
                    {'title': '先摆外框', 'body': '画边长 a+b 的大正方形，面积 (a+b)²=a²+2ab+b²。'},
                    {'title': '再放四个三角形', 'body': '四个 ½ab 拼在四角，中间留下边长 c 的四边形。'},
                    {'title': '最后相减', 'body': '(a²+2ab+b²)−2ab=a²+b²；中间又是 c²，所以 a²+b²=c²。'},
                ],
                'aside': '讲不清哪一步，就回到那一张图，不要背句子。',
                'caption': '证明不是背结论，是让面积一块一块对上。',
            }
        },
        's19': {
            'variant': {
                'heading': '记住动作，不是句子',
                'quote': '看到三角形，先找直角；直角对面才是斜边；求斜边用加，求直角边用减。',
                'author': '星火课堂',
                'source': '勾股定理 · 收束',
                'note': '公式忘了一半，这套动作还能把你拉回来。',
            }
        },
        's20': {
            'variant': {
                'heading': '今晚三次：量、讲、判',
                'lead': '每次 5 分钟，做完在纸上留一个数。',
                'points': [
                    {'title': '量一次', 'body': 'A4 纸 29.7 cm × 21.0 cm，对角线应约 36.37 cm；量完算误差。'},
                    {'title': '讲一次', 'body': '用 (a+b)²−4×½ab 讲面积证明，不许看讲义。'},
                    {'title': '判一次', 'body': '3-4-6 不是直角：9+16=25≠36；再用 5、12、13 验证一次。'},
                ],
                'aside': '下一课：逆定理与两点间距离。',
            }
        },
    },
    'm12_quadratic_long.ir.json': {
        's1': {
            'variant': {
                'coverLead': '从篮球轨迹到卫星锅；三个字母如何控制一条曲线，今天一次看懂。',
                'coverTags': ['19 页', '6 段', '1 个实验', '可离线'],
            }
        },
        's2': {
            'variant': {
                'heading': '篮球出手后，最高点在哪',
                'quote': 'h(t)=−5t²+20t+2：2 秒到最高 22 米，约 4.1 秒落地。',
                'author': '星火课堂',
                'source': '二次函数 · 从一条真实轨迹开始',
                'note': '先看一条轨迹怎么被三个参数控制，再决定式子怎么写。',
            }
        },
        's4': {
            'variant': {
                'heading': '三个字母，各管一件事',
                'stageTitle': 'a 管开口；b 管轴；c 管截距',
                'lead': '同一个 y=x²+bx+c，每次只改一个参数，其他两个锁死。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 原图', 'text': 'y=x²：顶点 (0,0)，对称轴 x=0。'},
                    {'at': 1300, 'kicker': '02 · 只动 a', 'text': 'a 从 1 到 −1：开口翻面；顶点不动。'},
                    {'at': 2300, 'kicker': '03 · 只动 b', 'text': 'b 从 0 到 −4：对称轴 x=−b/(2a) 从 0 移到 2。'},
                    {'at': 3300, 'kicker': '04 · 只动 c', 'text': 'c 从 0 到 3：整条曲线向上 3 格，截距变 3。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 参数分工', 'position': 'center', 'compact': True,
                    'formula': 'a 管开口；b 管对称轴 x=−b/(2a)；c 管截距 (0,c)',
                    'takeaway': '一次只动一个，图像变化才归因清楚。',
                },
                'caption': '三个字母不是三个装饰，是三根控制杆。',
            }
        },
        's6': {
            'variant': {
                'heading': '先画图：五个点定一条抛物线',
                'stageTitle': '顶点、两根、截距、对称点',
                'lead': '不急着配方；先读五个点，图就不会画歪。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 标准式', 'text': 'y=x²−4x+3；a=1>0，开口向上。'},
                    {'at': 900, 'kicker': '02 · 顶点', 'text': '对称轴 x=2；顶点 (2,−1)。'},
                    {'at': 1800, 'kicker': '03 · 两根', 'text': 'y=0：x=1、x=3；Δ=16−12=4。'},
                    {'at': 2600, 'kicker': '04 · 截距与对称点', 'text': 'x=0 得 y=3；关于 x=2 的对称点是 (4,3)。'},
                ],
                'freeze': {
                    'at': 4500, 'kicker': 'FREEZE · 五点定图', 'position': 'center', 'compact': True,
                    'formula': '顶点 (2,−1)；根 (1,0)(3,0)；截距 (0,3)；对称点 (4,3)',
                    'takeaway': '五点连成骨架；配方只是另一种读法。',
                },
                'caption': '先把图画对，再谈式子怎么变。',
            }
        },
        's7': {
            'variant': {
                'heading': '只动 |a|：开口变胖变瘦',
                'stageTitle': '符号锁住，只改绝对值',
                'lead': '先固定 a 的符号，只改 |a|；顶点和对称轴都不许动。',
                'predict': '|a| 越大，开口越窄；顶点仍是 (0,0)。',
                'params': {'a': 1, 'b': 0, 'c': 0, 'showGrid': True, 'compare': True},
                'caption': '比较 y=x²、y=2x²、y=0.5x²：同一个顶点，不同胖瘦。',
            }
        },
        's8': {
            'variant': {
                'heading': '三种写法，三副眼镜',
                'stageTitle': '同一条曲线，三种写法',
                'lead': '同一条 y=x²−4x+3：一般式看 c=3；顶点式看 (2,−1)；交点式看 x=1,3。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 一般式', 'text': 'y=x²−4x+3；x=0 得 c=3，截距直接读。'},
                    {'at': 2000, 'kicker': '02 · 顶点式', 'text': 'y=(x−2)²−1；顶点 (2,−1) 直接露出来。'},
                    {'at': 2600, 'kicker': '03 · 交点式', 'text': 'y=(x−1)(x−3)；与 x 轴交于 1 和 3。'},
                    {'at': 2800, 'kicker': '04 · 同一函数', 'text': '三种写法展开都回到 x²−4x+3；不是三个函数。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 三副眼镜', 'position': 'center', 'compact': True,
                    'formula': '一般式看 c；顶点式看 (h,k)；交点式看 x₁,x₂',
                    'takeaway': '形式服务于信息；同一个函数，三种读法。',
                },
            }
        },
        's9': {
            'variant': {
                'heading': '配方：从 x²−4x+3 到 (x−2)²−1',
                'stageTitle': '配方的每一步，都能在图上找到',
                'lead': '不是背公式；是把 x²−4x 补成完全平方，多补少减。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 原式', 'text': 'y=x²−4x+3。'},
                    {'at': 1600, 'kicker': '02 · 配一半', 'text': '−4 的一半是 −2，平方得 4：x²−4x+4=(x−2)²。'},
                    {'at': 2200, 'kicker': '03 · 多补少减', 'text': '加了 4 就要减 4：y=(x−2)²−4+3=(x−2)²−1。'},
                    {'at': 2800, 'kicker': '04 · 读图', 'text': '顶点 (2,−1)，对称轴 x=2；和上一页图像对上了。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 配方', 'position': 'center', 'compact': True,
                    'formula': 'y=(x−2)²−1；顶点 (2,−1)',
                    'takeaway': '配方不是变形游戏；它把顶点从式子里逼出来。',
                },
                'caption': '每一步代数，都能落到图上的一个位置。',
            }
        },
        's13': {
            'variant': {
                'heading': '三个应用：最高点、落点、跨度',
                'stageTitle': '同一条抛物线，回答三个问题',
                'lead': '投石机、洒水车、篮球都问这三件事；答案都藏在顶点和根。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 最高点', 'text': 'h(t)=−5t²+20t+2：顶点 t=2，最高 22 m。'},
                    {'at': 1400, 'kicker': '02 · 落点', 'text': '令 h=0：t≈4.1 s；落点由正根决定。'},
                    {'at': 2300, 'kicker': '03 · 跨度', 'text': '射程 = 落点横坐标 − 起点横坐标；对称轴在正中间。'},
                    {'at': 2800, 'kicker': '04 · 定格', 'text': '最高点看顶点，落点看根，跨度看两根之差。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 三个应用', 'position': 'center', 'compact': True,
                    'formula': '顶点→最高；根→落点；两根差→跨度',
                    'takeaway': '实际问题先问“求哪一点”，再决定用哪种形式。',
                },
                'caption': '三张 mini 图不是三种曲线，是三个问题。',
            }
        },
        's15': {
            'variant': {
                'heading': '一条抛物线，四个读数',
                'formulaKicker': '一个式子，四个数',
                'formula': 'y = a(x − h)² + k',
                'formulaNote': 'a 管开口；顶点 (h,k)；对称轴 x=h；交点由 Δ 决定。',
                'points': [
                    {'title': '开口', 'body': 'a>0 向上，a<0 向下；|a| 越大越窄。'},
                    {'title': '顶点', 'body': '配方或 x=−b/(2a)；纵坐标 k=c−b²/(4a)。'},
                    {'title': '对称轴', 'body': 'x=h；也可写成 x=−b/(2a)。'},
                    {'title': '交点', 'body': '令 y=0；Δ=b²−4ac 决定 0/1/2 个实根。'},
                ],
                'closing': '',
                'workedLabel': '例题 · 四个读数',
                'worked': 'y=2x²−8x+5=2(x−2)²−3；顶点 (2,−3)，最小值 −3，Δ=64−40=24。',
                'caption': '四个读数不是四个标签，是同一条曲线的四个坐标。',
            }
        },
        's16': {
            'variant': {
                'heading': '三道错题，改对再走',
                'lead': '都是“看起来对”的写法；先找错在哪一步。',
                'points': [
                    {'title': '错题 1', 'body': 'y=(x+2)²−1 的顶点写成 (2,−1)。错：括号里是 x+2，顶点横坐标是 −2。'},
                    {'title': '错题 2', 'body': 'y=x²−4x+3 的对称轴写成 x=−4/2=−2。错：x=−b/(2a)=−(−4)/2=2。'},
                    {'title': '错题 3', 'body': 'Δ<0 就说“图像不存在”。错：图像仍在，只是不碰 x 轴。'},
                ],
                'aside': '把三道错题各改一遍，比再做十道新题有用。',
                'caption': '错题不是坏消息；它告诉你公式的哪一块还没长牢。',
            }
        },
        's18': {
            'variant': {
                'heading': '三个点，真能定一条抛物线吗',
                'stageTitle': '三个点 → 三个方程 → 唯一曲线',
                'lead': '给 (1,0)、(3,0)、(2,−1)，求 a、b、c；解完再画图验证。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 设交点式', 'text': '两个根是 1 和 3，设 y=a(x−1)(x−3)。'},
                    {'at': 1400, 'kicker': '02 · 代第三点', 'text': '代 (2,−1)：−1=a(1)(−1)，所以 a=1。'},
                    {'at': 2900, 'kicker': '03 · 展开', 'text': 'y=(x−1)(x−3)=x²−4x+3；b=−4，c=3。'},
                    {'at': 3300, 'kicker': '04 · 唯一性', 'text': '三个不共线点给三个独立条件；a≠0，曲线唯一。'},
                ],
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 三点定抛物线', 'position': 'center', 'compact': True,
                    'formula': 'a=1；y=x²−4x+3；顶点 (2,−1)',
                    'takeaway': '三点定抛物线，不是“看着像”，是三个方程解出 a、b、c。',
                },
                'caption': '先设交点式，代第三点，比硬解三元一次方程快。',
            }
        },
        's19': {
            'variant': {
                'heading': '三道小实验，今晚做完',
                'lead': '每题写一行“因为所以”，不要只写答案。',
                'points': [
                    {'title': '配方', 'body': 'y=2x²−8x+5 → 2(x−2)²−3；顶点 (2,−3)。'},
                    {'title': '判别式', 'body': 'y=x²−2x+3：Δ=4−12=−8<0；图像不与 x 轴相交。'},
                    {'title': '反例', 'body': 'a 相同、顶点不同：y=x² 与 y=x²+2x=(x+1)²−1；顶点 (0,0) 与 (−1,−1)。'},
                ],
                'aside': '下一课：用抛物线解最大面积与最大利润。',
            }
        },
        's14': {
            'variant': {
                'freeze': {
                    'at': 3900, 'kicker': 'FREEZE · 同一个模型', 'position': 'center', 'compact': True,
                    'formula': 'h(t)=−5t²+20t+2；顶点 (2,22)',
                    'takeaway': '投石机和卫星锅共用同一条抛物线：一个看轨迹，一个看焦点。',
                },
                'caption': '同一个二次函数，在物理里叫轨迹，在工程里叫抛物面。',
            }
        },
        's17': {
            'variant': {
                'lead': '左边把负号丢了；右边是修正后的位置。先代 b=−4 算一遍。',
                'caption': '负号不是装饰；它决定对称轴在左还是右。',
            }
        },
    },
    'm12_newton_long.ir.json': {
        's1': {
            'variant': {
                'coverLead': '从推墙到火箭；先分清谁对谁，再谈力气大小。',
                'coverTags': ['18 页', '6 段', '1 个实验', '可离线'],
            }
        },
        's3': {
            'variant': {
                'heading': '先给“力”建一张名片',
                'lead': '第三定律不是口号；先把大小、方向、作用点、施力者、受力者写全。',
                'points': [
                    {'title': '大小与方向', 'body': '50 N 向右；箭头长度按比例，不能只写“很大”。'},
                    {'title': '作用点', 'body': '力落在哪个物体、哪个位置；人推墙，作用点在墙面。'},
                    {'title': '施力者与受力者', 'body': '写成“人对墙”“墙对人”；缺一个，力就没有来源。'},
                ],
                'aside': '先会写“谁对谁”，再谈作用与反作用。',
            }
        },
        's4': {
            'variant': {
                'heading': '三个容易信的误会',
                'stageTitle': '同力不同效果；同时不分先后；异体不能抵消',
                'lead': '三个坑都用可检验的数字拆开，不靠语感。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 同力，不同效果', 'text': '1 N 推 2 kg：a=0.5 m/s²；推 20 kg：a=0.05 m/s²。'},
                    {'at': 1750, 'kicker': '02 · 同时，不分先后', 'text': 'A 对 B、B 对 A 在 t=0 同时出现；没有“先有作用力”。'},
                    {'at': 2850, 'kicker': '03 · 异体，不能抵消', 'text': '两力分别作用在 A、B；各自求合力，不能相加为 0。'},
                    {'at': 4300, 'kicker': '04 · 定格', 'text': '先问几个物体，再看大小、方向、时间。'},
                ],
                'freeze': {
                    'at': 4600, 'kicker': 'FREEZE · 三个检查', 'position': 'center', 'compact': True,
                    'formula': '同力≠同效果；同时≠先后；异体≠可抵消',
                    'takeaway': '判断一对力：先分物体，再看大小方向，最后看时间。',
                },
            }
        },
        's5': {
            'variant': {
                'lead': 'A 1.2 kg、B 3.0 kg；两个传感器读数都是 12 N。',
                'beats': [
                    {'at': 0, 'kicker': '01 · A 撞 B', 'text': 'A 车撞上 B 车，A 对 B 的力 12 N 向右。'},
                    {'at': 900, 'kicker': '02 · B 回撞', 'text': '同一瞬间，B 对 A 的力 12 N 向左。'},
                    {'at': 1650, 'kicker': '03 · 一样大', 'text': '两个力等大、反向，但分别落在两辆车上。'},
                    {'at': 2500, 'kicker': '04 · 各归各', 'text': '各在各的车上，不能相加抵消。'},
                    {'at': 3150, 'kicker': '05 · 效果不同', 'text': 'a(A)=12/1.2=10 m/s²；a(B)=12/3=4 m/s²。'},
                    {'at': 4300, 'kicker': '06 · 定格', 'text': '等大、反向、同时、异体；效果看质量。'},
                ],
                'freeze': {
                    'at': 4500, 'kicker': 'FREEZE · 等大不等于同效果', 'position': 'center', 'compact': True,
                    'formula': 'F(A→B)=F(B→A)=12 N；a=F/m',
                    'takeaway': '力一样大，加速度由质量决定；A 更轻，加速度更大。',
                },
            }
        },
        's7': {
            'variant': {
                'heading': '墙、水、燃气：三对力，三个数',
                'stageTitle': '先写“谁对谁”，再标大小',
                'lead': '墙 50 N、桨 200 N、火箭 2.5×10⁵ N；介质不同，成对关系相同。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 人推墙', 'text': '人对墙 50 N 向右；墙对人 50 N 向左。'},
                    {'at': 1650, 'kicker': '02 · 桨划水', 'text': '桨对水 200 N 向后；水对桨 200 N 向前，船前进。'},
                    {'at': 3200, 'kicker': '03 · 火箭喷气', 'text': '火箭对燃气 2.5×10⁵ N 向下；燃气对火箭同值向上。'},
                    {'at': 4400, 'kicker': '04 · 定格', 'text': '介质不同，规则相同：异体、等大、反向、同时。'},
                ],
                'freeze': {
                    'at': 4700, 'kicker': 'FREEZE · 三对力', 'position': 'center', 'compact': True,
                    'formula': 'F(人→墙)=−F(墙→人)；F(桨→水)=−F(水→桨)；F(箭→气)=−F(气→箭)',
                    'takeaway': '先找施力者与受力者；再看数值是否成对。',
                },
                'caption': '墙、水、燃气都不是“力源”，只是传递力的介质。',
            }
        },
        's13': {
            'variant': {
                'heading': '反作用力为什么推得动，却常看不见',
                'stageTitle': '同样的力，质量不同，加速度不同',
                'lead': '人蹬地、人划水、火箭喷气：看 F/m，才知道谁动得明显。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 走路', 'text': '人 60 kg，地给 60 N：a=1 m/s²；地球质量太大，位移看不见。'},
                    {'at': 1500, 'kicker': '02 · 游泳', 'text': '人 60 kg，水给 120 N：a=2 m/s²；水被向后推，人才前进。'},
                    {'at': 3000, 'kicker': '03 · 火箭', 'text': '火箭 5000 kg，推力 2.5×10⁵ N：a=50 m/s²；燃气高速喷出。'},
                    {'at': 4200, 'kicker': '04 · 定格', 'text': '力等大，加速度不一定等大；看 F/m 和谁被约束。'},
                ],
                'freeze': {
                    'at': 4600, 'kicker': 'FREEZE · 看不见的原因', 'position': 'center', 'compact': True,
                    'formula': 'F 相同，a=F/m 不同；效果由质量和约束决定',
                    'takeaway': '反作用力不是“看不见就不存在”；它可能作用在质量极大的物体上。',
                },
                'caption': '走路时地球也在被推，只是它的加速度小到测不出。',
            }
        },
        's14': {
            'variant': {
                'heading': '一对力，四行写清',
                'formulaKicker': '把句子换成公式，再把公式写回句子',
                'formula': 'F(A→B) = −F(B→A)',
                'formulaNote': '同一直线、大小相等、方向相反、同时产生；作用在 B 与 A 两个不同物体。',
                'points': [
                    {'title': '先写物体', 'body': 'A 对 B，B 对 A；两个受力物体不能合并。'},
                    {'title': '再写矢量', 'body': '等大反向；方向沿同一直线，不能只写“相反”。'},
                    {'title': '最后写时间', 'body': '同时出现、同时变化、同时消失；没有先后。'},
                ],
                'closing': '',
                'workedLabel': '例题 · 书与桌',
                'worked': '书重 G=10 N；桌对书 N=10 N（同体平衡）；书对桌 F=10 N（异体成对）。',
                'caption': '四行写全，才不会把“平衡”和“反作用”混成一张账。',
            }
        },
        's15': {
            'variant': {
                'heading': '背对了，为什么还是用错',
                'stageTitle': '同体才求合力；异体分别算',
                'lead': 'A 2 kg、B 10 kg，F=20 N；把两个力塞进同一物体，会算出 0，但两车都在加速。',
                'beats': [
                    {'at': 0, 'kicker': '01 · 错法', 'text': '把 A 对 B、B 对 A 画在同一物体上，合力写成 0。'},
                    {'at': 900, 'kicker': '02 · 矛盾', 'text': '可 a(A)=10 m/s²，a(B)=2 m/s²；没有一个是 0。'},
                    {'at': 1700, 'kicker': '03 · 正法', 'text': 'A 只受 B 的 20 N；B 只受 A 的 20 N，各算各的 a=F/m。'},
                    {'at': 3000, 'kicker': '04 · 定格', 'text': '同体才求合力；异体只谈成对，不谈抵消。'},
                ],
                'freeze': {
                    'at': 3600, 'kicker': 'FREEZE · 两本账', 'position': 'center', 'compact': True,
                    'formula': '同体：ΣF=ma；异体：F(A→B)=−F(B→A)',
                    'takeaway': '把两个物体分开画，是避免“抵消”错误的唯一办法。',
                },
                'caption': '错不在公式，错在把两个受力物体偷换成一个。',
            }
        },
        's16': {
            'variant': {
                'heading': '把一对力写完整：四行答案',
                'lead': '拿“书压桌”当模板，四行都写全，才算会。',
                'columns': 2,
                'points': [
                    {'title': '谁对谁', 'body': '书对桌的压力 F；桌对书的支持力 N。'},
                    {'title': '多大', 'body': '书重 10 N：F 与 N 都是 10 N，大小相等。'},
                    {'title': '什么方向', 'body': 'F 向下压桌，N 向上托书；方向相反。'},
                    {'title': '何时、为何不抵消', 'body': '同时出现、同时消失；分属桌和书，不能抵消。'},
                ],
                'aside': '',
                'caption': '模板不是填空游戏；每一行都要能指回一个物体。',
            }
        },
        's11': {
            'variant': {
                'beats': [
                    {'at': 0, 'kicker': '01 · 接触前', 'text': '两球各自运动，还没有相互作用。'},
                    {'at': 1000, 'kicker': '02 · 开始接触', 'text': 'A 对 B、B 对 A 同时出现，读数从 0 起跳。'},
                    {'at': 1800, 'kicker': '03 · 形变最大', 'text': '两个力同时到峰值；示例峰值 800 N。'},
                    {'at': 2700, 'kicker': '04 · 开始分离', 'text': '两个力同时减小，没有谁先松手。'},
                    {'at': 3600, 'kicker': '05 · 完全分离', 'text': '两个力同时消失；整个碰撞只有 0.04 s。'},
                ],
            }
        },
        's17': {
            'variant': {
                'beats': [
                    {'at': 0, 'kicker': '01 · 真空舱', 'text': '抽走空气；没有空气可推，但燃气还在。'},
                    {'at': 1400, 'kicker': '02 · 喷气', 'text': '火箭对燃气 2.5×10⁵ N 向下；燃气对火箭同值向上。'},
                    {'at': 2200, 'kicker': '03 · 不靠空气', 'text': '火箭推的是自己喷出的燃气，不是外面的空气。'},
                    {'at': 3300, 'kicker': '04 · 定格', 'text': '真空里也能飞：动量守恒，反作用力仍然成立。'},
                ],
            }
        },
        's18': {
            'variant': {
                'heading': '今晚三次：画、找、改',
                'lead': '每次 5 分钟，写完拍一张照，明天带来。',
                'points': [
                    {'title': '画一次', 'body': '苹果 200 g：G=1.96 N；桌对苹果 N=1.96 N；苹果对桌 F=1.96 N。'},
                    {'title': '找一次', 'body': '在操场找“人踢球”：脚对球、球对脚；写清谁施谁受。'},
                    {'title': '改一次', 'body': '把“作用力与反作用力抵消”改成“分属两个物体，各自求合力”。'},
                ],
                'aside': '下一课：牛顿第二定律与连接体。',
            }
        },
    },
}

ACTOR_TEXT = {
    ('m12_pythagoras_long.ir.json', 's8', 'note'): '5-12-13、8-15-17：另一批种子',
    ('m12_quadratic_long.ir.json', 's4', 'aNote'): ' ',
    ('m12_quadratic_long.ir.json', 's4', 'bNote'): ' ',
    ('m12_quadratic_long.ir.json', 's4', 'cNote'): ' ',
    ('m12_quadratic_long.ir.json', 's8', 'f1'): '一般式：y=x²−4x+3',
    ('m12_quadratic_long.ir.json', 's8', 'f2'): '顶点式：y=(x−2)²−1',
    ('m12_quadratic_long.ir.json', 's8', 'f3'): '交点式：y=(x−1)(x−3)',
    ('m12_quadratic_long.ir.json', 's9', 'step1'): 'x²−4x+3',
    ('m12_quadratic_long.ir.json', 's9', 'step2'): '=(x−2)²−1',
    ('m12_quadratic_long.ir.json', 's13', 'head'): '三个应用：最高点、落点、跨度',
    ('m12_quadratic_long.ir.json', 's13', 'na'): '最高点 22 m',
    ('m12_quadratic_long.ir.json', 's13', 'nb'): '落点 4.1 s',
    ('m12_quadratic_long.ir.json', 's13', 'nc'): '跨度 40 m',
    ('m12_newton_long.ir.json', 's5', 'massA'): 'A · 1.2 kg',
    ('m12_newton_long.ir.json', 's5', 'massB'): 'B · 3.0 kg',
    ('m12_newton_long.ir.json', 's5', 'accLabelA'): 'a(A)=10 m/s²',
    ('m12_newton_long.ir.json', 's5', 'accLabelB'): 'a(B)=4 m/s²',
    ('m12_newton_long.ir.json', 's5', 'sensorValue'): 'F = 12 N  ·  F = 12 N',
}

ACTOR_POS = {
    ('m12_pythagoras_long.ir.json', 's9', 'sum'): {'x': 660, 'y': 420},
    ('m12_pythagoras_long.ir.json', 's9', 'sqAt'): {'y': 500},
    ('m12_quadratic_long.ir.json', 's4', 'ta'): {'y': 230},
    ('m12_quadratic_long.ir.json', 's4', 'tb'): {'y': 300},
    ('m12_quadratic_long.ir.json', 's4', 'tc'): {'y': 370},
}


def apply_patch(v, patch):
    for key, val in patch.items():
        if key == 'freeze' and isinstance(val, dict):
            v.setdefault('freeze', {}).update(val)
        else:
            v[key] = copy.deepcopy(val)


def scale_text_actors(container):
    """舞台文字按 1000×560 坐标系放大；大标题不动。"""
    for a in container.get('actors', []) or []:
        if a.get('type') != 'text':
            continue
        s = a.get('size')
        if not isinstance(s, (int, float)):
            continue
        if s > 24:
            continue
        ns = max(18, round(s * 1.32))
        a['size'] = min(32, ns)


def main():
    changed_files = []
    for fn, scenes in PATCHES.items():
        path = SAMPLES / fn
        data = json.loads(path.read_text(encoding='utf-8'))
        for scene in data['scenes']:
            sid = scene.get('id')
            v = scene.setdefault('variant', {})
            if sid in scenes:
                patch = scenes[sid]
                apply_patch(v, patch.get('variant', patch))
                if patch.get('heading'):
                    scene['title'] = patch['heading']
                elif patch.get('variant', {}).get('heading'):
                    scene['title'] = patch['variant']['heading']
            scale_text_actors(v)
            for mode in v.get('modes', []) or []:
                scale_text_actors(mode)
            for key, text in ACTOR_TEXT.items():
                if key[0] == fn and key[1] == sid:
                    for a in v.get('actors', []) or []:
                        if a.get('id') == key[2]:
                            a['text'] = text
            for key, props in ACTOR_POS.items():
                if key[0] == fn and key[1] == sid:
                    for a in v.get('actors', []) or []:
                        if a.get('id') == key[2]:
                            a.update(props)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        changed_files.append(str(path))
    print('PATCHED')
    for p in changed_files:
        print(p)


if __name__ == '__main__':
    main()
