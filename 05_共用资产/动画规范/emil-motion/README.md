# emil-motion（本地安装）

来源：https://skills.sh/emilkowalski/skills（emil-design-eng / animate / improve-animations / mobile-native / review-animations）

安装方式说明：`skills add emilkowalski/skills@emil-design-eng` 因 GitHub 克隆网络超时失败，
改为下载各 SKILL.md 原文到本地（内容与仓库一致）。v0.9.0 / v0.8.0 的点火仪式与星链长卷动画
按这些规则实现：只动 transform / opacity、不用 scale(0)、入场用 ease-out 强曲线、
reduced-motion 与 hover gating 随动画一起交付、避免父级 CSS 变量驱动子元素 transform。
