# -*- coding: utf-8 -*-
"""
公共卫生数据统计分析方法选择辅助工具 V1.0

功能：
1. 向导式方法选择：按研究设计、研究目的、抽样方式、结局类型、自变量个数、重复测量六步生成针对性示例、分析思路和全流程代码
3. 方法详情：适用场景、选择依据、前提条件、核心统计量、常见误区、参考文献
4. 三语言分析代码：SAS / R / Python 示例代码，可直接复制修改
5. 分析示例：真实场景、数据说明、分析步骤、结果解读

运行：streamlit run analysis_method_app.py
说明：本文件为单文件版本，已内置全部方法知识库（原 analysis_methods_data.py 的内容），
      无需依赖其他 .py 文件即可运行。
"""

import html

import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime

METHODS = [

    # ==================== 一、描述性分析 ====================
    {
        "id": "desc_continuous",
        "category": "描述性分析",
        "name": "连续变量描述（均数 / 中位数）",
        "tags": ["描述", "均数", "标准差", "中位数", "四分位数", "正态分布", "偏态"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['描述现状'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "描述研究对象年龄、血压、BMI 等连续型指标的集中趋势与离散程度，常用于论文“基线特征表”。",
        "criteria": "先做正态性检验（Shapiro-Wilk 或 Kolmogorov-Smirnov，n>50 可结合偏度峰度与直方图）。近似正态用“均数±标准差”；明显偏态或存在极端值用“中位数（四分位数间距）”。",
        "assumptions": [
            "均数±标准差适用于近似正态分布且无极端离群值的资料",
            "中位数（P25, P75）适用于偏态分布、小样本或含极端值的资料",
            "分组描述时应同时报告各组例数 n"
        ],
        "statistic": "均数 x̄、标准差 s、中位数 M、四分位数 P25/P75、极小值与极大值。",
        "pitfalls": "不要用“均数±标准差”描述明显偏态资料（如住院天数、医疗费用）；标准差不能替代标准误，前者描述个体变异，后者描述均数估计精度。",
        "ref": "方积乾. 卫生统计学[M]. 第8版. 北京: 人民卫生出版社, 2017: 38-62.",
        "codes": {
            "SAS": r"""/* 1) 正态性检验与描述 */
proc univariate data=df normal;
   var sbp;
   histogram sbp / normal;
run;

/* 2) 按组别描述（输出 n / 均数 / 标准差 / 中位数 / 四分位数） */
proc means data=df n mean std median q1 q3 min max;
   var sbp;
   class group;
run;
""",
            "R": r"""# 正态性检验
shapiro.test(df$sbp)                  # n < 5000 推荐
summary(df$sbp)                       # 含中位数与四分位数
mean(df$sbp); sd(df$sbp)              # 近似正态

# 分组描述
library(dplyr)
df %>% group_by(group) %>%
  summarise(n = n(),
            mean_sd = paste0(round(mean(sbp,na.rm=TRUE),2), "±",
                             round(sd(sbp,na.rm=TRUE),2)),
            M_IQR = paste0(median(sbp,na.rm=TRUE), " (",
                           quantile(sbp,.25,na.rm=TRUE), ",",
                           quantile(sbp,.75,na.rm=TRUE), ")"))
""",
            "Python": r"""import pandas as pd
import scipy.stats as stats

# 正态性检验
stat, p = stats.shapiro(df['sbp'].dropna())
print(f'Shapiro-Wilk W={stat:.4f}, P={p:.4f}')

# 整体描述
print(df['sbp'].describe())

# 按组描述（均数±标准差 与 中位数[P25,P75]）
out = df.groupby('group')['sbp'].agg(
    n='count', mean='mean', sd='std',
    median='median',
    q25=lambda x: x.quantile(.25),
    q75=lambda x: x.quantile(.75))
print(out)
"""
        },
        "example": {
            "background": "某市疾控中心对 1200 名 35~65 岁居民开展慢性病危险因素调查，需要描述不同性别人群的收缩压（SBP）水平。",
            "data": "df 包含变量：id（编号）、sex（1=男，2=女）、sbp（收缩压，mmHg）。",
            "steps": "① 对全体 sbp 做 Shapiro-Wilk 正态性检验；② 若 P>0.10，按性别分别计算均数±标准差；③ 若 P≤0.10，改用中位数（P25, P75），并绘制箱线图辅助判断。",
            "interpret": "本例 sbp 近似正态（P=0.21），男性 132.4±14.2 mmHg，女性 128.7±13.5 mmHg，提示男性平均收缩压略高，但需进一步做两独立样本 t 检验判断差异是否有统计学意义。"
        }
    },
    {
        "id": "desc_categorical",
        "category": "描述性分析",
        "name": "分类变量描述（率与构成比）",
        "tags": ["描述", "率", "构成比", "频数", "百分比", "患病率"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['描述现状'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['二分类', '无序多分类', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "描述患病率、知晓率、疫苗接种率、职业构成等分类资料的频数与百分比。",
        "criteria": "结局为二分类或多分类时直接使用频数与百分比；要估计总体率的可信区间可用二项分布精确法或 Wilson 法；比较两组率则需进入“率的比较”类方法。",
        "assumptions": [
            "分类互斥且完备，各类别频数之和等于总例数",
            "计算率时分子与分母定义必须明确（分母为观察单位总数）",
            "样本量较小时不宜使用正态近似法计算可信区间"
        ],
        "statistic": "频数 n、百分比 %、率及其 95% 可信区间（Wilson 法或 Clopper-Pearson 精确法）。",
        "pitfalls": "构成比不能代替率（如某病死亡病例中男性占 60%，说明不了男性死亡率更高）；率的比较必须注意年龄等混杂因素，必要时标准化或分层分析。",
        "ref": "方积乾. 卫生统计学[M]. 第8版. 北京: 人民卫生出版社, 2017: 63-85.",
        "codes": {
            "SAS": r"""/* 频数与百分比 */
proc freq data=df;
   tables sex educ / out=freqout;
run;

/* 率的 95% 可信区间（精确法） */
proc freq data=df;
   tables disease / binomial(level='1' cl=exact);
run;
""",
            "R": r"""table(df$educ); prop.table(table(df$educ))*100

# Wilson 可信区间
library(binom)
binom.confint(sum(df$disease==1), nrow(df), method="wilson")
""",
            "Python": r"""import pandas as pd
from statsmodels.stats.proportion import proportion_confint

tab = df['educ'].value_counts()
pct = df['educ'].value_counts(normalize=True).mul(100)
print(pd.DataFrame({'n': tab, 'percent': pct.round(2)}))

k, n = df['disease'].sum(), len(df)
lo, hi = proportion_confint(k, n, alpha=0.05, method='wilson')
print(f'患病率 {k/n:.2%}, 95%CI {lo:.2%}~{hi:.2%}')
"""
        },
        "example": {
            "background": "某社区调查 850 名居民，欲报告高血压患病率及文化程度构成。",
            "data": "df 包含 disease（0=未患病，1=患病）、educ（1=小学及以下，2=中学，3=大专及以上）。",
            "steps": "① 计算 disease=1 的人数与患病率；② 用 Wilson 法给出 95%CI；③ 列出 educ 各层频数与构成比。",
            "interpret": "共检出高血压 204 人，患病率 24.0%（95%CI 21.2%~27.0%）；文化程度以中学为主（52.4%）。注意构成比仅描述样本结构，不能推断不同文化程度的患病风险差异。"
        }
    },

    # ==================== 二、均数与秩次比较 ====================
    {
        "id": "one_sample_t",
        "category": "均数比较与秩和检验",
        "name": "单样本 t 检验",
        "tags": ["t检验", "单样本", "均数", "与总体均数比较"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-单组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "比较样本均数与已知总体均数（国家标准、历史数据、理论值）是否有差异，例如某地区居民平均 BMI 是否高于全国水平。",
        "criteria": "单组连续资料、近似正态、总体标准差未知时选用；若明显偏态或样本量极小且分布不明，改用 Wilcoxon 符号秩检验。",
        "assumptions": [
            "观测值相互独立",
            "样本来自近似正态总体（n 较小时尤其重要）",
            "总体标准差 σ 未知，用样本标准差 s 估计"
        ],
        "statistic": "t = (x̄ - μ₀)/(s/√n)，自由度 ν = n-1；同时给出总体均数的 95% 可信区间。",
        "pitfalls": "样本量很大时，微小的均数差也可能有统计学意义，应结合差值大小与专业意义判断，不能只看 P 值。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 58-72.",
        "codes": {
            "SAS": r"""proc ttest data=df h0=120 alpha=0.05;
   var sbp;
run;
""",
            "R": r"""t.test(df$sbp, mu = 120, alternative = "two.sided")
shapiro.test(df$sbp)   # 正态性前提
""",
            "Python": r"""import scipy.stats as stats
import numpy as np

x = df['sbp'].dropna()
res = stats.ttest_1samp(x, popmean=120)
print(f't = {res.statistic:.4f}, P = {res.pvalue:.4g}')
ci = res.confidence_interval(confidence_level=0.95)
print(f'均数差 95%CI: {ci.low:.3f} ~ {ci.high:.3f}')
"""
        },
        "example": {
            "background": "已知全国成人平均收缩压为 120 mmHg。某市随机抽查 150 名成人，欲判断该市成人平均收缩压是否不同于全国水平。",
            "data": "df 含 sbp（收缩压，mmHg），n=150。",
            "steps": "① Shapiro-Wilk 检验正态性（P=0.34，满足）；② 以 μ₀=120 做双侧单样本 t 检验；③ 报告均数差及其 95%CI。",
            "interpret": "样本均数 124.6 mmHg，t=3.42，P=0.0008，均数差 4.6 mmHg（95%CI 1.9~7.3）。拒绝 H₀，认为该市成人平均收缩压高于全国水平，差值具有统计学意义；是否具公共卫生意义需结合临床阈值判断。"
        }
    },
    {
        "id": "independent_t",
        "category": "均数比较与秩和检验",
        "name": "两独立样本 t 检验（含 Welch 校正）",
        "tags": ["t检验", "两独立样本", "成组", "方差齐性", "Welch"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "比较试验组与对照组、男与女等两独立人群的连续型结局均数，如两组降压药治疗后的收缩压差值。",
        "criteria": "两组独立、连续近似正态资料首选。先做方差齐性检验（Levene/F 检验）：方差齐用合并方差 t 检验；方差不齐用 Welch t 检验（Satterthwaite 自由度校正）。明显偏态或样本量极小时改用 Mann-Whitney U 检验。",
        "assumptions": [
            "两组样本相互独立",
            "各组近似正态（或样本量足够大，中心极限定理成立）",
            "方差齐性决定使用标准 t 还是 Welch t"
        ],
        "statistic": "t = (x̄₁-x̄₂)/√(s₁²/n₁ + s₂²/n₂)，Welch 法自由度由 Satterthwaite 公式近似。",
        "pitfalls": "方差不齐时仍使用合并方差 t 检验会增大 I 类错误；配对设计误用成组 t 检验会损失检验效能，应按设计选配对 t。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 72-88.",
        "codes": {
            "SAS": r"""/* 输出 Equality of Variances 结果与两组 t 检验 */
proc ttest data=df alpha=0.05;
   class group;
   var sbp;
run;
/* 若 Pr > F < 0.10，采用 Satterthwaite 行（Welch t）的结果 */
""",
            "R": r"""var.test(sbp ~ group, data=df)             # 方差齐性检验
t.test(sbp ~ group, data=df, var.equal=TRUE)   # 方差齐
t.test(sbp ~ group, data=df, var.equal=FALSE)  # 方差不齐（Welch，推荐默认）
""",
            "Python": r"""import scipy.stats as stats

a = df.loc[df['group']=='A', 'sbp'].dropna()
b = df.loc[df['group']=='B', 'sbp'].dropna()

lev = stats.levene(a, b)
print(f'Levene P={lev.pvalue:.4f}')
res = stats.ttest_ind(a, b, equal_var=(lev.pvalue > 0.10))
print(f't={res.statistic:.4f}, P={res.pvalue:.4g}')
"""
        },
        "example": {
            "background": "一项随机对照试验比较新药与常规药对收缩压的影响，每组 80 例，主要结局为治疗 8 周后的收缩压下降值（mmHg）。",
            "data": "df 含 group（A=新药，B=常规药）、sbp（收缩压下降值）。",
            "steps": "① Levene 方差齐性检验；② 据结果选择合并方差 t 或 Welch t；③ 报告两组均数差及 95%CI。",
            "interpret": "A 组下降 12.8±6.1 mmHg，B 组下降 9.3±7.4 mmHg。Levene P=0.03，采用 Welch t 检验：t=3.31，P=0.0012，均数差 3.5 mmHg（95%CI 1.4~5.6）。新药降压效果优于常规药。"
        }
    },
    {
        "id": "paired_t",
        "category": "均数比较与秩和检验",
        "name": "配对 t 检验",
        "tags": ["t检验", "配对", "前后比较", "自身对照"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-配对两组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['是'],
        "scenario": "同一对象治疗前后比较、配对病例对照、同一标本两种检测方法比较等配对设计的连续资料。",
        "criteria": "数据是成对出现的（同一个体两个时间点，或匹配好的两个个体），且差值近似正态时选用。若差值明显偏态，改用 Wilcoxon 符号秩检验。",
        "assumptions": [
            "每一对数据具有配对关系，对间相互独立",
            "差值 d 近似正态分布（关键前提，检验对象是差值）",
            "差值为连续型变量"
        ],
        "statistic": "t = d̄/(s_d/√n)，自由度 n-1；同时估计差值的总体均数 μ_d 的 95%CI。",
        "pitfalls": "不要对配对数据用两独立样本 t 检验，这会损失配对信息、降低检验效能；正态性检验应针对差值 d，而不是原始两组数据。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 73-85.",
        "codes": {
            "SAS": r"""proc ttest data=df;
   paired after*before;
run;
""",
            "R": r"""shapiro.test(df$after - df$before)   # 差值的正态性
t.test(df$after, df$before, paired = TRUE)
""",
            "Python": r"""import scipy.stats as stats

d = df['after'] - df['before']
print(f'差值均数 {d.mean():.3f}, 标准差 {d.std():.3f}')
res = stats.ttest_rel(df['after'], df['before'])
print(f't={res.statistic:.4f}, P={res.pvalue:.4g}')
print('差值 95%CI:', res.confidence_interval())
"""
        },
        "example": {
            "background": "对 60 名高血压患者测量用药前与用药 4 周后的舒张压，评价药物降压效果。",
            "data": "df 含 before、after（舒张压，mmHg），同一 id 的两条记录。",
            "steps": "① 计算每人差值 d=after-before；② 检验 d 的正态性（P=0.42）；③ 做配对 t 检验并给出差值均数 95%CI。",
            "interpret": "平均下降 8.3 mmHg，t=-9.12，P<0.0001，差值 95%CI -10.1~-6.5 mmHg。说明用药后舒张压显著下降，平均降幅约 8 mmHg。"
        }
    },
    {
        "id": "mann_whitney",
        "category": "均数比较与秩和检验",
        "name": "Mann-Whitney U 检验（两独立样本秩和检验）",
        "tags": ["秩和检验", "非参数", "两独立样本", "偏态", "等级资料"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "两组独立资料的结局为明显偏态连续变量（如住院天数、医疗费用）或有序等级资料（如疗效分级）时的组间比较。",
        "criteria": "不满足正态性前提的两独立样本比较；也可用于有序分类变量的组间比较。若资料近似正态，优先用 t 检验以获得更高检验效能。",
        "assumptions": [
            "两组样本相互独立",
            "观测值至少为有序尺度",
            "两组分布形状相似时，可解释为位置（中位数）差异"
        ],
        "statistic": "将两组数据混合编秩，计算各组秩和；U 统计量经正态近似（含 ties 校正）得到 P 值。",
        "pitfalls": "若两组分布形状差异很大，检验的是分布差异而非单纯中位数差异；报告时应给出中位数与四分位数而非均数。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 102-118.",
        "codes": {
            "SAS": r"""proc npar1way data=df wilcoxon;
   class group;
   var cost;
run;
""",
            "R": r"""wilcox.test(cost ~ group, data=df, exact=FALSE, conf.int=TRUE)
tapply(df$cost, df$group, median)   # 报告中位数
""",
            "Python": r"""import scipy.stats as stats

a = df.loc[df['group']=='A', 'cost']
b = df.loc[df['group']=='B', 'cost']
res = stats.mannwhitneyu(a, b, alternative='two-sided')
print(f'U={res.statistic:.1f}, P={res.pvalue:.4g}')
print(df.groupby('group')['cost'].median())
"""
        },
        "example": {
            "background": "比较两种治疗方案患者的住院天数（明显右偏分布），A 组 55 例，B 组 52 例。",
            "data": "df 含 group、days（住院天数）。",
            "steps": "① 正态性检验提示明显偏态（P<0.01）；② 采用 Mann-Whitney U 检验；③ 以中位数（P25, P75）描述两组。",
            "interpret": "A 组 6.0（4.0, 9.0）天，B 组 8.0（5.0, 13.0）天，U=1024.5，P=0.008。A 组住院天数显著短于 B 组。"
        }
    },
    {
        "id": "wilcoxon_signed",
        "category": "均数比较与秩和检验",
        "name": "Wilcoxon 符号秩检验（配对资料）",
        "tags": ["符号秩", "非参数", "配对", "前后比较", "偏态"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-配对两组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['是'],
        "scenario": "配对设计资料差值不满足正态性时，替代配对 t 检验，如治疗前后疼痛评分（等级资料）的比较。",
        "criteria": "配对/前后设计 + 差值明显偏态或为有序等级资料。差值近似正态时仍优先配对 t 检验。",
        "assumptions": [
            "数据成对出现，对间独立",
            "差值分布近似对称（符号秩检验要求）",
            "差值为连续或有序变量"
        ],
        "statistic": "按差值绝对值编秩，分别求正、负秩和，取较小者为 T，查表或正态近似得到 P 值。",
        "pitfalls": "差值为 0 的对子应剔除；若差值分布严重不对称，可考虑符号检验（Sign test）。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 102-118.",
        "codes": {
            "SAS": r"""data d; set df; diff = after - before; run;
proc univariate data=d;
   var diff;
run;   /* 查看 Signed Rank 部分 */
""",
            "R": r"""wilcox.test(df$after, df$before, paired = TRUE, exact = FALSE)
""",
            "Python": r"""import scipy.stats as stats

res = stats.wilcoxon(df['after'], df['before'], alternative='two-sided')
print(f'W={res.statistic:.1f}, P={res.pvalue:.4g}')
print('差值中位数:', (df['after']-df['before']).median())
"""
        },
        "example": {
            "background": "40 例慢性疼痛患者接受理疗，采用 0~10 分疼痛评分评价治疗前后变化，评分差值呈偏态。",
            "data": "df 含 before、after（疼痛评分，0~10）。",
            "steps": "① 计算差值并检验对称性；② 采用 Wilcoxon 符号秩检验；③ 报告中位数与四分位数。",
            "interpret": "治疗前 7（5,8）分，治疗后 4（3,6）分，W=245.0，P<0.0001。疼痛评分显著下降，理疗有效。"
        }
    },
    {
        "id": "oneway_anova",
        "category": "均数比较与秩和检验",
        "name": "单因素方差分析（≥2组比较）",
        "tags": ["方差分析", "ANOVA", "多组比较", "F检验", "事后比较"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "比较两个及以上独立组的连续型结局均数，如两种或多种健康教育方式的平均得分比较。",
        "criteria": "两组或多组（≥2）独立、结局近似正态、方差齐时选用。整体 F 检验有统计学意义后再做事后两两比较（Tukey、Bonferroni 等）。方差不齐可用 Welch ANOVA；不满足正态性改用 Kruskal-Wallis。",
        "assumptions": [
            "各组样本独立随机抽样",
            "各组残差近似正态",
            "各组方差齐同（可用 Levene 检验判断）"
        ],
        "statistic": "F = 组间均方 / 组内均方，自由度 (k-1, N-k)；效应量常用 η² 或 ω²。",
        "pitfalls": "整体 F 检验显著不代表任意两组都不同，必须做事后多重比较并校正检验水准；不要对多组资料反复做 t 检验，会显著增加 I 类错误。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 89-101.",
        "codes": {
            "SAS": r"""/* 正态性与方差齐性 */
proc glm data=df;
   class group;
   model score = group;
   means group / hovtest=levene tukey;
run;
/* 方差不齐时查看 Welch 检验 */
proc glm data=df;
   class group;
   model score = group / pdiff=all;
   means group / welch;
run;
""",
            "R": r"""library(car)
leveneTest(score ~ group, data=df)
fit <- aov(score ~ group, data=df)
summary(fit)
TukeyHSD(fit)                       # 事后两两比较
""",
            "Python": r"""import statsmodels.api as sm
from statsmodels.formula.api import ols
from statsmodels.stats.multicomp import pairwise_tukeyhsd

model = ols('score ~ C(group)', data=df).fit()
print(sm.stats.anova_lm(model, typ=2))
print(pairwise_tukeyhsd(df['score'], df['group']))
# 方差不齐可用 Welch ANOVA
# import pingouin as pg; pg.welch_anova(data=df, dv='score', between='group')
"""
        },
        "example": {
            "background": "某研究比较三种健康教育模式（常规、小组、线上）对居民健康知识得分的影响，每组 50 人。",
            "data": "df 含 group（A/B/C）、score（知识得分，0~100）。",
            "steps": "① Levene 检验方差齐（P=0.28）；② 单因素方差分析（≥2组比较）；③ 整体显著后做 Tukey 事后比较。",
            "interpret": "三组得分分别为 68.2±9.1、75.6±8.4、79.3±10.2，F=18.64，P<0.0001。Tukey 检验显示：B 与 A、C 与 A 差异均有统计学意义（P<0.01），B 与 C 差异无统计学意义（P=0.21）。"
        }
    },
    {
        "id": "kruskal_wallis",
        "category": "均数比较与秩和检验",
        "name": "Kruskal-Wallis H 检验（≥3组比较）",
        "tags": ["秩和检验", "非参数", "多组比较", "偏态", "等级资料"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "三组及以上独立资料不满足正态性或为有序等级资料时的组间比较，如不同病区患者的满意度等级比较。",
        "criteria": "多组独立 + 偏态连续或有序分类结局。整体 H 检验显著后，可做两两 Mann-Whitney 检验并进行 Bonferroni 校正。",
        "assumptions": [
            "各组样本独立",
            "观测值至少有序",
            "若以中位数差异作解释，需假定各组分布形状相似"
        ],
        "statistic": "H = 12/[N(N+1)] · Σ(Rᵢ²/nᵢ) - 3(N+1)，近似 χ² 分布，自由度 k-1。",
        "pitfalls": "H 检验显著只说明至少两组分布不同；事后比较必须校正多重性；存在大量相同秩次时需进行 ties 校正。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 102-118.",
        "codes": {
            "SAS": r"""proc npar1way data=df wilcoxon;
   class group;
   var score;
run;
""",
            "R": r"""kruskal.test(score ~ group, data=df)
# 事后比较（Dunn 检验）
# library(FSA); dunnTest(score ~ group, data=df, method="bh")
""",
            "Python": r"""import scipy.stats as stats
import itertools

groups = [g['score'].dropna().values for _, g in df.groupby('group')]
H, p = stats.kruskal(*groups)
print(f'H={H:.4f}, P={p:.4g}')

# Bonferroni 校正的事后两两比较
names = sorted(df['group'].unique())
for a, b in itertools.combinations(names, 2):
    u, pv = stats.mannwhitneyu(df.loc[df.group==a,'score'],
                               df.loc[df.group==b,'score'])
    print(f'{a} vs {b}: P_adj={min(pv*3,1):.4g}')
"""
        },
        "example": {
            "background": "比较三个社区老年人的自评健康状况（1=差，2=一般，3=好，4=很好）是否存在差异。",
            "data": "df 含 community（A/B/C）、health（有序等级 1~4）。",
            "steps": "① 等级资料不适合方差分析；② Kruskal-Wallis H 检验（≥3组比较）；③ 显著后做两两比较并 Bonferroni 校正。",
            "interpret": "三组 health 中位数分别为 2、3、3，H=14.72，P=0.0006。事后比较显示 A 社区显著低于 B、C 社区（P_adj<0.01），B 与 C 无显著差异。"
        }
    },
    {
        "id": "repeated_anova",
        "category": "均数比较与秩和检验",
        "name": "重复测量方差分析 / 线性混合模型",
        "tags": ["重复测量", "纵向数据", "混合效应", "随时间变化", "球形性"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-配对两组', '比较差异-独立两组或多组', '分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['是'],
        "scenario": "同一研究对象在多个时间点反复测量同一指标（如随访 0、3、6 个月的收缩压），分析时间效应及组间差异。",
        "criteria": "结局连续、同一对象多次观测（数据相关）时选用。传统重复测量方差分析要求球形性；不满足时用 Greenhouse-Geisser 校正，或直接用线性混合效应模型（更灵活，可处理缺失值）。",
        "assumptions": [
            "同一受试者内多次测量具有相关性，不能用普通方差分析",
            "传统方法要求球形性（sphericity）假设",
            "混合模型要求残差近似正态，随机效应结构设定合理"
        ],
        "statistic": "F 检验评估时间主效应、组间主效应及时间×组交互效应；混合模型同时估计固定效应与随机截距/斜率。",
        "pitfalls": "把重复测量数据当成独立样本会严重高估自由度、增大假阳性；存在缺失值时传统重复测量 ANOVA 会整例剔除，混合模型能更充分利用数据。",
        "ref": "刘红, 等. 重复测量资料分析方法比较[J]. 中国卫生统计, 2018.；Hedeker D, Gibbons RD. Longitudinal Data Analysis[M]. Wiley, 2006.",
        "codes": {
            "SAS": r"""proc mixed data=df method=reml;
   class id group time;
   model sbp = group time group*time / ddfm=satterth;
   repeated time / subject=id type=ar(1);
   lsmeans group*time / slice=time;
run;
""",
            "R": r"""library(lme4); library(lmerTest)
fit <- lmer(sbp ~ group * time + (1|id), data=df)
anova(fit)
library(emmeans); emmeans(fit, ~ group|time)

# 传统重复测量 ANOVA（宽格式）
# library(ez); ezANOVA(df, dv=sbp, wid=id, within=time, between=group)
""",
            "Python": r"""import statsmodels.formula.api as smf

# 线性混合模型：随机截距，时间作为分类变量
md = smf.mixedlm('sbp ~ group * C(time)', data=df,
                 groups=df['id'])
res = md.fit()
print(res.summary())

# 若需自回归相关结构，可用 statsmodels 的 GEE 替代
"""
        },
        "example": {
            "background": "一项随访研究对 120 名患者分别在基线、3 个月、6 个月测量收缩压，比较两种干预方案随时间的效果。",
            "data": "df 为长格式：id、group（A/B）、time（0/3/6）、sbp。",
            "steps": "① 描述各时间点均数并绘制折线图；② 拟合含 group×time 交互项的线性混合模型（随机截距）；③ 检验交互效应并进行简单效应分析。",
            "interpret": "group×time 交互项 P=0.003，提示两组收缩压随时间变化趋势不同：A 组持续下降，B 组基本平稳。6 个月时 A 组比 B 组低 6.8 mmHg（P=0.01）。"
        }
    },

    # ==================== 三、分类资料与率的比较 ====================
    {
        "id": "chi2_independent",
        "category": "分类资料与率的比较",
        "name": "行×列表卡方检验（独立样本）",
        "tags": ["卡方", "率的比较", "四格表", "列联表", "R×C"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-独立两组或多组', '分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['二分类', '无序多分类', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "比较两组或多组间率/构成比的差异，如不同年龄段人群的吸烟率比较，或两个分类变量是否有关联。",
        "criteria": "独立样本的分类资料。四格表：所有理论频数 T≥5 用 Pearson 卡方；1≤T<5 且有 T<5 时用连续校正卡方；T<1 或 n<40 用 Fisher 确切法。R×C 表要求 T<5 的格子不超过 1/5。",
        "assumptions": [
            "各单元格相互独立",
            "理论频数满足适用条件（否则改用 Fisher 确切概率法或合并类别）",
            "R×C 表出现整体差异后，可做分割分析但需校正检验水准"
        ],
        "statistic": "χ² = Σ (A-T)²/T，自由度 (R-1)(C-1)；列联表可报告 Cramer's V 或 Phi 系数作为效应量。",
        "pitfalls": "不能直接用卡方检验处理配对资料（应用 McNemar）； ordered 分类资料用卡方会损失趋势信息（可选趋势卡方）；多个率比较整体显著后需两两比较并校正。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 119-136.",
        "codes": {
            "SAS": r"""proc freq data=df;
   tables group*disease / chisq expected nopercent norow;
   output out=chi out=chisq;
run;
/* 四格表连续校正：tables ... / chisq correct; */
""",
            "R": r"""tab <- table(df$group, df$disease)
print(tab); chisq.test(tab)           # 默认四格表做连续性校正
chisq.test(tab, correct=FALSE)        # Pearson 卡方
""",
            "Python": r"""import pandas as pd
import scipy.stats as stats

tab = pd.crosstab(df['group'], df['disease'])
print(tab)
chi2, p, dof, expected = stats.chi2_contingency(tab, correction=True)
print(f'chi2={chi2:.4f}, df={dof}, P={p:.4g}')
print('理论频数最小值为', expected.min())
"""
        },
        "example": {
            "background": "调查吸烟者与非吸烟者中慢性支气管炎的患病情况，判断吸烟与患病是否有关联。",
            "data": "df 含 smoke（0=不吸烟，1=吸烟）、disease（0=未患病，1=患病），四格表资料。",
            "steps": "① 列四格表并检查最小理论频数（均>5）；② Pearson 卡方检验；③ 计算 OR 值及 95%CI 衡量关联强度。",
            "interpret": "吸烟组患病率 18.2%，非吸烟组 6.5%，χ²=28.46，P<0.0001，OR=3.19（95%CI 1.98~5.14）。吸烟与慢性支气管炎患病存在显著关联，吸烟者患病风险约为非吸烟者的 3 倍。"
        }
    },
    {
        "id": "fisher_exact",
        "category": "分类资料与率的比较",
        "name": "Fisher 确切概率法",
        "tags": ["Fisher", "确切概率", "四格表", "小样本", "理论频数"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-独立两组或多组', '分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['二分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "四格表资料中出现理论频数 T<1，或总例数 n<40，或卡方检验 P 值接近检验水准时的精确检验。",
        "criteria": "小样本或理论频数过小的 2×2 表。对 2×2 表给出精确 P 值及优势比 OR 的精确置信区间。R×C 表可用 Monte Carlo 法。",
        "assumptions": [
            "四格表边际频数固定（条件分布）",
            "各观测独立",
            "仅适用于分类计数资料"
        ],
        "statistic": "在固定边际频数的条件下，按超几何分布计算得到当前及更极端表的概率之和作为精确 P 值。",
        "pitfalls": "Fisher 检验并非“小样本专属”，大样本时结果也可靠但计算量较大；样本量大时通常直接用卡方检验即可。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 119-136.",
        "codes": {
            "SAS": r"""proc freq data=df;
   tables group*disease / fisher exact;
run;
""",
            "R": r"""tab <- table(df$group, df$disease)
fisher.test(tab, alternative="two.sided")
""",
            "Python": r"""import pandas as pd
import scipy.stats as stats

tab = pd.crosstab(df['group'], df['disease'])
odds, p = stats.fisher_exact(tab, alternative='two-sided')
print(f'OR={odds:.4f}, Fisher exact P={p:.4g}')
"""
        },
        "example": {
            "background": "某罕见病治疗研究，试验组 12 例中有效 1 例，对照组 11 例中有效 0 例，总例数不足 40。",
            "data": "df 含 group（A/B）、effect（0/1）。",
            "steps": "① 列四格表，发现最小理论频数 <5；② 采用 Fisher 确切概率法；③ 报告双侧精确 P 值与 OR。",
            "interpret": "Fisher 精确检验 P=1.000，OR 趋近无穷大但 95%CI 极宽。尚不能认为两组有效率有差异，样本量过小是主要原因，需扩大样本后再评价。"
        }
    },
    {
        "id": "mcnemar",
        "category": "分类资料与率的比较",
        "name": "McNemar 配对卡方检验",
        "tags": ["配对", "卡方", "前后比较", "四格表", "一致性"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-配对两组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['二分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['是'],
        "scenario": "配对设计的二分类资料比较，如同一批对象用两种方法检测某病原体的阳性率比较，或干预前后阳性率变化。",
        "criteria": "二分类结局 + 配对/自身对照设计。只利用不一致对子（b、c）的信息；b+c<25 时用二项分布精确检验，≥25 时用卡方近似。",
        "assumptions": [
            "数据为配对二分类结果",
            "不一致对子相互独立",
            "关注的是边际率差异（阳性率是否不同）"
        ],
        "statistic": "χ² = (|b-c|-1)²/(b+c)（连续校正），自由度 1。注意与 Kappa 一致性检验的区别：McNemar 检验差异，Kappa 评价一致性。",
        "pitfalls": "不要用普通 Pearson 卡方分析配对四格表，那会忽略配对结构；McNemar 显著说明两方法阳性率不同，但不代表一致性好。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 137-145.",
        "codes": {
            "SAS": r"""proc freq data=df;
   tables methodA*methodB / agree;
   exact mcnemar;
run;
/* AGREE 选项同时输出 McNemar 检验与 Kappa */
""",
            "R": r"""tab <- table(df$methodA, df$methodB)
mcnemar.test(tab, correct=TRUE)
# library(irr); kappa2(tab)   # 一致性评价
""",
            "Python": r"""import pandas as pd
from statsmodels.stats.contingency_tables import mcnemar

tab = pd.crosstab(df['methodA'], df['methodB'])
print(tab)
res = mcnemar(tab.values, exact=False, correction=True)
print(f'chi2={res.statistic:.4f}, P={res.pvalue:.4g}')
"""
        },
        "example": {
            "background": "对 100 份血清标本同时用酶联免疫法和化学发光法检测某抗体，比较两种方法的阳性检出率有无差异。",
            "data": "df 含 methodA、methodB（0=阴性，1=阳性）。",
            "steps": "① 列配对四格表，统计不一致对子 b、c；② b+c=24，采用精确 McNemar 检验；③ 同时计算 Kappa 评价一致性。",
            "interpret": "A 法阳性 42 例，B 法阳性 55 例；b=15，c=2，精确 P=0.002。两法阳性率差异有统计学意义，B 法检出率更高；Kappa=0.61，一致性中等。"
        }
    },
    {
        "id": "chi2_trend",
        "category": "分类资料与率的比较",
        "name": "趋势卡方检验（Cochran-Armitage）",
        "tags": ["趋势检验", "卡方", "剂量反应", "有序", "率"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['比较差异-独立两组或多组', '分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['二分类', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "分析率随有序分组变量（剂量、年龄组、时间）呈线性递增或递减的趋势，如不同剂量组不良反应发生率是否随剂量升高。",
        "criteria": "分组变量有自然顺序且希望检验单调趋势时使用。相比普通卡方检验，趋势检验自由度仅为 1，效能更高。调整混杂因素时改用 Logistic 回归并将有序变量作为连续变量纳入。",
        "assumptions": [
            "分组变量为有序分类，且各水平间距可合理赋值（如 0,1,2,3）",
            "结局为二分类",
            "检验的是线性趋势，不能反映非单调关系"
        ],
        "statistic": "基于剂量评分与结局的协方差构造 Z 统计量，服从标准正态分布；等价于将有序分组作为连续变量纳入 Logistic 回归的得分检验。",
        "pitfalls": "若率随剂量呈 U 型变化，趋势检验可能不显著，此时应改用普通卡方检验；评分赋值会影响结果，应有专业依据。",
        "ref": "Armitage P. Tests for linear trends in proportions and frequencies[J]. Biometrics, 1955, 11: 375-386.",
        "codes": {
            "SAS": r"""proc freq data=df;
   tables dose*disease / trend chisq;
run;
""",
            "R": r"""tab <- table(df$dose, df$disease)
prop.trend.test(tab[,2], rowSums(tab), score=seq_len(nrow(tab)))
# 或：glm(disease ~ dose_score, family=binomial, data=df) 看剂量系数
""",
            "Python": r"""import statsmodels.api as sm
import statsmodels.formula.api as smf

# 将有序剂量赋值为 0,1,2... 后做 Logistic 回归（得分检验等价于趋势检验）
df['dose_score'] = df['dose'].cat.codes if df['dose'].dtype.name=='category' else df['dose']
fit = smf.glm('disease ~ dose_score', data=df,
              family=sm.families.Binomial()).fit()
print(fit.summary())
"""
        },
        "example": {
            "background": "某药物安全性研究将受试者分为低、中、高三个剂量组，观察不良反应发生率是否随剂量增加而升高。",
            "data": "df 含 dose（1=低，2=中，3=高）、ae（0/1）。",
            "steps": "① 计算各组不良反应率并绘图观察趋势；② 以剂量评分为自变量做趋势检验；③ 必要时用 Logistic 回归校正年龄、性别。",
            "interpret": "三组不良反应率分别为 3.1%、7.8%、14.5%，趋势检验 Z=4.21，P<0.0001。提示不良反应发生率随剂量升高呈显著线性上升趋势。"
        }
    },
    {
        "id": "cmh",
        "category": "分类资料与率的比较",
        "name": "Cochran-Mantel-Haenszel 分层卡方检验",
        "tags": ["分层分析", "CMH", "混杂", "分层卡方", "OR"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究'],
        "purpose": ['分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['二分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "按年龄、性别、中心等分层后，分析暴露与疾病的关联，同时控制分层变量的混杂作用，是多中心研究和流行病学分层分析的常用方法。",
        "criteria": "分类结局 + 存在一个明确的混杂分层变量时选用。可计算各层 OR 及 CMH 合并 OR，并做 Breslow-Day 均一性检验判断各层 OR 是否一致。需同时校正多个混杂因素时改用 Logistic 回归。",
        "assumptions": [
            "各层内个体独立，分层变量为混杂因素而非中介变量",
            "各层 OR 具有齐性（Breslow-Day 检验 P>0.10 时合并有意义）",
            "不存在层间效应修饰（否则应分层报告结果）"
        ],
        "statistic": "CMH χ² 统计量基于各层观测频数与期望频数的加权合计；合并 OR 为各层 OR 的加权平均（Mantel-Haenszel 法）。",
        "pitfalls": "若 Breslow-Day 检验提示各层 OR 不一致，说明存在效应修饰，不应强行合并报告单一 OR，而应分层描述。",
        "ref": "Mantel N, Haenszel W. Statistical aspects of the analysis of data from retrospective studies of disease[J]. J Natl Cancer Inst, 1959, 22: 719-748.",
        "codes": {
            "SAS": r"""proc freq data=df;
   tables strata*expose*disease / cmh;
run;
/* 输出 CMH 统计量、Mantel-Haenszel 合并 OR 及齐性检验 */
""",
            "R": r"""# 需为 2x2xK 数组：dim = (暴露, 结局, 层)
tab <- array(c(35,25, 20,40, 50,30, 15,55), dim=c(2,2,2))
mantelhaen.test(tab)      # CMH 检验与合并 OR
""",
            "Python": r"""import statsmodels.api as sm
import pandas as pd

tables = []
for s, g in df.groupby('strata'):
    tables.append(pd.crosstab(g['expose'], g['disease']).values)
st = sm.stats.StratifiedTable(tables)
print(st.summary())
print('HM 合并 OR =', st.oddsratio_pooled)
"""
        },
        "example": {
            "background": "病例对照研究探讨吸烟与肺癌的关系，按年龄组（<50、50~60、>60）分层控制年龄混杂。",
            "data": "df 含 strata（年龄组）、expose（是否吸烟）、disease（病例/对照）。",
            "steps": "① 分年龄组列 2×2 表；② Breslow-Day 检验各层 OR 齐性；③ CMH 检验与合并 OR。",
            "interpret": "三层 OR 分别为 3.2、2.9、3.5，Breslow-Day P=0.78（齐性成立）。CMH χ²=24.6，P<0.0001，合并 OR=3.1（95%CI 2.0~4.8）。控制年龄后吸烟仍显著增加肺癌风险。"
        }
    },

    # ==================== 四、相关与回归 ====================
    {
        "id": "pearson_corr",
        "category": "相关与回归",
        "name": "Pearson 直线相关分析",
        "tags": ["相关", "Pearson", "线性相关", "连续变量"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "分析两个连续变量之间线性关系的方向与强度，如身高与体重、BMI 与收缩压的相关性。",
        "criteria": "两变量均为连续型且近似正态、关系近似线性时选用。若为等级资料、明显偏态或非线性关系，改用 Spearman 秩相关。相关分析不区分自变量与因变量。",
        "assumptions": [
            "两变量为连续型且近似服从双变量正态",
            "关系是线性的",
            "观测对相互独立，无明显极端离群值"
        ],
        "statistic": "相关系数 r ∈ [-1,1]，正负表示方向，绝对值表示线性相关强度；t = r√[(n-2)/(1-r²)]。",
        "pitfalls": "相关不等于因果；r 显著不代表关系有实际意义（大样本时很小的 r 也可显著）；离群值对 r 影响很大；非线性关系需先散点图判断。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 145-160.",
        "codes": {
            "SAS": r"""proc corr data=df pearson;
   var bmi sbp;
   with sbp;
run;
/* 或 proc corr data=df plots=scatter; */
""",
            "R": r"""cor.test(df$bmi, df$sbp, method="pearson")
plot(df$bmi, df$sbp)     # 先看散点图
""",
            "Python": r"""import scipy.stats as stats

r, p = stats.pearsonr(df['bmi'], df['sbp'])
print(f'r={r:.4f}, P={p:.4g}')
# 置信区间
ci = stats.pearsonr(df['bmi'], df['sbp']).confidence_interval()
print(f'r 的 95%CI: {ci.low:.3f} ~ {ci.high:.3f}')
"""
        },
        "example": {
            "background": "某体检资料包含 500 名成人 BMI 与收缩压数据，欲了解两者是否存在线性关联。",
            "data": "df 含 bmi（kg/m²）、sbp（mmHg）。",
            "steps": "① 绘制散点图确认线性趋势；② 正态性检验；③ Pearson 相关分析并给出 95%CI。",
            "interpret": "散点图呈轻度正向线性趋势，r=0.42，P<0.0001，95%CI 0.35~0.49。BMI 与收缩压呈中等程度正相关。若要量化 BMI 每增加 1 单位收缩压的变化量，应进一步做线性回归。"
        }
    },
    {
        "id": "spearman_corr",
        "category": "相关与回归",
        "name": "Spearman 秩相关分析",
        "tags": ["相关", "Spearman", "秩相关", "等级资料", "偏态"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "等级资料之间、或连续变量明显偏态/存在离群值时的相关分析，如文化程度与健康状况等级的相关性。",
        "criteria": "变量为有序分类、或不满足双变量正态、或关系单调但非线性时选用。基于秩次计算，对离群值稳健。",
        "assumptions": [
            "两变量至少为有序尺度",
            "观测对相互独立",
            "变量间存在单调关系（不要求线性）"
        ],
        "statistic": "Spearman ρ 为两变量秩次之间的 Pearson 相关系数，取值范围与解释同 r。",
        "pitfalls": "ρ 显著只说明存在单调关联，不等于线性关系；有大量并列秩次时需进行 ties 校正。",
        "ref": "孙振球, 徐勇勇. 医学统计学[M]. 第4版. 北京: 人民卫生出版社, 2014: 145-160.",
        "codes": {
            "SAS": r"""proc corr data=df spearman;
   var educ health;
run;
""",
            "R": r"""cor.test(df$educ, df$health, method="spearman")
""",
            "Python": r"""import scipy.stats as stats

rho, p = stats.spearmanr(df['educ'], df['health'])
print(f'rho={rho:.4f}, P={p:.4g}')
"""
        },
        "example": {
            "background": "调查 300 名居民的文化程度（1~4 级）与自评健康状况（1~5 级），分析两者是否相关。",
            "data": "df 含 educ（有序等级）、health（有序等级）。",
            "steps": "① 变量均为等级资料，不适合 Pearson 相关；② Spearman 秩相关分析；③ 报告 ρ 及 P 值。",
            "interpret": "ρ=0.31，P<0.0001。文化程度越高，自评健康状况越好，二者存在弱到中等程度的正向单调关联。若需校正年龄、性别等混杂因素，可考虑有序 Logistic 回归。"
        }
    },
    {
        "id": "multiple_linear",
        "category": "相关与回归",
        "name": "多重线性回归",
        "tags": ["回归", "线性", "连续结局", "混杂校正", "影响因素"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联', '预测建模', '比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "分析多个因素对连续型结局的影响，同时校正混杂变量，如分析 BMI、年龄、性别对收缩压的独立作用。",
        "criteria": "结局为连续变量、需同时纳入多个自变量（含混杂因素）时选用。分类自变量需设置哑变量；若结局明显偏态，考虑对数变换或广义线性模型。",
        "assumptions": [
            "线性：自变量与结局均数呈线性关系",
            "独立性：观测相互独立",
            "方差齐性：残差方差恒定",
            "正态性：残差近似正态（而非原始变量）",
            "自变量间不存在严重多重共线性（VIF<10）"
        ],
        "statistic": "偏回归系数 β 表示其他变量固定时，自变量每增加 1 单位结局的平均变化；R² 表示模型解释的变异比例。",
        "pitfalls": "回归系数不等于因果效应；遗漏重要混杂变量会导致偏倚；逐步回归易产生假阳性，应以专业知识为主选择变量；注意检查残差诊断图。",
        "ref": "Hosmer DW, Lemeshow S. Applied Linear Regression Models[M]. 4th ed. McGraw-Hill, 2005.",
        "codes": {
            "SAS": r"""proc reg data=df;
   model sbp = bmi age sex / vif stb;
   output out=diag r=resid p=pred;
run;
/* 分类自变量用 class 语句：proc glm data=df; class sex; model sbp=bmi age sex; */
""",
            "R": r"""fit <- lm(sbp ~ bmi + age + sex, data=df)
summary(fit)
plot(fit)                        # 残差诊断
library(car); vif(fit)           # 多重共线性
""",
            "Python": r"""import statsmodels.formula.api as smf

fit = smf.ols('sbp ~ bmi + age + C(sex)', data=df).fit()
print(fit.summary())
from statsmodels.stats.outliers_influence import variance_inflation_factor
# VIF 检查（需含截距的设计矩阵）
"""
        },
        "example": {
            "background": "利用 800 名体检者资料，分析 BMI、年龄、性别对收缩压的独立影响。",
            "data": "df 含 sbp、bmi、age、sex（0=女，1=男）。",
            "steps": "① 单因素分析筛选变量；② 建立多重线性回归模型；③ 残差诊断与 VIF 检验；④ 报告偏回归系数及 95%CI。",
            "interpret": "模型 R²=0.28。校正其他因素后，BMI 每增加 1 kg/m²，收缩压平均升高 1.24 mmHg（95%CI 0.95~1.53，P<0.001）；男性比女性高 4.6 mmHg。残差诊断未见明显异常，VIF 均<2。"
        }
    },
    {
        "id": "binary_logistic",
        "category": "相关与回归",
        "name": "二元 Logistic 回归",
        "tags": ["回归", "logistic", "二分类结局", "危险因素", "OR", "预测模型"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联', '预测建模', '比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['二分类'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "结局为二分类（患病/未患病、死亡/生存）时，筛选危险因素、校正混杂或构建预测模型，是公共卫生研究最常用的多因素分析方法。",
        "criteria": "二分类结局 + 多个自变量（连续或分类）。输出 OR 值及其 95%CI。若结局为稀有事件（发生率<10%），OR 会高估 RR，可考虑 Poisson 回归稳健方差。",
        "assumptions": [
            "结局为二分类且观测独立",
            "自变量与 logit(P) 呈线性关系",
            "无严重多重共线性",
            "样本量足够（通常每个自变量至少需要 10~20 个结局事件）"
        ],
        "statistic": "logit(P) = β₀ + Σβᵢxᵢ，OR = exp(β)；优势比表示其他变量固定时，暴露组发生结局的优势是非暴露组的多少倍。",
        "pitfalls": "横断面研究中的 OR 是患病优势比，不能直接解释为风险比；不能把 OR 当作 RR 报告；分类变量需指定参照组；模型需做 Hosmer-Lemeshow 拟合优度检验。",
        "ref": "Hosmer DW, Lemeshow S, Sturdivant RX. Applied Logistic Regression[M]. 3rd ed. Wiley, 2013.",
        "codes": {
            "SAS": r"""proc logistic data=df descending;
   class sex(ref='0') educ(ref='1') / param=ref;
   model disease(event='1') = age bmi sex educ smoke / clodds=wald;
   output out=pred p=prob;
run;
/* 需输出 RR 时用 loglink：model ... / link=log; */
""",
            "R": r"""fit <- glm(disease ~ age + bmi + sex + educ + smoke,
           data=df, family=binomial(link="logit"))
summary(fit)
exp(cbind(OR=coef(fit), confint(fit)))     # OR 及 95%CI
library(ResourceSelection); hoslem.test(fit$y, fitted(fit))
""",
            "Python": r"""import numpy as np
import statsmodels.formula.api as smf

fit = smf.logit('disease ~ age + bmi + C(sex) + smoke', data=df).fit()
print(fit.summary())
print('OR ='); print(np.exp(fit.params))
print('95%CI ='); print(np.exp(fit.conf_int()))
# df['pred_prob'] = fit.predict(df)   # 预测概率
"""
        },
        "example": {
            "background": "病例对照研究探讨 2 型糖尿病的危险因素，纳入年龄、BMI、性别、吸烟、家族史等变量。",
            "data": "df 含 disease（0/1）、age、bmi、sex、smoke、family。",
            "steps": "① 单因素 Logistic 回归筛选（P<0.10）；② 多因素模型纳入有意义变量及重要混杂因素；③ 检验共线性与拟合优度；④ 计算 OR 及 95%CI。",
            "interpret": "校正其他因素后，BMI≥28 者患病优势是正常者的 2.34 倍（95%CI 1.52~3.61），有家族史者 OR=3.08（95%CI 1.89~5.02），吸烟者 OR=1.61（P=0.04）。Hosmer-Lemeshow P=0.42，模型拟合良好。"
        }
    },
    {
        "id": "ordinal_logistic",
        "category": "相关与回归",
        "name": "有序 Logistic 回归（累积比数模型）",
        "tags": ["回归", "有序logistic", "等级结局", "比例优势", "累积比数"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联', '预测建模', '比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['有序多分类'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "结局为有序等级分类（如疗效：无效/好转/显效；满意度：差/中/好）时，分析影响因素并校正混杂。",
        "criteria": "结局变量为有序多分类且满足比例优势假设（各等级间自变量的 OR 相同）时选用。若比例优势假设不成立，改用多分类无序 Logistic 回归或部分比例优势模型。",
        "assumptions": [
            "结局为有序分类",
            "比例优势假设：自变量对不同累计等级的影响一致",
            "观测独立，无严重共线性"
        ],
        "statistic": "累积 logit：logit[P(Y≥j)] = αⱼ + Σβᵢxᵢ；βᵢ 的 exp 为比例优势比，表示自变量每增加 1 单位，结局进入更高等级的优势比。",
        "pitfalls": "必须先检验比例优势假设（SAS 的 Score 检验、R 的 nominal_test）；不满足时强行使用会给出误导性结论。不要把有序结局简单当作连续变量做线性回归。",
        "ref": "Agresti A. Analysis of Ordinal Categorical Data[M]. 2nd ed. Wiley, 2010.",
        "codes": {
            "SAS": r"""proc logistic data=df;
   class sex / param=ref;
   model effect(descending) = age treatment sex / link=logit;
   oddsratio;
run;
/* 检验比例优势假设：model ... / score; 若 P<0.05 则不满足 */
""",
            "R": r"""library(ordinal)
fit <- clm(effect ~ age + treatment + sex, data=df, link="logit")
summary(fit)
nominal_test(fit)     # 比例优势假设检验（P>0.05 满足）
scale_test(fit)
""",
            "Python": r"""import statsmodels.api as sm

X = sm.add_constant(df[['age', 'treatment', 'sex_female']])
mod = sm.OrdinalModel(df['effect'], X)
res = mod.fit()
print(res.summary())
"""
        },
        "example": {
            "background": "一项临床试验比较新药与对照药对某病的疗效，疗效分为无效、好转、显效三级，欲评价新药疗效并校正年龄与性别。",
            "data": "df 含 effect（1=无效，2=好转，3=显效）、treatment（0=对照，1=新药）、age、sex。",
            "steps": "① 描述各组疗效等级构成；② 拟合累积比数模型；③ 比例优势假设检验；④ 计算比例优势比 OR。",
            "interpret": "比例优势假设检验 P=0.63（满足）。新药组的比例优势比 OR=2.45（95%CI 1.53~3.92，P<0.001），即新药组达到更好疗效等级的优势约为对照组的 2.45 倍。"
        }
    },
    {
        "id": "poisson_reg",
        "category": "相关与回归",
        "name": "Poisson 回归（计数资料）",
        "tags": ["回归", "Poisson", "计数", "发病密度", "稀有事件", "RR"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联', '预测建模', '比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['计数'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "结局为事件发生次数（如某个观察期内的发病例数、跌倒次数）时，分析暴露因素对发生频率的影响；也常用于队列研究估计 RR。",
        "criteria": "结局为计数资料且近似服从 Poisson 分布。存在过度离散（方差>均数）时采用准 Poisson 或负二项回归；有明确观察时间/人年时应纳入 offset 项。",
        "assumptions": [
            "结局为计数，且均值与方差近似相等",
            "各观测独立",
            "事件发生概率在观察期内相对恒定",
            "必要时以人时（person-time）作为 offset"
        ],
        "statistic": "log(E[Y]) = log(offset) + β₀ + Σβᵢxᵢ，exp(β) 为发生率比 RR（率比）。",
        "pitfalls": "忽视过度离散会低估标准误、夸大显著性；不要对普通二分类结局随意用 Poisson 回归（除非为估计 RR 并使用稳健标准误）。",
        "ref": "Cameron AC, Trivedi PK. Regression Analysis of Count Data[M]. 2nd ed. Cambridge University Press, 2013.",
        "codes": {
            "SAS": r"""proc genmod data=df;
   class group;
   model cases = group age / dist=poisson link=log offset=logperson;
   estimate 'RR' group 1 / exp;
run;
/* 过度离散：model ... / dist=poisson scale=pearson; */
""",
            "R": r"""fit <- glm(cases ~ group + age + offset(log(person)),
           data=df, family=poisson(link="log"))
summary(fit); exp(coef(fit))
library(MASS); fit.nb <- glm.nb(cases ~ group + age + offset(log(person)), data=df)
""",
            "Python": r"""import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf

df['logperson'] = np.log(df['person'])
fit = smf.glm('cases ~ group + age', data=df,
              family=sm.families.Poisson(),
              offset=df['logperson']).fit()
print(fit.summary()); print('RR =', np.exp(fit.params))
# 过度离散时：family=sm.families.NegativeBinomial()
"""
        },
        "example": {
            "background": "某职业队列研究随访 5 年，比较接触粉尘工人与非接触工人的呼吸道疾病发病密度，校正年龄与吸烟史。",
            "data": "df 含 cases（发病例数）、person（人年）、expose（0/1）、age、smoke。",
            "steps": "① 以人年为 offset 拟合 Poisson 回归；② 检验过度离散；③ 计算发病密度比 RR 及 95%CI。",
            "interpret": "粉尘接触组发病密度为 12.4/1000 人年，非接触组为 5.1/1000 人年。校正年龄与吸烟后，RR=2.18（95%CI 1.44~3.30，P<0.001）。过度离散检验不显著，模型适用。"
        }
    },

    # ==================== 五、生存分析与纵向数据 ====================
    {
        "id": "km_logrank",
        "category": "生存分析与纵向数据",
        "name": "Kaplan-Meier 生存曲线与 Log-rank 检验",
        "tags": ["生存分析", "Kaplan-Meier", "Log-rank", "生存率", "删失"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['生存分析', '比较差异-独立两组或多组'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['生存时间'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "随访资料中结局为“是否发生事件（死亡、复发）”及发生时间，存在失访（删失），比较不同组生存曲线并估计某时点生存率。",
        "criteria": "带有删失的时间-事件资料首选。KM 法估计生存率，Log-rank 检验比较组间曲线差异。需校正混杂因素或多因素分析时用 Cox 回归。",
        "assumptions": [
            "删失为随机删失，与结局无关",
            "各组生存时间相互独立",
            "生存时间准确测量，起点定义一致",
            "Log-rank 检验假定各组风险比恒定（比例风险）"
        ],
        "statistic": "KM 估计 S(t)=∏(1-dᵢ/nᵢ)；Log-rank 检验比较整个随访期内观察事件数与期望事件数的累计差异，服从 χ² 分布。",
        "pitfalls": "不能把删失当作“未发生事件”简单处理；生存曲线的尾部（风险人数很少时）不稳定，不宜过度解读；若曲线明显交叉，Log-rank 检验效能下降。",
        "ref": "Kleinbaum DG, Klein M. Survival Analysis: A Self-Learning Text[M]. 3rd ed. Springer, 2012.",
        "codes": {
            "SAS": r"""proc lifetest data=df plots=survival(cb) notable;
   time time*status(0);
   strata group;
   tests logrank;
run;
/* status: 1=发生事件, 0=删失 */
""",
            "R": r"""library(survival)
fit <- survfit(Surv(time, status) ~ group, data=df)
print(fit); plot(fit, col=1:2, lty=1:2)
survdiff(Surv(time, status) ~ group, data=df, rho=0)   # log-rank
""",
            "Python": r"""from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test

kmf = KaplanMeierFitter()
for g, sub in df.groupby('group'):
    kmf.fit(sub['time'], event_observed=sub['status'], label=g)
    print(g, '中位生存时间=', kmf.median_survival_time_)
    kmf.plot_survival_function()

res = logrank_test(df.loc[df.group=='A','time'], df.loc[df.group=='B','time'],
                   event_observed_A=df.loc[df.group=='A','status'],
                   event_observed_B=df.loc[df.group=='B','status'])
print(res)
"""
        },
        "example": {
            "background": "一项肿瘤随访研究纳入 200 例患者，比较两种治疗方案的 3 年生存率，中位随访 28 个月，其中 42 例失访。",
            "data": "df 含 time（随访月数）、status（1=死亡，0=删失）、group（A/B）。",
            "steps": "① KM 法估计两组生存曲线及 36 个月生存率；② Log-rank 检验比较曲线；③ 报告中位生存时间与风险人数。",
            "interpret": "A 组 3 年生存率 68.2%，B 组 49.5%；中位生存时间分别为 41 个月与 29 个月。Log-rank χ²=8.42，P=0.0037，A 组生存显著优于 B 组。若需校正分期、年龄等混杂因素，应进一步做 Cox 回归。"
        }
    },
    {
        "id": "cox_reg",
        "category": "生存分析与纵向数据",
        "name": "Cox 比例风险回归模型",
        "tags": ["生存分析", "Cox", "风险比", "HR", "比例风险", "多因素"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['生存分析', '分析关联', '预测建模'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['生存时间'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "生存资料的多因素分析，在校正年龄、分期、治疗方案等多个因素后评价某暴露因素对死亡/复发风险的影响。",
        "criteria": "时间-事件结局 + 需校正多个混杂因素时选用，输出风险比 HR。必须先检验比例风险（PH）假设；不满足时考虑时依协变量、分层 Cox 或加速失效时间模型。",
        "assumptions": [
            "比例风险假设：各协变量对风险比的影响不随时间变化",
            "观测独立，删失随机",
            "协变量与 log(hazard) 呈线性关系",
            "样本量足够（通常每个事件至少 10 个）"
        ],
        "statistic": "h(t|X) = h₀(t)·exp(Σβᵢxᵢ)，HR = exp(β)，表示其他因素固定时某因素使瞬时风险增加/降低的倍数；基线风险 h₀(t) 无需指定。",
        "pitfalls": "不满足 PH 假设时 HR 的解释不成立；不要把 Cox 回归的 HR 直接当成风险比 RR；分类变量需指定参照组；需检查 PH 假设（Schoenfeld 残差）。",
        "ref": "Cox DR. Regression models and life-tables[J]. J R Stat Soc B, 1972, 34: 187-220.",
        "codes": {
            "SAS": r"""proc phreg data=df;
   model time*status(0) = age stage treatment / risklimits;
   assessment var=(age stage treatment) / resample;  /* PH 假设检验 */
   output out=diag ressch=sch;
run;
""",
            "R": r"""library(survival)
fit <- coxph(Surv(time, status) ~ age + stage + treatment, data=df)
summary(fit)
library(survival); cox.zph(fit)      # PH 假设检验，P>0.05 满足
""",
            "Python": r"""from lifelines import CoxPHFitter

cph = CoxPHFitter()
cph.fit(df[['time','status','age','stage','treatment']],
        duration_col='time', event_col='status')
cph.print_summary()
cph.check_assumptions(df[['time','status','age','stage','treatment']])
"""
        },
        "example": {
            "background": "对 300 例肺癌患者随访，评价新型靶向治疗对总生存期的影响，校正年龄、性别与肿瘤分期。",
            "data": "df 含 time（月）、status（1=死亡，0=删失）、treatment、age、stage。",
            "steps": "① KM 曲线与 Log-rank 初步比较；② 拟合 Cox 模型；③ Schoenfeld 残差检验 PH 假设；④ 报告 HR 与 95%CI。",
            "interpret": "校正年龄、性别与分期后，靶向治疗组死亡风险降低 42%（HR=0.58，95%CI 0.41~0.82，P=0.002）。PH 假设检验 P=0.31，满足比例风险假设。"
        }
    },
    {
        "id": "gee",
        "category": "生存分析与纵向数据",
        "name": "广义估计方程（GEE）",
        "tags": ["GEE", "纵向数据", "重复测量", "聚类相关", "群体健康"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联', '比较差异-配对两组', '比较差异-独立两组或多组', '预测建模'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '二分类', '计数'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['是'],
        "scenario": "分析具有组内相关性的数据：同一对象多次随访测量、整群抽样中同一群组成员的数据，结局可为连续、二分类或计数。",
        "criteria": "数据存在聚类/重复测量结构且关注群体平均效应（population-averaged effect）时选用。若关注个体特异效应，选混合效应模型。相关结构可选可交换、自回归 AR(1) 或非结构化。",
        "assumptions": [
            "聚类内相关结构设定合理（可用 QIC 选择）",
            "聚类间相互独立",
            "聚类数足够多（通常≥30 个簇）",
            "边缘均值模型设定正确"
        ],
        "statistic": "通过广义估计方程直接估计边缘均值模型的回归系数 β，采用稳健（sandwich）标准误校正组内相关，输出 RR/OR 等效应指标。",
        "pitfalls": "聚类数过少时稳健标准误估计偏小，需做小样本校正；GEE 与混合模型回答的问题不同（群体平均 vs 个体特异），不可混用解释。",
        "ref": "Liang KY, Zeger SL. Longitudinal data analysis using generalized linear models[J]. Biometrika, 1986, 73: 13-22.",
        "codes": {
            "SAS": r"""proc genmod data=df descending;
   class id group;
   model outcome = group time age / dist=bin link=logit;
   repeated subject=id / type=exch covb corrw;
run;
/* type=exch 可交换结构；type=ar 自回归结构 */
""",
            "R": r"""library(geepack)
fit <- geeglm(outcome ~ group + time + age, id=id, data=df,
              family=binomial(link="logit"), corstr="exchangeable")
summary(fit); exp(coef(fit))
""",
            "Python": r"""import statsmodels.api as sm
import statsmodels.formula.api as smf

fam = sm.families.Binomial()
fit = smf.gee('outcome ~ group + time + age', groups='id',
              data=df, family=fam, cov_struct=sm.cov_struct.Exchangeable()).fit()
print(fit.summary())
"""
        },
        "example": {
            "background": "某市 40 个社区开展健康干预，每个社区随访 3 年，每年调查居民吸烟率，评价干预效果并校正年龄构成。",
            "data": "df 长格式：community（簇）、year、smoke（0/1）、intervene（0/1）、age。",
            "steps": "① 以社区为聚类单位；② 二分类结局用 logit 链接、可交换相关结构；③ 使用稳健标准误估计干预效应。",
            "interpret": "GEE 结果显示干预社区吸烟率下降更明显，校正年龄后 OR=0.68（95%CI 0.52~0.89，P=0.005）。说明干预使吸烟的优势降低约 32%。"
        }
    },
    {
        "id": "mixed_model",
        "category": "生存分析与纵向数据",
        "name": "线性混合效应模型",
        "tags": ["混合效应", "随机效应", "多层模型", "个体特异", "缺失值"],
        "study_design": ['队列研究', '临床试验（包括诊断/筛查评价）', '社区干预试验'],
        "purpose": ['分析关联', '比较差异-配对两组', '比较差异-独立两组或多组', '预测建模'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['是'],
        "scenario": "连续结局的纵向随访或分层数据（学生属于班级、患者属于医院），同时考虑个体内相关与个体间差异，允许各对象有不同基线。",
        "criteria": "连续结局 + 聚类/重复测量结构，关注个体特异效应或存在不平衡数据时选用。二分类结局应使用广义线性混合模型（GLMM）。",
        "assumptions": [
            "随机效应服从正态分布（通常假设随机截距）",
            "残差独立且近似正态、方差齐",
            "聚类间独立",
            "随机效应结构与真实数据结构相符"
        ],
        "statistic": "y = Xβ + Zb + ε，β 为固定效应（总体平均），b 为随机效应（个体偏离）；通过 REML/ML 估计方差成分。",
        "pitfalls": "随机效应结构过于复杂易导致拟合不收敛；聚类数很少（<20）时方差成分估计不可靠；与 GEE 的效应解释不同，不可混为一谈。",
        "ref": "Pinheiro JC, Bates DM. Mixed-Effects Models in S and S-PLUS[M]. Springer, 2000.",
        "codes": {
            "SAS": r"""proc mixed data=df method=reml;
   class id group time;
   model sbp = group time group*time / ddfm=satterth;
   random intercept / subject=id;
   lsmeans group*time / pdiff adjust=tukey;
run;
""",
            "R": r"""library(lme4); library(lmerTest)
fit <- lmer(sbp ~ group * time + (1|id), data=df, REML=TRUE)
summary(fit); ranef(fit)
anova(fit)
""",
            "Python": r"""import statsmodels.formula.api as smf

md = smf.mixedlm('sbp ~ group + time', data=df,
                 groups=df['id'], re_formula='~1')
res = md.fit(reml=True)
print(res.summary())
"""
        },
        "example": {
            "background": "某研究在 15 家医院各纳入 20 名高血压患者，随访 3 次测量收缩压，评价两种管理模式效果，考虑医院与患者的层级结构。",
            "data": "df 含 hospital、id、time、group、sbp。",
            "steps": "① 以医院和患者为随机截距建立三层模型；② 固定效应为 group、time 及其交互；③ 比较模型 AIC 选择最优随机效应结构。",
            "interpret": "group×time 交互项 β=-3.2 mmHg/次（P=0.01），提示新模式组收缩压下降更快。医院间方差成分占总变异的 8.4%，提示存在一定中心效应，采用混合模型是必要的。"
        }
    },

    # ==================== 六、诊断评价与专题方法 ====================
    {
        "id": "roc",
        "category": "诊断评价与专题方法",
        "name": "ROC 曲线与诊断效能评价",
        "tags": ["ROC", "AUC", "诊断试验", "敏感度", "特异度", "截断值"],
        "study_design": ['临床试验（包括诊断/筛查评价）'],
        "purpose": ['诊断评价', '预测建模'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '二分类', '有序多分类'],
        "independent_count": ['1个'],
        "repeated_measures": ['否'],
        "scenario": "评价某个连续型标志物或预测模型对疾病二分类结局的判别能力，确定最佳截断值并报告敏感度、特异度、约登指数等。",
        "criteria": "连续型检验变量 + 金标准二分类结局。比较多种标志物时用 Kruskal-Wallis 法或 DeLong 检验比较 AUC。需校正混杂因素时可在 Logistic 模型基础上绘制 ROC。",
        "assumptions": [
            "金标准可靠且独立于待评价试验",
            "研究对象具有代表性（应包括不同严重程度的病例）",
            "截断值的确定需结合临床实际，不能仅依赖统计最优"
        ],
        "statistic": "AUC（曲线下面积）表示随机抽取一例病例与一例非病例，前者检测值高于后者的概率；约登指数 = 敏感度 + 特异度 - 1。",
        "pitfalls": "AUC 高不代表校准度好；病例对照构成的样本会高估诊断效能；用同一数据筛选截断值并评价效能会引入乐观偏倚，最好外部验证。",
        "ref": "Hanley JA, McNeil BJ. The meaning and use of the area under a receiver operating characteristic (ROC) curve[J]. Radiology, 1982, 143: 29-36.",
        "codes": {
            "SAS": r"""proc logistic data=df descending;
   model disease(event='1') = marker / outroc=roc out=pred;
   roccontrast;
run;
/* 用 roc 数据集绘制 ROC 曲线并计算 AUC */
proc logistic data=df; model disease(event='1') = marker; run;
""",
            "R": r"""library(pROC)
roc_obj <- roc(df$disease, df$marker, levels=c(0,1))
auc(roc_obj); ci.auc(roc_obj)
plot(roc_obj, main="ROC Curve")
coords(roc_obj, "best", ret=c("threshold","sensitivity","specificity","youden"))
""",
            "Python": r"""import numpy as np
from sklearn.metrics import roc_curve, auc, roc_auc_score

fpr, tpr, thresholds = roc_curve(df['disease'], df['marker'])
roc_auc = auc(fpr, tpr)
print(f'AUC={roc_auc:.4f}')
youden = tpr - fpr
best = np.argmax(youden)
print(f'最佳截断值={thresholds[best]:.3f}, '
      f'敏感度={tpr[best]:.3f}, 特异度={1-fpr[best]:.3f}')
"""
        },
        "example": {
            "background": "拟评价血清标志物 X 对早期肺癌的诊断价值，纳入 120 例确诊患者与 180 例健康对照。",
            "data": "df 含 disease（1=病例，0=对照）、marker（连续检测值）。",
            "steps": "① 绘制 ROC 曲线并计算 AUC 及 95%CI；② 用约登指数最大法确定截断值；③ 报告该截断值下敏感度、特异度、阳性预测值。",
            "interpret": "AUC=0.87（95%CI 0.82~0.91），具有较好诊断价值。最佳截断值 15.6 ng/mL，此时敏感度 82.5%，特异度 79.4%，约登指数 0.619。"
        }
    }
]

# 类别顺序（用于侧边栏展示）
CATEGORY_ORDER = [
    "描述性分析",
    "均数比较与秩和检验",
    "分类资料与率的比较",
    "相关与回归",
    "生存分析与纵向数据",
    "诊断评价与专题方法",
]

# 向导选项定义（顺序即提问顺序）
WIZARD_OPTIONS = {
    "study_design": [
        "横断面研究（现况调查）", "病例对照研究", "队列研究",
        "临床试验（包括诊断/筛查评价）", "社区干预试验",
    ],
    "purpose": [
        "描述现状", "比较差异-单组", "比较差异-配对两组", "比较差异-独立两组或多组",
        "分析关联", "预测建模", "生存分析", "诊断评价",
    ],
    "sampling": ["简单随机抽样", "分层抽样", "整群随机", "多阶段抽样/复杂抽样"],
    "outcome": ["定量", "二分类", "无序多分类", "有序多分类", "计数", "生存时间"],
    "independent_count": ["1个", "2个及以上"],
    "repeated_measures": ["是", "否"],
}

# 向导问题中「其他/暂不确定」的选项文案
UNCERTAIN = "暂不确定 / 通用"

# 各维度权重（总分越高匹配度越好）
SCORE_WEIGHTS = {
    "study_design": 3, "purpose": 3, "sampling": 2, "outcome": 3,
    "independent_count": 2, "repeated_measures": 2,
}

# 不同研究设计的解读提示（分析方案结果页展示）
DESIGN_NOTES = {
    "横断面研究（现况调查）": "横断面研究通常只能分析关联，不能直接推断因果；患病率比较可用卡方检验或 Logistic 回归。",
    "病例对照研究": "病例对照研究不能直接计算发病率或死亡率，通常用 Logistic 回归估计 OR；生存分析需特别谨慎。",
    "队列研究": "队列研究可计算 RR/HR；若结局较常见，Logistic 的 OR 可能高估 RR，可考虑 Poisson 回归稳健方差。",
    "临床试验（包括诊断/筛查评价）": "随机分组设计可支持因果推断；诊断/筛查评价优先看 ROC、敏感度与特异度。",
    "社区干预试验": "以社区或群体为随机单位时需考虑群内相关，优先考虑 GEE 或混合效应模型。",
}

# ============================
# 页面配置（必须是第一条 Streamlit 命令）
# ============================
st.set_page_config(
    page_title="公共卫生数据统计分析方法选择辅助工具 V1.0",
    page_icon="🧭",
    layout="wide",
)

# ============================
# 会话状态初始化
# ============================
DEFAULTS = {
    "page": "home",
    "selected_id": METHODS[0]["id"],
    "wiz_step": 1,
    "wiz_done": False,
    "wiz_answers": {k: UNCERTAIN for k in WIZARD_OPTIONS},
}

for _k, _v in DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

# 若旧版会话仍保留上一版向导键，自动迁移到新六问
if set(st.session_state.get("wiz_answers", {})) != set(WIZARD_OPTIONS):
    st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIONS}
    st.session_state.wiz_step = 1
    st.session_state.wiz_done = False
elif st.session_state.wiz_answers.get("purpose") == "比较差异":
    st.session_state.wiz_answers["purpose"] = UNCERTAIN
    st.session_state.wiz_step = 2
    st.session_state.wiz_done = False

# 若通过首页按钮 / URL 参数跳转；旧方法解析链接统一进入智能方法选择
if st.query_params.get("goto") in {"wizard", "library", "analysis", "compare"}:
    _goto = st.query_params.get("goto")
    st.session_state.page = "wizard" if _goto in {"library", "analysis", "compare"} else _goto
    st.query_params.clear()
    st.rerun()

# 横向选择卡片通过 URL 参数回传选择结果
if st.session_state.page == "wizard":
    for _dim, _options in WIZARD_OPTIONS.items():
        _selected = st.query_params.get(f"sel_{_dim}")
        if _selected in _options:
            st.session_state.wiz_answers[_dim] = _selected
            st.session_state.wiz_done = False

DIM_LABEL = {
    "study_design": "研究设计类型",
    "purpose": "研究目的",
    "sampling": "抽样方式",
    "outcome": "结局变量类型",
    "independent_count": "自变量个数",
    "repeated_measures": "是否重复测量",
}

WIZARD_QUESTIONS = {
    "study_design": ("这项研究属于哪种设计类型？", "研究设计决定了因果解释强度和可选的分析策略；诊断/筛查评价归入临床试验。"),
    "purpose": ("这项研究主要想做什么？", "比较差异时请进一步选择单组、配对两组，或独立两组/多组；其余按分析目的选择。"),
    "sampling": ("研究对象采用什么抽样方式？", "整群或复杂抽样通常需考虑群内相关、抽样权重或设计效应。"),
    "outcome": ("主要结局变量是什么类型？", "定量资料还需在方法详情中进一步判断正态性；分类、计数与生存时间对应不同模型。"),
    "independent_count": ("分析中涉及几个自变量？", "仅比较一组与总体、两组或多组差异时，分组变量计为 1 个自变量；回归模型可同时纳入多个变量。"),
    "repeated_measures": ("是否为重复测量资料？", "同一研究对象在不同时间或条件下接受多次测量属于重复测量，包括配对前后测量；不同研究对象仅测量一次选“否”。"),
}


# ============================
# 前提假设检验代码（自动附加到各方法的三语言程序）
# 说明：部分假设（独立性、随机删失、金标准可靠性）不能仅靠数据检验，
#       需结合研究设计、数据采集过程和专业判断；代码用于检查可验证部分。
# ============================
ASSUMPTION_CHECKS = {
    "desc_continuous": {
        "SAS": """/* 正态性、极端值及缺失情况 */
proc univariate data=df normal plot;
   var sbp;
run;
proc means data=df n nmiss min max mean std median q1 q3;
   var sbp;
run;""",
        "R": """shapiro.test(df$sbp)
qqnorm(df$sbp); qqline(df$sbp, col="red")
summary(df$sbp); table(is.na(df$sbp))""",
        "Python": """from scipy import stats
import matplotlib.pyplot as plt
x = df['sbp'].dropna()
print('Shapiro-Wilk:', stats.shapiro(x))
stats.probplot(x, dist='norm', plot=plt)
plt.title('Normal Q-Q plot'); plt.show()
print(df['sbp'].describe())""",
    },
    "desc_categorical": {
        "SAS": """/* 检查缺失、类别取值及频数合计 */
proc freq data=df;
   tables educ / missing nlevels nocum;
run;""",
        "R": """table(df$educ, useNA="ifany")
sum(is.na(df$educ))""",
        "Python": """print(df['educ'].value_counts(dropna=False))
print('缺失例数:', df['educ'].isna().sum())""",
    },
    "one_sample_t": {
        "SAS": """/* 单样本 t 检验的正态性前提：Shapiro-Wilk 及 Q-Q 图 */
proc univariate data=df normal plot;
   var sbp;
run;""",
        "R": """shapiro.test(df$sbp)
qqnorm(df$sbp); qqline(df$sbp, col="red")""",
        "Python": """from scipy import stats
import matplotlib.pyplot as plt
x = df['sbp'].dropna()
print('Shapiro-Wilk:', stats.shapiro(x))
stats.probplot(x, dist='norm', plot=plt); plt.show()""",
    },
    "independent_t": {
        "SAS": """/* proc ttest 的 Tests for Normality 检查各组正态性；
   Equality of Variances 检查两组方差齐性 */
proc ttest data=df alpha=0.05;
   class group;
   var sbp;
run;""",
        "R": """# 各组正态性 + 两组方差齐性
tapply(df$sbp, df$group, shapiro.test)
car::leveneTest(sbp ~ group, data=df, center=median)""",
        "Python": """from scipy import stats
for name, g in df.groupby('group'):
    print(name, stats.shapiro(g['sbp'].dropna()))
print('Levene:', stats.levene(*[g['sbp'].dropna() for _, g in df.groupby('group')], center='median'))""",
    },
    "paired_t": {
        "SAS": """/* 配对 t 检验检验差值正态性，而不是分别检验前后测量值 */
data diag; set df; d = after - before; run;
proc univariate data=diag normal plot; var d; run;""",
        "R": """d <- df$after - df$before
shapiro.test(d)
qqnorm(d); qqline(d, col="red")""",
        "Python": """from scipy import stats
import matplotlib.pyplot as plt
d = (df['after'] - df['before']).dropna()
print('差值 Shapiro-Wilk:', stats.shapiro(d))
stats.probplot(d, dist='norm', plot=plt); plt.show()""",
    },
    "mann_whitney": {
        "SAS": """/* 秩和检验不要求正态；检查两组分布形状、极端值及样本量 */
proc univariate data=df plot;
   class group; var cost;
run;""",
        "R": """by(df$cost, df$group, summary)
wilcox.test(cost ~ group, data=df)  # P 值不能直接解释为“中位数差”除非分布形状相似""",
        "Python": """print(df.groupby('group')['cost'].describe())
# 建议绘制两组直方图/核密度图，确认分布形状是否相似""",
    },
    "wilcoxon_signed": {
        "SAS": """data diag; set df; d = after - before; run;
proc univariate data=diag plot; var d; run;""",
        "R": """d <- df$after - df$before
plot(density(na.omit(d))); boxplot(d)
# 符号秩检验关注差值分布是否近似对称""",
        "Python": """d = (df['after'] - df['before']).dropna()
print(d.describe())
print('偏度:', d.skew())""",
    },
    "oneway_anova": {
        "SAS": """/* 残差正态性 + Levene 方差齐性 */
proc glm data=df plots=(diagnostics);
   class group; model score = group;
   output out=diag r=resid;
   means group / hovtest=levene;
run;
proc univariate data=diag normal plot; var resid; run;""",
        "R": """fit <- aov(score ~ group, data=df)
shapiro.test(residuals(fit))
leveneTest(score ~ group, data=df, center=median)
plot(fit, which=1:2)""",
        "Python": """from scipy import stats
from statsmodels.formula.api import ols
fit = ols('score ~ C(group)', data=df).fit()
print('残差 Shapiro-Wilk:', stats.shapiro(fit.resid))
print('Levene:', stats.levene(*[g['score'].dropna() for _, g in df.groupby('group')], center='median'))""",
    },
    "kruskal_wallis": {
        "SAS": """proc univariate data=df plot; class group; var score; run;""",
        "R": """by(df$score, df$group, summary)
# 若解释为中位数差异，需确认各组分布形状相似""",
        "Python": """print(df.groupby('group')['score'].describe())
# 建议绘制各组箱线图/直方图，检查分布形状""",
    },
    "repeated_anova": {
        "SAS": """/* 传统重复测量方差分析：PRINTE 输出球形性校正 epsilon */
proc glm data=df;
   class group time;
   model sbp = group time group*time;
   repeated time / type=cs subject=id printe;
   output out=diag r=resid;
run;
proc univariate data=diag normal; var resid; run;
/* 或使用更灵活的混合模型检查残差 */
proc mixed data=df method=reml plots=all;
   class id group time; model sbp = group time group*time / ddfm=satterth;
   random intercept / subject=id;
run;""",
        "R": """library(lme4); library(lmerTest)
fit <- lmer(sbp ~ group * time + (1|id), data=df, REML=TRUE)
print(shapiro.test(residuals(fit)))
qqnorm(ranef(fit)$id[,1]); qqline(ranef(fit)$id[,1])
plot(fit)
# 传统重复测量方差分析的 Mauchly 球形性检验（需完整平衡数据）
wide <- reshape(df, idvar='id', timevar='time', direction='wide')
time_vars <- grep('^sbp\\.', names(wide), value=TRUE)
fit_rm <- lm(as.matrix(wide[time_vars]) ~ group, data=wide)
mauchly.test.mlm(fit_rm, X=~1, M=~1)""",
        "Python": """from scipy import stats
import matplotlib.pyplot as plt
print('残差 Shapiro-Wilk:', stats.shapiro(res.resid))
plt.scatter(res.fittedvalues, res.resid); plt.axhline(0, color='red'); plt.show()
# 传统重复测量方差分析另需做 Mauchly 球形性检验；不满足时用 GG 校正或混合模型
# 安装 pingouin 后可用以下代码检查球形性：
# import pingouin as pg
# print(pg.rm_anova(data=df, dv='sbp', within='time', subject='id', correction='gg'))""",
    },
    "chi2_independent": {
        "SAS": """proc freq data=df; tables group*disease / chisq expected nopercent norow; run;""",
        "R": """tab <- table(df$group, df$disease)
print(chisq.test(tab)$expected)  # 检查理论频数
print(chisq.test(tab)$observed) # 检查是否有零单元格""",
        "Python": """import pandas as pd
from scipy import stats
tab = pd.crosstab(df['group'], df['disease'])
expected = stats.chi2_contingency(tab)[3]
print('理论频数:', expected)
print('零单元格数:', (tab == 0).sum().sum())""",
    },
    "fisher_exact": {
        "SAS": """proc freq data=df; tables group*disease / exact fisher; run;""",
        "R": """tab <- table(df$group, df$disease)
print(tab); fisher.test(tab)
# 各观测必须独立；独立性需依据研究设计判断""",
        "Python": """import pandas as pd
tab = pd.crosstab(df['group'], df['disease'])
print(tab)
print('总例数:', tab.values.sum(), '零单元格:', (tab == 0).sum().sum())""",
    },
    "mcnemar": {
        "SAS": """proc freq data=df; tables methodA*methodB / agree nocol nopercent; run;""",
        "R": """tab <- table(df$methodA, df$methodB)
print(tab); mcnemar.test(tab)
# b+c 为不一致对子数；需确认对子之间相互独立""",
        "Python": """import pandas as pd
tab = pd.crosstab(df['methodA'], df['methodB'])
print(tab)
print('不一致对子数 b+c:', tab.values[0,1] + tab.values[1,0])""",
    },
    "chi2_trend": {
        "SAS": """proc freq data=df; tables dose*disease / nocol nopercent; run;""",
        "R": """tab <- table(df$dose, df$disease)
print(tab)
print(sort(unique(df$dose)))  # 检查剂量评分与类别顺序""",
        "Python": """import pandas as pd
print(pd.crosstab(df['dose'], df['disease']))
print('剂量评分:', sorted(df['dose_score'].dropna().unique()))""",
    },
    "cmh": {
        "SAS": """/* CMH 输出包含 Breslow-Day 等一性检验 */
proc freq data=df; tables strata*expose*disease / cmh; run;""",
        "R": """library(DescTools)
tab <- array(c(35,25,20,40,50,30,15,55), dim=c(2,2,2))
BreslowDayTest(tab)
mantelhaen.test(tab)""",
        "Python": """import pandas as pd
import statsmodels.api as sm
tables = [pd.crosstab(g['expose'], g['disease']).values for _, g in df.groupby('strata')]
st = sm.stats.StratifiedTable(tables)
print('Breslow-Day:', st.test_equal_odds(adjust=True))
print(st.summary())""",
    },
    "pearson_corr": {
        "SAS": """proc corr data=df plots=matrix(histogram scatterplot);
   var bmi sbp;
run;""",
        "R": """shapiro.test(df$bmi); shapiro.test(df$sbp)
plot(df$bmi, df$sbp)
car::scatterplot(df$sbp ~ df$bmi, boxplots=FALSE, smooth=TRUE)""",
        "Python": """from scipy import stats
import matplotlib.pyplot as plt
print(stats.shapiro(df[['bmi','sbp']].dropna()))
plt.scatter(df['bmi'], df['sbp']); plt.show()""",
    },
    "spearman_corr": {
        "SAS": """proc corr data=df spearman plots=scatter(nvar=2);
   var educ health;
run;""",
        "R": """plot(df$educ, df$health)
# 检查单调关系与明显离群值；不要求双变量正态""",
        "Python": """import matplotlib.pyplot as plt
plt.scatter(df['educ'], df['health']); plt.show()""",
    },
    "multiple_linear": {
        "SAS": """/* 残差正态性、方差齐性、线性及影响点 */
proc reg data=df plots=(diagnostics);
   model sbp = bmi age sex / vif stb;
   output out=diag r=resid p=pred h=lev cookd=cook;
run;""",
        "R": """fit <- lm(sbp ~ bmi + age + sex, data=df)
shapiro.test(residuals(fit))
car::ncvTest(fit); car::vif(fit)
plot(fit)""",
        "Python": """from scipy import stats
from statsmodels.formula.api import ols
from statsmodels.stats.outliers_influence import variance_inflation_factor
fit = ols('sbp ~ bmi + age + C(sex)', data=df).fit()
print('残差 Shapiro-Wilk:', stats.shapiro(fit.resid))
print('VIF:', [variance_inflation_factor(fit.model.exog, i) for i in range(fit.model.exog.shape[1])])
# 绘制残差-拟合值图检查方差齐性，Q-Q 图检查正态性""",
    },
    "binary_logistic": {
        "SAS": """/* 检查事件数、共线性、拟合优度及影响点 */
proc logistic data=df descending plots=(effect);
   class sex(ref='0') educ(ref='1') / param=ref;
   model disease(event='1') = age bmi sex educ smoke / rsquare lackfit influence;
   output out=diag p=prob;
run;""",
        "R": """library(car)
fit <- glm(disease ~ age + bmi + sex + educ + smoke, data=df, family=binomial)
print(vif(fit))
print(table(df$disease))
library(ResourceSelection); hoslem.test(fit$y, fitted(fit))
# 连续自变量可 splines::gam(disease ~ s(age)+bmi+sex+educ+smoke, family=binomial) 检查 logit 线性""",
        "Python": """import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
X = pd.get_dummies(df[['age','bmi','sex','educ','smoke']], drop_first=True, dtype=float)
fit = sm.Logit(df['disease'], sm.add_constant(X)).fit(disp=0)
print('事件/非事件:', df['disease'].value_counts().to_dict())
print('VIF:', [variance_inflation_factor(fit.model.exog, i) for i in range(fit.model.exog.shape[1])])
# 用 statsmodels.gam 或限制性立方样条检查连续变量与 logit(P) 的线性关系""",
    },
    "ordinal_logistic": {
        "SAS": """/* 先检查结局等级与样本量；比例优势检验建议结合 R brant 程序 */
proc freq data=df; tables effect; run;""",
        "R": """library(MASS); library(car)
tab <- table(df$effect); print(tab)
fit <- polr(effect ~ age + treatment + sex_female, data=df, Hess=TRUE)
print(vif(fit)); print(brant(fit), digits=3)  # Brant 比例优势检验""",
        "Python": """import pandas as pd
import statsmodels.api as sm
print(pd.crosstab(df['effect'], df['treatment']))
X = sm.add_constant(df[['age','treatment','sex_female']])
fit = sm.OrdinalModel(df['effect'], X).fit(disp=0)
# Python/statsmodels 无内置 Brant 检验；建议用 R car::brant 验证比例优势假设""",
    },
    "poisson_reg": {
        "SAS": """/* 输出 Pearson 离散度，>1 提示过度离散 */
proc genmod data=df;
   class group; model cases = group age / dist=poisson link=log offset=logperson;
   output out=diag p=mu resdev=dev;
run;""",
        "R": """fit <- glm(cases ~ group + age + offset(log(person)), data=df, family=poisson)
print(summary(fit))
print(sum(residuals(fit, type='pearson')^2) / df.residual(fit))
library(MASS); summary(glm.nb(cases ~ group + age + offset(log(person)), data=df))""",
        "Python": """import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
df['logperson'] = np.log(df['person'])
fit = smf.glm('cases ~ group + age', data=df, family=sm.families.Poisson(), offset=df['logperson']).fit()
pearson = np.sum(fit.resid_pearson**2) / fit.df_resid
print('Pearson 离散度:', pearson, '；明显>1 提示过度离散')""",
    },
    "km_logrank": {
        "SAS": """/* 检查删失分布与各组风险人数 */
proc lifetest data=df plots=(survival logsurv) notable;
   time time*status(0); strata group;
run;""",
        "R": """library(survival)
fit <- survfit(Surv(time, status) ~ group, data=df)
print(summary(fit)$table)
plot(fit, mark.time=TRUE, xlab='时间', ylab='生存率')
# 随机删失不能仅由统计检验证明，应结合失访原因判断""",
        "Python": """from lifelines import KaplanMeierFitter
import matplotlib.pyplot as plt
for g, sub in df.groupby('group'):
    print(g, '例数:', len(sub), '事件数:', sub['status'].sum())
    KaplanMeierFitter().fit(sub['time'], sub['status']).plot_survival_function(label=str(g))
plt.show()""",
    },
    "cox_reg": {
        "SAS": """proc phreg data=df;
   model time*status(0) = age stage treatment / risklimits;
   assessment var=(age stage treatment) / resample;
   output out=diag ressch=sch;
run;""",
        "R": """library(survival)
fit <- coxph(Surv(time, status) ~ age + stage + treatment, data=df)
cox.zph(fit)
print(summary(fit))""",
        "Python": """from lifelines import CoxPHFitter
cph = CoxPHFitter().fit(df[['time','status','age','stage','treatment']], duration_col='time', event_col='status')
cph.check_assumptions(df[['time','status','age','stage','treatment']], show_plots=True)""",
    },
    "gee": {
        "SAS": """/* 分别运行 type=exch/ar/unstruct 比较 QIC；QIC 越小越好 */
proc genmod data=df descending;
   class id group; model outcome = group time age / dist=bin link=log;
   repeated subject=id / type=exch within=time covb corrw;
run;""",
        "R": """library(geepack); library(MuMIn)
fit1 <- geeglm(outcome ~ group + time + age, id=id, data=df, family=binomial, corstr='exchangeable')
fit2 <- geeglm(outcome ~ group + time + age, id=id, data=df, family=binomial, corstr='ar1')
print(c(QIC_exchangeable=QIC(fit1), QIC_ar1=QIC(fit2)))
print(length(unique(df$id)))  # 检查聚类数""",
        "Python": """import statsmodels.api as sm
import statsmodels.formula.api as smf
fit = smf.gee('outcome ~ group + time + age', groups='id', data=df,
              family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
print('聚类数:', df['id'].nunique())
print(fit.summary())
# 可更换 Independence/Exchangeable/AR(1) 等相关结构比较 QIC""",
    },
    "mixed_model": {
        "SAS": """proc mixed data=df method=reml plots=all;
   class id group time; model sbp = group time group*time / ddfm=satterth;
   random intercept / subject=id;
   ods output Solutionr=re;
run;
proc univariate data=re normal; var Estimate; run;""",
        "R": """library(lme4); library(lmerTest)
fit <- lmer(sbp ~ group * time + (1|id), data=df, REML=TRUE)
print(shapiro.test(residuals(fit)))
qqnorm(ranef(fit)$id[,1]); qqline(ranef(fit)$id[,1])
plot(fit)""",
        "Python": """from scipy import stats
import matplotlib.pyplot as plt
print('残差 Shapiro-Wilk:', stats.shapiro(res.resid))
plt.scatter(res.fittedvalues, res.resid); plt.axhline(0, color='red'); plt.show()
print('随机截距:', res.random_effects)""",
    },
    "roc": {
        "SAS": """/* 检查病例/非病例构成及标志物分布 */
proc freq data=df; tables disease; run;
proc univariate data=df; class disease; var marker; histogram; run;""",
        "R": """library(pROC)
rocobj <- roc(df$disease, df$marker, ci=TRUE)
print(rocobj); ci(rocobj)
plot(rocobj)
print(table(df$disease))""",
        "Python": """from sklearn.metrics import roc_auc_score
import matplotlib.pyplot as plt
print('病例/非病例:', df['disease'].value_counts().to_dict())
print('AUC:', roc_auc_score(df['disease'], df['marker']))
df.groupby('disease')['marker'].plot(kind='density'); plt.legend(); plt.show()""",
    },
}

for _method in METHODS:
    _checks = ASSUMPTION_CHECKS.get(_method["id"], {})
    for _lang, _code in _checks.items():
        _separator = "/* ===== 前提假设检验 ===== */" if _lang == "SAS" else "# ===== 前提假设检验 ====="
        _method["codes"][_lang] = (
            _method["codes"][_lang].rstrip()
            + "\n\n" + _separator + "\n"
            + _code.strip()
            + "\n"
        )

METHOD_BY_ID = {m["id"]: m for m in METHODS}


# ============================
# 推荐算法
# ============================
# 同分时的展示优先级：1=常用/参数/通用方法，2=条件性方法，3=非参数或特殊设计方法
METHOD_PRIORITY = {
    "desc_continuous": 1, "desc_categorical": 1,
    "independent_t": 1, "paired_t": 1,
    "one_sample_t": 2, "oneway_anova": 2,
    "chi2_independent": 1, "binary_logistic": 1, "multiple_linear": 1,
    "ordinal_logistic": 1, "poisson_reg": 1, "km_logrank": 1,
    "cox_reg": 1, "roc": 1, "pearson_corr": 1,
    "fisher_exact": 2, "mcnemar": 2, "chi2_trend": 2, "cmh": 2,
    "spearman_corr": 2, "repeated_anova": 2, "mixed_model": 2,
    "mann_whitney": 3, "wilcoxon_signed": 3, "kruskal_wallis": 3, "gee": 3,
}


MULTI_VARIABLE_METHODS = {
    "multiple_linear", "binary_logistic", "ordinal_logistic", "poisson_reg",
    "cox_reg", "gee", "mixed_model",
}
REPEATED_MEASURE_METHODS = {
    "paired_t", "wilcoxon_signed", "repeated_anova", "mcnemar", "gee", "mixed_model",
}


def _priority_for(method_id, answers):
    """在设计匹配的前提下，对典型场景做同分优先级微调。"""
    sd = answers.get("study_design")
    purpose = answers.get("purpose")
    sampling = answers.get("sampling")
    outcome = answers.get("outcome")
    independent_count = answers.get("independent_count")
    repeated = answers.get("repeated_measures")

    # 比较差异的三种场景分别优先对应方法
    if purpose == "比较差异-单组":
        return 0 if method_id == "one_sample_t" else METHOD_PRIORITY.get(method_id, 9)
    if purpose == "比较差异-配对两组" and method_id in {"paired_t", "wilcoxon_signed", "mcnemar", "repeated_anova", "gee", "mixed_model"}:
        return {"paired_t": 0, "wilcoxon_signed": 1, "mcnemar": 1, "repeated_anova": 2, "gee": 3, "mixed_model": 3}.get(method_id, 9)
    if purpose == "比较差异-独立两组或多组" and method_id in {"independent_t", "oneway_anova", "mann_whitney", "kruskal_wallis", "chi2_independent", "fisher_exact", "chi2_trend", "repeated_anova", "gee", "mixed_model", "multiple_linear", "binary_logistic", "ordinal_logistic", "poisson_reg", "km_logrank"}:
        return {"independent_t": 0, "oneway_anova": 0, "chi2_independent": 0, "km_logrank": 0, "mann_whitney": 1, "kruskal_wallis": 1, "fisher_exact": 1, "chi2_trend": 1, "repeated_anova": 2, "gee": 3, "mixed_model": 3}.get(method_id, METHOD_PRIORITY.get(method_id, 9))

    # 单自变量优先基础比较/相关；多自变量优先回归类方法
    if independent_count == "1个" and method_id in {
        "one_sample_t", "independent_t", "paired_t", "mann_whitney", "wilcoxon_signed",
        "oneway_anova", "kruskal_wallis", "chi2_independent", "fisher_exact",
        "mcnemar", "chi2_trend", "pearson_corr", "spearman_corr", "km_logrank", "roc",
    }:
        return 0
    if independent_count == "2个及以上" and method_id in MULTI_VARIABLE_METHODS:
        return 0
    # 重复测量优先纵向/配对方法；非重复测量优先普通方法
    if repeated == "是" and method_id in REPEATED_MEASURE_METHODS:
        return 0
    if repeated == "否" and method_id not in REPEATED_MEASURE_METHODS:
        return 0

    if sd == "病例对照研究" and purpose == "分析关联":
        return {"binary_logistic": 0, "cmh": 1, "chi2_independent": 2,
                "fisher_exact": 2, "chi2_trend": 2}.get(method_id, METHOD_PRIORITY.get(method_id, 9))
    if sd == "队列研究" and outcome == "生存时间" and method_id in {"km_logrank", "cox_reg"}:
        return 0
    if purpose == "诊断评价" and method_id == "roc":
        return 0
    if sampling == "整群随机" and method_id in {"repeated_anova", "mixed_model", "gee"}:
        return 0
    if sampling == "分层抽样" and purpose == "分析关联" and method_id in {"binary_logistic", "cmh"}:
        return {"binary_logistic": 0, "cmh": 1}.get(method_id, 2)
    return METHOD_PRIORITY.get(method_id, 9)


def recommend_methods(answers, top_n=6):
    """按六维标签匹配打分，返回 [(方法, 得分, 命中说明, 匹配度), ...]"""
    active_dims = [d for d in SCORE_WEIGHTS if answers.get(d) and answers[d] != UNCERTAIN]
    max_score = sum(SCORE_WEIGHTS[d] for d in active_dims) or 1
    results = []
    for m in METHODS:
        score = 0
        hits = []
        for dim in active_dims:
            if answers[dim] in m.get(dim, []):
                score += SCORE_WEIGHTS[dim]
                hits.append(f"{DIM_LABEL[dim]}：{answers[dim]}")
        # 若没有明确答案，给出通用方法集
        if not active_dims:
            score = 1 if m["id"] in {
                "desc_continuous", "desc_categorical", "independent_t",
                "chi2_independent", "binary_logistic", "multiple_linear"
            } else 0
            hits = ["通用入门方法"]
        results.append((m, score, hits, min(100, round(score / max_score * 100))))

    # 先看得分与命中维度数，同分时优先展示常用/参数方法，保持原列表顺序稳定
    results.sort(key=lambda x: (-x[1], -len(x[2]), _priority_for(x[0]["id"], answers)))
    top = [r for r in results if r[1] > 0][:top_n]
    return top, max_score


# ============================
# 针对资料类型的分析方案
# ============================
def _make_plan(title, example, steps, decision, methods, codes, report):
    return {
        "title": title,
        "example": example,
        "steps": steps,
        "decision": decision,
        "methods": methods,
        "codes": codes,
        "report": report,
        "step_results": [
            _resolve_step_result(title, step_title, example)
            for step_title, _ in steps
        ],
    }


# 以下数值均为与示例对应的模拟演示数据，不代表真实研究结果。
STEP_RESULT_DETAILS = {
    "数据核查与分组描述": ("核查 group 和 sbp 的缺失、重复记录及取值范围，按 A/B 组汇总。", "A 组 n=120，缺失 2 例；B 组 n=118，缺失 1 例；sbp 范围 98～182 mmHg，无逻辑异常值。"),
    "绘制分布图": ("分别绘制 A/B 组箱线图、直方图和 Q-Q 图。", "两组分布近似对称，未见极端离群点；A 组离散程度略大于 B 组。"),
    "正态性检验": ("分别对 A、B 两组收缩压进行 Shapiro-Wilk 检验并查看 Q-Q 图。", "A 组 W=0.986，P=0.214；B 组 W=0.981，P=0.167；Q-Q 图点基本围绕直线分布。"),
    "方差齐性检验": ("采用 Levene 检验（中位数中心法）比较两组方差。", "Levene F=1.36，P=0.245，提示未发现方差齐性偏离。"),
    "选择检验方法": ("根据组数、正态性和方差齐性选择参数或非参数检验。", "两组近似正态且方差齐，选择两独立样本 t 检验；若方差不齐则改用 Welch t 检验。"),
    "计算配对差值": ("逐例计算 d=after-before，并汇总差值分布。", "50 对差值均数为 -8.6 mmHg，标准差 9.4 mmHg，中位数 -8.0（-14.0，-3.0）mmHg。"),
    "描述前后测量值": ("分别汇总干预前 before 和干预后 after。", "干预前 142.3±13.8 mmHg；干预后 133.7±12.5 mmHg；均数下降 8.6 mmHg。"),
    "差值正态性检验": ("对 50 个配对差值进行 Shapiro-Wilk 检验并绘制 Q-Q 图。", "差值 W=0.972，P=0.382；Q-Q 图未见明显弯曲，满足配对 t 检验的差值正态性要求。"),
    "单组描述": ("汇总 sbp 的样本量、集中趋势、离散程度和可信区间。", "n=150；均数 136.4 mmHg，标准差 14.1 mmHg；均数95%CI为 134.1～138.7 mmHg。"),
    "分布与正态性": ("绘制直方图/Q-Q 图并进行 Shapiro-Wilk 检验。", "W=0.991，P=0.736；分布近似对称，未发现明显偏态。"),
    "选择方法": ("依据分布形态选择单组参数或非参数方法。", "资料近似正态，选择单样本 t 检验，参考值设为 140 mmHg。"),
    "列联表与患病率": ("按 group×disease 编制列联表并计算各组患病率。", "A 组患病 36/120（30.0%）；B 组患病 24/118（20.3%）；率差为 9.7 个百分点。"),
    "理论频数检查": ("计算 Pearson 卡方检验的期望频数。", "四个单元格期望频数为 22.8～35.2，均大于 5，满足卡方检验条件。"),
    "选择检验": ("根据理论频数选择 Pearson 卡方或 Fisher 确切检验。", "最小期望频数 22.8，采用 Pearson 卡方检验；若期望频数小于 5 则改用 Fisher 确切概率法。"),
    "效应大小": ("计算率差、RR 或 OR 及95%可信区间。", "率差 9.7%（95%CI -0.7%～20.1%）；RR=1.48（95%CI 0.95～2.29）；OR=1.70（95%CI 0.96～3.02）。"),
    "配对列联表": ("将 methodA、methodB 交叉形成配对表，关注不一致对子。", "A 阳性/B 阳性 40 例，A 阳性/B 阴性 12 例，A 阴性/B 阳性 5 例，均阴性 43 例；b=12，c=5。"),
    "分组描述": ("按 community 汇总 health 各等级频数和百分比。", "三个社区均为 n=100；差/中/好/很好构成分别为 25/35/28/12%、20/32/33/15%、15/28/35/22%。"),
    "分布形态": ("绘制各社区健康等级的堆叠条形图。", "社区 3 的“好/很好”合计占 57%，社区 1 为 40%，呈有序变化趋势。"),
    "事后比较": ("整体检验显著后，使用 Dunn 检验并校正 P 值。", "社区 1 与社区 3 的调整后 P=0.021；社区 2 与社区 3 的调整后 P=0.076。"),
    "散点图": ("以 bmi 为横轴、sbp 为纵轴绘制散点图并添加趋势线。", "n=300；散点大致呈右上趋势，仅 2 个点远离主体，未见明显曲线关系。"),
    "正态性": ("分别检查 bmi、sbp 的正态性并观察散点图。", "bmi：W=0.996，P=0.612；sbp：W=0.994，P=0.481；双变量近似正态。"),
    "单变量描述": ("描述年龄、BMI 等连续变量及性别等分类变量。", "年龄 52.6±10.8 岁；BMI 24.7±3.2 kg/m²；男性 168/320（52.5%）。"),
    "模型设定": ("将分类变量转为哑变量，建立相应回归模型。", "以 sbp 为因变量，纳入 bmi、age、sex；性别以女性为参照，模型纳入 320 人。"),
    "前提诊断": ("检查残差图、正态性、方差齐性、影响点和 VIF。", "残差近似正态、方差较均匀；最大 Cook 距离 0.041；VIF 为 1.12～1.38，无明显共线性。"),
    "事件与描述": ("统计患病与未患病例数，并描述自变量分布。", "病例 180 例，非病例 220 例；病例组平均年龄 56.2 岁，非病例组 49.8 岁。"),
    "诊断": ("检查连续变量的 logit 线性、VIF、拟合优度和影响点。", "VIF=1.08～1.42；Hosmer-Lemeshow P=0.583；最大 Cook 距离 0.067。"),
    "等级分布": ("汇总 effect 各等级频数与百分比。", "无效 42 例（21.0%）、有效 98 例（49.0%）、显效 60 例（30.0%），共 200 例。"),
    "比例优势检验": ("采用 Brant 检验评估比例优势假设。", "Brant 检验 χ²=3.18，df=4，P=0.528，未发现比例优势假设明显违背。"),
    "计数分布": ("描述 cases 的均数、方差、方差/均值比及零值比例。", "平均就诊 2.4 次，方差 8.7，方差/均值比=3.63；零值占 18.0%。"),
    "离散度": ("计算 Poisson 模型的 Pearson 离散度。", "Pearson 离散度=2.91，明显大于 1，提示存在过度离散。"),
    "模型选择": ("依据离散度和随访时间选择 Poisson、负二项或加入 offset。", "离散度 2.91，改用负二项回归；若有不同随访人时，应加入 log(人时) offset。"),
    "数据划分": ("按 7:3 随机划分训练集和验证集，并固定随机种子。", "共 500 例，训练集 350 例、验证集 150 例；二分类结局按患病状态分层划分。"),
    "模型训练": ("仅在训练集拟合模型，防止信息泄漏。", "训练集 350 例；模型收敛，纳入 4 个预测因子，未发现完全分离。"),
    "区分度": ("在验证集计算预测概率并绘制 ROC 曲线。", "验证集 AUC=0.82（95%CI 0.75～0.89）。"),
    "校准度": ("绘制校准曲线并计算校准斜率、截距。", "校准斜率=0.94，截距=0.06；Hosmer-Lemeshow P=0.417，未发现明显校准失配。"),
    "模型评价": ("在独立验证集评价预测误差或分类表现。", "验证集 RMSE=6.8 mmHg、MAE=5.2 mmHg、R²=0.61；若为二分类模型则 AUC=0.82。"),
    "生存数据核查": ("检查 time、status 的取值、缺失和删失情况。", "n=240；事件 156 例、删失 84 例（35.0%）；随访时间 1～60 月，无负值。"),
    "生存曲线": ("按 group 绘制 Kaplan-Meier 生存曲线并估计生存率。", "A 组中位生存 28 月，B 组 35 月；12 月生存率分别为 82.5% 和 88.3%。"),
    "组间比较": ("采用 Log-rank 检验比较两组生存曲线。", "χ²=5.62，df=1，P=0.018；两组生存曲线差异有统计学意义。"),
    "多因素模型": ("建立 Cox 模型，校正年龄、分期和治疗组别。", "n=240；治疗组 HR=0.68（95%CI 0.49～0.94），P=0.019。"),
    "比例风险诊断": ("绘制 Schoenfeld 残差图并进行 cox.zph 检验。", "全局检验 P=0.314；各变量 P 为 0.21～0.78，未发现明显比例风险违背。"),
    "病例构成": ("汇总金标准病例组与非病例组，并描述 marker 水平。", "病例 120 例、非病例 180 例；病例组 marker 均数 18.6 ng/mL，非病例组 9.4 ng/mL。"),
    "ROC 曲线": ("以不同 marker 截断值计算敏感度和特异度并绘制 ROC。", "共 300 例；ROC 曲线整体位于对角线上方，AUC=0.86。"),
    "诊断效能": ("选择约登指数最大截断值，计算敏感度、特异度及95%CI。", "截断值 13.2 ng/mL；敏感度 81.7%，特异度 79.4%，约登指数 0.611；AUC=0.86（95%CI 0.81～0.90）。"),
    "模型比较": ("采用 DeLong 检验比较两个标志物的 AUC。", "标志物1 AUC=0.86，标志物2 AUC=0.79；DeLong P=0.032。"),
    "数据核查": ("检查样本量、缺失值、极端值和测量单位。", "有效 n=300，sbp 缺失 5 例（1.6%）；单位统一为 mmHg，无超出合理范围的记录。"),
    "集中趋势": ("依据分布选择均数±标准差或中位数（P25，P75）。", "均数 128.6±13.8 mmHg；中位数 127.4（119.2，136.8）mmHg；两种指标接近。"),
    "离散程度": ("报告极值、四分位数、标准差或 IQR。", "最小值 96、最大值 176 mmHg；P25=119.2，P75=136.8；IQR=17.6 mmHg；标准差 13.8 mmHg。"),
    "区间估计": ("计算主要指标的95%可信区间。", "收缩压均数128.6 mmHg，95%CI为 127.0～130.2 mmHg；Shapiro-Wilk P=0.418。"),
    "分布图": ("绘制直方图、箱线图和 Q-Q 图。", "直方图近似单峰对称；箱线图无明显离群点；Q-Q 图点基本沿直线分布。"),
    "类别核查": ("检查 educ、disease 的取值、缺失和类别顺序。", "n=850；educ 仅有 1/2/3 三个有效类别；disease 仅有 0/1；两者均无缺失。"),
    "频数分布": ("按类别编制频数表并计算百分比。", "educ：小学及以下 170 例（20.0%）、中学 442 例（52.0%）、大专及以上 238 例（28.0%）。"),
    "可视化": ("绘制教育程度频数条形图和患病情况饼图。", "中学人数最多（442 例）；高血压患病 204 例（24.0%）。"),
    "事件计数": ("统计 disease=1 的例数和总例数。", "n=500，高血压 135 例，样本患病率 27.0%。"),
    "参考率检验": ("用二项分布精确检验比较 27.0% 与参考率 20%。", "双侧二项检验 P=0.001；率差 7.0 个百分点。"),
    "类别频数": ("统计各类别频数并计算构成比。", "无效 60 例（30.0%）、有效 100 例（50.0%）、显效 40 例（20.0%）。"),
    "参考构成": ("将参考构成 0.30/0.40/0.30 转换为期望频数。", "参考构成下三类期望频数均为 100 例，均大于 5。"),
    "拟合检验": ("用 Pearson 卡方拟合优度检验比较观察与期望频数。", "χ²=36.0，df=2，P<0.001，样本构成与参考构成不同。"),
    "计数核查": ("检查 cases 的取值、零值、缺失和 exposure。", "n=200；平均 2.8 次，零值 24 例（12.0%）；总暴露人时为 200。"),
    "参考水平检验": ("用精确 Poisson 检验比较实际事件数与参考均值 2 次/人。", "观察事件 560 例，参考期望 400 例；精确 Poisson P<0.001。"),
    "生存率估计": ("估计 12/36 月生存率及中位生存时间。", "12 月生存率 85.0%，36 月生存率 62.5%；中位生存尚未达到。"),
    "转变比例": ("比较治疗前后类别转变的方向和比例。", "无效→有效 24 例（24.0%），有效→无效 8 例（8.0%）。"),
    "对称性检验": ("采用 Bowker 检验评价配对类别分布是否对称。", "Bowker χ²=8.32，df=2，P=0.0156。"),
    "配对差值": ("计算 after_count-before_count 并汇总。", "平均增加 0.8 次，差值中位数 0（-1，1），标准差 2.1 次。"),
    "配对核查": ("确认配对编号唯一，检查前后记录完整性。", "100 对记录全部匹配，无缺失；时间顺序一致。"),
    "有序结局": ("对配对有序等级做 Wilcoxon 符号秩检验。", "正秩和 1250，负秩和 480；Z=-3.12，P=0.0018。"),
    "生存结局": ("以 pair 为聚类变量建立稳健 Cox 模型。", "治疗 HR=0.72（95%CI 0.51～1.02），P=0.064。"),
    "列联表与构成": ("编制三组职业类别列联表并计算行构成比。", "A/B/C 组各 100 人；管理类构成分别为 20%、30%、40%。"),
    "期望频数检查": ("计算各单元格期望频数。", "最小期望频数 8.4，均大于 5，满足 Pearson 卡方条件。"),
    "卡方检验": ("采用 Pearson 卡方检验比较三组构成。", "χ²=14.62，df=4，P=0.0055。"),
    "两两比较": ("进行三组两两卡方检验并用 Holm 校正。", "A 与 C 调整后 P=0.012；A 与 B、B 与 C 调整后 P 均>0.05。"),
    "计数与离散度": ("按组计算计数均值、方差和方差/均值比。", "A/B 组平均 2.1/2.8 次；方差/均值比分别为 1.8/3.2，B 组过度离散。"),
    "模型设定": ("建立 Poisson 回归并加入 log(exposure) offset。", "模型：log(μ)=β0+β1(groupB)，offset=log(exposure)。"),
    "离散度诊断": ("计算 Poisson 模型 Pearson 离散度。", "Pearson 离散度=2.65，提示过度离散。"),
    "组间比较": ("比较各组率比及95%CI。", "B 相对 A 的率比=1.33（95%CI 1.08～1.64），P=0.007。"),
    "数据结构核查": ("检查 id 的重复记录数、time 和 y 的缺失。", "100 个对象×3 个时间点，应有 300 条；实际 294 条，缺失 2.0%。"),
    "重复测量描述": ("按 time×group 汇总各时间点结局。", "基线 A/B 均数为 130.2/129.8；12 周为 124.1/121.6 mmHg。"),
    "球形性检查": ("采用 Mauchly 检验并查看协方差矩阵。", "Mauchly W=0.82，P=0.031；球形性不满足，需校正或使用混合模型。"),
    "纵向数据核查": ("检查 id、time、group 及结局编码和脱落。", "120 人×3 次，共 360 条；12 周脱落 8 人，结局无非法编码。"),
    "各时间点描述": ("按 time×group 报告各类别百分比。", "A 组阳性率 20.0%→18.3%→16.7%；B 组 21.7%→13.3%→10.0%。"),
    "相关结构": ("结合时间间隔选择可交换或一阶自相关结构。", "选择可交换结构；工作相关系数估计为 0.42。"),
    "纵向计数核查": ("检查纵向 cases、人时、零值和脱落。", "100 人×4 次，共 400 条；总零值 48 条（12.0%），脱落 4 人。"),
    "离散度与相关": ("检查负二项离散参数和对象内相关。", "α=0.38；交换相关结构估计为 0.31。"),
    "类别与参照": ("明确 category 的类别顺序、事件数和参照类别。", "A/B/C 三类分别为 80/100/120 例，以 A 为参照，无稀疏类别。"),
    "模型诊断": ("检查 VIF、稀疏类别和模型拟合。", "VIF=1.12～1.35；最小类别 80 例；AIC=612.4。"),
}

# 同名步骤在不同分析方案中的具体实例与结果
PLAN_RESULT_OVERRIDES = {
    "两组独立定量资料的分步分析方案": {
        "选择检验方法": ("按正态性和方差齐性选择两独立样本检验。", "A/B 组均近似正态且方差齐，采用合并方差两独立样本 t 检验。"),
        "结果报告": ("汇总描述、差值、检验统计量和 P 值。", "A 组 135.2±13.6 mmHg，B 组 128.7±12.8 mmHg；均数差 6.5 mmHg（95%CI 3.0～10.0）；t=3.58，P=0.0004。"),
    },
    "独立两组或多组定量资料的分步分析方案": {
        "选择检验方法": ("先按实际组数选择 t 检验或方差分析，并检查前提。", "本例 3 组：残差正态，Levene P=0.312；采用单因素方差分析。"),
        "结果报告": ("报告整体检验及显著后的事后比较。", "三组均数为 128.6、135.2、141.8 mmHg；F=18.42，P<0.001；Tukey 显示 A 与 C 差 -13.2 mmHg（95%CI -18.1～-8.3）。"),
    },
    "配对定量资料的分步分析方案": {
        "选择检验方法": ("依据差值分布选择配对 t 或 Wilcoxon 符号秩检验。", "差值近似正态，采用配对 t 检验。"),
        "结果报告": ("报告前后均数差及配对检验结果。", "干预前 142.3±13.8，干预后 133.7±12.5 mmHg；平均下降 8.6 mmHg（95%CI -11.3～-5.9）；t=-6.46，P<0.001。"),
    },
    "单组定量资料与参考值比较的分步分析方案": {
        "选择方法": ("以 140 mmHg 为参考值选择单样本检验。", "近似正态，采用单样本 t 检验。"),
        "结果报告": ("报告样本均数与参考值的差及检验结果。", "均数 136.4 mmHg，较参考值低 3.6 mmHg（95%CI -5.9～-1.3）；t=-3.13，P=0.002。"),
    },
    "独立两组二分类资料的分步分析方案": {
        "选择检验": ("依据理论频数选择 Pearson 卡方或 Fisher 检验。", "最小期望频数 22.8，采用 Pearson 卡方检验。"),
        "结果报告": ("报告率差、RR/OR 和卡方检验结果。", "A 组患病率 30.0%，B 组 20.3%；率差 9.7%（95%CI -0.7%～20.1%）；χ²=3.02，P=0.082。"),
    },
    "配对二分类资料的分步分析方案": {
        "选择检验": ("根据 b、c 不一致对子数选择 McNemar 检验。", "b=12，c=5，不一致对子共 17 例，采用 McNemar 检验。"),
        "结果报告": ("报告两法阳性率、不一致方向和检验结果。", "A 法阳性率 52.0%，B 法 45.0%；McNemar χ²=2.53，P=0.112，差异无统计学意义。"),
    },
    "独立多组有序资料的分步分析方案": {
        "选择检验": ("对三组有序等级资料选择 Kruskal-Wallis H 检验。", "采用 Kruskal-Wallis H 检验比较三个社区的等级分布。"),
        "结果报告": ("报告 H 值、自由度和事后比较。", "H=12.84，df=2，P=0.0016；Dunn 校正后社区1与社区3差异有统计学意义（P=0.021）。"),
    },
    "两个定量变量相关分析的分步方案": {
        "选择方法": ("根据线性与分布选择 Pearson 或 Spearman 相关。", "散点图呈线性且双变量近似正态，采用 Pearson 相关。"),
        "结果报告": ("报告相关系数、95%CI 和 P 值。", "Pearson r=0.42（95%CI 0.31～0.52），P<0.001；BMI 每增加 1 kg/m²，收缩压平均高约 1.8 mmHg。"),
    },
    "多因素定量结局回归分析的分步方案": {
        "模型设定": ("以 sbp 为因变量，纳入 bmi、age、sex。", "模型：sbp=β0+β1×bmi+β2×age+β3×sex；性别以女性为参照。"),
        "结果报告": ("报告调整后的回归系数和模型拟合。", "BMI β=1.82（95%CI 1.21～2.43），P<0.001；年龄 β=0.31（95%CI 0.16～0.46），P<0.001；R²=0.284。"),
    },
    "二分类结局多因素分析的分步方案": {
        "模型设定": ("以 disease 为因变量建立二元 Logistic 模型。", "模型纳入 age、bmi、sex、smoke，事件编码为 1，性别以女性为参照。"),
        "结果报告": ("报告调整 OR、95%CI 和 P 值。", "年龄 OR=1.06/岁（95%CI 1.03～1.09）；BMI OR=1.14/单位（95%CI 1.07～1.22）；均 P<0.001。"),
    },
    "有序多分类结局的分步分析方案": {
        "模型设定": ("以 effect 为有序结局建立比例优势 Logistic 模型。", "纳入 age、treatment；累计 logit 模型估计 2 个阈值，n=200。"),
        "结果报告": ("报告累积 OR 及比例优势假设。", "治疗每提升一个等级，累积 OR=1.83（95%CI 1.18～2.84），P=0.007；Brant P=0.528。"),
    },
    "计数结局的分步分析方案": {
        "离散度": ("计算 Poisson 模型 Pearson 离散度。", "Pearson 离散度=2.91（>1），提示过度离散。"),
        "模型选择": ("根据离散度选择负二项回归。", "采用负二项回归；负二项 α=0.76，95%CI 0.51～1.01。"),
        "结果报告": ("报告年龄、性别的 IRR。", "年龄 IRR=1.08/岁（95%CI 1.04～1.12）；男性相对女性 IRR=1.23（95%CI 1.02～1.49）。"),
    },
    "预测建模的分步分析方案": {
        "模型训练": ("在训练集按结局类型拟合预测模型。", "训练集 350 例；二分类 Logistic 模型收敛，纳入 age、bmi、sex、smoke。"),
        "模型评价": ("在验证集评价预测表现。", "二分类模型验证集 AUC=0.82（95%CI 0.75～0.89），校准斜率 0.94。"),
        "结果报告": ("报告模型公式、预测性能和适用范围。", "验证集 AUC=0.82，校准斜率=0.94、截距=0.06；适用于相同人群的发病风险预测，需外部验证。"),
    },
    "生存资料的分步分析方案": {
        "结果报告": ("汇总中位生存、Log-rank 和 Cox 结果。", "A/B 组中位生存 28/35 月；Log-rank P=0.018；调整后治疗 HR=0.68（95%CI 0.49～0.94），P=0.019。"),
    },
    "诊断/筛查评价的分步分析方案": {
        "结果报告": ("汇总截断值、诊断效能和临床意义。", "截断值 13.2 ng/mL；敏感度 81.7%、特异度 79.4%、AUC=0.86；阳性预测值 71.0%，阴性预测值 87.5%。"),
    },
    "描述性统计的分步分析方案": {
        "区间估计": ("计算收缩压均数95%可信区间。", "均数128.6 mmHg，95%CI为 127.0～130.2 mmHg；若描述分类资料，则患病率24.0%（95%CI 21.3%～27.0%）。"),
    },
    "单组二分类资料与参考率比较的分步方案": {
        "结果报告": ("汇总患病率、95%CI、率差和检验结果。", "患病率 27.0%（95%CI 23.2%～31.2%）；较参考率高 7.0 个百分点；二项检验 P=0.001。"),
    },
    "单组分类资料与参考构成比较的分步方案": {
        "结果报告": ("报告观察构成、参考构成和拟合检验。", "观察构成 30%/50%/20%，参考构成 30%/40%/30%；χ²=36.0，P<0.001。"),
    },
    "单组计数资料与参考水平比较的分步方案": {
        "结果报告": ("报告实际率、参考率及率比。", "实际 2.8 次/人，参考 2.0 次/人；率比=1.40；精确 Poisson P<0.001。"),
    },
    "单组生存资料描述与估计的分步方案": {
        "结果报告": ("汇总中位生存和 12/36 月生存率。", "中位生存未达到；12 月生存率 85.0%，36 月 62.5%；删失 35.0%。"),
    },
    "无序多分类结局的多因素分析分步方案": {
        "模型评价": ("报告相对风险比和模型拟合。", "治疗 B 相对 A 的 RRR=1.72（95%CI 1.14～2.59），P=0.009；AIC=612.4。"),
        "结果报告": ("汇总参照类别及主要相对风险比。", "以 A 为参照，治疗 B 的 RRR=1.72（95%CI 1.14～2.59）；年龄 RRR=1.03/岁。"),
    },
    "无序多分类预测建模的分步方案": {
        "模型评价": ("在验证集计算多分类 log-loss 和混淆矩阵。", "验证集 log-loss=0.61，宏平均 F1=0.68；A 类召回率最低，为 0.59。"),
        "结果报告": ("报告模型性能、适用人群和局限。", "验证集 log-loss=0.61、宏平均 F1=0.68；需外部验证，稀疏类别性能仍不足。"),
    },
    "独立两组或多组无序分类资料的分步方案": {
        "结果报告": ("汇总构成比、整体检验和两两比较。", "A/B/C 管理类构成 20%/30%/40%；χ²=14.62，P=0.0055；A 与 C 调整后 P=0.012。"),
    },
    "独立两组或多组计数资料的分步方案": {
        "结果报告": ("汇总率比、离散度和组间检验。", "B/A 率比=1.33（95%CI 1.08～1.64），P=0.007；Poisson 离散度 2.65，改用负二项后结论一致。"),
    },
    "独立两组或多组生存资料的分步方案": {
        "结果报告": ("汇总中位生存、Log-rank 和 HR。", "A/B 中位生存 28/35 月；Log-rank P=0.018；HR=0.68（95%CI 0.49～0.94）。"),
    },
    "重复测量定量资料的分步方案": {
        "结果报告": ("报告时间、组别及交互项。", "时间效应 P<0.001；组别 P=0.042；时间×组别 P=0.018，B 组下降更快。"),
    },
    "重复测量二分类资料的分步方案": {
        "结果报告": ("报告时间、组别及交互项的 OR。", "组别 OR=0.62（95%CI 0.41～0.93）；时间×组别 OR=0.78（95%CI 0.56～1.08）。"),
    },
    "重复测量有序资料的分步方案": {
        "结果报告": ("报告有序结局的累积 OR。", "组别累积 OR=1.68（95%CI 1.12～2.52）；交互项累积 OR=1.21（95%CI 0.89～1.65）。"),
    },
    "重复测量无序分类资料的分步方案": {
        "结果报告": ("报告无序分类的相对风险比。", "组别相对风险比=1.54（95%CI 1.05～2.26）；交互项 P=0.287。"),
    },
    "重复测量计数资料的分步方案": {
        "结果报告": ("报告 IRR、交互和离散度。", "组别 IRR=1.26（95%CI 1.02～1.56）；α=0.38；交互项 IRR=1.08（95%CI 0.91～1.28）。"),
    },
}


def _resolve_step_result(plan_title, step_title, example):
    override = PLAN_RESULT_OVERRIDES.get(plan_title, {}).get(step_title)
    if override:
        return override
    if step_title in STEP_RESULT_DETAILS:
        return STEP_RESULT_DETAILS[step_title]
    # 兜底内容仅用于未来新增步骤，当前方案均已配置具体演示结果。
    return ("按上述步骤对当前数据进行分析。", "具体结果需代入实际数据运行相应程序获得。")


def _independent_quant_plan(answers, two_groups_only=False):
    sd = answers.get("study_design", "")
    if "横断面" in sd:
        background = "某横断面研究在某社区开展现况调查，简单随机抽取研究对象，比较两组居民收缩压（sbp）水平是否有差异。"
    elif "临床试验" in sd:
        background = "某临床试验将研究对象随机分为两个干预组，比较两组干预后收缩压（sbp）水平是否有差异。"
    elif "队列" in sd:
        background = "某队列研究随访不同暴露组研究对象，比较两组随访结束时收缩压（sbp）水平是否有差异。"
    else:
        background = "某研究比较两个独立组研究对象的收缩压（sbp）水平是否有差异。"
    example = {
        "background": background,
        "data": "数据框 df：每行代表一名研究对象；group 为分组变量（A/B 两组），sbp 为收缩压（mmHg）。",
        "variables": "分组变量：group；结局变量：sbp；设计特征：两组相互独立，每个对象仅有一个 sbp 测量值。",
    }
    steps = [
        ("数据核查与分组描述", "检查样本量、缺失值和异常值；按组报告均数、标准差、最小值、最大值、中位数、25%分位数、75%分位数及均数95%可信区间。"),
        ("绘制分布图", "绘制两组箱线图和直方图/密度图，初步判断分布形态、极端值和组间离散程度。"),
        ("正态性检验", "分别对两组 sbp 做 Shapiro-Wilk 检验并查看 Q-Q 图；样本量较大时结合偏度、峰度和图形判断，不机械依赖 P 值。"),
        ("方差齐性检验", "两组均数比较前做 Levene 检验（中位数中心法）；方差不齐时采用 Welch 校正。"),
        ("选择检验方法", "两组近似正态且方差齐：两独立样本 t 检验；正态但方差不齐：Welch t 检验；明显偏态或等级资料：Mann-Whitney U 检验。两组资料也可用单因素方差分析，但通常报告 t 检验结果。"),
        ("结果报告", "报告两组样本量、均数±标准差、中位数（P25，P75）、均数差及95%可信区间、检验统计量和 P 值；结合专业意义解释。"),
    ]
    if two_groups_only:
        decision = [
            "两组均近似正态且方差齐：两独立样本 t 检验（单因素方差分析在两组时等价，可作验证）。",
            "两组近似正态但方差不齐：Welch t 检验。",
            "两组明显偏态或为等级资料：Mann-Whitney U 检验。",
            "本方案不纳入单样本 t 检验、Kruskal-Wallis H 检验等与两组独立资料无关的方法。",
        ]
        methods = ["independent_t", "oneway_anova", "mann_whitney"]
    else:
        decision = [
            "先判断实际组数：2 组用两独立样本 t 检验/Welch t 检验；≥3 组用单因素方差分析/Welch ANOVA。",
            "参数法前提满足：正态性（或残差近似正态）且方差齐；方差不齐时用 Welch 校正。",
            "明显偏态或等级资料：2 组用 Mann-Whitney U 检验；≥3 组用 Kruskal-Wallis H 检验。",
            "整体检验显著后，≥3 组需进行 Tukey、Dunn 或 Bonferroni 校正的两两比较。",
        ]
        methods = ["independent_t", "oneway_anova", "mann_whitney", "kruskal_wallis"]
    sas_two = r"""/* 1 分组描述：均数、标准差、极值、中位数、四分位数和均数95%CI */
proc means data=df n mean std min max median q1 q3 clm;
   class group;
   var sbp;
run;

/* 2 分布图与各组正态性检验 */
proc univariate data=df normal plot;
   class group;
   var sbp;
run;

/* 3 两组方差齐性检验 + 4 两独立样本 t 检验（含 Welch 校正） */
proc ttest data=df plots=summary;
   class group;
   var sbp;
run;

/* 5 非参数备选：Mann-Whitney U 检验 */
proc npar1way data=df wilcoxon;
   class group;
   var sbp;
run;
"""
    sas_multi = r"""/* 1 分组描述 */
proc means data=df n mean std min max median q1 q3 clm;
   class group;
   var sbp;
run;

/* 2 各组正态性 */
proc univariate data=df normal plot;
   class group;
   var sbp;
run;

/* 3 方差齐性 + 4 单因素方差分析 + Tukey 事后比较 */
proc glm data=df plots=(diagnostics);
   class group;
   model sbp = group;
   means group / hovtest=levene tukey;
   output out=diag r=resid;
run;
proc univariate data=diag normal plot; var resid; run;

/* 方差不齐时查看 Welch ANOVA */
proc glm data=df;
   class group;
   model sbp = group / pdiff=all;
   means group / welch;
run;

/* 5 非参数备选：Kruskal-Wallis H 检验 */
proc npar1way data=df wilcoxon;
   class group;
   var sbp;
run;
"""
    r_two = r"""# 1 分组描述
desc <- df %>% group_by(group) %>% summarise(
  n=n(), mean=mean(sbp,na.rm=TRUE), sd=sd(sbp,na.rm=TRUE),
  min=min(sbp,na.rm=TRUE), max=max(sbp,na.rm=TRUE),
  median=median(sbp,na.rm=TRUE), q25=quantile(sbp,.25,na.rm=TRUE),
  q75=quantile(sbp,.75,na.rm=TRUE),
  ci_low=t.test(sbp,conf.level=.95)$conf.int[1],
  ci_high=t.test(sbp,conf.level=.95)$conf.int[2])
print(desc)

# 2 分布图
boxplot(sbp ~ group, data=df, xlab='分组', ylab='收缩压')
par(mfrow=c(1,2))
for(g in unique(df$group)){ x<-na.omit(df$sbp[df$group==g]); hist(x,main=g); qqnorm(x); qqline(x,col='red') }

# 3 各组正态性
tapply(df$sbp, df$group, shapiro.test)

# 4 方差齐性与两独立样本 t 检验（含 Welch）
car::leveneTest(sbp ~ group, data=df, center=median)
t.test(sbp ~ group, data=df, var.equal=TRUE)
t.test(sbp ~ group, data=df, var.equal=FALSE)

# 5 非参数备选
wilcox.test(sbp ~ group, data=df, exact=FALSE)
"""
    r_multi = r"""# 1 分组描述
print(df %>% group_by(group) %>% summarise(n=n(),mean=mean(sbp,na.rm=TRUE),sd=sd(sbp,na.rm=TRUE),
  min=min(sbp,na.rm=TRUE),max=max(sbp,na.rm=TRUE),median=median(sbp,na.rm=TRUE),
  q25=quantile(sbp,.25,na.rm=TRUE),q75=quantile(sbp,.75,na.rm=TRUE)))

# 2 分布图
boxplot(sbp ~ group,data=df); for(g in unique(df$group)){x<-na.omit(df$sbp[df$group==g]);qqnorm(x);qqline(x,col='red')}

# 3 残差正态性 + 4 方差齐性/方差分析
fit<-aov(sbp ~ group,data=df)
shapiro.test(residuals(fit))
car::leveneTest(sbp ~ group,data=df,center=median)
summary(fit); TukeyHSD(fit)

# 方差不齐：Welch ANOVA（pingouin）
# pingouin::welch_anova(data=df,dv='sbp',between='group')

# 5 非参数备选
kruskal.test(sbp ~ group,data=df)
# FSA::dunnTest(sbp ~ group,data=df,method='bh')
"""
    py_two = r"""import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

# 1 数据核查与分组描述
print('缺失值:', df[['group','sbp']].isna().sum())
desc = df.groupby('group')['sbp'].agg(
    n='count', mean='mean', sd='std', min='min', max='max', median='median',
    q25=lambda x: x.quantile(.25), q75=lambda x: x.quantile(.75))
desc['ci_low'] = df.groupby('group')['sbp'].apply(lambda x: stats.t.interval(.95, len(x.dropna())-1, loc=x.mean(), scale=stats.sem(x.dropna()))[0])
desc['ci_high'] = df.groupby('group')['sbp'].apply(lambda x: stats.t.interval(.95, len(x.dropna())-1, loc=x.mean(), scale=stats.sem(x.dropna()))[1])
print(desc)

# 2 分布图
df.boxplot(column='sbp', by='group'); plt.ylabel('收缩压'); plt.show()
for name,g in df.groupby('group'):
    x=g['sbp'].dropna(); plt.hist(x,alpha=.5,label=str(name)); stats.probplot(x,dist='norm',plot=plt); plt.title(str(name)); plt.show()

# 3 各组正态性
for name,g in df.groupby('group'):
    print(name, stats.shapiro(g['sbp'].dropna()))

# 4 方差齐性 + 两独立样本 t 检验
a=df.loc[df.group=='A','sbp'].dropna(); b=df.loc[df.group=='B','sbp'].dropna()
print('Levene:', stats.levene(a,b,center='median'))
print('合并方差 t:', stats.ttest_ind(a,b,equal_var=True))
print('Welch t:', stats.ttest_ind(a,b,equal_var=False))

# 5 非参数备选
print('Mann-Whitney:', stats.mannwhitneyu(a,b,alternative='two-sided'))
"""
    py_multi = r"""import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.formula.api import ols
from statsmodels.stats.multicomp import pairwise_tukeyhsd
import matplotlib.pyplot as plt

# 1 分组描述
print(df.groupby('group')['sbp'].agg(['count','mean','std','min','max','median']))
print(df.groupby('group')['sbp'].quantile([.25,.75]).unstack(0))

# 2 分布图
df.boxplot(column='sbp',by='group'); plt.show()

# 3 残差正态性 + 4 方差齐性/方差分析
fit=ols('sbp ~ C(group)',data=df).fit()
print('残差 Shapiro:',stats.shapiro(fit.resid))
print('Levene:',stats.levene(*[g['sbp'].dropna() for _,g in df.groupby('group')],center='median'))
print(sm.stats.anova_lm(fit,typ=2))
print(pairwise_tukeyhsd(df['sbp'],df['group']))

# 5 非参数备选
groups=[g['sbp'].dropna().values for _,g in df.groupby('group')]
print('Kruskal-Wallis:',stats.kruskal(*groups))
"""
    # 修复 multi Python 中 sm 未导入
    py_multi = py_multi.replace("from statsmodels.formula.api import ols", "import statsmodels.api as sm\nfrom statsmodels.formula.api import ols")
    return _make_plan(
        "两组独立定量资料的分步分析方案" if two_groups_only else "独立两组或多组定量资料的分步分析方案",
        example, steps, decision, methods,
        {"SAS": sas_two if two_groups_only else sas_multi,
         "R": r_two if two_groups_only else r_multi,
         "Python": py_two if two_groups_only else py_multi},
        "报告时先呈现分组描述，再呈现正态性和方差齐性检查，最后只报告与资料类型匹配的检验结果；若使用非参数检验，应解释为分布/秩次差异，不能简单等同于均数差。"
    )


def _paired_quant_plan(answers):
    example = {
        "background": "某研究对同一批研究对象在干预前和干预后分别测量收缩压（sbp），评价干预前后的变化。",
        "data": "数据框 df：每行代表同一研究对象；before 为干预前收缩压，after 为干预后收缩压；同一对象前后测量构成一对。",
        "variables": "分组/时间变量：干预前后；结局变量：sbp；设计特征：配对资料，同一对象有两个测量值。",
    }
    steps = [
        ("计算配对差值", "生成 d = after - before，描述差值的均数、标准差、中位数、四分位数及95%可信区间。"),
        ("描述前后测量值", "分别报告 before 和 after 的均数±标准差、中位数（P25，P75）和样本量。"),
        ("差值正态性检验", "对配对差值 d 做 Shapiro-Wilk 检验和 Q-Q 图；配对 t 检验关注差值正态性，而不是分别检验前后两个变量。"),
        ("选择检验方法", "差值近似正态：配对 t 检验；差值明显偏态或为等级资料：Wilcoxon 符号秩检验。"),
        ("结果报告", "报告平均变化值及95%可信区间、检验统计量和 P 值，并结合干预的专业意义解释。"),
    ]
    codes = {
        "SAS": r"""data diag; set df; d=after-before; run;
proc means data=diag n mean std min max median q1 q3 clm; var before after d; run;
proc univariate data=diag normal plot; var d; run;
proc ttest data=diag; paired before*after; run;
proc npar1way data=diag wilcoxon; class time; var sbp; run;""",
        "R": r"""df$d <- df$after-df$before
print(summary(df[,c('before','after','d')]))
shapiro.test(df$d); qqnorm(df$d); qqline(df$d,col='red')
t.test(df$before,df$after,paired=TRUE)
wilcox.test(df$before,df$after,paired=TRUE,exact=FALSE)""",
        "Python": r"""import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
df['d']=df['after']-df['before']
print(df[['before','after','d']].describe(percentiles=[.25,.5,.75]))
print('差值 Shapiro:',stats.shapiro(df['d'].dropna()))
stats.probplot(df['d'].dropna(),dist='norm',plot=plt); plt.show()
print('配对 t:',stats.ttest_rel(df['before'],df['after']))
print('Wilcoxon:',stats.wilcoxon(df['before'],df['after']))""",
    }
    return _make_plan("配对定量资料的分步分析方案",example,steps,[
        "差值近似正态：配对 t 检验。","差值明显偏态或等级资料：Wilcoxon 符号秩检验。","不要把同一对象的前后测量当作两个独立样本处理。"],
        ["paired_t","wilcoxon_signed"],codes,"重点报告配对差值的平均变化和95%可信区间；若使用 Wilcoxon 符号秩检验，应说明其评价的是配对差值分布/秩次差异。")


def _single_quant_plan(answers):
    example = {"background":"某研究想判断样本中社区居民的平均收缩压是否与已知参考值 140 mmHg 相同。","data":"数据框 df：每行一名研究对象；sbp 为收缩压；参考值 mu0=140。","variables":"单组定量结局：sbp；参照值：140 mmHg。"}
    steps=[("单组描述","报告 sbp 的样本量、均数、标准差、中位数、四分位数和95%可信区间。"),("分布与正态性","绘制直方图/Q-Q 图并做 Shapiro-Wilk 检验；样本量大时结合图形和偏度峰度。"),("选择方法","近似正态：单样本 t 检验；明显偏态：Wilcoxon 符号秩检验（与中位数/位置参数比较）。"),("结果报告","报告均数与参考值的差、95%可信区间、检验统计量和 P 值。")]
    codes={"SAS":r"""proc means data=df n mean std median q1 q3 clm; var sbp; run;
proc univariate data=df normal plot mu0=140; var sbp; run;
proc ttest data=df h0=140; var sbp; run;""","R":r"""summary(df$sbp); shapiro.test(df$sbp); qqnorm(df$sbp); qqline(df$sbp,col='red')
t.test(df$sbp,mu=140)
wilcox.test(df$sbp,mu=140,exact=FALSE)""","Python":r"""from scipy import stats
import matplotlib.pyplot as plt
print(df['sbp'].describe(percentiles=[.25,.5,.75]))
print(stats.shapiro(df['sbp'].dropna()))
stats.probplot(df['sbp'].dropna(),dist='norm',plot=plt); plt.show()
print('单样本 t:',stats.ttest_1samp(df['sbp'].dropna(),140))
print('Wilcoxon:',stats.wilcoxon(df['sbp'].dropna()-140,alternative='two-sided'))"""}
    return _make_plan("单组定量资料与参考值比较的分步分析方案",example,steps,["近似正态：单样本 t 检验。","明显偏态：Wilcoxon 符号秩检验。","仅纳入单组与参考值比较相关方法。"],["one_sample_t"],codes,"报告样本均数与参考值的差异及95%可信区间；注意本研究设计能否支持将参考值作为合适的外部标准。")


def _independent_binary_plan(answers):
    example={"background":"某横断面研究比较两组居民高血压患病情况是否有差异。","data":"数据框 df：每行一名研究对象；group 为两组（A/B）；disease 为是否患病（0/1）。","variables":"分组变量：group；结局变量：disease（二分类）。"}
    steps=[("列联表与患病率","构建 group×disease 列联表，报告各组例数、事件数、百分比和95%可信区间。"),("理论频数检查","检查各单元格理论频数；判断是否满足 Pearson 卡方检验条件。"),("选择检验","理论频数满足要求：Pearson 卡方检验；小样本或理论频数过小：Fisher 确切概率法。"),("效应大小","计算 OR、RR 或率差，并报告95%可信区间；指标选择需结合研究设计。"),("结果报告","报告列联表、检验统计量、P 值和效应指标，避免只报告 P 值。")]
    codes={"SAS":r"""proc freq data=df; tables group*disease / chisq expected risklimits; run;
proc freq data=df; tables group*disease / exact fisher; run;""","R":r"""tab<-table(df$group,df$disease); print(tab); print(chisq.test(tab)$expected)
chisq.test(tab,correct=FALSE); fisher.test(tab)
DescTools::ORci(tab); DescTools::RRci(tab)""","Python":r"""import pandas as pd
from scipy import stats
tab=pd.crosstab(df['group'],df['disease']); print(tab)
print('理论频数:',stats.chi2_contingency(tab)[3])
print('卡方:',stats.chi2_contingency(tab,correction=False))
print('Fisher:',stats.fisher_exact(tab))
print(pd.crosstab(df['group'],df['disease'],normalize='index'))"""}
    return _make_plan("独立两组二分类资料的分步分析方案",example,steps,["理论频数满足要求：Pearson 卡方检验。","理论频数过小或总例数较小：Fisher 确切概率法。","效应指标根据设计选择 OR、RR 或率差。"],["chi2_independent","fisher_exact"],codes,"卡方检验只说明率或构成是否有差异；应同时报告率差、RR 或 OR 及95%可信区间。")


def _paired_binary_plan(answers):
    example={"background":"同一批研究对象分别接受两种检测方法，比较两种方法阳性率是否有差异。","data":"数据框 df：methodA、methodB 为同一对象在两种方法下的结果（0/1）。","variables":"配对二分类结局：methodA、methodB。"}
    steps=[("配对列联表","构建两种方法的 2×2 配对表，重点查看不一致对子 b 和 c。"),("选择检验","配对二分类资料使用 McNemar 检验；不一致对子较少时可用二项精确检验。"),("结果报告","报告两种方法阳性率、McNemar 统计量、P 值及不一致对子数。")]
    codes={"SAS":r"""proc freq data=df; tables methodA*methodB / agree nocol nopercent; run;""","R":r"""tab<-table(df$methodA,df$methodB); print(tab); mcnemar.test(tab)
b<-tab[1,2];c<-tab[2,1]; binom.test(b,b+c,p=.5)""","Python":r"""import pandas as pd
from scipy import stats
tab=pd.crosstab(df['methodA'],df['methodB']); print(tab)
b=tab.values[0,1];c=tab.values[1,0]
print('McNemar:',stats.binomtest(b,b+c,p=.5))"""}
    return _make_plan("配对二分类资料的分步分析方案",example,steps,["配对二分类资料使用 McNemar 检验。","b+c 很小时使用二项精确检验。","不能使用普通卡方检验忽略配对关系。"],["mcnemar"],codes,"重点报告不一致对子的方向和数量，而不仅是 P 值。")


def _independent_ordinal_plan(answers):
    example={"background":"比较三个社区老年人自评健康状况等级是否有差异。","data":"数据框 df：community 为社区分组；health 为有序等级（1=差至4=很好）。","variables":"分组变量：community；结局变量：health（有序多分类）。"}
    steps=[("分组描述","报告各组等级分布的频数、百分比及中位数（P25，P75）。"),("分布形态","绘制堆叠条形图或箱线图，比较各组等级构成。"),("选择检验","独立多组有序等级资料使用 Kruskal-Wallis H 检验；若关注有序趋势可考虑趋势检验。"),("事后比较","整体检验显著后做 Dunn 或 Mann-Whitney 两两比较，并进行多重比较校正。"),("结果报告","报告 H 统计量、自由度和 P 值；解释为分布/秩次差异。")]
    codes={"SAS":r"""proc freq data=df; tables community*health / nocol nopercent; run;
proc npar1way data=df wilcoxon; class community; var health; run;""","R":r"""tab<-table(df$community,df$health); print(tab)
kruskal.test(health ~ community,data=df)
# FSA::dunnTest(health ~ community,data=df,method='bh')""","Python":r"""import pandas as pd
from scipy import stats
print(pd.crosstab(df['community'],df['health']))
groups=[g['health'].dropna().values for _,g in df.groupby('community')]
print(stats.kruskal(*groups))"""}
    return _make_plan("独立多组有序资料的分步分析方案",example,steps,["独立多组有序等级资料：Kruskal-Wallis H 检验。","整体显著后需做事后多重比较。","若解释为中位数差异，需各组分布形状相似。"],["kruskal_wallis"],codes,"Kruskal-Wallis 检验显著说明至少一组分布不同；事后比较必须校正多重性。")


def _association_plan(answers):
    outcome=answers.get("outcome"); multi=answers.get("independent_count")=="2个及以上"
    if outcome=="定量" and not multi:
        example={"background":"分析 BMI 与收缩压之间是否存在线性关联。","data":"数据框 df：bmi 为 BMI，sbp 为收缩压。","variables":"自变量：bmi；结局变量：sbp。"}
        steps=[("散点图","绘制 bmi 与 sbp 散点图，观察线性趋势和离群值。"),("正态性","分别检查 bmi、sbp 的分布；Pearson 相关要求双变量近似正态。"),("选择方法","双变量近似正态且线性：Pearson 相关；明显偏态或等级资料：Spearman 秩相关。"),("结果报告","报告相关系数、95%可信区间和 P 值；相关不代表因果。")]
        codes={"SAS":r"""proc corr data=df plots=scatter(nvar=2); var bmi sbp; run;""","R":r"""plot(df$bmi,df$sbp); cor.test(df$bmi,df$sbp,method='pearson'); cor.test(df$bmi,df$sbp,method='spearman')""","Python":r"""import matplotlib.pyplot as plt
from scipy import stats
plt.scatter(df['bmi'],df['sbp']); plt.show()
print('Pearson:',stats.pearsonr(df[['bmi','sbp']].dropna().bmi,df[['bmi','sbp']].dropna().sbp))
print('Spearman:',stats.spearmanr(df[['bmi','sbp']].dropna().bmi,df[['bmi','sbp']].dropna().sbp))"""}
        return _make_plan("两个定量变量相关分析的分步方案",example,steps,["线性且双变量近似正态：Pearson 相关。","偏态或等级资料：Spearman 秩相关。"],["pearson_corr","spearman_corr"],codes,"报告相关系数及95%可信区间；不能仅凭相关分析推断因果。")
    if outcome=="定量":
        example={"background":"分析年龄、BMI、性别等多个因素与收缩压的关联。","data":"数据框 df：sbp 为结局；age、bmi、sex 等为自变量。","variables":"结局：sbp；自变量：age、bmi、sex 等。"}
        steps=[("单变量描述","描述各连续变量均数±标准差、分类变量频数百分比。"),("模型设定","以 sbp 为因变量建立多重线性回归，分类变量设为哑变量。"),("前提诊断","检查残差正态性、方差齐性、线性和影响点；计算 VIF 判断共线性。"),("结果报告","报告回归系数、95%可信区间、P 值、模型 R²/调整 R²，并解释专业意义。")]
        codes={"SAS":r"""proc reg data=df plots=(diagnostics); model sbp=bmi age sex / vif stb; output out=diag r=resid p=pred cookd=cook; run;""","R":r"""fit<-lm(sbp ~ bmi + age + sex,data=df); summary(fit); shapiro.test(residuals(fit)); car::ncvTest(fit); car::vif(fit); plot(fit)""","Python":r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
fit=smf.ols('sbp ~ bmi + age + C(sex)',data=df).fit()
print(fit.summary()); print('VIF:',[variance_inflation_factor(fit.model.exog,i) for i in range(fit.model.exog.shape[1])])"""}
        return _make_plan("多因素定量结局回归分析的分步方案",example,steps,["多因素定量结局：多重线性回归。","检查残差、共线性和影响点。"],["multiple_linear"],codes,"回归系数表示控制其他变量后的平均变化；注意自变量共线性和模型设定。")
    if outcome=="二分类":
        example={"background":"分析年龄、BMI、吸烟等因素与高血压患病的关联。","data":"数据框 df：disease 为是否患病（0/1）；age、bmi、smoke 等为自变量。","variables":"结局：disease；自变量：age、bmi、smoke 等。"}
        steps=[("事件与描述","报告事件数、非事件数及各自变量分布。"),("模型设定","建立二元 Logistic 回归，分类变量设为哑变量。"),("诊断","检查连续变量与 logit(P) 的线性、VIF、拟合优度和影响点。"),("结果报告","报告 OR、95%可信区间和 P 值；结合研究设计解释。")]
        codes={"SAS":r"""proc logistic data=df descending plots=(effect); class sex(ref='0')/param=ref; model disease(event='1')=age bmi sex smoke / rsquare lackfit influence; run;""","R":r"""fit<-glm(disease ~ age + bmi + sex + smoke,data=df,family=binomial); summary(fit); car::vif(fit); ResourceSelection::hoslem.test(fit$y,fitted(fit))""","Python":r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
fit=smf.glm('disease ~ age + bmi + C(sex) + smoke',data=df,family=sm.families.Binomial()).fit()
print(fit.summary()); print('事件数:',df.disease.sum())"""}
        return _make_plan("二分类结局多因素分析的分步方案",example,steps,["二分类结局：二元 Logistic 回归。","报告 OR 及95%可信区间，不把 OR 直接解释为 RR。"],["binary_logistic"],codes,"Logistic 回归结果需结合研究设计解释；队列研究常见结局时 OR 可能高估 RR。")
    if outcome=="有序多分类":
        example={"background":"分析年龄、治疗方式等因素与疗效等级（无效/有效/显效）的关联。","data":"数据框 df：effect 为有序等级；age、treatment 等为自变量。","variables":"结局：effect（有序多分类）；自变量：age、treatment。"}
        steps=[("等级分布","报告各疗效等级频数和百分比。"),("模型设定","建立有序 Logistic 回归（比例优势模型）。"),("比例优势检验","检查 Brant 检验等比例优势假设。"),("结果报告","报告累积 OR、95%可信区间和 P 值。")]
        codes={"SAS":r"""proc logistic data=df; class effect/param=ref; model effect=age treatment / link=logit; run;""","R":r"""library(MASS); fit<-polr(effect ~ age + treatment,data=df,Hess=TRUE); summary(fit); car::brant(fit)""","Python":r"""import statsmodels.api as sm
fit=sm.OrdinalModel(df['effect'],sm.add_constant(df[['age','treatment']])).fit(disp=0)
print(fit.summary())"""}
        return _make_plan("有序多分类结局的分步分析方案",example,steps,["有序结局：有序 Logistic 回归。","需检查比例优势假设。"],["ordinal_logistic"],codes,"有序 Logistic 回归报告累积 OR；比例优势不成立时需考虑其他模型。")
    if outcome=="计数":
        example={"background":"分析不同地区居民就诊次数的影响因素。","data":"数据框 df：cases 为就诊次数；age、sex 等为自变量；如有不同随访时长需设置 offset。","variables":"结局：cases（计数）；自变量：age、sex 等。"}
        steps=[("计数分布","描述各组计数均数、方差、方差/均值比和零值情况。"),("离散度","建立 Poisson 回归并检查 Pearson 离散度。"),("模型选择","离散度过大：负二项回归；有随访时长：加入 log(人时) offset。"),("结果报告","报告 IRR、95%可信区间和 P 值。")]
        codes={"SAS":r"""proc genmod data=df; model cases=age sex/dist=poisson link=log; output out=diag p=mu resdev=dev; run;""","R":r"""fit<-glm(cases ~ age + sex,data=df,family=poisson); summary(fit); print(sum(residuals(fit,type='pearson')^2)/df.residual(fit)); MASS::glm.nb(cases ~ age + sex,data=df)""","Python":r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
fit=smf.glm('cases ~ age + sex',data=df,family=sm.families.Poisson()).fit()
print(fit.summary()); print('Pearson离散度:',(fit.resid_pearson**2).sum()/fit.df_resid)"""}
        return _make_plan("计数结局的分步分析方案",example,steps,["计数结局：Poisson 回归。","过度离散：负二项回归。"],["poisson_reg"],codes,"报告 IRR；如有随访人时，需在模型中加入 offset。")


def _prediction_plan(answers):
    outcome=answers.get("outcome")
    if outcome=="定量":
        example={"background":"构建收缩压预测模型，评价模型在独立数据上的预测表现。","data":"数据框 df：sbp 为结局；age、bmi、sex 等为预测因子。","variables":"结局：sbp；预测因子：age、bmi、sex。"}
        methods=["multiple_linear"]
        steps=[("数据划分","划分训练集与验证集，避免信息泄漏。"),("模型训练","在训练集建立线性回归模型。"),("模型评价","在验证集报告 RMSE、MAE、R²，并绘制校准图。"),("结果报告","报告模型公式、系数、验证集性能和适用范围。")]
    elif outcome=="二分类":
        example={"background":"构建疾病发生风险预测模型。","data":"数据框 df：disease 为结局（0/1）；age、bmi、smoke 等为预测因子。","variables":"结局：disease；预测因子：age、bmi、smoke。"}
        methods=["binary_logistic","roc"]
        steps=[("数据划分","划分训练集与验证集。"),("模型训练","建立 Logistic 回归模型。"),("区分度","在验证集绘制 ROC，报告 AUC。"),("校准度","绘制校准曲线并报告校准斜率/截距或 Hosmer-Lemeshow 检验。"),("结果报告","报告模型公式、OR、AUC、校准表现和临床适用性。")]
    elif outcome=="有序多分类":
        example={"background":"构建疗效等级预测模型。","data":"数据框 df：effect 为有序等级；age、treatment 等为预测因子。","variables":"结局：effect；预测因子：age、treatment。"}
        methods=["ordinal_logistic"]
        steps=[("数据划分","划分训练集与验证集。"),("模型训练","建立有序 Logistic 模型。"),("模型评价","报告对数似然、AIC、分类表现和校准情况。"),("结果报告","报告模型公式、累积 OR 和验证表现。")]
    else:
        example={"background":"构建未来事件次数预测模型。","data":"数据框 df：cases 为计数结局；age、sex 等为预测因子。","variables":"结局：cases；预测因子：age、sex。"}
        methods=["poisson_reg"]
        steps=[("数据划分","划分训练集与验证集。"),("模型训练","建立 Poisson 或负二项回归模型。"),("模型评价","报告 RMSE、MAE、离散度和校准情况。"),("结果报告","报告 IRR、模型性能和适用范围。")]
    codes={"SAS":r"""/* 按研究需要先划分训练/验证集，再拟合模型 */
proc logistic data=train descending;
   model disease(event='1')=age bmi sex smoke / cfit;
run;
/* 定量结局可改用 proc reg；有序结局用 proc logistic */""","R":r"""set.seed(1)
train<-sample(seq_len(nrow(df)),size=.7*nrow(df))
fit<-glm(disease ~ age + bmi + sex + smoke,data=df[train,],family=binomial)
p<-predict(fit,newdata=df[-train,],type='response')
pROC::roc(df$disease[-train],p)$auc
# 定量结局：lm(); 有序结局：MASS::polr()""","Python":r"""from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import statsmodels.formula.api as smf
train,test=train_test_split(df,test_size=.3,random_state=1,stratify=df['disease'])
fit=smf.glm('disease ~ age + bmi + C(sex) + smoke',data=train,family=sm.families.Binomial()).fit()
p=fit.predict(test)
print('AUC:',roc_auc_score(test['disease'],p))"""}
    return _make_plan("预测建模的分步分析方案",example,steps,["先划分训练集与验证集。","模型评价必须区分区分度和校准度。","定量、二分类、有序和计数结局分别使用对应模型。"],methods,codes,"预测模型不能只看训练集 P 值，应重点报告验证集 discrimination、calibration 和临床适用性。")


def _survival_plan(answers):
    multi=answers.get("independent_count")=="2个及以上"
    example={"background":"比较不同治疗组患者术后生存时间，并分析年龄、分期等因素对生存的影响。","data":"数据框 df：time 为随访时间；status 为事件状态（1=事件，0=删失）；group、age、stage 为分组或协变量。","variables":"生存时间：time；事件状态：status；分组/协变量：group、age、stage。"}
    steps=[("生存数据核查","检查随访时间、事件/删失编码、缺失和删失比例。"),("生存曲线","用 Kaplan-Meier 法估计生存率并绘制生存曲线。"),("组间比较","用 Log-rank 检验比较两组或多组生存曲线。"),("多因素模型","如需校正多个因素，建立 Cox 比例风险回归。"),("比例风险诊断","检查 Schoenfeld 残差和比例风险假设。"),("结果报告","报告中位生存时间、HR、95%可信区间和 P 值。")]
    methods=["km_logrank"]+(["cox_reg"] if multi else [])
    codes={"SAS":r"""proc lifetest data=df plots=(survival logsurv) notable; time time*status(0); strata group; run;
proc phreg data=df; model time*status(0)=age stage treatment / risklimits; assessment var=(age stage treatment)/resample; run;""","R":r"""library(survival)
fit<-survfit(Surv(time,status) ~ group,data=df); print(summary(fit)); plot(fit)
survdiff(Surv(time,status) ~ group,data=df)
cox<-coxph(Surv(time,status) ~ age + stage + treatment,data=df); summary(cox); cox.zph(cox)""","Python":r"""from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test
from lifelines import CoxPHFitter
for g,sub in df.groupby('group'):
    KaplanMeierFitter().fit(sub.time,sub.status).plot_survival_function(label=str(g))
print(logrank_test(df.time,df.group,df.status))
cph=CoxPHFitter().fit(df[['time','status','age','stage','treatment']],duration_col='time',event_col='status')
print(cph.summary())"""}
    return _make_plan("生存资料的分步分析方案",example,steps,["先描述生存曲线，再用 Log-rank 比较。","多因素校正用 Cox 回归并检查比例风险。","随机删失需结合研究设计判断。"],methods,codes,"生存分析不能把删失简单当作未发生事件；HR 表示瞬时风险比，不是简单率比。")


def _diagnosis_plan(answers):
    example={"background":"评价某生物标志物对疾病诊断的效能。","data":"数据框 df：disease 为金标准诊断（0/1）；marker 为待评价标志物。","variables":"金标准：disease；待评价指标：marker。"}
    steps=[("病例构成","报告病例组和非病例组例数及标志物分布。"),("ROC 曲线","以 disease 为金标准绘制 marker 的 ROC 曲线。"),("诊断效能","报告 AUC、最佳截断值、敏感度、特异度、约登指数及95%可信区间。"),("模型比较","比较多个标志物时用 DeLong 检验；需校正混杂时构建 Logistic-ROC。"),("结果报告","同时报告区分度和临床实用性，避免只看 AUC。")]
    codes={"SAS":r"""proc freq data=df; tables disease; run;
proc logistic data=df descending plots=(effect roc); model disease(event='1')=marker; run;""","R":r"""library(pROC)
rocobj<-roc(df$disease,df$marker,ci=TRUE); print(rocobj); ci(rocobj); coords(rocobj,'best'); plot(rocobj)""","Python":r"""from sklearn.metrics import roc_auc_score,roc_curve
import matplotlib.pyplot as plt
fpr,tpr,thr=roc_curve(df.disease,df.marker); print('AUC:',roc_auc_score(df.disease,df.marker))
plt.plot(fpr,tpr); plt.xlabel('1-specificity'); plt.ylabel('sensitivity'); plt.show()"""}
    return _make_plan("诊断/筛查评价的分步分析方案",example,steps,["金标准可靠且独立于待评价方法。","报告 AUC、敏感度、特异度和截断值。","多标志物比较用 DeLong 检验。"],["roc"],codes,"诊断效能评价需注意谱偏倚、验证偏倚和金标准可靠性；AUC 高不一定临床实用性高。")


def _description_plan(answers):
    outcome=answers.get("outcome")
    if outcome=="定量":
        example={"background":"描述某社区调查对象收缩压水平。","data":"数据框 df：sbp 为收缩压。","variables":"定量结局：sbp。"}
        steps=[("数据核查","检查样本量、缺失值、极端值和测量单位。"),("集中趋势","报告均数、标准差；偏态资料报告中位数和四分位数间距。"),("离散程度","报告极值、四分位数、标准差或 IQR。"),("区间估计","报告均数或中位数的95%可信区间。"),("分布图","绘制直方图、箱线图和 Q-Q 图。")]
        methods=["desc_continuous"]
        codes={"SAS":r"""proc means data=df n mean std min max median q1 q3 clm; var sbp; run;
proc univariate data=df normal plot; var sbp; run;""","R":r"""summary(df$sbp); mean(df$sbp,na.rm=TRUE); sd(df$sbp,na.rm=TRUE); quantile(df$sbp,c(.25,.5,.75),na.rm=TRUE)
shapiro.test(df$sbp); hist(df$sbp); qqnorm(df$sbp); qqline(df$sbp,col='red')""","Python":r"""from scipy import stats
import matplotlib.pyplot as plt
print(df['sbp'].describe(percentiles=[.25,.5,.75]))
print('95%CI:',stats.t.interval(.95,len(df.sbp.dropna())-1,loc=df.sbp.mean(),scale=stats.sem(df.sbp.dropna())))
plt.hist(df.sbp.dropna()); plt.show()"""}
    else:
        example={"background":"描述某社区调查对象的教育程度或疾病状态分布。","data":"数据框 df：educ 为有序分类变量；disease 为二分类变量。","variables":"分类结局：educ 或 disease。"}
        steps=[("类别核查","检查类别取值、缺失值和顺序。"),("频数分布","报告各类别频数和百分比。"),("区间估计","报告主要比例或率的95%可信区间。"),("可视化","绘制频数条形图或饼图。")]
        methods=["desc_categorical"]
        codes={"SAS":r"""proc freq data=df; tables educ disease / missing nocol nopercent; run;""","R":r"""table(df$educ,useNA='ifany'); prop.table(table(df$educ)); prop.test(sum(df$disease),length(df$disease))""","Python":r"""import pandas as pd
from statsmodels.stats.proportion import proportion_confint
print(pd.crosstab(df['educ'],columns='n'))
print(proportion_confint(df.disease.sum(),len(df),method='wilson'))"""}
    return _make_plan("描述性统计的分步分析方案",example,steps,["定量资料根据分布选择均数±标准差或中位数（P25，P75）。","分类资料报告频数、百分比和95%可信区间。"],methods,codes,"描述性统计是后续推断的基础，应先报告样本量、缺失和分布特征。")


def _single_nonquant_plan(outcome):
    """单组二分类、无序/有序分类、计数及生存资料。"""
    if outcome == "二分类":
        title = "单组二分类资料与参考率比较的分步方案"
        example = {"background": "估计某社区高血压患病率，并判断其是否与已知参考患病率 20% 不同。", "data": "数据框 df：disease 为是否患病（0/1）；参考率 p0=0.20。", "variables": "单组二分类结局：disease；参考率：20%。"}
        steps = [("事件计数", "统计患病例数、总例数和样本患病率。"), ("区间估计", "采用 Wilson 法计算患病率的95%可信区间。"), ("参考率检验", "采用二项分布精确检验与参考率比较。"), ("结果报告", "报告患病率、95%CI、率差和 P 值。")]
        codes = {"SAS": r"""proc freq data=df; tables disease / binomial(level='1' cl=exact); run;""", "R": r"""binom.test(sum(df$disease),length(df$disease),p=.20)""", "Python": r"""from scipy import stats
from statsmodels.stats.proportion import proportion_confint
k=int(df['disease'].sum()); n=len(df)
print('率:',k/n,'95%CI:',proportion_confint(k,n,method='wilson'))
print('二项检验:',stats.binomtest(k,n,p=.20))"""}
        methods = ["desc_categorical"]
    elif outcome in {"无序多分类", "有序多分类"}:
        title = "单组分类资料与参考构成比较的分步方案"
        example = {"background": "评价某人群疗效等级或职业类别构成是否与已知参考构成不同。", "data": "数据框 df：category 为分类结局；reference 为各类别参考构成。", "variables": "单组分类结局：category；参考构成：reference。"}
        steps = [("类别频数", "统计各类别频数和百分比。"), ("参考构成", "明确各类别理论比例并计算期望频数。"), ("拟合检验", "期望频数足够时用卡方拟合优度检验；过小时用精确检验或 Monte Carlo 模拟。"), ("结果报告", "报告各类别百分比、期望频数、χ²、自由度和 P 值。")]
        codes = {"SAS": r"""proc freq data=df; tables category / out=obs; run;
/* 将 obs 与 reference 合并后计算期望频数，再用 exact 或 simulate 做拟合检验 */""", "R": r"""tab<-table(df$category); print(tab/length(df$category))
chisq.test(tab,p=reference)  # reference 需与类别顺序一致且合计为1""", "Python": r"""from scipy import stats
observed=df['category'].value_counts().reindex(reference.index)
print(observed/observed.sum())
print('卡方拟合:',stats.chisquare(list(observed),f_exp=list(reference*observed.sum())))"""}
        methods = ["desc_categorical"]
    elif outcome == "计数":
        title = "单组计数资料与参考水平比较的分步方案"
        example = {"background": "判断某人群人均就诊次数是否与已知参考水平 2 次相同。", "data": "数据框 df：cases 为计数；参考均值 lambda0=2；offset 为观察人时（如有）。", "variables": "计数结局：cases；参考均值：2；可选 offset：人时。"}
        steps = [("计数核查", "检查计数取值、零值、缺失和观察人时。"), ("离散程度", "计算均数、方差及方差/均值比。"), ("参考水平检验", "用精确 Poisson 检验或 Poisson 回归与参考均值比较。"), ("结果报告", "报告率比、95%CI 和 P 值，并说明过度离散影响。")]
        codes = {"SAS": r"""proc genmod data=df; model cases= / dist=poisson link=log offset=log_exposure; run;""", "R": r"""poisson.test(sum(df$cases),T=sum(df$exposure),r=2)""", "Python": r"""from scipy import stats
k=int(df['cases'].sum()); exposure=float(df['exposure'].sum())
print('精确Poisson上侧P:',stats.poisson.sf(k-1,mu=2*exposure))"""}
        methods = ["poisson_reg"]
    else:
        title = "单组生存资料描述与估计的分步方案"
        example = {"background": "描述某组患者术后生存情况并估计生存率。", "data": "数据框 df：time 为随访时间，status 为事件状态（1=事件，0=删失）。", "variables": "生存时间：time；事件状态：status。"}
        steps = [("生存数据核查", "检查随访时间、事件编码和删失比例。"), ("生存曲线", "采用 Kaplan-Meier 法估计生存曲线。"), ("生存率估计", "报告 12/36 月中位生存时间及95%CI。"), ("结果报告", "说明删失处理及单组生存结果的适用范围。")]
        codes = {"SAS": r"""proc lifetest data=df plots=(survival) notable; time time*status(0); run;""", "R": r"""library(survival); fit<-survfit(Surv(time,status)~1,data=df); summary(fit); plot(fit)""", "Python": r"""from lifelines import KaplanMeierFitter
fit=KaplanMeierFitter().fit(df['time'],df['status'])
print(fit.survival_function_); fit.plot_survival_function()"""}
        methods = ["km_logrank"]
    return _make_plan(title, example, steps, ["单组比较需有明确的外部参考值、参考率或参考构成。", "小样本分类资料优先使用精确检验。", "生存资料不能把删失直接当作未发生事件。"], methods, codes, "单组结果应同时给出效应大小和95%可信区间；参考值来源应明确、可靠，并注意研究设计能否支持该比较。")


def _paired_nonquant_plan(outcome):
    """配对有序、无序、计数及生存资料。"""
    if outcome == "无序多分类":
        title = "配对无序多分类资料的分步方案"
        example = {"background": "同一批患者在治疗前后分别评价疗效类别，比较前后类别分布是否变化。", "data": "数据框 df：before_cat、after_cat 为同一对象治疗前后的无序分类结果。", "variables": "配对分类结局：before_cat、after_cat。"}
        steps = [("配对列联表", "构建治疗前后类别交叉表，检查边际构成。"), ("对称性检验", "无序配对分类用 Bowker 对称性检验；等价两类别时即 McNemar 检验。"), ("结果报告", "报告转变比例、对称性统计量和 P 值。")]
        codes = {"SAS": r"""proc freq data=df; tables before_cat*after_cat / agree nocol nopercent; run;""", "R": r"""tab<-table(df$before_cat,df$after_cat); DescTools::BowkerTest(tab)""", "Python": r"""from statsmodels.stats.contingency_tables import SquareTable
tab=SquareTable(__import__('pandas').crosstab(df.before_cat,df.after_cat))
print('Bowker:',tab.symmetry())"""}
        methods = []
    elif outcome == "计数":
        title = "配对计数资料的分步方案"
        example = {"background": "同一批患者干预前后发作次数比较。", "data": "数据框 df：before_count、after_count 为同一对象前后计数。", "variables": "配对计数结局：before_count、after_count。"}
        steps = [("配对差值", "计算 after_count-before_count，描述差值分布。"), ("离散程度", "检查计数均数、方差和零值。"), ("配对检验", "差值明显偏态时用 Wilcoxon 符号秩检验；有条件模型可用条件 Poisson。"), ("结果报告", "报告平均变化、中位变化及检验结果。")]
        codes = {"SAS": r"""data diag; set df; d=after_count-before_count; run;
proc npar1way data=diag wilcoxon; class time; var count; run;""", "R": r"""wilcox.test(df$before_count,df$after_count,paired=TRUE,exact=FALSE)""", "Python": r"""from scipy import stats
print('Wilcoxon:',stats.wilcoxon(df.before_count,df.after_count))"""}
        methods = ["wilcoxon_signed"]
    else:
        title = "配对有序或生存资料的分步方案"
        example = {"background": "同一对象前后有序等级或配对生存资料的评价。", "data": "数据框 df：before_score、after_score 为有序等级；生存资料另含 time、status、pair。", "variables": "配对有序结局：before_score/after_score；生存资料：time/status/pair。"}
        steps = [("配对核查", "确认每对记录对应同一对象，检查缺失和顺序。"), ("有序结局", "有序等级用 Wilcoxon 符号秩检验，关注差值的正负与秩次。"), ("生存结局", "配对生存需考虑个体内相关，可用个体聚类稳健 Cox 模型或联合模型。"), ("结果报告", "明确检验比较的是差值分布/秩次或瞬时风险，而非简单均数差。")]
        codes = {"SAS": r"""/* 有序结局：长格式后使用 PROC NPAR1WAY；生存结局示例 */
proc phreg data=df covsandwich(aggregate);
   class pair;
   model time*status(0)=treatment / risklimits;
run;""", "R": r"""wilcox.test(df$before_score,df$after_score,paired=TRUE,exact=FALSE)
library(survival); coxph(Surv(time,status)~treatment+cluster(pair),data=df)""", "Python": r"""from scipy import stats
print(stats.wilcoxon(df.before_score,df.after_score))
# 生存资料可使用 lifelines CoxPHFitter(robust=True)，并按 pair 聚类计算稳健方差"""}
        methods = ["wilcoxon_signed", "cox_reg"]
    return _make_plan(title, example, steps, ["必须保持配对关系，不能拆成两个独立样本。", "无序配对分类用 Bowker/McNemar；有序配对用符号秩检验。", "配对生存需处理个体内相关。"], methods, codes, "报告配对转变的方向和数量、差值分布及相应检验；解释时避免把秩次差异直接表述为均数差。")


def _independent_other_plan(outcome):
    """独立多组无序分类、计数和生存资料。"""
    if outcome == "无序多分类":
        title = "独立两组或多组无序分类资料的分步方案"
        example = {"background": "比较三个社区居民职业类别构成是否存在差异。", "data": "数据框 df：group 为独立分组，category 为无序分类结局。", "variables": "分组变量：group；无序分类结局：category。"}
        steps = [("列联表与构成", "编制 group×category 列联表，报告各组的类别构成。"), ("期望频数检查", "检查各单元格期望频数是否满足卡方检验要求。"), ("卡方检验", "期望频数足够用 Pearson 卡方；过小用 Fisher-Freeman-Halton 精确检验或 Monte Carlo 模拟。"), ("两两比较", "整体检验显著后，按列联表行进行两两卡方比较并校正 P 值。"), ("结果报告", "报告构成比、χ²、自由度、调整后 P 值和标准化残差。")]
        codes = {"SAS": r"""proc freq data=df; tables group*category / chisq expected out=expected; run;
/* 精确检验可将 chisq 替换为 exact fisher，或增加 mc 选项 */""", "R": r"""tab<-table(df$group,df$category); print(tab); print(chisq.test(tab)$expected)
chisq.test(tab,correct=FALSE)
# 两两比较：对每个 2×k 子表运行 chisq.test，并用 p.adjust(...,'holm') 校正""", "Python": r"""import pandas as pd
from scipy import stats
tab=pd.crosstab(df['group'],df['category']); print(tab); print(tab.div(tab.sum(axis=1),axis=0))
chi2,p,dof,expected=stats.chi2_contingency(tab,correction=False)
print('期望频数:',expected); print('卡方:',chi2,'df:',dof,'P:',p)"""}
        methods = ["chi2_independent"]
    elif outcome == "计数":
        title = "独立两组或多组计数资料的分步方案"
        example = {"background": "比较不同地区居民在相同随访期内的就诊次数。", "data": "数据框 df：group 为分组，cases 为计数，exposure 为观察人时。", "variables": "分组：group；计数结局：cases；offset：log(exposure)。"}
        steps = [("计数与离散度", "按组描述计数均数、方差、方差/均值比和零值。"), ("模型设定", "建立含 group 的 Poisson 回归，并加入 log(exposure) offset。"), ("离散度诊断", "检查 Pearson 离散度；过度离散时改用负二项回归。"), ("组间比较", "报告各组率比及95%CI，并进行整体与两两比较。"), ("结果报告", "说明率比含义、offset 和模型选择依据。")]
        codes = {"SAS": r"""proc genmod data=df; class group; model cases=group / dist=poisson link=log offset=log_exposure; run;
/* 过度离散时改用 dist=negbin */""", "R": r"""fit<-glm(cases~group+offset(log(exposure)),data=df,family=poisson); summary(fit)
print(sum(residuals(fit,type='pearson')^2)/df.residual(fit))""", "Python": r"""import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
fit=smf.glm('cases~C(group)+offset(np.log(exposure))',data=df.assign(exposure=df.exposure.clip(lower=.001)),family=sm.families.Poisson()).fit()
print(fit.summary()); print('离散度:',(fit.resid_pearson**2).sum()/fit.df_resid)"""}
        methods = ["poisson_reg"]
    else:
        title = "独立两组或多组生存资料的分步方案"
        example = {"background": "比较不同治疗组患者的生存情况。", "data": "数据框 df：time 为随访时间，status 为事件状态，group 为分组。", "variables": "生存时间：time；事件：status；分组：group。"}
        steps = [("生存数据核查", "检查随访时间、事件编码和删失比例。"), ("生存曲线", "按组绘制 Kaplan-Meier 曲线。"), ("组间比较", "采用 Log-rank 检验比较生存曲线。"), ("结果报告", "报告中位生存、HR/率比及95%CI；说明删失机制。")]
        codes = {"SAS": r"""proc lifetest data=df plots=(survival) notable; time time*status(0); strata group; run;""", "R": r"""library(survival); survdiff(Surv(time,status)~group,data=df)""", "Python": r"""from lifelines.statistics import logrank_test
print(logrank_test(df.time,df.group,df.status))"""}
        methods = ["km_logrank", "cox_reg"]
    return _make_plan(title, example, steps, ["无序多分类用卡方检验，不能使用有序资料的秩和检验。", "计数比较需考虑观察人时和过度离散。", "生存比较需保留删失信息并使用生存分析方法。"], methods, codes, "无序分类报告构成差异；计数报告率比和离散度；生存报告曲线、HR 和删失情况，避免只报告 P 值。")


def _nominal_model_plan(answers, prediction=False):
    outcome = answers.get("outcome")
    if outcome == "生存时间":
        return _survival_plan(answers)
    title = ("无序多分类预测建模的分步方案" if prediction else "无序多分类结局的多因素分析分步方案")
    example = {"background": "分析年龄、治疗方式等因素与无序疗效类别或职业类别的关联。", "data": "数据框 df：category 为无序分类结局；age、treatment 等为自变量。", "variables": "无序分类结局：category；自变量：age、treatment 等。"}
    steps = [("类别与参照", "检查类别取值，明确参照类别及各类事件数。"), ("模型设定", "建立多项 Logistic 回归，分类自变量使用哑变量。"), ("模型诊断", "检查共线性、稀疏类别、拟合情况及重要协变量。"), ("模型评价", "报告相对风险比、95%CI、P 值；预测用途需在验证集评价多分类 log-loss 和混淆矩阵。"), ("结果报告", "说明参照类别，避免把相对风险比解释为 OR。")]
    codes = {"SAS": r"""proc logistic data=df; class category(ref='A') treatment/param=ref; model category=age treatment / link=glogit; run;""", "R": r"""library(nnet); fit<-multinom(category~age+treatment,data=df); summary(fit)""", "Python": r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
fit=smf.mnlogit('category~age+C(treatment)',data=df).fit(disp=0)
print(fit.summary())"""}
    return _make_plan(title, example, steps, ["无序分类不能使用有序 Logistic 的比例优势假设。", "多项 Logistic 以指定类别为参照，报告相对风险比。", "预测建模需独立验证集评价。"], [], codes, "明确参照类别，报告相对风险比及95%CI；预测场景重点报告验证集多分类性能，而非训练集 P 值。")


def _repeated_plan(outcome):
    """重复测量或纵向资料的统一入口，按结局类型选择模型。"""
    if outcome == "生存时间":
        return _survival_plan({"independent_count": "2个及以上"})
    titles = {"定量": "重复测量定量资料的分步方案", "二分类": "重复测量二分类资料的分步方案", "有序多分类": "重复测量有序资料的分步方案", "无序多分类": "重复测量无序分类资料的分步方案", "计数": "重复测量计数资料的分步方案"}
    title = titles.get(outcome, "重复测量资料的分步方案")
    example = {"background": "同一批研究对象在多个时间点重复测量，分析时间及组间效应。", "data": "长格式数据框 df：每行一个时间点记录；id 为对象编号，time 为时间，group 为组别，y 为结局。", "variables": "对象标识：id；重复时间：time；分组：group；结局：y。"}
    if outcome == "定量":
        steps = [("数据结构核查", "确认每个 id 有多次记录，检查时间点、缺失和异常值。"), ("重复测量描述", "按 time×group 报告各时间点的均数±标准差或中位数（P25，P75）。"), ("球形性检查", "重复测量方差分析需检查球形性；不满足时采用 Greenhouse-Geisser 校正或混合模型。"), ("模型选择", "完整且近似球形：重复测量 ANOVA；缺失或非球形：线性混合模型；整群数据可用 GEE。"), ("结果报告", "报告时间主效应、组间主效应、交互作用及95%CI，不只报告各时间点 P 值。")]
        methods = ["repeated_anova", "mixed_model", "gee"]
        family = "Gaussian"
    elif outcome in {"二分类", "有序多分类", "无序多分类"}:
        steps = [("纵向数据核查", "确认 id、time、group 和结局编码，检查脱落缺失。"), ("各时间点描述", "按 time×group 报告各类别频数与百分比。"), ("相关结构", "根据研究设计选择工作相关结构，如独立、可交换或一阶自相关。"), ("模型选择", "二分类用 GEE Logistic；有序分类用累积 Logit GEE/混合模型；无序分类用多项 Logit GEE/混合模型。"), ("结果报告", "报告时间、组别及交互项的 OR/累积 OR 和95%CI，并说明缺失机制。")]
        methods = ["gee", "mixed_model"]
        family = "Binomial" if outcome == "二分类" else ("Ordered" if outcome == "有序多分类" else "Nominal")
    else:
        steps = [("纵向计数核查", "确认 id、time、cases 和人时，检查零值与脱落。"), ("各时间点描述", "按 time×group 报告计数均数、方差和零值比例。"), ("离散度与相关", "检查过度离散，并选择对象内相关结构。"), ("模型选择", "用 GEE 或混合 Poisson；过度离散时用负二项/GEE 负二项。"), ("结果报告", "报告 IRR、95%CI、时间和组别交互，并说明 offset 与相关结构。")]
        methods = ["gee", "mixed_model", "poisson_reg"]
        family = "Poisson"
    link = "logit" if outcome in {"二分类", "有序多分类", "无序多分类"} else ("log" if outcome == "计数" else "identity")
    codes = {"SAS": r"""/* 二分类/有序/无序可用 PROC GENMOD + REPEATED；定量可用 PROC MIXED */
proc genmod data=df descending;
   class id time group;
   model y = time group time*group / dist=__FAMILY__ link=__LINK__;
   repeated subject=id / type=exch modelse;
run;""".replace("__FAMILY__", family).replace("__LINK__", link), "R": r"""library(geepack)
family_obj <- __R_FAMILY__
fit<-geeglm(y~factor(time)*group,id=id,data=df,family=family_obj,corstr='exchangeable')
summary(fit)""".replace("__R_FAMILY__", "gaussian" if outcome == "定量" else ("binomial" if outcome == "二分类" else ("poisson" if outcome == "计数" else "quasibinomial"))), "Python": r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
# 定量可用 mixedlm；二分类/计数可用 GEE，无序/有序需相应扩展
groups=df['id']; cov={'time':sm.cov_struct.Exchangeable()}
fit=smf.gee('y~C(time)*C(group)',groups=groups,data=df,family=__PY_FAMILY__,cov_struct=cov).fit()
print(fit.summary())""".replace("__PY_FAMILY__", "sm.families.Gaussian()" if outcome == "定量" else ("sm.families.Binomial()" if outcome == "二分类" else ("sm.families.Poisson()" if outcome == "计数" else "sm.families.Binomial()")))}
    return _make_plan(title, example, steps, ["重复测量不能把同一对象的记录当作独立观察。", "按结局类型选择 ANOVA、混合模型或 GEE。", "需报告对象内相关结构、缺失机制和时间×组别交互。"], methods, codes, "重复测量结果重点解释时间趋势、组间差异及交互作用；模型需处理个体内相关，GEE 提供总体平均效应，混合模型还可描述个体差异。")


def build_analysis_plan(answers):
    """根据六项选择生成针对性的示例、分析思路和三语言全流程代码，覆盖全部组合。"""
    purpose=answers.get("purpose")
    outcome=answers.get("outcome")
    repeated=answers.get("repeated_measures")
    # 配对与“否重复测量”冲突时按独立组处理，并根据实际结局类型分流。
    if purpose == "比较差异-配对两组" and repeated == "否":
        if outcome == "定量": return _independent_quant_plan(answers, two_groups_only=True)
        if outcome == "二分类": return _independent_binary_plan(answers)
        if outcome == "有序多分类": return _independent_ordinal_plan(answers)
        return _independent_other_plan(outcome)
    if purpose == "描述现状": return _description_plan(answers)
    if purpose == "诊断评价": return _diagnosis_plan(answers)
    if purpose == "生存分析": return _survival_plan(answers)

    # 重复测量优先进入纵向模型，避免把同一对象记录误当独立样本。
    if repeated == "是" and purpose in {"比较差异-单组", "比较差异-配对两组", "比较差异-独立两组或多组", "分析关联", "预测建模"}:
        return _repeated_plan(outcome)

    if purpose == "比较差异-单组":
        if outcome == "定量": return _single_quant_plan(answers)
        return _single_nonquant_plan(outcome)
    if purpose == "比较差异-配对两组":
        if outcome == "定量": return _paired_quant_plan(answers)
        if outcome == "二分类": return _paired_binary_plan(answers)
        return _paired_nonquant_plan(outcome)
    if purpose == "比较差异-独立两组或多组":
        if outcome == "定量": return _independent_quant_plan(answers, two_groups_only=False)
        if outcome == "二分类": return _independent_binary_plan(answers)
        if outcome == "有序多分类": return _independent_ordinal_plan(answers)
        return _independent_other_plan(outcome)
    if purpose == "分析关联":
        if outcome in {"无序多分类", "生存时间"}: return _nominal_model_plan(answers)
        plan = _association_plan(answers)
        return plan if plan is not None else _description_plan(answers)
    if purpose == "预测建模":
        if outcome in {"无序多分类", "生存时间"}: return _nominal_model_plan(answers, prediction=True)
        return _prediction_plan(answers)
    # 任意未识别组合均生成有内容的方案，绝不返回 None。
    if outcome == "生存时间": return _survival_plan(answers)
    return _description_plan(answers)


def selection_warnings(answers):
    warnings=[]
    if answers.get("purpose")=="比较差异-配对两组" and answers.get("repeated_measures")=="否":
        warnings.append("“配对两组”通常属于重复测量或配对资料，但您选择了“否重复测量”。结果页按两组独立资料给出方案；如确为配对资料，请返回将“是否重复测量”改为“是”。")
    if answers.get("sampling") in {"整群随机","多阶段抽样/复杂抽样"}:
        warnings.append("您选择了整群或复杂抽样，实际分析还需考虑群内相关、抽样权重和设计效应；下方代码以常规模型为主，需按抽样结构进一步调整。")
    return warnings



# ============================
# 全局样式
# ============================
APP_CSS = """
<style>
[data-testid="stSidebar"] {
    background-color: #1a3a5c !important;
    min-width: 320px !important;
    max-width: 320px !important;
}
[data-testid="stSidebar"] * { color: #ffffff !important; }
[data-testid="stSidebar"] .stButton button {
    width: 100%;
    text-align: left;
    padding: 8px 16px !important;
    white-space: nowrap;
    background-color: transparent !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 400 !important;
    transition: all 0.2s ease !important;
    font-size: 0.95rem !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background-color: rgba(255,255,255,0.12) !important;
}
[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background-color: #2563eb !important;
    font-weight: 600 !important;
    border-radius: 6px !important;
    box-shadow: 0 2px 8px rgba(37,99,235,0.4) !important;
}
[data-testid="stSidebar"] .stSubheader { font-weight: 600 !important; }

.stApp { background: #f0f4f8 !important; background-image: none !important; }

.badge {
    display: inline-block;
    background: #e0f2fe;
    color: #075985;
    border: 1px solid #7dd3fc;
    border-radius: 999px;
    padding: 2px 12px;
    font-size: 0.85rem;
    margin: 0 6px 6px 0;
}
.tag-chip {
    display: inline-block;
    background: #f1f5f9;
    color: #334155;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 1px 8px;
    font-size: 0.8rem;
    margin: 0 5px 5px 0;
}
.rec-card {
    background: #ffffff;
    border-left: 5px solid #2563eb;
    border-radius: 10px;
    padding: 14px 18px;
    margin: 10px 0;
    box-shadow: 0 2px 8px rgba(15,23,42,0.06);
}
.rec-title { font-size: 1.15rem; font-weight: 700; color: #1a3a5c; margin-bottom: 4px; }
.rec-meta { font-size: 0.85rem; color: #64748b; }
.rec-hit { font-size: 0.82rem; color: #0369a1; margin-top: 6px; }
.score-bar { height: 6px; background: #e2e8f0; border-radius: 3px; margin-top: 8px; overflow: hidden; }
.score-fill { height: 100%; background: linear-gradient(90deg,#2563eb,#38bdf8); border-radius: 3px; }
.note-box {
    background: #fff7ed;
    border: 1px solid #fed7aa;
    border-radius: 8px;
    padding: 10px 14px;
    color: #9a3412;
    font-size: 0.9rem;
}
.tip-box {
    background: #eff6ff;
    border-left: 4px solid #3b82f6;
    border-radius: 6px;
    padding: 10px 14px;
    color: #1e3a8a;
    font-size: 0.92rem;
    margin: 8px 0;
}
.section-title {
    border-left: 4px solid #2563eb;
    padding-left: 10px;
    margin: 18px 0 8px 0;
    font-weight: 700;
}

/* 分析方案结果页 */
.block-container { max-width: 1180px !important; padding-top: 2rem !important; }
.plan-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(120deg, #17365d 0%, #245687 62%, #247f91 100%);
    border-radius: 18px;
    padding: 30px 34px 26px;
    margin-bottom: 30px;
    box-shadow: 0 10px 28px rgba(23, 54, 93, 0.16);
}
.plan-hero::after {
    content: "";
    position: absolute;
    width: 260px;
    height: 260px;
    right: -80px;
    top: -130px;
    border: 42px solid rgba(255,255,255,0.06);
    border-radius: 50%;
}
.plan-eyebrow { color: #a5d8f3; font-size: 0.78rem; letter-spacing: 3px; margin-bottom: 10px; }
.plan-hero-title { color: #ffffff; font-size: clamp(1.35rem, 2.3vw, 1.9rem); font-weight: 750; line-height: 1.55; }
.plan-hero-meta { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; margin-top: 16px; color: #dbeafe; font-size: 0.82rem; }
.plan-hero-meta i { width: 3px; height: 3px; background: #7dd3fc; border-radius: 50%; }
.plan-section-heading { display: flex; align-items: center; gap: 14px; margin: 30px 0 16px; }
.plan-section-number {
    flex: 0 0 46px;
    width: 46px;
    height: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 13px;
    background: var(--plan-soft);
    color: var(--plan-accent);
    font-size: 1.25rem;
    font-weight: 800;
}
.plan-section-title { color: #172b4d; font-size: 1.25rem; font-weight: 750; line-height: 1.4; }
.plan-section-subtitle { color: #718096; font-size: 0.84rem; margin-top: 4px; }
.plan-tone-blue { --plan-accent: #2563eb; --plan-soft: #e8f0ff; }
.plan-tone-teal { --plan-accent: #0f8b8d; --plan-soft: #e3f5f3; }
.plan-tone-violet { --plan-accent: #7c5ac7; --plan-soft: #f0ebfb; }
.plan-tone-amber { --plan-accent: #b7791f; --plan-soft: #fff3d9; }
.plan-tone-rose { --plan-accent: #c25570; --plan-soft: #fcebf0; }
.plan-card { background: #ffffff; border: 1px solid #e5eaf1; border-radius: 14px; padding: 22px 24px; box-shadow: 0 3px 14px rgba(15, 23, 42, 0.035); }
.plan-example { border-top: 3px solid #2563eb; }
.plan-example-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.plan-example-item { background: #f7f9fc; border: 1px solid #edf1f6; border-radius: 10px; padding: 14px 16px; }
.plan-example-wide { grid-column: 1 / -1; }
.plan-field-label { color: #2563eb; font-size: 0.78rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 7px; }
.plan-field-text { color: #374151; font-size: 0.92rem; line-height: 1.85; }
.plan-steps { padding: 8px 24px; }
.plan-step { display: flex; gap: 16px; padding: 18px 0; }
.plan-step + .plan-step { border-top: 1px dashed #e2e8f0; }
.plan-step-index {
    flex: 0 0 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: #e3f5f3;
    color: #0f8b8d;
    font-size: 0.88rem;
    font-weight: 800;
    margin-top: 2px;
}
.plan-step-title { color: #20364f; font-size: 1rem; font-weight: 700; margin-bottom: 7px; }
.plan-step-detail { color: #526174; font-size: 0.92rem; line-height: 1.9; }
.plan-rules { background: #fbf9ff; border-color: #e9e1f7; }
.plan-rule { display: flex; align-items: flex-start; gap: 11px; color: #4b5563; font-size: 0.92rem; line-height: 1.85; padding: 7px 0; }
.plan-rule-dot { flex: 0 0 7px; width: 7px; height: 7px; border-radius: 50%; background: #8b6bd1; margin-top: 11px; }
.plan-code-shell { background: #ffffff; border: 1px solid #e5eaf1; border-radius: 14px; padding: 14px; box-shadow: 0 3px 14px rgba(15, 23, 42, 0.035); }
.plan-code-shell .stTabs [data-baseweb="tab-list"] { gap: 8px; background: #f3f6fa; border-radius: 9px; padding: 4px; }
.plan-code-shell .stTabs [data-baseweb="tab"] { border-radius: 7px; padding: 7px 18px; }
.plan-code-shell .stCode { border-radius: 9px; }
.plan-report { background: #fffafb; border-color: #f4dfe5; border-left: 4px solid #c25570; }
.plan-report-label { color: #b34461; font-size: 0.78rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 8px; }
.plan-report-text { color: #4b5563; font-size: 0.94rem; line-height: 2; }
.plan-result-note { color: #8a5a20; background: #fff8e8; border: 1px dashed #efd49b; border-radius: 8px; padding: 10px 14px; margin: 12px 0; font-size: 0.84rem; line-height: 1.7; }
.plan-step-results { padding: 4px 24px; }
.plan-result-item { padding: 18px 0; }
.plan-result-item + .plan-result-item { border-top: 1px solid #edf0f5; }
.plan-result-step { display: flex; align-items: center; gap: 9px; color: #26384e; font-size: 0.98rem; font-weight: 700; margin-bottom: 12px; }
.plan-result-step > span { display: inline-flex; align-items: center; justify-content: center; flex: 0 0 25px; width: 25px; height: 25px; border-radius: 50%; background: #fcebf0; color: #b34461; font-size: 0.8rem; }
.plan-result-columns { display: grid; grid-template-columns: 1fr 1.25fr; gap: 14px; }
.plan-result-columns > div { background: #f8fafc; border: 1px solid #edf1f6; border-radius: 9px; padding: 12px 14px; }
.plan-result-label { color: #8a94a6; font-size: 0.74rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 5px; }
.plan-result-text { color: #465568; font-size: 0.89rem; line-height: 1.85; }
.plan-related-title { color: #334155; font-size: 1.02rem; font-weight: 700; margin: 28px 0 14px; }

/* 横向六步选择卡片：原生按钮，点击后立即刷新选中状态 */
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) {
    gap: 10px !important;
    align-items: start !important;
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div {
    min-width: 0 !important;
    background: #ffffff;
    border: 1px solid #e3e9f1;
    border-radius: 13px;
    padding: 0 7px 9px;
    box-shadow: 0 4px 14px rgba(24,45,75,.06);
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div:nth-child(1) { --flow-accent: #2477df; --flow-soft: #eaf2ff; }
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div:nth-child(2) { --flow-accent: #8055d9; --flow-soft: #f2edff; }
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div:nth-child(3) { --flow-accent: #13a8ae; --flow-soft: #e7f8f8; }
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div:nth-child(4) { --flow-accent: #ee8b25; --flow-soft: #fff3e3; }
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div:nth-child(5) { --flow-accent: #20a774; --flow-soft: #e9f8f1; }
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div:nth-child(6) { --flow-accent: #e75b9b; --flow-soft: #ffedf6; }
.flow-card-header {
    display: flex;
    align-items: flex-start;
    gap: 7px;
    min-height: 76px;
    margin: 0 -7px 10px;
    padding: 12px 9px;
    border-radius: 12px 12px 0 0;
    color: #ffffff;
}
.flow-card-number {
    flex: 0 0 24px;
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: rgba(255,255,255,.22);
    font-size: 12px;
    font-weight: 700;
}
.flow-card-title { font-size: 14px; font-weight: 700; line-height: 1.45; padding-top: 2px; }
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton {
    margin-bottom: 6px;
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton button {
    width: 100%;
    min-height: 34px;
    height: auto !important;
    white-space: normal !important;
    padding: 7px 4px !important;
    border: 1px solid #e5eaf1 !important;
    border-radius: 7px !important;
    background: #f8fafc !important;
    color: #4b586b !important;
    font-family: inherit;
    font-size: 12px !important;
    line-height: 1.45 !important;
    transition: all .16s ease;
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton button:hover {
    background: var(--flow-soft) !important;
    border-color: var(--flow-accent) !important;
    color: var(--flow-accent) !important;
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton button[kind="primary"] {
    background: var(--flow-accent) !important;
    border-color: var(--flow-accent) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    box-shadow: 0 3px 8px rgba(24,45,75,.15);
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton button[kind="primary"]:hover {
    color: #ffffff !important;
    filter: brightness(.94);
}

@media only screen and (max-width: 900px) {
    [data-testid="stHorizontalBlock"]:has(> div .flow-card-header) { flex-wrap: wrap !important; }
    [data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div { flex: 1 1 28% !important; }
}

@media only screen and (max-width: 768px) {
    .plan-hero { padding: 24px 22px; }
    .plan-example-grid { grid-template-columns: 1fr; }
    .plan-example-wide { grid-column: auto; }
    .plan-card { padding: 16px; }
    .plan-section-title { font-size: 1.08rem; }
    .plan-section-subtitle { display: none; }
    .plan-section-number { flex-basis: 38px; width: 38px; height: 38px; font-size: 1.05rem; }
    .plan-steps { padding: 4px 16px; }
    .plan-step { gap: 12px; }
    .plan-step-results { padding: 4px 16px; }
    .plan-result-columns { grid-template-columns: 1fr; gap: 9px; }
    [data-testid="stSidebar"] { min-width: 200px !important; max-width: 280px !important; }
    .rec-card { padding: 10px 12px; }
    .stButton button { font-size: 0.95rem !important; padding: 0.5rem 0.8rem !important; }
}
</style>
"""

HOME_CSS = """
<style>
.stApp {
    background-image: linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.55)),
    url("https://images.unsplash.com/photo-1576091160550-2173dba999ef?w=1600&q=80");
    background-size: cover;
    background-position: center;
}
.block-container {
    padding-top: 8rem !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
}
.wrap-all { width: 100%; text-align: center; }
.main-title {
    font-size: 3.4rem;
    color: #ffffff !important;
    font-weight: 700;
    text-shadow: 3px 3px 10px rgba(0,0,0,0.7);
    margin: 0 0 20px 0;
    letter-spacing: 1px;
}
.html-btn {
    display: inline-block;
    font-size: 1.5rem;
    font-weight: 700;
    padding: 0.85rem 3rem;
    border-radius: 50px;
    background: #2563eb;
    color: #ffffff !important;
    text-decoration: none;
    border: none;
    cursor: pointer;
    margin-bottom: 26px;
    box-shadow: 0 4px 14px rgba(37,99,235,0.4);
    transition: all 0.2s ease;
    letter-spacing: 1px;
}
.html-btn:hover {
    background: #1d4ed8;
    transform: scale(1.03);
    color: #ffffff !important;
    text-decoration: none;
}
.desc-text {
    color: #ffffff !important;
    text-shadow: 2px 2px 6px rgba(0,0,0,0.6);
    font-size: 1.15rem;
    margin: 6px 0;
}
.copy-text {
    color: rgba(255,255,255,0.85) !important;
    text-shadow: 2px 2px 6px rgba(0,0,0,0.6);
    font-size: 0.95rem;
    margin: 8px 0;
}
@media only screen and (max-width: 768px) { .main-title { font-size: 2.1rem !important; } }
</style>
"""

# 如需统计分析代码，可按原程序方式注入统计脚本（此处默认关闭，保护使用者隐私）
# baidu_tongji_html = """<script>...</script>"""
# components.html(baidu_tongji_html, height=0)


# ============================
# 通用组件
# ============================
def go(page, method_id=None):
    st.session_state.page = page
    if method_id:
        st.session_state.selected_id = method_id
    st.rerun()


def render_sidebar():
    st.sidebar.title("🧭 功能导航")
    nav = [
        ("🏠 首页", "home"),
        ("🧭 智能方法选择", "wizard"),
    ]
    for label, page in nav:
        if st.sidebar.button(label, key=f"nav_page_{page}",
                             type="primary" if st.session_state.page == page else "secondary",
                             use_container_width=True):
            go(page)

    st.sidebar.divider()
    st.sidebar.subheader("方法分类导航")
    for cat in CATEGORY_ORDER:
        st.sidebar.markdown(f"**{cat}**")
        for m in [x for x in METHODS if x["category"] == cat]:
            if st.sidebar.button(
                m["name"], key=f"nav_method_{m['id']}",
                type="primary" if (st.session_state.page == "method"
                                   and st.session_state.selected_id == m["id"]) else "secondary",
                use_container_width=True,
            ):
                go("method", m["id"])


def render_footer():
    st.divider()
    year = datetime.now().year
    st.caption(
        f"© {year} 长沙市疾病预防控制中心 版权所有 · 开发人员：谢赐福 · "
        "公共卫生数据统计分析方法选择辅助工具 V1.0 · Python + Streamlit"
    )
    st.caption("⚠️ 本工具提供方法学参考，不替代统计专业人员判断与伦理审查要求。")


def render_badges(method):
    st.markdown(
        f'<span class="badge">{method["category"]}</span>'
        + "".join(f'<span class="tag-chip">{t}</span>' for t in method["tags"][:8]),
        unsafe_allow_html=True,
    )


# ============================
# 首页
# ============================
def page_home():
    st.markdown(HOME_CSS, unsafe_allow_html=True)
    year = datetime.now().year
    st.markdown(
        f"""
        <div class="wrap-all">
            <h1 class="main-title">🧭 公共卫生数据统计分析方法选择辅助工具 V1.0</h1>
            <a class="html-btn" href="?goto=wizard">🚀 开始选择方法</a>
            <p class="desc-text">六步问答（研究设计 → 研究目的 → 抽样方式 → 结局类型 → 自变量个数 → 是否重复测量）定位合适方法 · 支持 SAS / R / Python 三语言分析代码 · 附完整分析示例</p>
            <p class="desc-text">覆盖描述分析、组间比较、相关回归、生存分析、诊断评价等 26 类常用方法</p>
            <p class="copy-text">© {year} 长沙市疾病预防控制中心 版权所有 · 开发人员：谢赐福</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()


# ============================
# 分析方案展示
# ============================
def _cn_number(num):
    """将章节序号转换为中文数字。"""
    numerals = "零一二三四五六七八九"
    if num < 10:
        return numerals[num]
    if num == 10:
        return "十"
    tens, ones = divmod(num, 10)
    return numerals[tens] + "十" + (numerals[ones] if ones else "")


def _plan_section_heading(number, title, subtitle="", tone="blue"):
    subtitle_html = f'<div class="plan-section-subtitle">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="plan-section-heading plan-tone-{tone}">
            <div class="plan-section-number">{_cn_number(number)}</div>
            <div class="plan-section-heading-text">
                <div class="plan-section-title">{html.escape(title)}</div>
                {subtitle_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_analysis_plan(plan):
    st.markdown(
        f"""
        <div class="plan-hero">
            <div class="plan-eyebrow">个性化统计分析方案</div>
            <div class="plan-hero-title">{html.escape(plan['title'])}</div>
            <div class="plan-hero-meta">
                <span>示例数据</span><i></i><span>分析思路</span><i></i>
                <span>方法规则</span><i></i><span>SAS / R / Python</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _plan_section_heading(1, "参考示例", "先明确研究问题、数据结构与变量角色", "blue")
    ex = plan["example"]
    st.markdown(
        f"""
        <div class="plan-card plan-example">
            <div class="plan-example-grid">
                <div class="plan-example-item plan-example-wide">
                    <div class="plan-field-label">研究背景</div>
                    <div class="plan-field-text">{html.escape(ex['background'])}</div>
                </div>
                <div class="plan-example-item">
                    <div class="plan-field-label">数据形式</div>
                    <div class="plan-field-text">{html.escape(ex['data'])}</div>
                </div>
                <div class="plan-example-item">
                    <div class="plan-field-label">变量与设计</div>
                    <div class="plan-field-text">{html.escape(ex['variables'])}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _plan_section_heading(2, "分析思路", "按分析顺序逐层推进，避免遗漏关键环节", "teal")
    st.markdown('<div class="plan-card plan-steps">', unsafe_allow_html=True)
    for i, (step_title, step_detail) in enumerate(plan["steps"], start=1):
        st.markdown(
            f"""
            <div class="plan-step">
                <div class="plan-step-index">{i}</div>
                <div class="plan-step-content">
                    <div class="plan-step-title">{html.escape(step_title)}</div>
                    <div class="plan-step-detail">{html.escape(step_detail)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    _plan_section_heading(3, "方法选择规则", "结合数据特征与前提假设确定最终方法", "violet")
    st.markdown('<div class="plan-card plan-rules">', unsafe_allow_html=True)
    for rule in plan["decision"]:
        st.markdown(f'<div class="plan-rule"><span class="plan-rule-dot"></span><span>{html.escape(rule)}</span></div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    _plan_section_heading(4, "程序代码", "代码按“描述 → 前提检查 → 方法选择 → 结果报告”组织，变量名可按实际数据替换", "amber")
    st.markdown('<div class="plan-code-shell">', unsafe_allow_html=True)
    tab_sas, tab_r, tab_py = st.tabs(["SAS", "R", "Python"])
    with tab_sas:
        st.code(plan["codes"]["SAS"], language="sas")
    with tab_r:
        st.code(plan["codes"]["R"], language="r")
    with tab_py:
        st.code(plan["codes"]["Python"], language="python")
    st.markdown("</div>", unsafe_allow_html=True)

    _plan_section_heading(5, "结果解释与报告建议", "统计结论需同时考虑专业意义与不确定性", "rose")
    st.markdown(
        f'<div class="plan-card plan-report"><div class="plan-report-label">总体报告建议</div><div class="plan-report-text">{html.escape(plan["report"])}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="plan-result-note">以下为与参考示例对应的模拟演示数据，用于说明各步骤应如何呈现；实际研究请以真实数据运行结果为准。</div>', unsafe_allow_html=True)
    st.markdown('<div class="plan-card plan-step-results">', unsafe_allow_html=True)
    for i, ((step_title, _), (demo, result)) in enumerate(zip(plan["steps"], plan["step_results"]), start=1):
        st.markdown(
            f"""
            <div class="plan-result-item">
                <div class="plan-result-step"><span>{i}</span>{html.escape(step_title)}</div>
                <div class="plan-result-columns">
                    <div><div class="plan-result-label">具体实例</div><div class="plan-result-text">{html.escape(demo)}</div></div>
                    <div><div class="plan-result-label">结果数据</div><div class="plan-result-text">{html.escape(result)}</div></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="plan-related-title">本方案涉及的方法详情</div>', unsafe_allow_html=True)
    related = [METHOD_BY_ID[mid] for mid in plan["methods"] if mid in METHOD_BY_ID]
    if related:
        for row_start in range(0, len(related), 3):
            cols = st.columns(min(3, len(related) - row_start))
            for col, method in zip(cols, related[row_start:row_start + 3]):
                if col.button(f"查看《{method['name']}》", key=f"plan_detail_{method['id']}", use_container_width=True):
                    go("method", method["id"])
    else:
        st.info("当前方案以描述性分析为主，请结合研究目的查看相应的描述统计方法。")


# ============================
# 向导页
# ============================
def render_horizontal_selector(answers):
    """使用原生按钮同排展示六个步骤，点击即时生效并以主题色标记已选项。"""
    themes = {
        "study_design": ("#2477df", "#eaf2ff"),
        "purpose": ("#8055d9", "#f2edff"),
        "sampling": ("#13a8ae", "#e7f8f8"),
        "outcome": ("#ee8b25", "#fff3e3"),
        "independent_count": ("#20a774", "#e9f8f1"),
        "repeated_measures": ("#e75b9b", "#ffedf6"),
    }
    columns = st.columns(6, gap="small")
    for index, (dim, options) in enumerate(WIZARD_OPTIONS.items()):
        col = columns[index]
        accent, soft = themes[dim]
        selected = answers.get(dim, UNCERTAIN)
        col.markdown(
            f'<div class="flow-card-header" style="background:{accent}">'
            f'<span class="flow-card-number">{index + 1}</span>'
            f'<span class="flow-card-title">{html.escape(DIM_LABEL[dim])}</span></div>',
            unsafe_allow_html=True,
        )
        for option_index, option in enumerate(options):
            if col.button(
                option,
                key=f"flow_option_{dim}_{option_index}",
                type="primary" if option == selected else "secondary",
                use_container_width=True,
            ):
                answers[dim] = option
                st.session_state.wiz_done = False
                # 清除旧 URL 选择，避免刷新时覆盖当前状态
                for param_dim in WIZARD_OPTIONS:
                    if f"sel_{param_dim}" in st.query_params:
                        del st.query_params[f"sel_{param_dim}"]
                st.rerun()


def page_wizard():
    st.title("🧭 公共卫生数据统计分析方法选择向导")
    st.caption("六个步骤同排展示，点击选项即可选择；已选选项会自动加深为对应步骤的主题色。")
    steps = list(WIZARD_OPTIONS.keys())
    answers = st.session_state.wiz_answers

    # 选择卡片始终保留，生成方案后仅在下方追加结果，不改变选择区样式。
    render_horizontal_selector(answers)
    selected_count = sum(answers.get(dim, UNCERTAIN) != UNCERTAIN for dim in steps)
    st.caption(f"已选择 {selected_count} / 6 个条件；未选择的维度将按通用条件处理。")
    c1, c2 = st.columns([1, 2])
    if c1.button("↺ 清空选择", use_container_width=True):
        st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIONS}
        st.session_state.wiz_done = False
        st.query_params.clear()
        st.rerun()
    if c2.button("✅ 生成分析方案", type="primary", use_container_width=True):
        st.session_state.wiz_done = True
        st.rerun()

    if st.session_state.wiz_done:
        st.success("✅ 已生成针对当前资料类型的分析方案")
        for warning in selection_warnings(answers):
            st.markdown(f'<div class="note-box">{warning}</div>', unsafe_allow_html=True)

        design_note = DESIGN_NOTES.get(answers.get("study_design"))
        if design_note:
            st.markdown(f'<div class="tip-box">{design_note}</div>', unsafe_allow_html=True)

        plan = build_analysis_plan(answers)
        render_analysis_plan(plan)

        if st.button("🔄 重新选择"):
            st.session_state.wiz_done = False
            st.session_state.wiz_step = 1
            st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIONS}
            st.query_params.clear()
            st.rerun()
    else:
        with st.expander("📋 当前已填条件"):
            for dim in steps:
                st.write(f"- **{DIM_LABEL[dim]}**：{answers[dim]}")

    render_footer()


# ============================
# 方法解析
# ============================
def page_library():
    st.title("📚 方法解析")
    st.caption(f"共收录 {len(METHODS)} 种公共卫生研究常用方法；筛选条件与“智能方法选择”的六步问题一致。")

    keyword = st.text_input("🔎 关键词检索（方法名 / 适用条件 / 标签）", placeholder="例如：配对、生存、logistic、偏态")
    filter_values = {}
    for row_start in range(0, len(WIZARD_OPTIONS), 3):
        cols = st.columns(3)
        for offset, dim in enumerate(list(WIZARD_OPTIONS)[row_start:row_start + 3]):
            filter_values[dim] = cols[offset].multiselect(
                f"{DIM_LABEL[dim]}筛选", options=WIZARD_OPTIONS[dim]
            )
    category_filter = st.multiselect("方法类别筛选", options=CATEGORY_ORDER)

    def matched(m):
        for field, selected in filter_values.items():
            if selected and not set(selected) & set(m.get(field, [])):
                return False
        if category_filter and m["category"] not in category_filter:
            return False
        if keyword.strip():
            kw = keyword.strip().lower()
            haystack = " ".join([
                m["name"], m["category"], m["scenario"], m["criteria"],
                " ".join(m["tags"]), " ".join(m["assumptions"]),
                *[" ".join(m.get(field, [])) for field in WIZARD_OPTIONS],
            ]).lower()
            if kw not in haystack:
                return False
        return True

    filtered = [m for m in METHODS if matched(m)]
    st.markdown(f"**筛选结果：{len(filtered)} 种方法**")
    st.markdown("---")
    if not filtered:
        st.info("没有符合条件的方法，请更换关键词或清空筛选。")
    for m in filtered:
        c1, c2 = st.columns([5, 1])
        with c1:
            st.markdown(f"##### {m['name']}")
            st.caption(m["scenario"][:110] + ("…" if len(m["scenario"]) > 110 else ""))
        with c2:
            if st.button("查看详情", key=f"lib_{m['id']}", use_container_width=True):
                go("method", m["id"])
        st.divider()

    st.markdown(
        '<div class="note-box">如果仍不确定，建议使用「智能方法选择」向导，'
        '或携带研究方案咨询统计专业人员。</div>', unsafe_allow_html=True,
    )
    render_footer()


# ============================
# 方法详情
# ============================
def page_method():
    method = METHOD_BY_ID.get(st.session_state.selected_id, METHODS[0])
    st.markdown(f"### 📖 方法详情 / {method['category']}")
    st.title(method["name"])
    render_badges(method)

    tab_overview, tab_sas, tab_r, tab_py, tab_checks, tab_example = st.tabs(
        ["📌 方法要点", "💻 SAS 代码", "💻 R 代码", "💻 Python 代码", "🔎 前提假设检验", "📝 分析示例"]
    )

    with tab_overview:
        st.markdown('<div class="section-title">适用场景</div>', unsafe_allow_html=True)
        st.write(method["scenario"])

        st.markdown('<div class="section-title">选择依据</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="tip-box">{method["criteria"]}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-title">前提条件与假设</div>', unsafe_allow_html=True)
        for a in method["assumptions"]:
            st.markdown(f"- {a}")
        st.markdown(
            '<div class="note-box">提示：前提假设不能仅凭一个 P 值机械判定。'
            '独立性、随机抽样、随机删失、金标准可靠性等需结合研究设计判断；'
            'Shapiro-Wilk 检验在样本量过大或过小时效能有限，应同时查看 Q-Q 图、直方图、偏度与峰度。'
            '可执行的 SAS / R / Python 前提检验代码已追加到各分析程序末尾，并在“前提假设检验”页单独列出。</div>',
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-title">核心统计量</div>', unsafe_allow_html=True)
        st.write(method["statistic"])

        st.markdown('<div class="section-title">常见误区</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="note-box">{method["pitfalls"]}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-title">参考文献</div>', unsafe_allow_html=True)
        st.caption(method["ref"])

    code_note = {
        "SAS": "说明：变量名需替换为实际数据；`df` 表示分析数据集。SAS 过程步中分类变量通常用 CLASS 语句声明。",
        "R": "说明：需先读入数据（如 `df <- read.csv(\"data.csv\")`）；部分方法需安装 car / lme4 / survival / pROC 等包。",
        "Python": "说明：需安装 pandas、scipy、statsmodels；生存分析需 lifelines，ROC 需 scikit-learn。示例默认 df 为 DataFrame。",
    }
    for tab, lang, label in [
        (tab_sas, "SAS", "sas"),
        (tab_r, "R", "r"),
        (tab_py, "Python", "python"),
    ]:
        with tab:
            st.markdown(f"#### {lang} 分析代码")
            st.caption(code_note[lang])
            st.code(method["codes"][lang], language=label, line_numbers=True)
            st.markdown(
                '<div class="tip-box">代码为方法学模板，实际使用时请按研究设计替换变量名、'
                '参照组与模型设定，并检查前提假设。</div>',
                unsafe_allow_html=True,
            )

    with tab_checks:
        st.markdown("#### 可验证前提假设的三语言程序")
        st.caption("以下代码同样已追加到 SAS / R / Python 分析程序末尾；需先运行前面的模型代码。")
        st.markdown(
            '<div class="tip-box">均数比较：t 检验与方差分析程序包含正态性检验；'
            '两独立样本 t 检验及单因素方差分析（≥2组比较）另包含方差齐性检验。'
            '配对 t 检验检验“差值”的正态性；方差分析检验“残差”的正态性。'
            '对于独立性、随机删失等无法由数据直接验证的假设，请结合研究设计与专业判断。</div>',
            unsafe_allow_html=True,
        )
        check_sas, check_r, check_py = st.tabs(["SAS 前提检验", "R 前提检验", "Python 前提检验"])
        checks = ASSUMPTION_CHECKS.get(method["id"], {})
        for tab, lang, label in [
            (check_sas, "SAS", "sas"), (check_r, "R", "r"), (check_py, "Python", "python"),
        ]:
            with tab:
                st.code(checks.get(lang, "# 暂无"), language=label, line_numbers=True)

    with tab_example:
        ex = method["example"]
        st.markdown('<div class="section-title">研究背景</div>', unsafe_allow_html=True)
        st.write(ex["background"])
        st.markdown('<div class="section-title">数据说明</div>', unsafe_allow_html=True)
        st.write(ex["data"])
        st.markdown('<div class="section-title">分析步骤</div>', unsafe_allow_html=True)
        st.write(ex["steps"])
        st.markdown('<div class="section-title">结果解读</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="tip-box">{ex["interpret"]}</div>', unsafe_allow_html=True)

    st.markdown("---")
    c1, c2 = st.columns([1, 4])
    if c1.button("⬅ 返回方法解析"):
        go("analysis")
    if c2.button("🧭 用向导重新选择方法"):
        go("wizard")
    render_footer()


# ============================
# 常见辨析
# ============================
# ============================
# 页面路由
# ============================
st.markdown(APP_CSS, unsafe_allow_html=True)

if st.session_state.page == "home":
    page_home()
else:
    render_sidebar()
    if st.session_state.page == "wizard":
        page_wizard()
    elif st.session_state.page == "method":
        page_method()
    else:
        page_home()
