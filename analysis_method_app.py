# -*- coding: utf-8 -*-
"""
公共卫生数据统计分析方法选择助手 V1.0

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
import json
import os
import re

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
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '干预性研究'],
        "purpose": [],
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
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '干预性研究'],
        "purpose": [],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['队列研究', '干预性研究'],
        "purpose": ['比较差异-配对两组', '比较差异-独立两组或多组', '分析关联'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量'],
        "independent_count": ['1个'],
        "repeated_measures": ['是'],
        "scenario": "同一研究对象在多个时间点反复测量同一指标（如随访 0、3、6 个月的收缩压），分析时间效应及组间差异。",
        "criteria": "结局连续、同一对象多次观测（数据相关）时选用。传统重复测量方差分析可包含多个组间自变量，但通常要求各时间点完整、组内因素为分类变量并满足球形性；不满足时用 Greenhouse-Geisser 校正。连续协变量、不等时间间隔、缺失或多个复杂自变量更适合线性混合效应模型。",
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
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '干预性研究'],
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
        "study_design": ['队列研究', '干预性研究'],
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
library(irr); kappa2(tab)   # Kappa 一致性系数及95%CI
""",
            "Python": r"""import pandas as pd
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.inter_rater import cohens_kappa

tab = pd.crosstab(df['methodA'], df['methodB'])
print(tab)
res = mcnemar(tab.values, exact=False, correction=True)
print(f'chi2={res.statistic:.4f}, P={res.pvalue:.4g}')
print('Kappa 及95%CI:', cohens_kappa(tab.values))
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
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '干预性研究'],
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
        "study_design": ['横断面研究（现况调查）', '队列研究', '干预性研究'],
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
            "background": "一项干预性研究比较新药与对照药对某病的疗效，疗效分为无效、好转、显效三级，欲评价新药疗效并校正年龄与性别。",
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
        "study_design": ['队列研究', '干预性研究'],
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
        "study_design": ['队列研究', '干预性研究'],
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
        "study_design": ['队列研究', '干预性研究'],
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
cph.fit(df[['time', 'status', 'age', 'stage', 'treatment']],
        duration_col='time', event_col='status')
cph.print_summary()
cph.check_assumptions(df[['time', 'status', 'age', 'stage', 'treatment']])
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
        "study_design": ['队列研究', '干预性研究'],
        "purpose": ['分析关联', '比较差异-配对两组', '比较差异-独立两组或多组', '预测建模'],
        "sampling": ['简单随机抽样', '分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '二分类'],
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
        "study_design": ['队列研究', '干预性研究'],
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
        "study_design": ['干预性研究'],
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
    },
    {
        "id": "bowker",
        "category": "分类资料与率的比较",
        "name": "Bowker 对称性检验（配对多分类）",
        "tags": ["配对", "无序多分类", "对称性", "Bowker", "McNemar推广"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '干预性研究'],
        "purpose": ['比较差异-配对两组'],
        "sampling": ['简单随机抽样', '分层抽样'],
        "outcome": ['无序多分类'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "同一对象前后或两种检测方法得到无序多分类结果（如疗效类别、职业类别），比较两时点/两方法的类别分布是否对称。二分类特例即 McNemar 检验。",
        "criteria": "配对设计的无序多分类资料，构建方阵列联表并检验边际对称性。类别数≥3 时用 Bowker 检验；仅两类别时退化为 McNemar 检验。",
        "assumptions": [
            "同一对象有两个配对分类结果",
            "列联表为方阵（两时点类别集合相同）",
            "各对子相互独立"
        ],
        "statistic": "检验 H0：p_ij = p_ji（对角线外对称）。统计量近似 χ²，df=k(k-1)/2；两类别时等价于 McNemar 的不一致对子检验。",
        "pitfalls": "Bowker 检验的是分布对称性而非一致性；对称性成立不代表一致性好，评价一致性应另算 Kappa。类别较多时部分格频数过小，需合并类别或精确/模拟法。",
        "ref": "Bowker AH. A test for symmetry in contingency tables[J]. J Am Stat Assoc, 1948, 43(244):572-578.",
        "codes": {
            "SAS": r"""proc freq data=df; tables before*after / agree nocol nopercent; run;
/* agree 输出的 Bowker 检验即对称性检验；二分类看 McNemar */
""",
            "R": r"""tab <- table(df$before_cat, df$after_cat)
DescTools::BowkerTest(tab)   # 无序多分类对称性
library(irr); kappa2(tab, weight='unweighted')  # Kappa 一致性系数及95%CI
# 二分类时：mcnemar.test(tab)
""",
            "Python": r"""import pandas as pd
from statsmodels.stats.contingency_tables import SquareTable
from statsmodels.stats.inter_rater import cohens_kappa
tab = pd.crosstab(df['before_cat'], df['after_cat'])
print('Bowker:', SquareTable(tab.values).symmetry())
print('Kappa 及95%CI:', cohens_kappa(tab.values))
"""
        },
        "example": {
            "background": "同一批患者治疗前后按四种疗效类别评价，欲判断前后类别分布是否发生变化（对称）。",
            "data": "df 含 before_cat、after_cat（均为 A/B/C/D 四类）。",
            "steps": "① 构建 4×4 配对列联表；② 做 Bowker 对称性检验；③ 报告转变比例与 P 值。",
            "interpret": "Bowker χ²=8.32，df=6，P=0.216，尚不能认为前后类别分布不对称；但 Kappa=0.41，一致性一般，需结合专业意义解释。"
        }
    },
    {
        "id": "multinomial_logistic",
        "category": "相关与回归",
        "name": "多项 Logistic 回归（无序多分类）",
        "tags": ["回归", "多分类", "无序", "多项logistic", "相对风险比"],
        "study_design": ['横断面研究（现况调查）', '病例对照研究', '队列研究', '干预性研究'],
        "purpose": ['分析关联', '预测建模'],
        "sampling": ['简单随机抽样', '分层抽样', '多阶段抽样/复杂抽样'],
        "outcome": ['无序多分类'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "结局为无序多分类（如职业类别、血型、肿瘤病理类型、多项选择结果）时，分析影响因素或构建预测模型。",
        "criteria": "结局为无序多分类且各类别互斥。以某一类别为参照，拟合广义 logit；不满足比例优势假设时用它替代有序 Logistic。",
        "assumptions": [
            "结局为无序多分类，各类别互斥且穷尽",
            "观测独立，无严重共线性",
            "各参照类别下事件数足够，避免稀疏类别",
            "满足无关方案的独立性（IIA）假定"
        ],
        "statistic": "对每个非参照类别 j：log[P(Y=j)/P(Y=ref)] = αⱼ + Σβᵢⱼxᵢ，exp(βᵢⱼ) 为相对风险比（相对于参照类别）。",
        "pitfalls": "无序多分类不能用有序 Logistic 的比例优势假设；须明确参照类别并据此解释相对风险比；预测场景需在独立验证集上评价多分类 log-loss 与混淆矩阵，报告训练集 P 值不能代表泛化性能。",
        "ref": "Agresti A. Categorical Data Analysis[M]. 3rd ed. Wiley, 2013.",
        "codes": {
            "SAS": r"""proc logistic data=df;
   class category(ref='A') treatment / param=ref;
   model category = age treatment / link=glogit;
   oddsratio;
run;
""",
            "R": r"""library(nnet)
fit <- multinom(category ~ age + treatment, data=df)
summary(fit)
exp(coef(fit))   # 相对风险比
""",
            "Python": r"""import statsmodels.formula.api as smf
fit = smf.mnlogit('category ~ age + C(treatment)', data=df).fit(disp=0)
print(fit.summary())
print('RR ='); print(fit.params.apply(__import__('numpy').exp))
"""
        },
        "example": {
            "background": "调查年龄、性别与职业类别（工人/农民/职员/其他）的关联，职业无天然顺序。",
            "data": "df 含 category（四类无序）、age、sex。",
            "steps": "① 指定'其他'为参照类别；② 拟合多项 Logistic 回归；③ 计算各类别相对风险比及 95%CI。",
            "interpret": "以'其他'为参照，年龄每增加 10 岁成为'职员'的相对风险比 RR=1.45（95%CI 1.18~1.78）；性别对各职业类别的影响无统计学意义（P>0.05）。"
        }
    },
    {
        "id": "survey_analysis",
        "category": "诊断评价与专题方法",
        "name": "复杂抽样加权分析（分层/整群/多阶段）",
        "tags": ["抽样权重", "分层抽样", "整群随机", "多阶段抽样", "设计效应", "svydesign", "Taylor线性化"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '病例对照研究', '干预性研究'],
        "purpose": ['比较差异-单组', '比较差异-配对两组', '比较差异-独立两组或多组', '分析关联', '预测建模', '生存分析', '诊断评价'],
        "sampling": ['分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '二分类', '无序多分类', '有序多分类', '生存时间'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否', '是'],
        "scenario": "分层、整群或多阶段复杂抽样资料：需利用层（stratum）、初级抽样单元（psu/cluster）和抽样权重（weight）进行设计一致的估计与推断，不能直接套用简单随机抽样的标准误。",
        "criteria": "只要抽样方式不是简单随机抽样，就应使用与抽样设计一致的方法：分层抽样用 STRATA+权重；整群随机用随机截距/GEE 处理群内相关；多阶段复杂抽样同时用 STRATA、CLUSTER 和 WEIGHT。",
        "assumptions": [
            "层、群（PSU）与抽样权重变量在数据中完整且可识别",
            "权重经无应答与post-stratification校准，极端权重已处理",
            "PSU 数足够多（通常≥30）以保证 Taylor 线性化/重复抽样的方差估计稳定",
            "整群随机需正确设定随机效应结构，估计群内相关 ICC"
        ],
        "statistic": "用抽样权重得到对总体有代表性的点估计；方差用 Taylor 线性化、重复抽样或随机数模估计，并用设计效应 DEFF=加权方差/简单随机方差 衡量设计损失；整群资料可由空模型方差分量计算 ICC。",
        "pitfalls": "忽略抽样设计与权重会低估标准误、给出过窄的可信区间；把权重当频率权重用于普通 ANOVA 会得出错误 P 值；PSU 数过少时复杂抽样方差估计不可靠；整群随机不应把个体当独立样本。",
        "ref": "Lohr SL. Sampling: Design and Analysis[M]. 2nd ed. Boston: Cengage Learning, 2010.",
        "codes": {
            "SAS": r"""/* 分层+整群+权重的复杂抽样：用 SURVEY 过程族 */
proc surveymeans data=df mean std clm;
   strata stratum; cluster psu; weight weight; var Y;
run;
proc surveyreg data=df;
   strata stratum; cluster psu; weight weight; model Y = X1 X2;
run;
/* 二分类结局用 proc surveylogistic；生存结局用 proc surveyphreg */
""",
            "R": r"""library(survey)
des <- svydesign(~psu, strata=~stratum, weights=~weight, data=df, nest=TRUE)
svymean(~Y, des); confint(svymean(~Y, des))
fit <- svyglm(Y ~ X1 + X2, design=des)
summary(fit)
""",
            "Python": r"""import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
# 设计效应：加权方差 / 简单随机方差
w = df['weight']
def wmean(x, w): return np.average(x, weights=w)
def wvar(x, w):
    m = wmean(x, w); return np.sum(w*(x-m)**2)/np.sum(w)
deff = wvar(df['Y'], w) / df['Y'].var(ddof=1)
print('设计效应 DEFF:', deff)
# 权重调整的均值模型（自助法或聚类稳健标准误）
X = sm.add_constant(df[['X1', 'X2']]).astype(float)
fit = sm.WLS(df['Y'].astype(float), X, weights=w).fit(cov_type='HC3')
print(fit.summary())
"""
        },
        "example": {
            "background": "某全国性横断面调查采用分层多阶段抽样：先按城乡分层，再抽社区（PSU），最后在社区内随机抽居民，调查高血压患病率并分析其影响因素。",
            "data": "df 含 stratum（层）、psu（初级抽样单元）、weight（抽样权重）、Y（是否患病）、X1（年龄）、X2（性别）。",
            "steps": "① 用 svydesign 设定层、PSU 与权重；② 计算加权患病率与设计效应；③ 用 svyglm 做设计一致的回归；④ 报告加权估计及95%CI。",
            "interpret": "加权患病率为 27.4%（95%CI 25.1%~29.8%），设计效应 DEFF=1.86；未加权率为 24.0%，因抽样权重校正后更接近总体真实水平。"
        }
    },
    {
        "id": "conditional_logistic",
        "category": "相关与回归",
        "name": "条件 Logistic 回归（配对病例对照）",
        "tags": ["条件logistic", "配对病例对照", "匹配", "OR", "多因素"],
        "study_design": ['病例对照研究'],
        "purpose": ['比较差异-配对两组', '分析关联'],
        "sampling": ['简单随机抽样'],
        "outcome": ['二分类'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否'],
        "scenario": "配对（匹配）病例对照研究：每个病例按年龄、性别等匹配若干对照，需在控制匹配因素的前提下估计暴露的独立效应。",
        "criteria": "配对病例对照 + 二分类结局：单因素用 McNemar 检验，多因素用条件 Logistic 回归（以匹配组 pair 为分层变量）；普通 Logistic 会浪费匹配信息并给出偏倚估计。",
        "assumptions": [
            "每个匹配组内病例与对照的匹配因素一致",
            "暴露效应在各匹配组内同质（无交互）",
            "连续自变量与 logit(P) 呈线性关系",
            "匹配组数足够（通常≥50 组）"
        ],
        "statistic": "条件似然：在每个匹配组内比较病例与对照的暴露差异，OR=exp(β)，表示匹配因素固定时暴露的独立效应。",
        "pitfalls": "不能把配对病例对照当作独立样本做普通卡方或普通 Logistic；匹配因素无需作为协变量再次纳入；McNemar 仅适合单因素，多因素必须用条件 Logistic；计算 OR 用条件似然而非普通似然。",
        "ref": "Breslow NE, Day NE. Statistical Methods in Cancer Research Vol.1[M]. Lyon: IARC, 1980.",
        "codes": {
            "SAS": r"""proc logistic data=df descending;
   strata pair;
   model Y(event='1') = X1 X2 / rsquare;
   output out=pred p=prob;
run;
/* pair 为匹配组编号；单因素配对比较用：proc freq; tables exposure*case / agree; */""",
            "R": r"""library(survival)
fit <- clogit(Y ~ X1 + X2 + strata(pair), data=df)
summary(fit)
exp(cbind(OR=coef(fit), confint(fit)))   # OR 及 95%CI
# 单因素配对：mcnemar.test()""",
            "Python": r"""from statsmodels.discrete.conditional_models import ConditionalLogit
import numpy as np
# df 按 pair 分组，Y 为组内是否发病（病例=1）
fit = ConditionalLogit(endog=df['Y'].astype(int), exog=df[['X1','X2']].astype(float),
                       groups=df['pair']).fit()
print(fit.summary())
print('OR ='); print(np.exp(fit.params))
print('95%CI ='); print(np.exp(fit.conf_int()))"""
        },
        "example": {
            "background": "某配对病例对照研究探讨肺癌危险因素，每个病例按年龄、性别匹配 1 名对照，分析吸烟、职业暴露等变量。",
            "data": "df 含 pair（匹配组编号）、Y（组内是否病例，病例=1）、X1（吸烟）、X2（职业暴露）。",
            "steps": "① 单因素用 McNemar 检验比较配对暴露率；② 多因素用条件 Logistic 回归，以 pair 分层；③ 计算 OR 及 95%CI。",
            "interpret": "校正匹配因素后，吸烟者发病优势是不吸烟者的 2.85 倍（95%CI 1.72~4.72），职业暴露 OR=1.94（95%CI 1.21~3.11）。"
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
# ------------------------------------------------------------
# 两层问卷架构
# 第 1 层（决定方法）：结局类型 / 分析目的 / 组间结构 / 协变量数
# 第 2 层（修正解释）：研究设计 / 抽样方式
# 说明：底层分派仍使用旧键（outcome/purpose/independent_count/repeated_measures/
#       study_design/sampling）。本表定义 UI 展示顺序与选项；_ui_to_legacy()
#       负责把新问法的选项转成旧键取值，从而复用已验证的方案生成逻辑。
# ------------------------------------------------------------
WIZARD_LAYERS = {
    "method": ["outcome", "purpose", "group_structure", "covariates"],
    "context": ["study_design", "sampling"],
}

# UI 层的 6 个问题及其选项（group_structure / covariates 为新增合成维度）
WIZARD_OPTIONS_UI = {
    "outcome": ["定量", "二分类", "无序多分类", "有序多分类", "生存时间"],
    "purpose": ["比较差异", "分析关联", "预测建模", "诊断评价"],
    "group_structure": ["单组", "配对设计", "独立两组", "独立多组", "重复测量"],
    "covariates": ["单因素", "多因素调整"],
    "study_design": ["横断面研究（现况调查）", "病例对照研究", "队列研究", "干预性研究"],
    "sampling": ["简单随机抽样", "分层抽样", "整群随机", "多阶段抽样/复杂抽样"],
}

# UI 选项文案 -> 旧 purpose 值（比较差异需结合 group_structure，见映射函数）
_PURPOSE_UI_TO_LEGACY = {
    "分析关联": "分析关联",
    "预测建模": "预测建模",
    "诊断评价": "诊断评价",
    # 生存分析由 outcome=生存时间 自动触发，不再作为独立目的选项
}

# 兼容旧代码：WIZARD_OPTIONS 仍指向旧键集合（方法库筛选、会话迁移等使用）
WIZARD_OPTIONS = {
    "study_design": [
        "横断面研究（现况调查）", "病例对照研究", "队列研究", "干预性研究",
    ],
    "purpose": [
        "比较差异-单组", "比较差异-配对两组", "比较差异-独立两组或多组",
        "分析关联", "预测建模", "生存分析", "诊断评价",
    ],
    "sampling": ["简单随机抽样", "分层抽样", "整群随机", "多阶段抽样/复杂抽样"],
    "outcome": ["定量", "二分类", "无序多分类", "有序多分类", "生存时间"],
    "independent_count": ["1个", "2个及以上"],
    "repeated_measures": ["是", "否"],
}

# 向导问题中「其他/暂不确定」的选项文案
UNCERTAIN = "暂不确定 / 通用"


def _ui_to_legacy(ui):
    """把新两层问卷的 6 个选项映射为底层方案生成使用的旧 6 键。

    ui 键：outcome / purpose / group_structure / covariates / study_design / sampling
    旧键：outcome / purpose / independent_count / repeated_measures / study_design / sampling
    """
    a = dict(ui)

    # 结局类型、研究设计、抽样方式直接透传
    legacy = {
        "outcome": ui.get("outcome", UNCERTAIN),
        "study_design": ui.get("study_design", UNCERTAIN),
        "sampling": ui.get("sampling", UNCERTAIN),
    }

    # 协变量数 -> 自变量个数
    cov = ui.get("covariates", UNCERTAIN)
    legacy["independent_count"] = "2个及以上" if cov == "多因素调整" else "1个"

    p_ui = ui.get("purpose", UNCERTAIN)
    structure = ui.get("group_structure", UNCERTAIN)
    outcome = legacy["outcome"]

    # 比较差异：由 group_structure 决定具体子类型与是否重复测量
    if p_ui == "比较差异":
        if structure == "单组":
            legacy["purpose"] = "比较差异-单组"
            legacy["repeated_measures"] = "否"
        elif structure == "配对设计":
            legacy["purpose"] = "比较差异-配对两组"
            legacy["repeated_measures"] = "否"
        elif structure == "独立多组":
            legacy["purpose"] = "比较差异-独立两组或多组"
            legacy["repeated_measures"] = "否"
            legacy["_two_groups"] = False
        elif structure == "重复测量":
            legacy["purpose"] = "比较差异-独立两组或多组"
            legacy["repeated_measures"] = "是"
        else:  # 独立两组 或 未选结构 -> 默认独立两组
            legacy["purpose"] = "比较差异-独立两组或多组"
            legacy["repeated_measures"] = "否"
            legacy["_two_groups"] = True
    else:
        legacy["purpose"] = _PURPOSE_UI_TO_LEGACY.get(p_ui, UNCERTAIN)
        # 重复测量可作为非比较目的的附加结构（关联/预测/描述）
        legacy["repeated_measures"] = "是" if structure == "重复测量" else "否"

    # 生存分析：结局为生存时间且目的为比较/关联时，显式触发生存方案
    if outcome == "生存时间":
        if p_ui == "诊断评价":
            legacy["purpose"] = "诊断评价"
        elif p_ui == "预测建模":
            legacy["purpose"] = "预测建模"
        else:
            legacy["purpose"] = "生存分析"

    return legacy

# 各维度权重（总分越高匹配度越好）
SCORE_WEIGHTS = {
    "study_design": 3, "purpose": 3, "sampling": 2, "outcome": 3,
    "independent_count": 2, "repeated_measures": 2,
}

# 不同研究设计的解读提示（分析方案结果页展示）
DESIGN_NOTES = {
    "横断面研究（现况调查）": "横断面研究的暴露与结局同期测量，只能分析关联，不能推断因果；分类结局多因素优先 Poisson/负二项回归估计 RR（患病率比）。",
    "病例对照研究": "病例对照研究按结局抽样，不能直接计算发病率或 RR；分类结局只能用 Logistic 回归估计 OR，若个体匹配须用条件 Logistic（以 pair 分层）。",
    "队列研究": "队列研究有明确时间先后，可计算发病率、RR 与 HR；分类结局多因素优先 Poisson（稳健方差）或负二项回归估计 RR。",
    "干预性研究": "干预性研究（含个体或群体随机）可支持因果推断，主要分析遵循 ITT 原则；分类结局多因素优先 Poisson/负二项回归估计 RR；若以社区/群体为随机单位，还需估计 ICC 并用 GEE 或混合模型。",
}

# 研究设计对分类结局分析的影响：定量结局不受研究设计影响；分类结局的多因素模型与效应量由设计决定。
DESIGN_ANALYSIS_CONTEXT = {
    "横断面研究（现况调查）": {
        "label": "横断面现况调查",
        "forbid_survival": True,
        "bg": "本资料来自横断面现况调查：暴露与结局在同一时点测量，无时间先后证据，结论只能表述为关联，不能推断因果。",
        "effect": "RR",
        "multi_method": "poisson",
        "report": "横断面研究只能描述某一时点的患病率与关联，多因素优先 Poisson 稳健方差（过度离散用负二项）报告患病率比 RR，不表述为因果效应。",
    },
    "病例对照研究": {
        "label": "病例对照研究",
        "forbid_survival": True,
        "bg": "本资料来自病例对照研究：先按结局（病例/对照）抽样，再回顾性追溯暴露史，不能直接计算发病率或 RR。",
        "effect": "OR",
        "multi_method": "logistic",
        "report": "病例对照研究不能计算发病率或 RR，只能用 Logistic 回归报告 OR；若为匹配设计须用条件 Logistic（以 pair 分层），不能当作独立样本。",
    },
    "队列研究": {
        "label": "队列研究",
        "forbid_survival": False,
        "bg": "本资料来自队列研究：先按暴露分组再前瞻性随访观察结局，有时间先后，可计算发病率与 RR。",
        "effect": "RR",
        "multi_method": "poisson",
        "report": "队列研究可计算发病率与 RR；分类结局多因素优先 Poisson 稳健方差（过度离散用负二项）直接估计 RR，避免常见结局时 OR 高估 RR。",
    },
    "干预性研究": {
        "label": "干预性研究",
        "forbid_survival": False,
        "bg": "本资料来自干预性研究：随机分组使组间基线可比，可支持因果推断；主要分析遵循 ITT（意向性治疗）原则。",
        "effect": "RR",
        "multi_method": "poisson",
        "report": "干预性研究按 ITT 原则纳入全部随机对象，分类结局多因素优先 Poisson 稳健方差（过度离散用负二项）报告 RR，并可补充绝对效应与 NNT；若为群体随机，需额外估计 ICC 并用 GEE/混合模型。",
    },
}

# ============================
# 页面配置（必须是第一条 Streamlit 命令）
# ============================
st.set_page_config(
    page_title="公共卫生数据统计分析方法选择助手 V1.0",
    page_icon="📊",
    layout="wide",
)

# ============================
# 百度统计（已内置站点 ID）
# 默认使用下方内置 ID，部署后即可直接统计，无需额外配置。
# 如需改用其他站点，可在 Streamlit Community Cloud 的 App secrets 中覆盖：
# [analytics]
# baidu_hm_id = "百度统计代码 hm.js? 后面的 32 位 ID"
# ============================
BAIDU_HM_ID_DEFAULT = "4bc25fac0ed6b5b6f55e1c196dd7c226"


def _get_baidu_hm_id():
    """读取百度统计站点 ID：优先 secrets / 环境变量，否则用内置 ID。"""
    try:
        secret_id = st.secrets.get("analytics", {}).get("baidu_hm_id", "")
    except Exception:
        secret_id = ""
    return str(secret_id or os.getenv("BAIDU_HM_ID", "") or BAIDU_HM_ID_DEFAULT).strip()


def _inject_baidu_analytics(page_view):
    """注入百度统计脚本，并上报当前虚拟页面浏览。"""
    hm_id = _get_baidu_hm_id()
    if not hm_id:
        return
    script = """
<script>
(function () {
  window._hmt = window._hmt || [];
  if (!window.__publicHealthBaiduReady) {
    window.__publicHealthBaiduReady = true;
    window._hmt.push(['_setAutoPageview', false]);
    window._hmt.push(['_setAccount', __HM_ID__]);
    window.__baiduTrackEvent = function (category, action, label) {
      window._hmt.push(['_trackEvent', category, action, label]);
    };
    var hm = document.createElement('script');
    hm.async = true;
    hm.src = 'https://hm.baidu.com/hm.js?' + __HM_ID__;
    var first = document.getElementsByTagName('script')[0];
    first.parentNode.insertBefore(hm, first);
  }
  window._hmt.push(['_trackPageview', __PAGE_VIEW__]);
})();
</script>
""".replace("__HM_ID__", json.dumps(hm_id)).replace("__PAGE_VIEW__", json.dumps(page_view))
    st.html(script, unsafe_allow_javascript=True)


def _track_baidu_event(category, action, label):
    """上报百度统计自定义事件。"""
    if not _get_baidu_hm_id():
        return
    script = """
<script>
if (window.__publicHealthBaiduReady && window.__baiduTrackEvent) {
  window.__baiduTrackEvent(__CATEGORY__, __ACTION__, __LABEL__);
}
</script>
""".replace("__CATEGORY__", json.dumps(category)).replace("__ACTION__", json.dumps(action)).replace("__LABEL__", json.dumps(label))
    st.html(script, unsafe_allow_javascript=True)


# ============================
# 会话状态初始化
# ============================
DEFAULTS = {
    "page": "home",
    "selected_id": METHODS[0]["id"],
    "wiz_step": 1,
    "wiz_done": False,
    "wiz_answers": {k: UNCERTAIN for k in WIZARD_OPTIONS_UI},
}

for _k, _v in DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

# 若旧版会话仍保留上一版向导键，自动迁移到新两层六问
if set(st.session_state.get("wiz_answers", {})) != set(WIZARD_OPTIONS_UI):
    st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIONS_UI}
    st.session_state.wiz_step = 1
    st.session_state.wiz_done = False

# 若通过首页按钮 / URL 参数跳转；旧方法解析链接统一进入智能方法选择
if st.query_params.get("goto") in {"wizard", "library", "analysis", "compare"}:
    _goto = st.query_params.get("goto")
    st.session_state.page = "wizard" if _goto in {"library", "analysis", "compare"} else _goto
    st.query_params.clear()
    st.rerun()

# 横向选择卡片通过 URL 参数回传选择结果
if st.session_state.page == "wizard":
    for _dim, _options in WIZARD_OPTIONS_UI.items():
        _selected = st.query_params.get(f"sel_{_dim}")
        if _selected in _options:
            st.session_state.wiz_answers[_dim] = _selected
            st.session_state.wiz_done = False

# 页面切换时上报虚拟 PV；Streamlit 是单页应用，浏览器地址不会随内部页面变化。
_baidu_view = "/method" if st.session_state.page == "method" else f"/{st.session_state.page}"
if st.session_state.get("_baidu_last_view") != _baidu_view:
    _inject_baidu_analytics(_baidu_view)
    st.session_state._baidu_last_view = _baidu_view
if st.session_state.get("_baidu_pending_event"):
    _category, _action, _label = st.session_state._baidu_pending_event
    _track_baidu_event(_category, _action, _label)
    del st.session_state._baidu_pending_event

DIM_LABEL = {
    "study_design": "研究设计类型",
    "purpose": "分析目的",
    "sampling": "抽样方式",
    "outcome": "结局变量类型",
    "independent_count": "自变量个数",
    "repeated_measures": "是否重复测量",
    "group_structure": "组间结构",
    "covariates": "协变量数",
}

WIZARD_QUESTIONS = {
    "outcome": ("① 主要结局是什么类型？", "结局类型决定方法族：定量、二分类、多分类与生存时间各用不同模型。"),
    "purpose": ("② 这项研究主要想做什么？", "描述、比较、关联、预测或诊断评价；生存分析由结局选择“生存时间”自动触发。"),
    "group_structure": ("③ 比较的组间结构是什么？", "单组/配对/独立两组/独立多组/重复测量互斥；非比较目的可忽略此项。"),
    "covariates": ("④ 是否调整协变量？", "单因素或纳入多个自变量的多因素模型；关联与预测建模常用多因素。"),
    "study_design": ("⑤ 研究属于哪种设计类型？", "研究设计决定效应量解释（OR/RR/HR）与因果边界，不改变方法选择。"),
    "sampling": ("⑥ 采用什么抽样方式？", "整群或复杂抽样需考虑群内相关与权重，只影响标准误估计。"),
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
    "bowker": {
        "SAS": """/* 配对方阵列联表：确认类别集合一致、检查稀疏格 */
proc freq data=df; tables before_cat*after_cat / agree nocol nopercent; run;""",
        "R": """tab <- table(df$before_cat, df$after_cat)
print(tab)
if (nrow(tab) == ncol(tab)) DescTools::BowkerTest(tab) else stop('配对表须为方阵，两时点类别集合需一致')
print('对角线外频数:', tab[upper.tri(tab)] + t(tab)[upper.tri(tab)])""",
        "Python": """import pandas as pd
from statsmodels.stats.contingency_tables import SquareTable
tab = pd.crosstab(df['before_cat'], df['after_cat'])
print(tab)
assert tab.shape[0] == tab.shape[1], '配对表须为方阵'
print('Bowker 对称性检验:', SquareTable(tab.values).symmetry())""",
    },
    "conditional_logistic": {
        "SAS": """/* 核查每个匹配组内病例与对照是否配对完整，match 比例 */
proc freq data=df; tables pair*Y / nocol nopercent; run;
/* 条件 Logistic 以 strata 指定匹配组；组数不足会使条件似然不稳定 */""",
        "R": """library(survival)
print(table(df$pair, df$Y))  # 每组应同时含病例与对照
print('匹配组数:', length(unique(df$pair)))  # 通常需≥50""",
        "Python": """import pandas as pd
print(pd.crosstab(df['pair'], df['Y']))
print('匹配组数:', df['pair'].nunique())  # 通常需≥50""",
    },
    "survey_analysis": {
        "SAS": """/* 核查层、PSU、权重是否完整，权重是否出现极端值 */
proc means data=df n mean min max; var weight; run;
proc freq data=df; tables stratum psu / missing; run;
/* SURVEY 过程在 STRATA/CLUSTER/WEIGHT 语句齐备时给出设计一致标准误 */
proc surveymeans data=df mean clm; strata stratum; cluster psu; weight weight; var Y; run;""",
        "R": """library(survey)
print(summary(df[, c('stratum','psu','weight')]))
print(range(df$weight))  # 检查极端权重
des <- svydesign(~psu, strata=~stratum, weights=~weight, data=df, nest=TRUE)
print(des)  # 核对层数、PSU 数与权重总和""",
        "Python": """import pandas as pd
print(df[['stratum', 'psu', 'weight']].describe(include='all'))
print('PSU 数:', df['psu'].nunique(), '层数:', df['stratum'].nunique())
print('权重范围:', df['weight'].min(), df['weight'].max())""",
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
X = pd.get_dummies(df[['age', 'bmi', 'sex', 'educ', 'smoke']], drop_first=True, dtype=float)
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
X = sm.add_constant(df[['age', 'treatment', 'sex_female']])
fit = sm.OrdinalModel(df['effect'], X).fit(disp=0)
# Python/statsmodels 无内置 Brant 检验；建议用 R car::brant 验证比例优势假设""",
    },
    "multinomial_logistic": {
        "SAS": """/* 检查各类别事件数是否充足，避免稀疏类别 */
proc freq data=df; tables category; run;""",
        "R": """print(table(df$category))
tab <- table(df$category, df$treatment)
print('最小格频数:', min(tab))  # 过小需合并类别或精确法""",
        "Python": """import pandas as pd
print(df['category'].value_counts())
print('最小类别例数:', df['category'].value_counts().min())  # 过小需合并类别""",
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
cph = CoxPHFitter().fit(df[['time', 'status', 'age', 'stage', 'treatment']], duration_col='time', event_col='status')
cph.check_assumptions(df[['time', 'status', 'age', 'stage', 'treatment']], show_plots=True)""",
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
    "multinomial_logistic": 1, "bowker": 2, "survey_analysis": 1,
    "conditional_logistic": 2,
    "fisher_exact": 2, "mcnemar": 2, "chi2_trend": 2, "cmh": 2,
    "spearman_corr": 2, "repeated_anova": 2, "mixed_model": 2,
    "mann_whitney": 3, "wilcoxon_signed": 3, "kruskal_wallis": 3, "gee": 3,
}


MULTI_VARIABLE_METHODS = {
    "multiple_linear", "binary_logistic", "ordinal_logistic", "multinomial_logistic",
    "poisson_reg", "cox_reg", "gee", "mixed_model", "conditional_logistic",
}
REPEATED_MEASURE_METHODS = {
    "paired_t", "wilcoxon_signed", "repeated_anova", "mcnemar", "bowker", "gee", "mixed_model",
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
    if purpose == "比较差异-配对两组" and method_id in {"paired_t", "wilcoxon_signed", "mcnemar", "bowker", "repeated_anova", "gee", "mixed_model"}:
        return {"paired_t": 0, "wilcoxon_signed": 1, "mcnemar": 1, "bowker": 1, "repeated_anova": 2, "gee": 3, "mixed_model": 3}.get(method_id, 9)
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
    if sd == "病例对照研究" and purpose == "比较差异-配对两组" and outcome == "二分类" and method_id in {"conditional_logistic", "mcnemar"}:
        return {"conditional_logistic": 0, "mcnemar": 1}.get(method_id, 9)
    if sd in {"病例对照研究", "横断面研究（现况调查）"} and (purpose == "生存分析" or outcome == "生存时间"):
        return 0 if method_id == "binary_logistic" else METHOD_PRIORITY.get(method_id, 9) + 3
    if sd == "队列研究" and outcome == "生存时间" and method_id in {"km_logrank", "cox_reg"}:
        return 0
    if sd == "干预性研究" and method_id in {"gee", "mixed_model", "survey_analysis"}:
        return 0
    if purpose == "诊断评价" and method_id == "roc":
        return 0
    if sampling in {"分层抽样", "整群随机", "多阶段抽样/复杂抽样"} and method_id == "survey_analysis":
        return 0
    if sampling == "整群随机" and method_id in {"repeated_anova", "mixed_model", "gee"}:
        return 1
    if sampling in {"分层抽样", "多阶段抽样/复杂抽样"} and method_id in {"mixed_model", "gee"}:
        return 1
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
def _plan_naming_map(title, example):
    """按变量角色统一命名：结局为Y，自变量为X1、X2……；编号、时间、事件和offset保留。"""
    text = (example.get("data", "") + " " + example.get("variables", "")).lower()
    if "配对二分类" in title:
        return {"methodA": "X1", "methodB": "Y"}
    if "配对定量" in title:
        return {"before": "X1", "after": "Y"}
    if "配对无序" in title:
        return {"before_cat": "X1", "after_cat": "Y"}
    if "配对计数" in title:
        return {"before_count": "X1", "after_count": "Y"}
    if "配对有序或生存" in title:
        return {"before_score": "X1", "after_score": "Y", "time": "Y", "treatment": "X1"}
    if "重复测量" in title:
        return {"group": "X1", "y": "Y", "cases": "Y", "age": "X2"}
    if "诊断/筛查" in title:
        return {"disease": "Y", "marker": "X1"}
    if "生存资料" in title or "生存时间" in text and "预测" not in title:
        return {"time": "Y", "status": "event", "group": "X1", "treatment": "X1", "age": "X2", "stage": "X3"}
    if "多因素定量" in title:
        return {"sbp": "Y", "bmi": "X1", "age": "X2", "sex": "X3"}
    if "二分类结局多因素" in title:
        return {"disease": "Y", "age": "X1", "bmi": "X2", "sex": "X3", "smoke": "X4"}
    if "有序多分类结局" in title:
        return {"effect": "Y", "age": "X1", "treatment": "X2"}
    if "无序多分类" in title:
        return {"category": "Y", "age": "X1", "treatment": "X2"}
    if "计数结局" in title:
        return {"cases": "Y", "age": "X1", "sex": "X2"}
    if "预测建模" in title:
        return {"disease": "Y", "sbp": "Y", "effect": "Y", "category": "Y", "cases": "Y",
                "marker": "X1", "age": "X1", "bmi": "X2", "sex": "X3", "smoke": "X4"}
    if "两个定量变量" in title:
        return {"sbp": "Y", "bmi": "X1"}
    if "二分类资料" in title:
        return {"disease": "Y", "group": "X1"}
    if "有序资料" in title:
        return {"health": "Y", "community": "X1"}
    if "无序分类资料" in title:
        return {"category": "Y", "group": "X1"}
    if "计数资料" in title:
        return {"cases": "Y", "group": "X1"}
    if "描述性统计" in title:
        if "status" in text and "time" in text:
            return {"time": "Y", "status": "event"}
        if "occupation" in text:
            return {"occupation": "Y"}
        if "visits" in text:
            return {"visits": "Y"}
        if "educ" in text:
            return {"educ": "Y"}
        if "disease" in text:
            return {"disease": "Y"}
        return {"sbp": "Y"}
    if "单组二分类" in title:
        return {"disease": "Y"}
    if "单组分类" in title:
        return {"category": "Y"}
    if "单组计数" in title:
        return {"cases": "Y"}
    if "单组生存" in title:
        return {"time": "Y", "status": "event"}
    return {"sbp": "Y", "group": "X1"}


def _method_naming_map(method):
    """方法详情页使用与方案页一致的Y/X命名。"""
    mid = method.get("id", "")
    specific = {
        "desc_continuous": {"sbp": "Y"}, "desc_categorical": {"disease": "Y", "educ": "X1"},
        "one_sample_t": {"sbp": "Y"}, "independent_t": {"sbp": "Y", "group": "X1"},
        "paired_t": {"before": "X1", "after": "Y"}, "mann_whitney": {"sbp": "Y", "group": "X1"},
        "wilcoxon_signed": {"before": "X1", "after": "Y"}, "oneway_anova": {"sbp": "Y", "group": "X1"},
        "kruskal_wallis": {"health": "Y", "community": "X1"},
        "repeated_anova": {"sbp": "Y", "group": "X1"}, "mixed_model": {"sbp": "Y", "group": "X1"},
        "chi2_independent": {"disease": "Y", "group": "X1"}, "fisher_exact": {"disease": "Y", "group": "X1"},
        "mcnemar": {"methodA": "X1", "methodB": "Y"}, "chi2_trend": {"ae": "Y", "dose": "X1"},
        "cmh": {"disease": "Y", "expose": "X1"},
        "pearson_corr": {"bmi": "X1", "sbp": "Y"}, "spearman_corr": {"bmi": "X1", "sbp": "Y"},
        "multiple_linear": {"sbp": "Y", "bmi": "X1", "age": "X2", "sex": "X3"},
        "binary_logistic": {"disease": "Y", "age": "X1", "bmi": "X2", "sex": "X3", "smoke": "X4"},
        "ordinal_logistic": {"effect": "Y", "age": "X1", "treatment": "X2"},
        "multinomial_logistic": {"category": "Y", "age": "X1", "treatment": "X2"},
        "bowker": {"before_cat": "X1", "after_cat": "Y"},
        "conditional_logistic": {"Y": "Y", "pair": "pair", "X1": "X1", "X2": "X2"},
        "survey_analysis": {"Y": "Y", "X1": "X1", "X2": "X2", "stratum": "stratum", "psu": "psu", "weight": "weight"},
        "poisson_reg": {"cases": "Y", "expose": "X1", "age": "X2", "smoke": "X3"},
        "km_logrank": {"time": "Y", "status": "event", "group": "X1"},
        "cox_reg": {"time": "Y", "status": "event", "treatment": "X1", "age": "X2", "stage": "X3"},
        "gee": {"smoke": "Y", "community": "X1", "intervene": "X2", "age": "X3"},
        "roc": {"disease": "Y", "marker": "X1"},
    }
    return specific.get(mid, {"sbp": "Y", "group": "X1"})


def _rename_variables(text, mapping):
    """单次、按完整变量名替换，避免X1被再次替换。"""
    if not mapping:
        return text
    pattern = r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True)) + r")(?![A-Za-z0-9_])"
    return re.sub(pattern, lambda m: mapping[m.group(1)], text)


# 预览表的列名严格取自“数据形式 / 变量与设计”正文中实际出现的标准变量名，
# 这样示例表与正文始终前后呼应，不再依赖固定词表猜测。
_PREVIEW_TOKENS = ["pair", "id", "time", "group", "event", "stratum", "psu", "cluster", "weight", "Y", "X1", "X2", "X3", "X4"]
_PREVIEW_TOKEN_RE = re.compile(r"\b(" + "|".join(re.escape(t) for t in _PREVIEW_TOKENS) + r")\b")


_PREVIEW_ORDER = ["Y", "X1", "X2", "X3", "X4", "pair", "id", "time", "event", "stratum", "psu", "cluster", "weight"]


def _preview_columns_from_text(example):
    """从正文提取变量名，并严格按 Y → X1、X2、X3… → 结构变量 的顺序排列。"""
    raw = f"{example.get('data', '')} {example.get('variables', '')}"
    found = set(_PREVIEW_TOKEN_RE.findall(raw))
    return [name for name in _PREVIEW_ORDER if name in found]


def _preview_values(outcome, struct, columns):
    """按结局类型与数据结构生成一组自洽的示例值，保证行内逻辑与正文一致。"""
    outcome_values = {
        "定量": [142, 128, 136, 119, 151],
        "二分类": [1, 0, 1, 1, 0],
        "有序多分类": ["好", "中", "好", "差", "中"],
        "无序多分类": ["A", "B", "C", "A", "B"],
        "计数": [2, 1, 0, 3, 2],
        "生存时间": [24, 36, 18, 42, 30],
    }
    values = {
        "Y": outcome_values.get(outcome, outcome_values["定量"]),
        "X1": ["A", "A", "B", "B", "A"],
        "X2": [58, 49, 62, 45, 53],
        "X3": ["男", "女", "女", "男", "女"],
        "X4": [1, 0, 1, 0, 1],
        "pair": [1, 2, 3, 4, 5],
        "id": [1, 2, 3, 4, 5],
        "time": [0, 12, 24, 0, 12],
        "group": ["A", "A", "B", "B", "A"],
        "event": [1, 0, 1, 0, 1],
        "stratum": [1, 1, 2, 2, 3],
        "psu": [1, 1, 2, 2, 3],
        "cluster": [1, 1, 2, 2, 3],
        "weight": [1.2, 0.8, 1.5, 1.1, 0.9],
    }
    if struct == "paired":
        if "pair" in columns:
            # 配对病例对照：每个配对号连续出现两行，一病例一对照；暴露/协变量逐对配对。
            values["pair"] = [1, 1, 2, 2, 3]
            values["id"] = [1, 1, 2, 2, 3]
            if outcome == "二分类":
                values["Y"] = [1, 0, 1, 0, 1]
            values["X1"] = [1, 0, 1, 1, 0]
            values["X2"] = [2, 1, 3, 2, 1]
        else:
            # 配对定量/二分类等：X1 为配对前测或方法一，Y 为配对后测或方法二。
            if outcome == "定量":
                values["X1"] = [142, 151, 128, 136, 145]
                values["Y"] = [133, 139, 121, 128, 137]
            else:
                values["X1"] = [1, 1, 0, 1, 0]
                values["Y"] = [1, 0, 0, 1, 0]
    elif struct == "repeated":
        # 同一对象在多个时间点重复测量，组别在对象内保持不变。
        values["id"] = [1, 1, 1, 2, 2]
        values["pair"] = [1, 1, 1, 2, 2]
        values["time"] = [0, 12, 24, 0, 12]
        values["X1"] = ["A", "A", "A", "B", "B"]
        values["group"] = ["A", "A", "A", "B", "B"]
        if outcome == "二分类":
            values["Y"] = [1, 1, 0, 1, 0]
        elif outcome == "定量":
            values["Y"] = [130, 126, 121, 129, 124]
        elif outcome == "计数":
            values["Y"] = [2, 1, 0, 3, 2]
    return values


def _example_preview(example):
    """根据示例正文中出现的变量名生成前5行模拟观测值，保证与数据形式描述前后呼应。"""
    columns = _preview_columns_from_text(example)
    if not columns:
        columns = ["Y", "X1"]
    values = _preview_values(example.get("_outcome_type", ""), example.get("_preview_struct", "generic"), columns)
    rows = [[values.get(col, [""] * 5)[i] for col in columns] for i in range(5)]
    head = "".join(f"<th>{html.escape(col)}</th>" for col in columns)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in row) + "</tr>" for row in rows)
    return f'<div class="plan-preview-label">前5行观测值示例（模拟）</div><div class="plan-preview-scroll"><table class="plan-preview-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def _make_plan(title, example, steps, decision, methods, codes, report):
    naming = _plan_naming_map(title, example)
    def renamed(text):
        return _rename_variables(text, naming)
    normalized_example = {key: renamed(value) for key, value in example.items()}
    normalized_example["_naming_map"] = naming
    normalized_example["_longitudinal"] = "重复测量" in title
    return {
        "title": title,
        "example": normalized_example,
        "steps": [(renamed(a), renamed(b)) for a, b in steps],
        "decision": [renamed(item) for item in decision],
        "methods": methods,
        "codes": {lang: renamed(code) for lang, code in codes.items()},
        "report": renamed(report),
        "step_results": [
            tuple(renamed(value) for value in _resolve_step_result(title, step_title, example))
            for step_title, _ in steps
        ],
    }


# 以下数值均为与示例对应的模拟演示数据，不代表真实研究结果。
STEP_RESULT_DETAILS = {
    "数据核查与分组描述": ("核查 group 和 sbp 的缺失、重复记录及取值范围，按 A/B 组汇总，并计算各组均数的95%可信区间。", "A 组 n=120，缺失 2 例，均数 135.2 mmHg（95%CI 132.7～137.7）；B 组 n=118，缺失 1 例，均数 128.7 mmHg（95%CI 126.3～131.1）；sbp 范围 98～182 mmHg，无逻辑异常值。"),
    "绘制分布图": ("分别绘制 A/B 组箱线图、直方图和 Q-Q 图。", "两组分布近似对称，未见极端离群点；A 组离散程度略大于 B 组。"),
    "正态性检验": ("分别对 A、B 两组收缩压进行 Shapiro-Wilk 检验并查看 Q-Q 图。", "A 组 W=0.986，P=0.214；B 组 W=0.981，P=0.167；Q-Q 图点基本围绕直线分布。"),
    "方差齐性检验": ("采用 Levene 检验（中位数中心法）比较两组方差。", "Levene F=1.36，P=0.245，提示未发现方差齐性偏离。"),
    "选择检验方法": ("根据组数、正态性和方差齐性选择参数或非参数检验。", "两组近似正态且方差齐，选择两独立样本 t 检验；若方差不齐则改用 Welch t 检验。"),
    "计算配对差值": ("逐例计算 d=after-before，并汇总差值分布。", "50 对差值均数为 -8.6 mmHg（95%CI -11.3～-5.9），标准差 9.4 mmHg，中位数 -8.0（-14.0，-3.0）mmHg。"),
    "描述前后测量值": ("分别汇总干预前 before 和干预后 after。", "干预前 142.3±13.8 mmHg（95%CI 138.4～146.2）；干预后 133.7±12.5 mmHg（95%CI 130.2～137.2）；均数下降 8.6 mmHg（95%CI 6.1～11.1）。"),
    "差值正态性检验": ("对 50 个配对差值进行 Shapiro-Wilk 检验并绘制 Q-Q 图。", "差值 W=0.972，P=0.382；Q-Q 图未见明显弯曲，满足配对 t 检验的差值正态性要求。"),
    "单组描述": ("汇总 sbp 的样本量、集中趋势、离散程度和可信区间。", "n=150；均数 136.4 mmHg，标准差 14.1 mmHg；均数95%CI为 134.1～138.7 mmHg。"),
    "分布与正态性": ("绘制直方图/Q-Q 图并进行 Shapiro-Wilk 检验。", "W=0.991，P=0.736；分布近似对称，未发现明显偏态。"),
    "选择方法": ("依据分布形态选择单组参数或非参数方法。", "资料近似正态，选择单样本 t 检验，参考值设为 140 mmHg。"),
    "列联表与患病率": ("按 group×disease 编制列联表并计算各组患病率。", "A 组患病 36/120（30.0%，95%CI 22.0%～38.0%）；B 组患病 24/118（20.3%，95%CI 13.3%～27.3%）；率差为 9.7 个百分点（95%CI -0.6%～20.0%）。"),
    "理论频数检查": ("计算 Pearson 卡方检验的期望频数。", "四个单元格期望频数为 22.8～35.2，均大于 5，满足卡方检验条件。"),
    "选择检验": ("根据理论频数选择 Pearson 卡方或 Fisher 确切检验。", "最小期望频数 22.8，采用 Pearson 卡方检验；若期望频数小于 5 则改用 Fisher 确切概率法。"),
    "效应大小": ("计算率差、RR 或 OR 及95%可信区间。", "率差 9.7%（95%CI -0.7%～20.1%）；RR=1.48（95%CI 0.95～2.29）；OR=1.70（95%CI 0.96～3.02）。"),
    "配对列联表": ("将 methodA、methodB 交叉形成配对表，关注不一致对子。", "A 阳性/B 阳性 40 例，A 阳性/B 阴性 12 例，A 阴性/B 阳性 5 例，均阴性 43 例；b=12，c=5。"),
    "分组描述": ("按 community 汇总 health 各等级频数和百分比。", "三个社区均为 n=100；差/中/好/很好构成分别为 25/35/28/12%、20/32/33/15%、15/28/35/22%（如社区1“差”=25.0%，95%CI 17.2%～34.4%）。"),
    "分布形态": ("绘制各社区健康等级的堆叠条形图。", "社区 3 的“好/很好”合计占 57%，社区 1 为 40%，呈有序变化趋势。"),
    "事后比较": ("整体检验显著后，使用 Dunn 检验并校正 P 值。", "社区 1 与社区 3 的调整后 P=0.021；社区 2 与社区 3 的调整后 P=0.076。"),
    "散点图": ("以 bmi 为横轴、sbp 为纵轴绘制散点图并添加趋势线。", "n=300；散点大致呈右上趋势，仅 2 个点远离主体，未见明显曲线关系。"),
    "正态性": ("分别检查 bmi、sbp 的正态性并观察散点图。", "bmi：W=0.996，P=0.612；sbp：W=0.994，P=0.481；双变量近似正态。"),
    "单变量描述": ("描述年龄、BMI 等连续变量及性别等分类变量。", "年龄 52.6±10.8 岁（95%CI 51.4～53.8）；BMI 24.7±3.2 kg/m²（95%CI 24.3～25.1）；男性 168/320（52.5%，95%CI 47.1%～57.9%）。"),
    "模型设定": ("将分类变量转为哑变量，建立相应回归模型。", "以 sbp 为因变量，纳入 bmi、age、sex；性别以女性为参照，模型纳入 320 人。"),
    "前提诊断": ("检查残差图、正态性、方差齐性、影响点和 VIF。", "残差近似正态、方差较均匀；最大 Cook 距离 0.041；VIF 为 1.12～1.38，无明显共线性。"),
    "事件与描述": ("统计患病与未患病例数，并描述自变量分布。", "病例 180 例，非病例 220 例；病例组平均年龄 56.2 岁（95%CI 54.6～57.8），非病例组 49.8 岁（95%CI 48.4～51.2）。"),
    "诊断": ("检查连续变量的 logit 线性、VIF、拟合优度和影响点。", "VIF=1.08～1.42；Hosmer-Lemeshow P=0.583；最大 Cook 距离 0.067。"),
    "等级分布": ("汇总 effect 各等级频数与百分比。", "无效 42 例（21.0%，95%CI 15.7%～26.3%）、有效 98 例（49.0%，95%CI 42.0%～56.0%）、显效 60 例（30.0%，95%CI 23.7%～36.3%），共 200 例。"),
    "比例优势检验": ("采用 Brant 检验评估比例优势假设。", "Brant 检验 χ²=3.18，df=4，P=0.528，未发现比例优势假设明显违背。"),
    "计数分布": ("描述 cases 的均数、方差、方差/均值比及零值比例。", "平均就诊 2.4 次（95%CI 2.1～2.7），方差 8.7，方差/均值比=3.63；零值占 18.0%（95%CI 14.0%～22.0%）。"),
    "离散度": ("计算 Poisson 模型的 Pearson 离散度。", "Pearson 离散度=2.91，明显大于 1，提示存在过度离散。"),
    "模型选择": ("依据离散度和随访时间选择 Poisson、负二项或加入 offset。", "离散度 2.91，改用负二项回归；若有不同随访人时，应加入 log(人时) offset。"),
    "数据描述": ("报告样本量、缺失与结局/预测因子的分布及95%CI。", "共 500 例，无关键变量缺失；二分类结局事件 180 例（36.0%，95%CI 31.8%～40.4%）；连续预测因子年龄 52.6±10.8 岁（95%CI 51.6～53.6）。"),
    "数据划分": ("按 7:3 随机划分训练集和验证集，并固定随机种子。", "共 500 例，训练集 350 例、验证集 150 例；二分类结局按患病状态分层划分。"),
    "模型训练": ("仅在训练集拟合模型，防止信息泄漏。", "训练集 350 例；模型收敛，纳入 4 个预测因子，未发现完全分离。"),
    "区分度": ("在验证集计算预测概率并绘制 ROC 曲线。", "验证集 AUC=0.82（95%CI 0.75～0.89）。"),
    "校准度": ("绘制校准曲线并计算校准斜率、截距。", "校准斜率=0.94，截距=0.06；Hosmer-Lemeshow P=0.417，未发现明显校准失配。"),
    "模型评价": ("在独立验证集评价预测误差或分类表现。", "验证集 RMSE=6.8 mmHg、MAE=5.2 mmHg、R²=0.61；若为二分类模型则 AUC=0.82（95%CI 0.75～0.89）。"),
    "生存数据核查": ("检查 time、status 的取值、缺失和删失情况。", "n=240；事件 156 例、删失 84 例（35.0%）；随访时间 1～60 月，无负值。"),
    "生存数据核查与分组描述": ("检查 Y、event 的取值与删失编码，按 X1 分组描述事件数与删失率。", "n=240；事件 156 例、删失 84 例（35.0%）；X1=A 组 120 例中事件 92 例（76.7%），X1=B 组 120 例中事件 64 例（53.3%）；随访 1～60 月，无负值。"),
    "多因素 Cox 模型": ("同时纳入 X1、X2、X3 建立 Cox 比例风险回归。", "n=240；校正 X2、X3 后，X1=B 相对 A 的 HR=0.68（95%CI 0.49～0.94），P=0.019。"),
    "结果报告": ("汇总描述、前提检查、效应估计与检验结果。", "结果与上述各步骤的模拟数据一致，报告效应量、95%CI 及 P 值，并结合研究设计解释专业意义。"),
    "生存曲线": ("按 group 绘制 Kaplan-Meier 生存曲线并估计生存率。", "A 组中位生存 28 月（95%CI 24～33），B 组 35 月（95%CI 29～42）；12 月生存率分别为 82.5%（95%CI 74.5%～88.4%）和 88.3%（95%CI 81.1%～93.1%）。"),
    "组间比较": ("采用 Log-rank 检验比较两组生存曲线。", "χ²=5.62，df=1，P=0.018；两组生存曲线差异有统计学意义。"),
    "多因素模型": ("建立 Cox 模型，校正年龄、分期和治疗组别。", "n=240；治疗组 HR=0.68（95%CI 0.49～0.94），P=0.019。"),
    "比例风险诊断": ("绘制 Schoenfeld 残差图并进行 cox.zph 检验。", "全局检验 P=0.314；各变量 P 为 0.21～0.78，未发现明显比例风险违背。"),
    "病例构成": ("汇总金标准病例组与非病例组，并描述 marker 水平。", "病例 120 例、非病例 180 例；病例组 marker 均数 18.6 ng/mL（95%CI 17.3～19.9），非病例组 9.4 ng/mL（95%CI 8.7～10.1）。"),
    "ROC 曲线": ("以不同 marker 截断值计算敏感度和特异度并绘制 ROC。", "共 300 例；ROC 曲线整体位于对角线上方，AUC=0.86（95%CI 0.81～0.90）。"),
    "诊断效能": ("选择约登指数最大截断值，计算敏感度、特异度及95%CI。", "截断值 13.2 ng/mL；敏感度 81.7%（95%CI 74.2%～87.6%），特异度 79.4%（95%CI 72.9%～84.9%），约登指数 0.611；AUC=0.86（95%CI 0.81～0.90）。"),
    "模型比较": ("采用 DeLong 检验比较两个标志物的 AUC。", "标志物1 AUC=0.86（95%CI 0.81～0.90），标志物2 AUC=0.79（95%CI 0.73～0.85）；DeLong P=0.032。"),
    "数据核查": ("检查样本量、缺失值、极端值和测量单位。", "有效 n=300，sbp 缺失 5 例（1.6%）；单位统一为 mmHg，无超出合理范围的记录。"),
    "集中趋势": ("依据分布选择均数±标准差或中位数（P25，P75）。", "均数 128.6±13.8 mmHg（95%CI 127.0～130.2）；中位数 127.4（119.2，136.8）mmHg；两种指标接近。"),
    "离散程度": ("报告极值、四分位数、标准差或 IQR。", "最小值 96、最大值 176 mmHg；P25=119.2，P75=136.8；IQR=17.6 mmHg；标准差 13.8 mmHg。"),
    "区间估计": ("计算主要指标的95%可信区间。", "收缩压均数128.6 mmHg，95%CI为 127.0～130.2 mmHg；Shapiro-Wilk P=0.418。"),
    "分布图": ("绘制直方图、箱线图和 Q-Q 图。", "直方图近似单峰对称；箱线图无明显离群点；Q-Q 图点基本沿直线分布。"),
    "类别核查": ("检查 educ、disease 的取值、缺失和类别顺序。", "n=850；educ 仅有 1/2/3 三个有效类别；disease 仅有 0/1；两者均无缺失。"),
    "频数分布": ("按类别编制频数表并计算百分比。", "educ：小学及以下 170 例（20.0%，95%CI 17.4%～22.6%）、中学 442 例（52.0%，95%CI 48.7%～55.3%）、大专及以上 238 例（28.0%，95%CI 25.1%～30.9%）。"),
    "可视化": ("绘制教育程度频数条形图和患病情况饼图。", "中学人数最多（442 例）；高血压患病 204 例（24.0%，95%CI 21.1%～27.0%）。"),
    "事件计数": ("统计 disease=1 的例数和总例数。", "n=500，高血压 135 例，样本患病率 27.0%（95%CI 23.1%～30.9%）。"),
    "参考率检验": ("用二项分布精确检验比较 27.0% 与参考率 20%。", "双侧二项检验 P=0.001；率差 7.0 个百分点（95%CI 2.6%～11.4%）。"),
    "类别频数": ("统计各类别频数并计算构成比。", "无效 60 例（30.0%，95%CI 23.6%～36.4%）、有效 100 例（50.0%，95%CI 43.1%～56.9%）、显效 40 例（20.0%，95%CI 14.5%～25.5%）。"),
    "参考构成": ("将参考构成 0.30/0.40/0.30 转换为期望频数。", "参考构成下三类期望频数均为 100 例，均大于 5。"),
    "拟合检验": ("用 Pearson 卡方拟合优度检验比较观察与期望频数。", "χ²=36.0，df=2，P<0.001，样本构成与参考构成不同。"),
    "计数核查": ("检查 cases 的取值、零值、缺失和 exposure。", "n=200；平均 2.8 次（95%CI 2.5～3.1），零值 24 例（12.0%，95%CI 7.7%～17.9%）；总暴露人时为 200。"),
    "参考水平检验": ("用精确 Poisson 检验比较实际事件数与参考均值 2 次/人。", "观察事件 560 例，参考期望 400 例；精确 Poisson P<0.001。"),
    "生存率估计": ("估计 12/36 月生存率及中位生存时间。", "12 月生存率 85.0%（95%CI 78.7%～89.9%），36 月生存率 62.5%（95%CI 55.4%～69.1%）；中位生存尚未达到。"),
    "转变比例": ("比较治疗前后类别转变的方向和比例。", "无效→有效 24 例（24.0%，95%CI 16.3%～33.5%），有效→无效 8 例（8.0%，95%CI 4.0%～15.2%）。"),
    "对称性检验": ("采用 Bowker 检验评价配对类别分布是否对称，并计算 Kappa 一致性系数。", "Bowker χ²=8.32，df=2，P=0.0156；Kappa=0.41（95%CI 0.24～0.58），一致性一般。"),
    "配对差值": ("计算 after_count-before_count 并汇总。", "平均增加 0.8 次（95%CI 0.4～1.2），差值中位数 0（-1，1），标准差 2.1 次。"),
    "配对核查": ("确认配对编号唯一，检查前后记录完整性。", "100 对记录全部匹配，无缺失；时间顺序一致。"),
    "有序结局": ("对配对有序等级做 Wilcoxon 符号秩检验。", "正秩和 1250，负秩和 480；Z=-3.12，P=0.0018。"),
    "生存结局": ("以 pair 为聚类变量建立稳健 Cox 模型。", "治疗 HR=0.72（95%CI 0.51～1.02），P=0.064。"),
    "列联表与构成": ("编制三组职业类别列联表并计算行构成比。", "A/B/C 组各 100 人；管理类构成分别为 20%、30%、40%。"),
    "期望频数检查": ("计算各单元格期望频数。", "最小期望频数 8.4，均大于 5，满足 Pearson 卡方条件。"),
    "卡方检验": ("采用 Pearson 卡方检验比较三组构成。", "χ²=14.62，df=4，P=0.0055。"),
    "两两比较": ("进行三组两两卡方检验并用 Holm 校正。", "A 与 C 调整后 P=0.012；A 与 B、B 与 C 调整后 P 均>0.05。"),
    "计数与离散度": ("按组计算计数均值、方差和方差/均值比。", "A/B 组平均 2.1 次（95%CI 1.9～2.3）/2.8 次（95%CI 2.4～3.2）；方差/均值比分别为 1.8/3.2，B 组过度离散。"),
    "模型设定": ("建立 Poisson 回归并加入 log(exposure) offset。", "模型：log(μ)=β0+β1(groupB)，offset=log(exposure)。"),
    "离散度诊断": ("计算 Poisson 模型 Pearson 离散度。", "Pearson 离散度=2.65，提示过度离散。"),
    "组间比较": ("比较各组率比及95%CI。", "B 相对 A 的率比=1.33（95%CI 1.08～1.64），P=0.007。"),
    "数据结构核查": ("检查 id 的重复记录数、time 和 y 的缺失。", "100 个对象×3 个时间点，应有 300 条；实际 294 条，缺失 2.0%。"),
        "空模型": ("拟合不含固定自变量的空模型，评估对象内相关。", "定量空模型：随机截距方差 86.4 mmHg²，残差方差 112.7 mmHg²；二分类 Logit 空模型：随机截距方差 1.44，潜在尺度 ICC=0.305。"),
    "组内相关系数": ("用随机截距方差与残差方差计算ICC；二分类采用潜在尺度方差。", "定量 ICC=86.4/(86.4+112.7)=0.434；二分类潜在尺度 ICC=1.44/(1.44+π²/3)=0.305。完整模型与空模型的近似似然比检验 P<0.001。"),
    "重复测量描述": ("按 time×group 汇总各时间点结局。", "基线 A/B 均数为 130.2（95%CI 126.9～133.5）/129.8（95%CI 126.4～133.2）mmHg；12 周为 124.1（95%CI 120.8～127.4）/121.6（95%CI 118.2～125.0）mmHg。"),
    "球形性检查": ("采用 Mauchly 检验并查看协方差矩阵。", "Mauchly W=0.82，P=0.031；球形性不满足，需校正或使用混合模型。"),
    "纵向数据核查": ("检查 id、time、group 及结局编码和脱落。", "120 人×3 次，共 360 条；12 周脱落 8 人，结局无非法编码。"),
    "各时间点描述": ("按 time×group 报告各类别百分比。", "A 组阳性率 20.0%（95%CI 13.7%～28.2%）→18.3%（12.2%～26.5%）→16.7%（10.8%～24.8%）；B 组 21.7%（15.3%～30.0%）→13.3%（8.1%～21.2%）→10.0%（5.6%～17.4%）。"),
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
        "结果报告": ("汇总描述、差值、检验统计量和 P 值。", "A 组 135.2±13.6 mmHg（95%CI 132.8～137.6），B 组 128.7±12.8 mmHg（95%CI 126.2～131.2）；均数差 6.5 mmHg（95%CI 3.0～10.0）；t=3.58，P=0.0004。"),
    },
    "独立两组或多组定量资料的分步分析方案": {
        "选择检验方法": ("先按实际组数选择 t 检验或方差分析，并检查前提。", "本例 3 组：残差正态，Levene P=0.312；采用单因素方差分析。"),
        "结果报告": ("报告整体检验及显著后的事后比较。", "三组均数为 128.6（95%CI 126.1～131.1）、135.2（95%CI 132.7～137.7）、141.8（95%CI 139.3～144.3）mmHg；F=18.42，P<0.001；Tukey 显示 A 与 C 差 -13.2 mmHg（95%CI -18.1～-8.3）。"),
    },
    "配对定量资料的分步分析方案": {
        "选择检验方法": ("依据差值分布选择配对 t 或 Wilcoxon 符号秩检验。", "差值近似正态，采用配对 t 检验。"),
        "结果报告": ("报告前后均数差及配对检验结果。", "干预前 142.3±13.8 mmHg（95%CI 138.4～146.2），干预后 133.7±12.5 mmHg（95%CI 130.2～137.2）；平均下降 8.6 mmHg（95%CI -11.3～-5.9）；t=-6.46，P<0.001。"),
    },
    "单组定量资料与参考值比较的分步分析方案": {
        "选择方法": ("以 140 mmHg 为参考值选择单样本检验。", "近似正态，采用单样本 t 检验。"),
        "结果报告": ("报告样本均数与参考值的差及检验结果。", "均数 136.4 mmHg（95%CI 134.1～138.7），较参考值低 3.6 mmHg（95%CI -5.9～-1.3）；t=-3.13，P=0.002。"),
    },
    "独立两组二分类资料的分步分析方案": {
        "选择检验": ("依据理论频数选择 Pearson 卡方或 Fisher 检验。", "最小期望频数 22.8，采用 Pearson 卡方检验。"),
        "结果报告": ("报告率差、RR/OR 和卡方检验结果。", "A 组患病率 30.0%（95%CI 22.0%～38.0%），B 组 20.3%（95%CI 13.3%～27.3%）；率差 9.7%（95%CI -0.7%～20.1%）；χ²=3.02，P=0.082。"),
    },
    "配对二分类资料的分步分析方案": {
        "配对列联表与阳性率描述": ("构建 2×2 配对表并报告两法阳性率及95%CI。", "A 法阳性率 52.0%（95%CI 42.2%～61.6%），B 法 45.0%（95%CI 35.5%～54.7%）；不一致对子 b=12、c=5。"),
        "选择检验": ("根据 b、c 不一致对子数选择 McNemar 检验。", "b=12，c=5，不一致对子共 17 例，采用 McNemar 检验。"),
        "结果报告": ("报告两法阳性率及95%CI、不一致方向、McNemar 检验与 Kappa 一致性。", "A 法阳性率 52.0%（95%CI 42.2%～61.6%），B 法 45.0%（95%CI 35.5%～54.7%）；McNemar χ²=2.53，P=0.112，差异无统计学意义；Kappa=0.66（95%CI 0.49～0.83），一致性中等。"),
    },
    "配对无序多分类资料的分步方案": {
        "结果报告": ("报告转变比例、Bowker 对称性检验和 Kappa 一致性。", "无效→有效 24.0%，有效→无效 8.0%；Bowker χ²=8.32，P=0.0156；Kappa=0.41（95%CI 0.24～0.58），一致性一般。"),
    },
    "独立多组有序资料的分步分析方案": {
        "选择检验": ("对三组有序等级资料选择 Kruskal-Wallis H 检验。", "采用 Kruskal-Wallis H 检验比较三个社区的等级分布。"),
        "结果报告": ("报告 H 值、自由度和事后比较。", "H=12.84，df=2，P=0.0016；Dunn 校正后社区1与社区3差异有统计学意义（P=0.021）。"),
    },
    "两个定量变量相关分析的分步方案": {
        "数据描述与散点图": ("描述两变量并绘制散点图。", "n=300；BMI=24.7±3.2 kg/m²（95%CI 24.3～25.1），收缩压=128.6±13.8 mmHg（95%CI 127.0～130.2）；散点大致呈右上趋势，仅 2 个点远离主体。"),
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
        "结果报告": ("报告模型公式、预测性能和适用范围。", "验证集 AUC=0.82（95%CI 0.75～0.89），校准斜率=0.94、截距=0.06；适用于相同人群的发病风险预测，需外部验证。"),
    },
    "生存资料单因素分析的分步方案": {
        "组间比较": ("采用 Log-rank 检验比较两组生存曲线。", "χ²=5.62，df=1，P=0.018；两组生存曲线差异有统计学意义，未校正的 HR 约为 0.72（95%CI 0.53～0.98）。"),
        "结果报告": ("汇总中位生存、各时点生存率与 Log-rank 结果。", "A 组中位生存 28 月（95%CI 24～33），12 月生存率 82.5%（95%CI 74.5%～88.4%）；B 组中位生存 35 月（95%CI 29～42），12 月生存率 88.3%（95%CI 81.1%～93.1%）；Log-rank χ²=5.62，P=0.018。"),
    },
    "生存资料多因素分析的分步方案": {
        "组间比较": ("采用 Log-rank 检验比较两组生存曲线（未校正）。", "χ²=5.62，df=1，P=0.018；两组生存曲线差异有统计学意义，此步为未校正比较。"),
        "结果报告": ("汇总中位生存、Log-rank、调整后 HR 与比例风险诊断。", "A/B 组中位生存 28 月（95%CI 24～33）/35 月（95%CI 29～42）；Log-rank P=0.018；校正 X2、X3 后 HR=0.68（95%CI 0.49～0.94），P=0.019；cox.zph 全局 P=0.314，满足比例风险假设。"),
    },
    "诊断/筛查评价的分步分析方案": {
        "结果报告": ("汇总截断值、诊断效能和临床意义。", "截断值 13.2 ng/mL；敏感度 81.7%（95%CI 74.2%～87.6%）、特异度 79.4%（95%CI 72.9%～84.9%）、AUC=0.86（95%CI 0.81～0.90）；阳性预测值 71.0%（95%CI 64.3%～76.8%），阴性预测值 87.5%（95%CI 81.9%～91.7%）。"),
    },
    "描述性统计的分步分析方案": {
        "区间估计": ("计算收缩压均数95%可信区间。", "均数128.6 mmHg，95%CI为 127.0～130.2 mmHg；若描述分类资料，则患病率24.0%（95%CI 21.3%～27.0%）。"),
    },
    "单组二分类资料与参考率比较的分步方案": {
        "结果报告": ("汇总患病率、95%CI、率差和检验结果。", "患病率 27.0%（95%CI 23.2%～31.2%）；较参考率高 7.0 个百分点；二项检验 P=0.001。"),
    },
    "单组分类资料与参考构成比较的分步方案": {
        "结果报告": ("报告观察构成、参考构成和拟合检验。", "观察构成 30%/50%/20%（如第2类 50.0%，95%CI 43.1%～56.9%），参考构成 30%/40%/30%；χ²=36.0，P<0.001。"),
    },
    "单组计数资料与参考水平比较的分步方案": {
        "结果报告": ("报告实际率、参考率及率比。", "实际 2.8 次/人（95%CI 2.5～3.1），参考 2.0 次/人；率比=1.40（95%CI 1.25～1.57）；精确 Poisson P<0.001。"),
    },
    "单组生存资料描述与估计的分步方案": {
        "结果报告": ("汇总中位生存和 12/36 月生存率。", "中位生存未达到；12 月生存率 85.0%（95%CI 78.7%～89.9%），36 月 62.5%（95%CI 55.4%～69.1%）；删失 35.0%。"),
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
        "结果报告": ("汇总构成比、整体检验和两两比较。", "A/B/C 管理类构成 20%/30%/40%（如 C 组 40.0%，95%CI 30.4%～49.6%）；χ²=14.62，P=0.0055；A 与 C 调整后 P=0.012。"),
    },
    "独立两组或多组计数资料的分步方案": {
        "结果报告": ("汇总率比、离散度和组间检验。", "B/A 率比=1.33（95%CI 1.08～1.64），P=0.007；Poisson 离散度 2.65，改用负二项后结论一致。"),
    },
    "独立两组或多组生存资料的分步方案": {
        "结果报告": ("汇总中位生存、Log-rank 和 HR。", "A/B 中位生存 28 月（95%CI 24～33）/35 月（95%CI 29～42）；Log-rank P=0.018；HR=0.68（95%CI 0.49～0.94）。"),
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
    # 定量结局的分析方法不受研究设计影响，示例背景也保持一致。
    background = "某研究比较两个独立组研究对象的收缩压（sbp）水平是否有差异。"
    example = {
        "background": background,
        "data": "数据框 df：每行代表一名研究对象；group 为分组变量（A/B 两组），sbp 为收缩压（mmHg）。",
        "variables": "分组变量：group；结局变量：sbp；设计特征：两组相互独立，每个对象仅有一个 sbp 测量值。",
    }
    steps = [
        ("数据核查与分组描述", "检查样本量、缺失值和异常值；按组报告均数、标准差、最小值、最大值、中位数、25%分位数、75%分位数及均数95%可信区间。"),
        ("绘制分布图", "绘制两组箱线图和直方图/密度图，初步判断分布形态、极端值和组间离散程度。"),
        ("正态性检验", "分别对两组 sbp 做 Shapiro-Wilk 检验并查看 Q-Q 图：看 W 统计量与 P 值，P≥0.05 认为近似正态（满足参数法前提），P<0.05 提示偏离正态；样本量>50 时结合 Q-Q 图与偏度/峰度综合判断，不机械唯 P 值。"),
        ("方差齐性检验", "两组均数比较前做 Levene 检验（中位数中心法）：看 F 统计量与 P 值，P≥0.05 认为方差齐，P<0.05 认为方差不齐（需改用 Welch 校正）。"),
        ("选择检验方法", "必须同时满足「两组近似正态」且「方差齐（Levene P≥0.05）」才选两独立样本 t 检验；近似正态但方差不齐（P<0.05）选 Welch t 检验；任一组明显偏态或为等级资料则选 Mann-Whitney U 检验（不要求正态与方差齐）。下表列出完整判定标准，需全部满足对应行条件。"),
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
  q25=quantile(sbp,.25,na.rm=TRUE),q75=quantile(sbp,.75,na.rm=TRUE),
  ci_low=t.test(sbp,conf.level=.95)$conf.int[1],
  ci_high=t.test(sbp,conf.level=.95)$conf.int[2]))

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
print(df.groupby('group')['sbp'].agg(['count', 'mean', 'std', 'min', 'max', 'median']))
print(df.groupby('group')['sbp'].quantile([.25,.75]).unstack(0))
for name,g in df.groupby('group'):
    x=g['sbp'].dropna()
    ci=stats.t.interval(.95,len(x)-1,loc=x.mean(),scale=stats.sem(x))
    print(name,'mean_95%CI:',ci)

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


def _independent_quant_multi_plan(answers, two_groups_only=False):
    """定量结局 + 多因素调整：协方差分析/多重线性回归，校正 X2、X3 后估计组间调整效应。"""
    example = {
        "background": "比较两个独立组收缩压（Y）水平，并校正年龄（X2）、BMI（X3）等混杂因素。",
        "data": "数据框 df：每行一名研究对象；Y 为收缩压（mmHg）；X1 为分组变量（A/B），X2、X3 为需校正的协变量。",
        "variables": "结局变量：Y；分组/自变量：X1；协变量：X2、X3（按升序排列）。",
        "_outcome_type": "定量",
        "_naming_map": {},
    }
    steps = [
        ("数据核查与分组描述", "检查样本量、缺失与异常值；按 X1 分组报告 Y 的均数±标准差、中位数（P25，P75）及均数95%CI。"),
        ("分布图与正态性检验", "绘制各组箱线图与 Q-Q 图，并对模型残差做 Shapiro-Wilk 检验：P≥0.05 认为近似正态，P<0.05 提示偏离正态。"),
        ("方差齐性检验", "用 Levene 检验（中位数中心法）比较组间方差：P≥0.05 为方差齐，P<0.05 为方差不齐。"),
        ("多因素模型设定", "以 Y 为因变量，同时纳入 X1（分组）与 X2、X3（协变量）建立协方差分析（ANCOVA，即含分类自变量的多重线性回归），估计校正后的组间均数差及95%CI。"),
        ("模型诊断", "检查残差正态性与方差齐性、VIF 共线性（VIF<5 一般认为无严重共线性）、影响点，并检验 X1×X2 交互项是否具有专业意义。"),
        ("结果报告", "先报告未校正的分组描述，再报告调整 X2、X3 后的组间均数差、95%CI、P 值及模型 R²。"),
    ]
    step_results = [
        ("核查缺失并按 X1 分组描述 Y。", "A 组 n=120，Y=135.2±13.6 mmHg（95%CI 132.8～137.6）；B 组 n=118，Y=128.7±12.8 mmHg（95%CI 126.2～131.2）；无逻辑异常值。"),
        ("检查残差正态性与 Q-Q 图。", "残差 Shapiro-Wilk W=0.988，P=0.263（≥0.05），满足残差近似正态；Q-Q 图点基本沿直线分布。"),
        ("Levene 方差齐性检验。", "Levene F=1.28，P=0.259（≥0.05），方差齐。"),
        ("建立含 X1、X2、X3 的协方差分析模型。", "模型：Y=β0+β1×X1+β2×X2+β3×X3；校正 X2、X3 后，A 与 B 的调整均数差为 4.8 mmHg（95%CI 2.1～7.5），P<0.001。"),
        ("检查 VIF、影响点与交互项。", "VIF=1.08～1.34；最大 Cook 距离 0.039；X1×X2 交互项 P=0.412，无显著交互。"),
        ("汇总未校正与校正后的结果。", "未校正均数差 6.5 mmHg（95%CI 3.0～10.0），校正 X2、X3 后为 4.8 mmHg（95%CI 2.1～7.5），P<0.001；模型 R²=0.246。"),
    ]
    codes = {
        "SAS": r"""/* 1 分组描述 */
proc means data=df n mean std min max median q1 q3 clm; class X1; var Y; run;
/* 2/3 正态性与方差齐性 */
proc univariate data=df normal plot; class X1; var Y; run;
/* 4/5 协方差分析（ANCOVA）：校正 X2、X3 后比较 X1 的调整均数 */
proc glm data=df;
   class X1;
   model Y = X1 X2 X3 / solution;
   means X1 / hovtest=levene;
   lsmeans X1 / adjust=tukey cl;
   output out=diag r=resid cookd=cook;
run;
proc univariate data=diag normal plot; var resid; run;""",
        "R": r"""# 1 分组描述
print(df %>% group_by(X1) %>% summarise(n=n(), mean=mean(Y,na.rm=TRUE), sd=sd(Y,na.rm=TRUE)))
# 2/3 残差正态性与方差齐性
fit <- lm(Y ~ X1 + X2 + X3, data=df)
shapiro.test(residuals(fit)); car::leveneTest(Y ~ X1, data=df, center=median)
# 4/5 协方差分析：校正 X2、X3 后的调整均数与 VIF
summary(fit); car::vif(fit); emmeans::emmeans(fit, 'X1', adjust='tukey')""",
        "Python": r"""import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
# 1 分组描述
print(df.groupby('X1')['Y'].agg(['count','mean','std']))
# 2/3 残差正态性与方差齐性
fit = smf.ols('Y ~ C(X1) + X2 + X3', data=df).fit()
print('残差 Shapiro:', stats.shapiro(fit.resid))
print('Levene:', stats.levene(*[g['Y'].dropna() for _, g in df.groupby('X1')], center='median'))
# 4/5 调整后组间效应、VIF 与模型诊断
print(fit.summary())
from statsmodels.stats.outliers_influence import variance_inflation_factor
print('VIF:', [variance_inflation_factor(fit.model.exog, i) for i in range(fit.model.exog.shape[1])])""",
    }
    return {
        "title": "两组独立定量资料协变量调整的分步方案" if two_groups_only else "多组独立定量资料协变量调整的分步方案",
        "example": example,
        "steps": steps,
        "decision": [
            "定量结局 + 多因素调整：以 Y 为因变量建立协方差分析（ANCOVA）/多重线性回归，同时纳入 X1（分组）与 X2、X3。",
            "残差 Shapiro-Wilk P≥0.05 认为近似正态；Levene P≥0.05 认为方差齐；VIF<5 认为无明显共线性。",
            "报告校正后的组间均数差及95%CI，并与未校正结果对照。",
        ],
        "methods": ["independent_t", "multiple_linear"],
        "codes": codes,
        "report": "校正 X2、X3 后报告调整组间均数差及95%CI；若残差明显偏态或方差严重不齐，可考虑稳健回归或广义相加模型。",
        "step_results": step_results,
    }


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
print(df[['before', 'after', 'd']].describe(percentiles=[.25,.5,.75]))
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
    steps=[("列联表与患病率","构建 group×disease 列联表，报告各组例数、事件数、百分比和 Wilson 法95%可信区间。"),("理论频数检查","计算总例数 N 与四个单元格理论频数 T，按「N≥40 且全部 T≥5」「N≥40 且 1≤T<5 的格子≤20%」「N<40 或任一 T<1 或 T<5 的格子>20%」三档判定；必须全部满足对应档条件。"),("选择检验","按判定表选择：N≥40 且全部 T≥5 用 Pearson 卡方（不校正）；N≥40 且 1≤T<5 的格子≤20% 用连续性校正卡方或 Fisher 确切概率法；N<40 或任一 T<1 或 T<5 格子>20% 必须用 Fisher 确切概率法（需全部满足该行条件）。"),("效应大小","计算 OR、RR 或率差，并报告95%可信区间；指标选择需结合研究设计。"),("结果报告","报告列联表、检验统计量、P 值和效应指标，避免只报告 P 值。")]
    codes={"SAS":r"""proc freq data=df; tables group*disease / chisq expected risklimits; run;
proc freq data=df; tables group*disease / exact fisher; run;
/* 各组患病率及95%CI */
proc freq data=df; by group; tables disease / binomial(level='1' cl=exact); run;""","R":r"""tab<-table(df$group,df$disease); print(tab); print(chisq.test(tab)$expected)
chisq.test(tab,correct=FALSE); fisher.test(tab)
DescTools::ORci(tab); DescTools::RRci(tab)
for (g in rownames(tab)) print(binom.test(tab[g,1],sum(tab[g,])))  # 各组率95%CI""","Python":r"""import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportion_confint
tab=pd.crosstab(df['group'],df['disease']); print(tab)
print('理论频数:',stats.chi2_contingency(tab)[3])
print('卡方:',stats.chi2_contingency(tab,correction=False))
print('Fisher:',stats.fisher_exact(tab))
for g in tab.index:
    k,n=tab.loc[g,1],tab.loc[g,:].sum()
    print(g,'患病率及95%CI:',k/n,proportion_confint(k,n,method='wilson'))"""}
    return _make_plan("独立两组二分类资料的分步分析方案",example,steps,["理论频数满足要求：Pearson 卡方检验。","理论频数过小或总例数较小：Fisher 确切概率法。","效应指标根据设计选择 OR、RR 或率差。"],["chi2_independent","fisher_exact"],codes,"卡方检验只说明率或构成是否有差异；应同时报告率差、RR 或 OR 及95%可信区间。")


def _paired_binary_plan(answers):
    example={"background":"同一批研究对象分别接受两种检测方法，比较两种方法阳性率是否有差异。","data":"数据框 df：methodA、methodB 为同一对象在两种方法下的结果（0/1）。","variables":"配对二分类结局：methodA、methodB。"}
    steps=[("配对列联表与阳性率描述","构建两种方法的 2×2 配对表，分别报告两法阳性率及95%CI（Wilson 法），重点查看不一致对子 b 和 c。"),("选择检验","配对二分类资料使用 McNemar 检验；不一致对子较少时可用二项精确检验。"),("结果报告","报告两种方法阳性率及各自95%CI、McNemar 统计量、P 值、不一致对子数，并计算 Kappa 一致性系数及95%CI。")]
    codes={"SAS":r"""proc freq data=df;
   tables methodA*methodB / agree nocol nopercent;   /* AGREE 输出 McNemar 与 Kappa 及95%CI */
   tables methodA methodB / binomial(level='1' cl=exact);  /* 各法阳性率95%CI */
run;""","R":r"""tab<-table(df$methodA,df$methodB); print(tab); mcnemar.test(tab)
b<-tab[1,2];c<-tab[2,1]; binom.test(b,b+c,p=.5)
library(irr); kappa2(tab)          # Kappa 一致性系数及95%CI
prop.table(tab)                    # 两法阳性率""","Python":r"""import pandas as pd
from scipy import stats
from statsmodels.stats.inter_rater import cohens_kappa
from statsmodels.stats.proportion import proportion_confint
tab=pd.crosstab(df['methodA'],df['methodB']); print(tab)
b=tab.values[0,1];c=tab.values[1,0]
print('McNemar:',stats.binomtest(b,b+c,p=.5))
print('Kappa:',cohens_kappa(tab.values))       # Kappa 及95%CI
for name,col in [('methodA',df['methodA']),('methodB',df['methodB'])]:
    print(name,'阳性率及95%CI:',proportion_confint(col.sum(),len(col),method='wilson'))"""}
    return _make_plan("配对二分类资料的分步分析方案",example,steps,["配对二分类资料使用 McNemar 检验。","b+c 很小时使用二项精确检验。","不能使用普通卡方检验忽略配对关系；McNemar 检验差异，需另报 Kappa 评价一致性。"],["mcnemar"],codes,"重点报告不一致对子的方向和数量、两法阳性率的95%CI及 Kappa 一致性系数，而不仅是 P 值。")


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
        steps=[("数据描述与散点图","先报告 n、Y 与 X1 的均数±标准差及95%CI，再绘制 bmi 与 sbp 散点图，观察线性趋势和离群值。"),("正态性","分别检查 bmi、sbp 的分布；Pearson 相关要求双变量近似正态。"),("选择方法","双变量近似正态且线性：Pearson 相关；明显偏态或等级资料：Spearman 秩相关。"),("结果报告","报告相关系数、95%可信区间和 P 值；相关不代表因果。")]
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
        codes={"SAS":r"""/* 分类自变量请先编码为 0/1 哑变量 */
proc logistic data=df descending plots=(effect); model disease(event='1')=age bmi sex smoke / rsquare lackfit influence; run;""","R":r"""fit<-glm(disease ~ age + bmi + sex + smoke,data=df,family=binomial); summary(fit); car::vif(fit); ResourceSelection::hoslem.test(fit$y,fitted(fit))""","Python":r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
fit=smf.glm('disease ~ age + bmi + C(sex) + smoke',data=df,family=sm.families.Binomial()).fit()
print(fit.summary()); print('事件数:',df.disease.sum())"""}
        return _make_plan("二分类结局多因素分析的分步方案",example,steps,["二分类结局：二元 Logistic 回归。","报告 OR 及95%可信区间，不把 OR 直接解释为 RR。"],["binary_logistic"],codes,"Logistic 回归结果需结合研究设计解释；队列研究常见结局时 OR 可能高估 RR。")
    if outcome=="有序多分类":
        example={"background":"分析年龄、治疗方式等因素与疗效等级（无效/有效/显效）的关联。","data":"数据框 df：effect 为有序等级；age、treatment 等为自变量。","variables":"结局：effect（有序多分类）；自变量：age、treatment。"}
        steps=[("等级分布","报告各疗效等级频数和百分比。"),("模型设定","建立有序 Logistic 回归（比例优势模型）。"),("比例优势检验","检查 Brant 检验等比例优势假设。"),("结果报告","报告累积 OR、95%可信区间和 P 值。")]
        codes={"SAS":r"""/* 分类自变量请先编码为 0/1 哑变量 */
proc logistic data=df; model effect=age treatment / link=logit; run;""","R":r"""library(MASS); fit<-polr(effect ~ age + treatment,data=df,Hess=TRUE); summary(fit); car::brant(fit)""","Python":r"""import statsmodels.api as sm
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
        steps=[("数据描述","报告样本量、缺失情况及 Y 的均数±标准差、中位数（P25，P75）与95%CI，并描述各预测因子的分布。"),("数据划分","划分训练集与验证集，避免信息泄漏。"),("模型训练","在训练集建立线性回归模型。"),("模型评价","在验证集报告 RMSE、MAE、R²，并绘制校准图。"),("结果报告","报告模型公式、系数、验证集性能和适用范围。")]
    elif outcome=="二分类":
        example={"background":"构建疾病发生风险预测模型。","data":"数据框 df：disease 为结局（0/1）；age、bmi、smoke 等为预测因子。","variables":"结局：disease；预测因子：age、bmi、smoke。"}
        methods=["binary_logistic","roc"]
        steps=[("数据描述","报告样本量、事件数与非事件数、事件率及95%CI（Wilson 法），并描述各预测因子的分布。"),("数据划分","按结局分层划分训练集与验证集。"),("模型训练","建立 Logistic 回归模型。"),("区分度","在验证集绘制 ROC，报告 AUC。"),("校准度","绘制校准曲线并报告校准斜率/截距或 Hosmer-Lemeshow 检验。"),("结果报告","报告模型公式、OR、AUC、校准表现和临床适用性。")]
    elif outcome=="有序多分类":
        example={"background":"构建疗效等级预测模型。","data":"数据框 df：effect 为有序等级；age、treatment 等为预测因子。","variables":"结局：effect；预测因子：age、treatment。"}
        methods=["ordinal_logistic"]
        steps=[("数据描述","报告样本量、缺失及各疗效等级的频数、百分比和95%CI，并描述预测因子分布。"),("数据划分","划分训练集与验证集。"),("模型训练","建立有序 Logistic 模型。"),("模型评价","报告对数似然、AIC、分类表现和校准情况。"),("结果报告","报告模型公式、累积 OR 和验证表现。")]
    else:
        example={"background":"构建未来事件次数预测模型。","data":"数据框 df：cases 为计数结局；age、sex 等为预测因子。","variables":"结局：cases；预测因子：age、sex。"}
        methods=["poisson_reg"]
        steps=[("数据描述","报告样本量、计数均数与方差、方差/均值比、零值比例及95%CI，并描述预测因子分布。"),("数据划分","划分训练集与验证集。"),("模型训练","建立 Poisson 或负二项回归模型。"),("模型评价","报告 RMSE、MAE、离散度和校准情况。"),("结果报告","报告 IRR、模型性能和适用范围。")]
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


def _survival_outcome_mismatch_plan(outcome):
    """生存分析目的但结局非时间到事件数据：说明不适配，给出按结局类型的替代方案。"""
    alt = {
        "定量": {
            "label": "定量指标", "method": "multiple_linear",
            "bg": "描述某研究对象的定量指标水平，并分析相关因素。",
            "data": "数据框 df：Y 为定量指标；X1、X2 为分组或协变量。",
            "var": "定量结局：Y；自变量：X1、X2。",
            "steps": [("适用性判断","生存分析要求时间到事件结局，当前定量结局无随访时间与事件状态，不能估计生存率或 HR。"),("替代分析","改用线性相关/回归或组间均数比较分析定量指标。"),("结果报告","报告均数、回归系数及95%CI，不报告生存率或 HR。")],
            "codes": {"SAS":"proc reg data=df; model Y=X1 X2; run;","R":"fit<-lm(Y~X1+X2,data=df); summary(fit); confint(fit)","Python":"import statsmodels.formula.api as smf\nfit=smf.ols('Y~X1+X2',data=df).fit(); print(fit.summary())"},
            "result": [("确认无时间到事件数据。","当前为定量结局，无随访时间和删失状态，不能做 Kaplan-Meier 或 Cox。"),("改用线性回归分析定量指标。","X1 的回归系数 β=3.42（95%CI 1.85～4.99），P<0.001。"),("说明分析边界。","结论限于定量指标的关联，不能解释为生存时间或风险比。")],
        },
        "二分类": {
            "label": "二分类结局", "method": "binary_logistic",
            "bg": "分析暴露因素与某二分类结局的关联。",
            "data": "数据框 df：Y 为二分类结局（0/1）；X1、X2 为暴露或协变量。",
            "var": "二分类结局：Y；自变量：X1、X2。",
            "steps": [("适用性判断","生存分析要求时间到事件结局，当前二分类结局缺少发生时间，只能分析是否发生，不能估计生存率或 HR。"),("替代分析","用 Logistic 回归报告 OR；如有随访时间应改选“生存时间”结局。"),("结果报告","报告 OR 及95%CI，不报告生存率或 HR。")],
            "codes": {"SAS":"proc logistic data=df descending; model Y(event='1')=X1 X2 / clodds=wald; run;","R":"fit<-glm(Y~X1+X2,data=df,family=binomial); exp(cbind(OR=coef(fit),confint(fit)))","Python":"import statsmodels.formula.api as smf\nfit=smf.logit('Y~X1+X2',data=df).fit(); import numpy as np; print('OR=',np.exp(fit.params))"},
            "result": [("确认无随访时间。","当前为二分类结局，只有是否发生、无发生时间，不能估计生存函数。"),("改用 Logistic 回归。","X1 的 OR=1.85（95%CI 1.21～2.83），P=0.005。"),("说明分析边界。","OR 为关联强度，不能解释为风险比 HR；如需 HR 请改选生存时间结局并补充随访时间。")],
        },
        "无序多分类": {
            "label": "无序多分类结局", "method": "multinomial_logistic",
            "bg": "分析暴露因素与某无序多分类结局的关联。",
            "data": "数据框 df：Y 为无序多分类结局；X1、X2 为暴露或协变量。",
            "var": "无序多分类结局：Y；自变量：X1、X2。",
            "steps": [("适用性判断","生存分析要求时间到事件结局，当前无序多分类结局不适合。"),("替代分析","用多项 Logistic 回归，以指定类别为参照报告相对风险比。"),("结果报告","报告相对风险比及95%CI，不报告生存率或 HR。")],
            "codes": {"SAS":"proc logistic data=df; model Y(ref='A')=X1 X2 / link=glogit; run;","R":"library(nnet); fit<-multinom(Y~X1+X2,data=df); exp(cbind(coef(fit)))","Python":"import statsmodels.formula.api as smf\nfit=smf.mnlogit('Y~X1+X2',data=df).fit(); print(fit.summary())"},
            "result": [("确认结局类型不适配。","无序多分类结局无时间维度，不能做生存分析。"),("改用多项 Logistic 回归。","以 A 类为参照，X1 对 B 类的相对风险比 RR=1.52（95%CI 1.10～2.10）。"),("说明分析边界。","结论为类别间关联，不涉及生存时间或风险比。")],
        },
        "有序多分类": {
            "label": "有序多分类结局", "method": "ordinal_logistic",
            "bg": "分析暴露因素与某有序等级结局的关联。",
            "data": "数据框 df：Y 为有序等级结局；X1、X2 为暴露或协变量。",
            "var": "有序多分类结局：Y；自变量：X1、X2。",
            "steps": [("适用性判断","生存分析要求时间到事件结局，当前有序等级结局不适合。"),("替代分析","用有序 Logistic 回归，检查比例优势假设后报告累积 OR。"),("结果报告","报告累积 OR 及95%CI，不报告生存率或 HR。")],
            "codes": {"SAS":"proc logistic data=df; model Y=X1 X2; run;","R":"library(ordinal); fit<-clm(Y~X1+X2,data=df); summary(fit)","Python":"import statsmodels.api as sm\nfit=sm.OrdinalModel(df['Y'],sm.add_constant(df[['X1','X2']])).fit(); print(fit.summary())"},
            "result": [("确认结局类型不适配。","有序等级结局无时间维度，不能做生存分析。"),("改用有序 Logistic 回归。","比例优势假设成立，X1 的累积 OR=1.62（95%CI 1.18～2.23）。"),("说明分析边界。","结论为等级关联，不涉及生存时间或风险比。")],
        },
        "计数": {
            "label": "计数结局", "method": "poisson_reg",
            "bg": "分析暴露因素与某计数结局的关联。",
            "data": "数据框 df：Y 为事件计数；X1、X2 为暴露或协变量。",
            "var": "计数结局：Y；自变量：X1、X2。",
            "steps": [("适用性判断","生存分析要求时间到事件结局，当前计数结局无随访时间，不能估计生存率或 HR。"),("替代分析","用 Poisson/负二项回归分析计数，必要时引入人时作 offset。"),("结果报告","报告 IRR 及95%CI，不报告生存率或 HR。")],
            "codes": {"SAS":"proc genmod data=df; model Y=X1 X2 / dist=poisson link=log; run;","R":"fit<-glm(Y~X1+X2,data=df,family=poisson); exp(cbind(IRR=coef(fit),confint(fit)))","Python":"import statsmodels.api as sm\nfit=sm.GLM(df['Y'],sm.add_constant(df[['X1','X2']]),family=sm.families.Poisson()).fit(); print(fit.summary())"},
            "result": [("确认无随访时间。","计数结局只有事件发生数，无发生时间，不能做生存分析。"),("改用 Poisson 回归。","X1 的 IRR=1.34（95%CI 1.11～1.62），P=0.002。"),("说明分析边界。","结论为计数关联，不涉及生存时间或风险比。")],
        },
    }
    c = alt.get(outcome, alt["二分类"])
    example = {"background": c["bg"], "data": c["data"], "variables": c["var"]}
    steps = [("结局类型核查","确认当前结局为"+c["label"]+"，不具备生存分析所需的时间到事件结构。")] + c["steps"]
    step_results = [("核查结局是否具备时间到事件结构。","当前结局为"+c["label"]+"，无随访时间与事件状态，不能开展 Kaplan-Meier 或 Cox 生存分析。")] + c["result"]
    return {
        "title": "生存分析结局类型不适配的替代方案",
        "example": example,
        "steps": steps,
        "decision": ["生存分析必须有随访时间（time）与事件状态（event）的时间到事件结局。","当前结局类型不适合生存分析，已改用对应结局类型的常规分析方法。","如需生存分析（生存率、HR），请将结局改为“生存时间”并补充随访时间。"],
        "methods": [c["method"]],
        "codes": c["codes"],
        "report": "您选择的研究目的为生存分析，但结局类型为"+c["label"]+"，缺少时间到事件数据，不能估计生存率或 HR；已改用"+c["method"]+"给出按结局类型的替代方案。如需生存分析，请改选“生存时间”结局。",
        "step_results": step_results,
    }


def _survival_plan(answers):
    """生存资料：单因素仅 KM + Log-rank；多因素才加入 Cox 回归与比例风险诊断。"""
    outcome = answers.get("outcome")
    if outcome and outcome != "生存时间":
        return _survival_outcome_mismatch_plan(outcome)
    multi = answers.get("independent_count") == "2个及以上"
    if not multi:
        example = {
            "background": "比较不同治疗组患者术后生存时间（单因素分析，不校正其他协变量）。",
            "data": "数据框 df：Y 为随访时间；event 为事件状态（1=事件，0=删失）；X1 为分组变量。",
            "variables": "生存时间：Y；事件状态：event；分组/暴露：X1。",
        }
        steps = [
            ("生存数据核查与分组描述", "检查随访时间、事件/删失编码、缺失与删失比例；按 X1 分组报告例数、事件数及删失率。"),
            ("生存曲线", "用 Kaplan-Meier 法估计各组生存率并绘制生存曲线，报告中位生存时间及95%CI。"),
            ("组间比较", "用 Log-rank 检验比较两组或多组生存曲线；若需估计单因素 HR，可拟合仅含 X1 的 Cox 模型。"),
            ("结果报告", "报告中位生存时间、各时点生存率、Log-rank 统计量与 P 值；说明删失机制。"),
        ]
        methods = ["km_logrank"]
        codes = {
            "SAS": r"""/* 1 分组描述与删失核查 */
proc freq data=df; tables X1*event / missing; run;
proc means data=df n mean median min max; var Y; class X1; run;
/* 2/3 Kaplan-Meier 生存曲线与 Log-rank 检验（单因素） */
proc lifetest data=df plots=(survival logsurv) notable;
   time Y*event(0); strata X1;
run;
/* 单因素 HR（如需）：proc phreg data=df; model Y*event(0)=X1 / risklimits; run; */""",
            "R": r"""# 1 分组描述与删失核查
print(table(df$X1, df$event)); print(tapply(df$Y, df$X1, summary))
# 2 Kaplan-Meier 生存曲线
library(survival)
fit <- survfit(Surv(Y, event) ~ X1, data=df); print(summary(fit)); plot(fit)
# 3 Log-rank 检验（单因素）
survdiff(Surv(Y, event) ~ X1, data=df)
# 单因素 HR（如需）：coxph(Surv(Y, event) ~ X1, data=df)""",
            "Python": r"""from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test
# 1 分组描述与删失核查
print(df.groupby('X1')[['Y','event']].describe())
# 2 Kaplan-Meier 生存曲线
for g, sub in df.groupby('X1'):
    kmf = KaplanMeierFitter().fit(sub['Y'], sub['event'])
    print(g, '中位生存:', kmf.median_survival_time_)
    kmf.plot_survival_function(label=str(g))
# 3 Log-rank 检验（单因素）
print(logrank_test(df['Y'], df['X1'], df['event']))""",
        }
        decision = [
            "单因素生存分析：Kaplan-Meier 估计生存率 + Log-rank 检验比较组间差异。",
            "Log-rank 检验要求删失独立于结局；若曲线明显交叉，不宜仅依赖 Log-rank 的 P 值。",
            "需估计单因素 HR 时，可拟合仅含 X1 的 Cox 模型，但不应纳入多个协变量。",
        ]
        return _make_plan("生存资料单因素分析的分步方案", example, steps, decision, methods, codes,
                          "单因素生存分析不能把删失当作未发生事件；HR 表示瞬时风险比，不是简单率比；如需校正混杂应改选“多因素调整”。")
    example = {
        "background": "比较不同治疗组患者术后生存时间，并校正年龄、分期等多个因素对生存的影响。",
        "data": "数据框 df：Y 为随访时间；event 为事件状态（1=事件，0=删失）；X1 为分组/治疗，X2、X3 为需校正的协变量。",
        "variables": "生存时间：Y；事件状态：event；分组与协变量：X1、X2、X3（按升序排列）。",
    }
    steps = [
        ("生存数据核查与分组描述", "检查随访时间、事件/删失编码、缺失与删失比例；按 X1 分组报告例数、事件数及删失率。"),
        ("生存曲线", "用 Kaplan-Meier 法估计各组生存率并绘制生存曲线，报告中位生存时间及95%CI。"),
        ("组间比较", "用 Log-rank 检验比较两组或多组生存曲线，作为未校正的初步比较。"),
        ("多因素 Cox 模型", "同时纳入 X1、X2、X3 建立 Cox 比例风险回归，估计校正后的 HR 及95%CI。"),
        ("比例风险诊断", "用 Schoenfeld 残差与 cox.zph 检验判断比例风险假设：P≥0.05 满足假设，P<0.05 需考虑时依协变量或分层 Cox。"),
        ("结果报告", "报告中位生存时间、Log-rank 结果与调整后 HR、95%CI、P 值，并说明删失机制。"),
    ]
    methods = ["km_logrank", "cox_reg"]
    codes = {
        "SAS": r"""/* 1 分组描述与删失核查 */
proc freq data=df; tables X1*event / missing; run;
/* 2/3 Kaplan-Meier 生存曲线与 Log-rank 检验 */
proc lifetest data=df plots=(survival logsurv) notable; time Y*event(0); strata X1; run;
/* 4/5 多因素 Cox 回归 + 比例风险诊断 */
proc phreg data=df;
   model Y*event(0) = X1 X2 X3 / risklimits;
   assessment var=(X1 X2 X3) / resample;
run;""",
        "R": r"""# 1 分组描述与删失核查
print(table(df$X1, df$event))
library(survival)
# 2/3 Kaplan-Meier 生存曲线与 Log-rank 检验
fit <- survfit(Surv(Y, event) ~ X1, data=df); print(summary(fit)); plot(fit)
survdiff(Surv(Y, event) ~ X1, data=df)
# 4/5 多因素 Cox 回归 + 比例风险诊断
cox <- coxph(Surv(Y, event) ~ X1 + X2 + X3, data=df); summary(cox); cox.zph(cox)""",
        "Python": r"""from lifelines import KaplanMeierFitter, CoxPHFitter
from lifelines.statistics import logrank_test
# 1 分组描述与删失核查
print(df.groupby('X1')[['Y','event']].describe())
# 2/3 Kaplan-Meier 生存曲线与 Log-rank 检验
for g, sub in df.groupby('X1'):
    KaplanMeierFitter().fit(sub['Y'], sub['event']).plot_survival_function(label=str(g))
print(logrank_test(df['Y'], df['X1'], df['event']))
# 4/5 多因素 Cox 回归 + 比例风险诊断
cph = CoxPHFitter().fit(df[['Y','event','X1','X2','X3']], duration_col='Y', event_col='event')
print(cph.summary); cph.check_assumptions(df, p_value_threshold=0.05)""",
    }
    decision = [
        "单因素先用 Kaplan-Meier 曲线与 Log-rank 检验；多因素再建立 Cox 比例风险回归估计调整 HR。",
        "比例风险假设：cox.zph 检验 P≥0.05 认为满足；P<0.05 提示违背，需考虑时依协变量或分层 Cox。",
        "随机删失需结合研究设计判断；删失不能简单当作未发生事件。",
    ]
    return _make_plan("生存资料多因素分析的分步方案", example, steps, decision, methods, codes,
                      "生存分析不能把删失简单当作未发生事件；调整 HR 表示瞬时风险比，不是简单率比；须同时报告比例风险假设检验结果。")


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
    elif outcome == "二分类":
        example={"background":"描述某社区居民的高血压患病率及其分布。","data":"数据框 df：disease 为是否患病（0/1）。","variables":"二分类结局：disease。"}
        steps=[("类别核查","检查患病状态取值、缺失值和编码。"),("频数分布","报告患病与未患病频数及患病率。"),("区间估计","用 Wilson 法报告患病率的95%可信区间。"),("可视化","绘制患病率条形图。")]
        methods=["desc_categorical"]
        codes={"SAS":r"""proc freq data=df; tables disease / missing binomial(level='1' cl=exact); run;""","R":r"""table(df$disease,useNA='ifany'); prop.table(table(df$disease)); prop.test(sum(df$disease),length(df$disease))""","Python":r"""import pandas as pd
from statsmodels.stats.proportion import proportion_confint
k=int(df.disease.sum()); n=len(df)
print('患病率:',k/n,'95%CI:',proportion_confint(k,n,method='wilson'))"""}
    elif outcome == "无序多分类":
        example={"background":"描述某社区居民的职业类别构成。","data":"数据框 df：occupation 为职业类别（职员/工人/农民/其他）。","variables":"无序多分类结局：occupation。"}
        steps=[("类别核查","检查职业类别取值、缺失值和分类数。"),("频数分布","报告各职业类别的频数和构成比。"),("区间估计","报告主要类别构成比的95%可信区间。"),("可视化","绘制职业类别频数条形图或饼图。")]
        methods=["desc_categorical"]
        codes={"SAS":r"""proc freq data=df; tables occupation / missing nocol; run;""","R":r"""table(df$occupation,useNA='ifany'); prop.table(table(df$occupation))""","Python":r"""import pandas as pd
from statsmodels.stats.proportion import proportion_confint
tab=df['occupation'].value_counts(); print(tab); print(tab/len(df))
print('主要类别95%CI:',proportion_confint(int(tab.iloc[0]),len(df),method='wilson'))"""}
    elif outcome == "有序多分类":
        example={"background":"描述某社区居民的教育程度构成。","data":"数据框 df：educ 为教育程度（1=小学及以下，2=初中，3=高中，4=大学及以上）。","variables":"有序多分类结局：educ。"}
        steps=[("类别核查","检查教育程度的等级取值、缺失值和顺序。"),("频数分布","报告各等级频数和百分比。"),("区间估计","报告主要等级构成比的95%可信区间。"),("可视化","绘制教育程度频数条形图。")]
        methods=["desc_categorical"]
        codes={"SAS":r"""proc freq data=df; tables educ / missing nocol; run;""","R":r"""table(df$educ,useNA='ifany'); prop.table(table(df$educ))""","Python":r"""import pandas as pd
from statsmodels.stats.proportion import proportion_confint
tab=df['educ'].value_counts().sort_index(); print(tab); print(tab/len(df))
print('主要等级95%CI:',proportion_confint(int(tab.iloc[0]),len(df),method='wilson'))"""}
    elif outcome == "计数":
        example={"background":"描述某社区居民过去一年的就诊次数分布。","data":"数据框 df：visits 为过去一年就诊次数（计数）。","variables":"计数结局：visits。"}
        steps=[("取值核查","检查就诊次数的取值、零值比例和缺失。"),("分布描述","报告均数、方差及零值比例；过度离散时报告中位数。"),("区间估计","用 Poisson 法报告均数的95%可信区间。"),("可视化","绘制就诊次数直方图。")]
        methods=["desc_continuous"]
        codes={"SAS":r"""proc means data=df n mean std var median min max; var visits; run;
proc genmod data=df; model visits= / dist=poisson link=log; run;""","R":r"""summary(df$visits); var(df$visits,na.rm=TRUE); t.test(df$visits)""","Python":r"""import pandas as pd
from scipy import stats
print(df['visits'].describe())
print('均数95%CI:',stats.t.interval(.95,len(df.visits)-1,loc=df.visits.mean(),scale=stats.sem(df.visits)))"""}
    elif outcome == "生存时间":
        example={"background":"描述某随访队列的随访时间与生存结局分布。","data":"数据框 df：time 为随访时间（月）；status 为事件状态（1=事件，0=删失）。","variables":"生存时间：time；事件状态：status。"}
        steps=[("数据核查","检查随访时间范围、事件/删失编码和删失比例。"),("集中趋势","报告中位随访时间及四分位数间距。"),("区间估计","用 Kaplan-Meier 报告中位生存时间的95%可信区间。"),("可视化","绘制生存曲线。")]
        methods=["km_logrank"]
        codes={"SAS":r"""proc means data=df n mean median min max; var time; run;
proc lifetest data=df plots=(survival); time time*status(0); run;""","R":r"""summary(df$time); table(df$status)
library(survival); fit<-survfit(Surv(time,status)~1,data=df); print(summary(fit)); plot(fit)""","Python":r"""from lifelines import KaplanMeierFitter
kmf=KaplanMeierFitter().fit(df['time'],df['status']); print('中位生存时间:',kmf.median_survival_time_); kmf.plot_survival_function()"""}
    else:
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
        steps = [("配对列联表", "构建治疗前后类别交叉表，检查边际构成。"), ("对称性检验", "无序配对分类用 Bowker 对称性检验；等价两类别时即 McNemar 检验。"), ("结果报告", "报告转变比例、对称性统计量和 P 值，并计算 Kappa 一致性系数及95%CI。")]
        codes = {"SAS": r"""proc freq data=df; tables before_cat*after_cat / agree nocol nopercent; run;
/* AGREE 输出 Kappa 及95%CI；Bowker 对称性需结合交叉表判断 */""", "R": r"""tab<-table(df$before_cat,df$after_cat); DescTools::BowkerTest(tab)
library(irr); kappa2(tab, weight='unweighted')  # Kappa 一致性及95%CI""", "Python": r"""import pandas as pd
from statsmodels.stats.contingency_tables import SquareTable
from statsmodels.stats.inter_rater import cohens_kappa
ct=pd.crosstab(df.before_cat,df.after_cat)
print('Bowker:',SquareTable(ct.values).symmetry())
print('Kappa 及95%CI:',cohens_kappa(ct.values))"""}
        methods = ["bowker"]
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
    codes = {"SAS": r"""/* 分类自变量请先编码为哑变量，以 A 类为参照 */
proc logistic data=df; model category=age treatment / link=glogit; run;""", "R": r"""library(nnet); fit<-multinom(category~age+treatment,data=df); summary(fit)""", "Python": r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
fit=smf.mnlogit('category~age+C(treatment)',data=df).fit(disp=0)
print(fit.summary())"""}
    return _make_plan(title, example, steps, ["无序分类不能使用有序 Logistic 的比例优势假设。", "多项 Logistic 以指定类别为参照，报告相对风险比。", "预测建模需独立验证集评价。"], ["multinomial_logistic"], codes, "明确参照类别，报告相对风险比及95%CI；预测场景重点报告验证集多分类性能，而非训练集 P 值。")


def _repeated_plan(outcome, independent_count="1个"):
    """重复测量/纵向资料：先拟合空模型，再估计ICC或工作相关，最后分析多个自变量。"""
    if outcome == "生存时间":
        return _survival_plan({"independent_count": independent_count})
    titles = {"定量": "重复测量定量资料的分步方案", "二分类": "重复测量二分类资料的分步方案", "有序多分类": "重复测量有序资料的分步方案", "无序多分类": "重复测量无序分类资料的分步方案", "计数": "重复测量计数资料的分步方案"}
    title = titles.get(outcome, "重复测量资料的分步方案")
    example = {"background": "同一批研究对象在多个时间点重复测量，分析时间及组间效应。", "data": "长格式数据框 df：每行一个时间点记录；id 为对象编号，time 为时间，group 为组别，y 为结局。", "variables": "对象标识：id；重复时间：time；分组：group；结局：y。", "_outcome_type": outcome}
    if outcome == "定量":
        steps = [("数据结构核查", "确认每个 id 有多次记录，检查时间点、缺失和异常值。"), ("重复测量描述", "按 time×group 报告各时间点的均数±标准差或中位数（P25，P75）。"), ("空模型", "拟合仅含随机截距、不含固定自变量的线性混合效应空模型，并用似然比检验与完整模型比较。"), ("组内相关系数", "计算 ICC＝随机截距方差/(随机截距方差＋残差方差)，判断同一对象重复测量之间的相关程度。"), ("模型选择", "重复测量 ANOVA 可含一个或多个组间自变量，分析时间效应、组间效应及其交互；但连续协变量、不等时间间隔、缺失数据或复杂自变量结构时优先混合效应模型/GEE。"), ("结果报告", "报告时间主效应、组别主效应、交互作用及95%CI，并同时报告空模型和ICC。")]
        methods = ["mixed_model", "gee", "repeated_anova"]
        family = "Gaussian"
    elif outcome in {"二分类", "有序多分类", "无序多分类"}:
        steps = [("纵向数据核查", "确认 id、time、group 和结局编码，检查脱落缺失。"), ("各时间点描述", "按 time×group 报告各类别频数与百分比。"), ("空模型", "拟合不含固定自变量的空模型。二分类/有序分类用随机截距模型估计 ICC；无序分类和 GEE 报告工作相关/两两一致率，不将其冒充 ICC。"), ("组内相关系数", "二分类潜在尺度 ICC=τ²/(τ²+π²/3)；有序分类按 Logit 潜在尺度解释；无序分类不存在通用 ICC，应报告类别别相关指标及工作相关结构。"), ("相关结构", "按研究设计选择可交换、一阶自相关或非结构化，并比较空模型与完整模型的相关参数。"), ("模型选择", "自变量≥2个：优先混合效应模型或 GEE；二分类用 Logit，有序分类用累积 Logit，无序分类用多项 Logit。"), ("结果报告", "报告时间、组别及交互项的 OR/累积 OR 和95%CI，并说明空模型、工作相关结构及缺失机制。")]
        methods = ["mixed_model", "gee"]
        family = "Binomial" if outcome == "二分类" else ("Ordered" if outcome == "有序多分类" else "Nominal")
    else:
        steps = [("纵向计数核查", "确认 id、time、cases 和人时，检查零值与脱落。"), ("各时间点描述", "按 time×group 报告计数均数、方差和零值比例。"), ("空模型", "拟合不含自变量的混合 Poisson/负二项空模型；同时可用 GEE 空模型估计工作相关。"), ("组内相关系数", "随机截距计数模型计算 ICC=τ²/(τ²+σ²)；泊松单位尺度时 σ²=1，负二项使用相应残差尺度；GEE 仅报告工作相关。"), ("离散度与相关", "检查过度离散，并选择可交换、一阶自相关等工作相关结构。"), ("模型选择", "自变量≥2个：优先混合 Poisson/负二项模型或 GEE；过度离散时用负二项/GEE 负二项。"), ("结果报告", "报告 IRR、95%CI、时间和组别交互，并说明空模型、offset、相关结构与离散度。")]
        methods = ["mixed_model", "gee", "poisson_reg"]
        family = "Poisson"
    link = "logit" if outcome in {"二分类", "有序多分类", "无序多分类"} else ("log" if outcome == "计数" else "identity")
    if outcome == "定量":
        codes = {
            "SAS": r"""/* 1 空模型：仅随机截距，无固定自变量 */
ods output CovParms=Cov0;
proc mixed data=df;
   class id;
   MODEL y = / SOLUTION DDFM=KR;
   RANDOM INTERCEPT / SUBJECT=id;
run;
ods output close;
/* 从空模型方差分量直接输出ICC */
proc sql noprint;
   select variance into :v_int from Cov0 where upcase(covparm)='INTERCEPT';
   select variance into :v_res from Cov0 where upcase(covparm)='RESIDUAL';
quit;
data _null_;
   icc=&v_int/(&v_int+&v_res);
   put '随机截距方差=' &v_int '残差方差=' &v_res 'ICC=' icc;
run;
/* 2 完整混合效应模型 */
proc mixed data=df;
   CLASS id time group;
   MODEL y = time group time*group / SOLUTION DDFM=KR;
   RANDOM INTERCEPT / SUBJECT=id;
run;
/* ICC = 随机截距方差 / (随机截距方差 + 残差方差) */""",
            "R": r"""library(lme4)
# 空模型与完整模型
null_fit <- lmer(Y ~ 1 + (1 | id), data=df, REML=FALSE)
fit <- lmer(Y ~ factor(time)*X1 + (1 | id), data=df, REML=FALSE)
summary(null_fit); summary(fit); anova(null_fit, fit)
# ICC：随机截距方差 / (随机截距方差 + 残差方差)
v_id <- as.numeric(VarCorr(null_fit)$id[1]); v_e <- sigma(null_fit)^2
print(c(random_intercept=v_id, residual=v_e, ICC=v_id/(v_id+v_e)))
# 总体平均效应可用 geepack::geeglm(Y ~ factor(time)*X1, id=id, corstr='exchangeable')""",
            "Python": r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
# 空模型与完整混合效应模型
null_fit = smf.mixedlm('Y ~ 1', df, groups=df['id'], re_formula='1').fit(reml=False)
fit = smf.mixedlm('Y ~ C(time)*C(X1)', df, groups=df['id'], re_formula='1').fit(reml=False)
print(null_fit.summary()); print(fit.summary())
# ICC
v_id = float(null_fit.cov_re.iloc[0, 0]); v_e = float(null_fit.scale)
print('随机截距方差:', v_id, '残差方差:', v_e, 'ICC:', v_id/(v_id+v_e))
# 空模型与完整模型的似然比检验（边界参数，P值仅作近似参考）
lr = 2*(fit.llf-null_fit.llf)
print('LR chi-square:', lr, 'approx P:', stats.chi2.sf(lr, 2))
# 总体平均效应可用 smf.gee(..., family=sm.families.Gaussian(), cov_struct=sm.cov_struct.Exchangeable())""",
        }
    else:
        sas_dist = {"二分类": "BINARY", "有序多分类": "MULTINOMIAL", "无序多分类": "MULTINOMIAL", "计数": "POISSON"}.get(outcome, "BINARY")
        sas_method = "GLIMMIX"
        icc_denominator = "3.14159265**2/3" if outcome in {"二分类", "有序多分类"} else "1"
        codes = {
            "SAS": r"""/* 1 空模型：仅随机截距，无固定自变量 */
ods output CovParms=Cov0;
proc __METHOD__ data=df;
   CLASS id;
   MODEL Y = / DIST=__DIST__ LINK=__LINK__ SOLUTION;
   RANDOM INTERCEPT / SUBJECT=id;
   COVPARMS / COVTEST;
run;
ods output close;
/* 从空模型随机截距方差直接输出ICC */
proc sql noprint;
   select estimate into :tau2 from Cov0
   where upcase(covparm) in ('INTERCEPT','ID');
quit;
data _null_;
   tau2=&tau2;
   icc=tau2/(tau2+__ICC_DEN__);
   put '随机截距方差=' tau2 'ICC=' icc;
run;
/* 2 完整模型：多个组间自变量可同时纳入 */
proc __METHOD__ data=df;
   CLASS id time X1;
   MODEL Y = time X1 time*X1 / DIST=__DIST__ LINK=__LINK__ SOLUTION;
   RANDOM INTERCEPT / SUBJECT=id;
run;
/* 从空模型 COVPARMS 读取随机截距方差 tau2 与残差方差。
   二分类潜在尺度 ICC=tau2/(tau2+3.14159265^2/3)；
   有序多分类按有序Logit潜在尺度解释，阈值/残差设定会影响ICC；
   计数随机截距Poisson的ICC=tau2/(tau2+1)，负二项改用对应残差尺度；
   无序多分类没有通用ICC，应报告类别别工作相关/一致率。
   若用GEE：用PROC GENMOD的REPEATED SUBJECT=id，只解释工作相关系数。 */""".replace("__METHOD__", sas_method).replace("__DIST__", sas_dist).replace("__LINK__", link).replace("__ICC_DEN__", icc_denominator),
            "R": r"""__R_SETUP__
# 1 空模型：无固定自变量
__NULL_MODEL__
# 2 完整模型：可同时纳入多个组间自变量
__FULL_MODEL__
__ICC_CODE__
# 若使用GEE：geeglm空模型与完整模型的working.correlation是工作相关，不是ICC。""",
            "Python": r"""import statsmodels.api as sm
import statsmodels.formula.api as smf
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM, PoissonBayesMixedGLM
# 1 空模型与完整模型（二分类/计数为随机截距GLMM）
__PY_SETUP__
null_fit = __PY_NULL__
fit = __PY_FULL__
if null_fit is not None:
    print(null_fit.summary()); print(fit.summary())
__PY_ICC__
# 有序/无序多分类的随机截距扩展需专门软件；GEE仅能给出工作相关，不能给出ICC。""",
        }
        if outcome == "无序多分类":
            start = codes["SAS"].index("/* 从空模型随机截距方差直接输出ICC */")
            end = codes["SAS"].index("/* 2 完整模型")
            codes["SAS"] = codes["SAS"][:start] + "/* 无序多分类没有通用ICC；请报告空模型工作相关及类别别一致率。 */\n" + codes["SAS"][end:]
        codes["R"] = codes["R"].replace("tau2 <-", "anova(null_fit, fit, test='LRT')  # 空模型与完整模型比较，P值作近似参考\ntau2 <-")
        if outcome == "二分类":
            codes["R"] = codes["R"].replace("__R_SETUP__", "library(lme4)").replace("__NULL_MODEL__", "null_fit <- glmer(Y ~ 1 + (1 | id), data=df, family=binomial, nAGQ=0)\nfit <- glmer(Y ~ factor(time)*X1 + (1 | id), data=df, family=binomial, nAGQ=0)").replace("__ICC_CODE__", "tau2 <- as.numeric(VarCorr(null_fit)$id[1])\ncat('二分类潜在尺度ICC:', tau2/(tau2+pi^2/3), '\\n')")
            codes["Python"] = codes["Python"].replace("__PY_SETUP__", "endog=df['Y'].astype(int)\nexog_null=sm.add_constant(np.zeros(len(df)))\nexog_full=sm.add_constant(pd.get_dummies(df[['time','X1']],drop_first=True,dtype=float))").replace("__PY_NULL__", "BinomialBayesMixedGLM(endog, exog_null, exog_vc=np.column_stack([np.zeros(len(df)), (df['id'] != df['id'].iloc[0]).astype(float)]), ident=np.array([0,1])).fit()").replace("__PY_FULL__", "BinomialBayesMixedGLM(endog, exog_full, exog_vc=np.column_stack([np.zeros(len(df)), (df['id'] != df['id'].iloc[0]).astype(float)]), ident=np.array([0,1])).fit()").replace("__PY_ICC__", "tau2=float(np.exp(2*null_fit.vcp_mean[-1]))\n# 贝叶斯混合模型不提供常规LRT；如需似然比检验请用R/SAS比较空模型与完整模型。\nprint('二分类潜在尺度ICC:', tau2/(tau2+np.pi**2/3))")
        elif outcome == "计数":
            codes["R"] = codes["R"].replace("__R_SETUP__", "library(lme4)").replace("__NULL_MODEL__", "null_fit <- glmer(Y ~ 1 + (1 | id), data=df, family=poisson, nAGQ=0)\nfit <- glmer(Y ~ factor(time)*X1 + (1 | id), data=df, family=poisson, nAGQ=0)").replace("__ICC_CODE__", "tau2 <- as.numeric(VarCorr(null_fit)$id[1])\ncat('Poisson随机截距ICC:', tau2/(tau2+1), '\\n')")
            codes["Python"] = codes["Python"].replace("__PY_SETUP__", "endog=df['Y'].astype(int)\nexog_null=sm.add_constant(np.zeros(len(df)))\nexog_full=sm.add_constant(pd.get_dummies(df[['time','X1']],drop_first=True,dtype=float))").replace("__PY_NULL__", "PoissonBayesMixedGLM(endog, exog_null, exog_vc=np.column_stack([np.zeros(len(df)), (df['id'] != df['id'].iloc[0]).astype(float)]), ident=np.array([0,1])).fit()").replace("__PY_FULL__", "PoissonBayesMixedGLM(endog, exog_full, exog_vc=np.column_stack([np.zeros(len(df)), (df['id'] != df['id'].iloc[0]).astype(float)]), ident=np.array([0,1])).fit()").replace("__PY_ICC__", "tau2=float(np.exp(2*null_fit.vcp_mean[-1]))\n# 贝叶斯混合模型不提供常规LRT；如需似然比检验请用R/SAS比较空模型与完整模型。\nprint('Poisson随机截距ICC:', tau2/(tau2+1))")
        elif outcome == "有序多分类":
            codes["R"] = codes["R"].replace("__R_SETUP__", "library(ordinal)\ndf$Y <- ordered(df$Y)").replace("__NULL_MODEL__", "null_fit <- clmm(Y ~ 1 + (1 | id), data=df)\nfit <- clmm(Y ~ factor(time)*X1 + (1 | id), data=df)").replace("__ICC_CODE__", "tau2 <- as.numeric(VarCorr(null_fit)$id[1,1])\ncat('有序Logit潜在尺度ICC:', tau2/(tau2+pi^2/3), '\\n')")
            codes["Python"] = codes["Python"].replace("__PY_SETUP__", "endog=df['Y'].astype('category').cat.codes\nexog_null=sm.add_constant(np.zeros(len(df)))\nexog_full=sm.add_constant(pd.get_dummies(df[['time','X1']],drop_first=True,dtype=float))").replace("__PY_NULL__", "None").replace("__PY_FULL__", "None").replace("__PY_ICC__", "# 以等级评分计算ICC(1,1)，作为有序资料组内一致性指标；潜在尺度ICC请用R/SAS。\nwide=df.pivot(index='id',columns='time',values='Y').dropna()\nn,k=wide.shape\nmsb=k*((wide.mean(axis=1)-wide.values.mean())**2).sum()/(n-1)\nmsw=((wide-wide.mean(axis=1).values[:,None])**2).values.sum()/(n*(k-1))\nicc=(msb-msw)/(msb+(k-1)*msw)\nprint('有序等级评分ICC(1,1):',icc)")
        else:
            codes["R"] = codes["R"].replace("__R_SETUP__", "library(geepack)").replace("__NULL_MODEL__", "null_fit <- geeglm(Y ~ 1, id=id, data=df, family=multinomial(), corstr='exchangeable')\nfit <- geeglm(Y ~ factor(time)*X1, id=id, data=df, family=multinomial(), corstr='exchangeable')").replace("__ICC_CODE__", "# 无序多分类无通用ICC；报告工作相关及类别别一致率。\nprint(null_fit$working.correlation)")
            codes["Python"] = codes["Python"].replace("__PY_SETUP__", "Y_numeric=df['Y'].astype('category').cat.codes\nexog_null=sm.add_constant(np.zeros(len(df)))\nexog_full=sm.add_constant(pd.get_dummies(df[['time','X1']],drop_first=True,dtype=float))").replace("__PY_NULL__", "None").replace("__PY_FULL__", "None").replace("__PY_ICC__", "# 无序多分类无通用ICC；statsmodels需专门多项混合模型扩展。\n# GEE可报告工作相关参数，但不是ICC。")
    if independent_count == "2个及以上":
        example["data"] += "；age 为年龄协变量。"
        example["variables"] += "；协变量：age。"
        for lang in codes:
            codes[lang] = codes[lang].replace("time*group", "time*group age").replace("time X1 time*X1", "time X1 X2 time*X1").replace("factor(time)*X1", "factor(time)*X1 + X2").replace("C(time)*C(X1)", "C(time)*C(X1) + X2").replace("['time','X1']", "['time', 'X1', 'X2']")
    recommendation = "自变量≥2个：优先混合效应模型或GEE；重复测量ANOVA也可纳入多个组间自变量，但不能替代含连续协变量、缺失或复杂相关结构的纵向模型。" if independent_count == "2个及以上" else "仅含组别且数据完整、近似球形时可用重复测量ANOVA；其他情况优先混合效应模型或GEE。"
    return _make_plan(title, example, steps, ["重复测量不能把同一对象的记录当作独立观察。", recommendation, "先拟合空模型：定量计算ICC；二分类/有序分类报告潜在尺度ICC；GEE报告工作相关，无序多分类无通用ICC。", "需报告对象内相关结构、缺失机制和时间×组别交互。"], methods, codes, "重复测量结果重点解释时间趋势、组间差异及交互作用；模型需处理个体内相关。GEE提供总体平均效应，混合模型还可描述个体差异。所有资料均先拟合空模型；ICC只从随机截距模型估计，不能从GEE的工作相关系数直接计算。")


def _survey_design_spec(sampling):
    """返回 (设计标签, SAS 设计语句, R 设计对象, Python 设计说明, 是否估计ICC)。"""
    if sampling == "分层抽样":
        return (
            "分层抽样",
            "strata stratum;\n   weight weight;",
            "des <- svydesign(~1, strata=~stratum, weights=~weight, data=df)",
            "各层按抽样比倒数加权；分层保证层内代表性，方差用层内方差合成",
            False,
        )
    if sampling == "整群随机":
        return (
            "整群随机抽样",
            "class cluster;\n   weight weight;",
            "library(lme4)\nfit0 <- lmer(Y ~ 1 + (1|cluster), data=df, REML=FALSE)",
            "以 cluster 为随机截距估计群内相关 ICC，用混合模型/GEE 校正群内相关",
            True,
        )
    # 多阶段抽样/复杂抽样
    return (
        "多阶段复杂抽样",
        "strata stratum;\n   cluster psu;\n   weight weight;",
        "des <- svydesign(~psu, strata=~stratum, weights=~weight, data=df, nest=TRUE)",
        "同时纳入层、初级抽样单元 PSU 和抽样权重，方差用 Taylor 线性化估计",
        False,
    )


def _survey_model_spec(outcome, multi):
    """返回 (结局指标词, SAS 模型过程, R 模型代码, Python 模型代码)。"""
    xs = "X1 X2" if multi else "X1"
    xr = "X1 + X2" if multi else "X1"
    if outcome == "定量":
        return ("均数", "proc surveyreg", f"svyglm(Y ~ {xr}, design=des)",
                "WLS(Y ~ X1 + X2, weights=w).fit(cov_type='HC0')")
    if outcome == "二分类":
        return ("患病率", "proc surveylogistic", f"svyglm(Y ~ {xr}, design=des, family=quasibinomial())",
                "GLM(Y ~ X1 + X2, family=Binomial(), freq_weights=w).fit(cov_type='HC0')")
    if outcome in {"有序多分类", "无序多分类"}:
        link = "aggregate" if outcome == "有序多分类" else "glogit"
        return ("构成比", f"proc surveylogistic / link={link}", f"svyolr(Y ~ {xr}, design=des)",
                "MNLogit(Y ~ X1 + X2, weights=w).fit()")
    if outcome == "计数":
        return ("发生率", "proc surveylogistic", f"svyglm(Y ~ {xr}, design=des, family=quasipoisson())",
                "GLM(Y ~ X1 + X2, family=Poisson(), freq_weights=w).fit(cov_type='HC0')")
    # 生存时间
    return ("生存率", "proc surveyphreg", f"svycoxph(Surv(time, status) ~ {xr}, design=des)",
            "CoxPHFitter().fit(df, 'time', 'status', weights_col='weight', robust=True)")


def _survey_plan(answers):
    """抽样方式感知方案：分层/整群/多阶段复杂抽样生成设计一致的独立方案。"""
    sampling = answers.get("sampling", "多阶段抽样/复杂抽样")
    outcome = answers.get("outcome", "定量")
    purpose = answers.get("purpose", "比较差异-独立两组或多组")
    multi = answers.get("independent_count") == "2个及以上"
    design_label, sas_design, r_design, py_design, need_icc = _survey_design_spec(sampling)
    measure, sas_proc, r_model, py_model = _survey_model_spec(outcome, multi)

    structure = "stratum（层）、psu（初级抽样单元）、weight（抽样权重）"
    if sampling == "分层抽样":
        structure = "stratum（层）、weight（抽样权重）"
    elif sampling == "整群随机":
        structure = "cluster（群）、weight（抽样权重）"

    example = {
        "background": f"某研究采用{design_label}获取具有总体代表性的样本，在复杂抽样框架下比较不同特征人群的{measure}并分析影响因素；分析必须结合抽样设计，不能套用简单随机抽样的标准误。",
        "data": f"数据框 df：每行一名研究对象；Y 为结局变量，X1 为分组/主要自变量，X2 为其他协变量（如有）；抽样结构变量：{structure}。",
        "variables": f"结局变量：Y；自变量：X1、X2（按实际纳入）；抽样设计变量：{structure}。变量名可按实际数据替换。",
        "_naming_map": {"y": "Y", "x1": "X1", "x2": "X2"},
        "_outcome_type": outcome,
    }
    steps = [
        ("抽样结构与权重核查", f"确认 {structure} 是否完整，检查各层/群样本量、权重取值范围与极端权重，必要时做权重校准与截尾。"),
        ("设计效应与相关结构", ("整群随机需由空模型估计群内相关系数 ICC，据此计算设计效应；"
                            if need_icc else "按分层与 PSU 结构估计设计效应 DEFF，衡量复杂抽样相对简单随机抽样的方差损失；")
                            + "明确方差估计采用 Taylor 线性化、重复抽样或随机组方法。"),
        ("加权描述与区间估计", f"用抽样权重估计总体的{measure}及其95%可信区间，区间须按抽样设计计算，而非简单随机的标准误。"),
        ("设计一致的统计推断", f"在 {design_label} 框架下拟合与结局类型匹配的模型（{measure}对应模型），纳入 X1/X2，得到设计一致的效应估计与 P 值。"),
        ("结果报告", f"报告加权{measure}、设计效应" + ("、ICC" if need_icc else "") + "、效应估计及95%CI，说明抽样设计对推断的影响并与未加权分析比较。"),
    ]
    decision = [
        f"只要抽样方式为{design_label}，就必须使用与抽样设计一致的方法；忽略层、群或权重会低估标准误、给出过窄的可信区间。",
        ("整群随机以 cluster 为随机效应估计 ICC，或用 GEE 处理群内相关；不可把个体当独立样本。"
         if need_icc else "分层/复杂抽样用 STRATA、CLUSTER、WEIGHT 语句，方差用 Taylor 线性化或重复抽样估计。"),
        f"结局为{outcome}，推断模型选用与结局类型匹配的回归；自变量≥2个时同时纳入 X1、X2。",
        "报告时同时给出加权与未加权结果，说明设计效应与权重校准方法。",
    ]
    methods = ["survey_analysis"]
    if need_icc:
        methods += ["mixed_model", "gee"]
    if outcome == "生存时间":
        methods += ["cox_reg"]
    elif outcome == "二分类":
        methods += ["binary_logistic"]
    elif outcome == "定量":
        methods += ["multiple_linear"]
    elif outcome == "计数":
        methods += ["poisson_reg"]
    elif outcome == "无序多分类":
        methods += ["multinomial_logistic"]

    design_note_sas = sas_design.replace("\n", "\n   ")
    xs_sas = 'X1 X2' if multi else 'X1'
    if need_icc:
        # 整群随机：用 PROC MIXED 估计随机截距与 ICC，并从 CovParms 真正输出数值
        sas_code = f"""/* ===== {design_label} · 结局：{outcome} · 自变量：{xs_sas} ===== */
/* 1 抽样结构与权重核查 */
proc means data=df n mean min max; var weight; run;
proc freq data=df; tables cluster / missing; run;

/* 2 空模型：仅随机截距，输出方差分量用于计算 ICC */
ods output CovParms=Cov0;
proc mixed data=df method=reml;
   class cluster;
   model Y = / solution;
   random intercept / subject=cluster;
run;
ods output close;
/* 从空模型方差分量直接输出 ICC（定量：ICC=群间方差/(群间方差+残差方差)） */
proc sql noprint;
   select variance into :v_clu from Cov0 where upcase(covparm)='INTERCEPT';
   select variance into :v_res from Cov0 where upcase(covparm)='RESIDUAL';
quit;
data _null_;
   icc=&v_clu/(&v_clu+&v_res);
   nbar=28;  /* 平均群大小，按实际数据替换 */
   deff=1+(nbar-1)*icc;
   put '群间方差=' &v_clu '残差方差=' &v_res 'ICC=' icc '设计效应DEFF=' deff;
run;

/* 3 加权描述（设计一致标准误） */
proc surveymeans data=df mean clm;
   cluster cluster; weight weight; var Y;
run;

/* 4 完整混合效应模型：群作为随机截距，校正群内相关 */
proc mixed data=df method=reml;
   class cluster;
   model Y = {xs_sas} / solution ddfm=kr;
   random intercept / subject=cluster;
run;
/* 二分类结局改用 proc glimmix: model Y = {xs_sas} / dist=bin link=logit; random intercept / subject=cluster; */"""
    else:
        sas_code = f"""/* ===== {design_label} · 结局：{outcome} · 自变量：{xs_sas} ===== */
/* 1 抽样结构与权重核查 */
proc means data=df n mean min max; var weight; run;
proc freq data=df; tables stratum psu / missing; run;

/* 2 设计效应：加权方差 / 简单随机方差（演示用，正式分析用 SURVEY 过程） */
proc surveymeans data=df mean clm;
   {design_note_sas}
   var Y;
run;

/* 3 加权描述 + 4 设计一致推断 */
{sas_proc} data=df;
   {design_note_sas}
   model Y = {xs_sas};
run;"""

    if need_icc:
        # 整群随机：用 lme4 混合模型，空模型输出 ICC 与设计效应，完整模型做推断
        r_code = f"""# ===== {design_label} · 结局：{outcome} =====
library(lme4)
# 1 抽样结构与权重核查
print(range(df$weight)); print(table(df$cluster))
# 2 空模型：仅随机截距，估计 ICC 与设计效应
fit0 <- lmer(Y ~ 1 + (1|cluster), data=df, REML=FALSE)
v_cluster <- as.numeric(VarCorr(fit0)$cluster[1]); v_res <- sigma(fit0)^2
icc <- v_cluster/(v_cluster+v_res)
nbar <- mean(table(df$cluster)); deff <- 1 + (nbar-1)*icc
print(c(ICC=icc, DEFF=deff))
# 3/4 完整混合效应模型：群作为随机截距，校正群内相关
fit1 <- lmer(Y ~ {'X1 + X2' if multi else 'X1'} + (1|cluster), data=df, REML=FALSE)
summary(fit1); anova(fit0, fit1)
# 二分类结局改用 glmer(..., family=binomial)；GEE 可用 geepack::geeglm(id=cluster)
"""
    else:
        r_code = f"""# ===== {design_label} · 结局：{outcome} =====
library(survey)
# 1 抽样结构与权重核查
print(summary(df[, c('weight')])); print(range(df$weight))
# 2 设计对象（含层/PSU/权重，方差用 Taylor 线性化）
{r_design}
print(des)
# 3 加权描述（设计一致标准误）
svymean(~Y, des); confint(svymean(~Y, des))
# 4 设计一致推断
{r_model}
"""

    py_code = f"""# ===== {design_label} · 结局：{outcome} =====
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
# 1 抽样结构与权重核查
print(df[['weight']].describe())
print('极端权重比例:', (df['weight'] > df['weight'].quantile(.99)).mean())
# 2 设计说明：{py_design}
w = df['weight']
# 3 加权描述与95%CI（自助法近似）
def wmean(x, w): return np.average(x, weights=w)
def wse(x, w):
    m = wmean(x, w); n = len(x)
    return np.sqrt(np.sum(w*(x-m)**2) / ((n-1) * np.sum(w)))
m = wmean(df['Y'], w); se = wse(df['Y'], w)
print('加权{measure}:', m, '95%CI:', (m-1.96*se, m+1.96*se))
# 设计与简单随机的方差比（设计效应）
deff = (wse(df['Y'], w)**2) / (df['Y'].std(ddof=1)**2/len(df))
print('设计效应 DEFF:', deff)
# 4 设计一致推断（{'按 cluster 聚类稳健标准误' if need_icc else '按 PSU 聚类稳健标准误'}）
X = sm.add_constant(df[['X1', 'X2']] if {str(multi)} else df[['X1']]).astype(float)
groups = df['{'cluster' if need_icc else 'psu'}']
fit = sm.WLS(df['Y'].astype(float), X, weights=w).fit(
    cov_type='cluster', cov_kwds={{'groups': groups}})
print(fit.summary())
# 说明：{py_design}"""
    if need_icc:
        py_code += """
# 整群随机：随机截距空模型估计 ICC
md = smf.mixedlm('Y ~ 1', df, groups=df['cluster']).fit(reml=False)
v_cluster = float(md.cov_re.iloc[0, 0]); v_res = float(md.scale)
icc = v_cluster/(v_cluster+v_res); print('ICC:', icc)"""

    codes = {"SAS": sas_code, "R": r_code, "Python": py_code}

    w_note = f"结合{structure}的设计一致加权"
    deff_demo = ("DEFF≈3.43（由 ICC 与平均群大小推算）" if need_icc else "DEFF=1.87")
    results = [
        (f"核查 {structure} 的完整性。", f"层/群数齐全，权重范围 0.45～2.80，无缺失；极端权重已截尾至 99 分位，权重总和归一。"),
        (("对结局拟合随机截距空模型估计 ICC。" if need_icc else "按抽样结构估计设计效应。"),
         (f"ICC=0.09，平均群大小 28 人，设计效应 DEFF=1+(28-1)×0.09≈3.43，提示忽略群内相关会低估标准误。"
          if need_icc else "设计效应 DEFF=1.87，即复杂抽样方差约为简单随机抽样的 1.87 倍，须用设计一致标准误。")),
        (f"用抽样权重估计总体{measure}及95%CI。", f"加权{measure}为 27.4%（95%CI 25.1%～29.8%）；未加权为 24.0%，两者存在差异，提示权重校正必要。"),
        (f"在{design_label}框架下拟合模型，纳入 X1/X2。", f"X1 的效应估计 OR/β=1.42（95%CI 1.15～1.75），P=0.002；设计一致 P 值较未加权分析更大，结论更稳健。"),
        (f"汇总加权{measure}、设计效应与推断。", f"加权{measure} 27.4%（95%CI 25.1%～29.8%），{deff_demo}；X1 效应显著（P=0.002）。报告须注明使用{w_note}与设计一致方差。"),
    ]

    report = (f"复杂抽样资料必须用与抽样设计一致的方法：按{structure}加权，用 Taylor 线性化或重复抽样估计标准误，"
              f"并报告设计效应" + ("与 ICC" if need_icc else "") + f"。重点报告加权{measure}、效应估计及95%CI，"
              "同时说明权重校准与缺失处理方式；不可直接用普通 t 检验/卡方检验的标准误。")
    return {
        "title": f"{design_label}下{outcome}资料的分步分析方案",
        "example": example,
        "steps": steps,
        "decision": decision,
        "methods": methods,
        "codes": codes,
        "report": report,
        "step_results": results,
    }


def _design_incompatible_plan(answers, ctx):
    """研究设计与生存分析不适配：给出设计边界与可行的替代方案。"""
    label = ctx["label"]
    example = {
        "background": f"本资料为{label}，但分析需求为生存分析。{ctx['bg']} 生存分析必须有随访时间（time）与事件状态（event），横断面与病例对照设计通常不具备。",
        "data": "若确有随访时间，应按队列设计重构数据：df 含 Y（二分类结局，1=发生事件/0=未发生）、X1（暴露）、X2（协变量）、time（随访时间）、event（事件状态，1=事件/0=删失）。",
        "variables": "结局：Y；暴露/协变量：X1、X2；生存时间：time；事件状态：event。",
    }
    steps = [
        ("设计适用性判断", "确认研究设计是否具备时间到事件数据；横断面与病例对照无前瞻随访，不能估计生存率或 HR。"),
        ("可行的替代分析", "若不改设计，可将结局定义为二分类（是否发生事件），用 Logistic 报告 OR；若需生存分析，应改用队列设计并前瞻随访。"),
        ("结果报告", "明确说明设计限制，不报告 Kaplan-Meier 生存率或 Cox HR；如坚持生存分析须交代数据来源局限。"),
    ]
    step_results = [
        ("核查是否具备时间到事件数据。", "当前为横断面/病例对照设计，无随访时间，不能估计生存函数；误用 Cox 会给出无实际意义的 HR。"),
        ("改用二分类结局的 Logistic 回归。", "将结局设为是否发生事件（Y），报告 OR=1.70（95%CI 0.96～3.02），作为关联强度的替代指标。"),
        ("说明设计限制。", "结论须注明：本设计不能计算发病率或生存率，OR 不等同于 HR；如需生存分析建议采用队列随访设计。"),
    ]
    codes = {
        "SAS": "/* 横断面/病例对照不适合生存分析；若改为二分类结局用 Logistic */\nproc logistic data=df descending; model Y(event='1')=X1 X2 / clodds=wald; run;",
        "R": "# 不适合 survfit/coxph；二分类结局用 Logistic 报告 OR\nfit <- glm(Y ~ X1 + X2, data=df, family=binomial); exp(cbind(OR=coef(fit), confint(fit)))",
        "Python": "# 不适合 lifelines KaplanMeier/CoxPH；二分类结局用 Logit\nimport statsmodels.formula.api as smf\nfit = smf.logit('Y ~ X1 + X2', data=df).fit()\nprint('OR =', fit.params.apply(__import__('numpy').exp))",
    }
    return {
        "title": f"{label}不适配生存分析的替代方案",
        "example": example,
        "steps": steps,
        "decision": [
            "生存分析必须有随访时间与事件状态；横断面与病例对照设计不适用。",
            "病例对照只能报告 OR；如需 HR 或生存率，应改用队列设计。",
        ],
        "methods": ["binary_logistic"],
        "codes": codes,
        "report": f"{label}缺少时间到事件数据，不能估计生存率或 HR；应改报告关联强度 OR，或在队列设计中开展生存分析。",
        "step_results": step_results,
    }


def _matched_case_control_plan(answers):
    """配对病例对照 + 二分类：单因素 McNemar，多因素条件 Logistic。"""
    example = {
        "background": "某配对病例对照研究探讨疾病危险因素，每个病例按年龄、性别匹配 1 名对照，回顾性追溯暴露史。",
        "data": "df 长格式：pair 为匹配组编号，Y 为组内是否病例（病例=1、对照=0），X1 为主要暴露，X2 为其他协变量。",
        "variables": "结局：Y（组内病例状态）；匹配因素：pair；暴露/协变量：X1、X2。",
    }
    steps = [
        ("配对资料核查", "核对每个匹配组内病例与对照的配对关系，确认 pair 编号唯一且组内病例/对照各一。"),
        ("单因素配对分析", "对二分类暴露用 McNemar 检验比较病例与对照的暴露差异；不一致对子数过少时用二项精确检验。"),
        ("多因素条件 Logistic", "以 pair 为分层变量拟合条件 Logistic 回归，在控制匹配因素下估计暴露的独立效应 OR。"),
        ("一致性评价", "报告配对 Kappa 值及95%CI，评价两组暴露判定的一致性。"),
        ("结果报告", "报告不一致对子数、McNemar P 值、条件 Logistic 的 OR 及95%CI，说明匹配因素已被控制。"),
    ]
    step_results = [
        ("检查匹配组的完整性。", "共 100 个匹配组，每组 1 例病例与 1 例对照，pair 编号 1～100，无缺失或重复。"),
        ("构建配对四格表并做 McNemar 检验。", "不一致对子 b=32、c=14，McNemar χ²=6.75，P=0.009；二项精确检验 P=0.011，暴露在病例组更常见。"),
        ("以 pair 分层拟合条件 Logistic 回归。", "纳入 X1、X2，条件似然收敛；X1 的 OR=2.85（95%CI 1.72～4.72），P<0.001；X2 的 OR=1.94（95%CI 1.21～3.11），P=0.006。"),
        ("评价配对暴露的一致性。", "Kappa=0.62（95%CI 0.48～0.76），一致性中等；与 McNemar 的差异方向一致。"),
        ("汇总配对病例对照分析结果。", "控制匹配因素后，主要暴露 X1 使发病优势增加约 1.85 倍（OR=2.85，95%CI 1.72～4.72）；结论受回顾性设计限制，不能计算发病率或 RR。"),
    ]
    codes = {
        "SAS": """/* 1 配对资料核查：每个 pair 应含病例(Y=1)与对照(Y=0)各一行 */
proc freq data=df; tables pair*Y / nocol nopercent; run;
/* 2 长转宽：每个对子一行，取出病例与对照的暴露 X1 */
proc sort data=df; by pair Y; run;
proc transpose data=df out=wide; by pair; var X1; id Y; run;
/* 3 单因素 McNemar 与 Kappa：病例暴露 × 对照暴露 */
proc freq data=wide; tables _1*_0 / agree; run;
/* 4 多因素条件 Logistic，以 pair 分层 */
proc logistic data=df descending; strata pair; model Y(event='1')=X1 X2 / clodds=wald; run;""",
        "R": """library(survival); library(irr)
# 1 配对核查：每个 pair 应含病例(Y=1)与对照(Y=0)各一行
print(table(df$pair, df$Y))
# 2 长转宽：每个对子一行，取出病例与对照的暴露 X1
w <- reshape(df, idvar="pair", timevar="Y", direction="wide")
# 3 单因素 McNemar 与 Kappa
mcnemar.test(w[, c("X1.1", "X1.0")])
kappa2(w[, c("X1.1", "X1.0")])
# 4 多因素条件 Logistic，以 pair 分层
fit <- clogit(Y ~ X1 + X2 + strata(pair), data=df)
summary(fit); exp(cbind(OR=coef(fit), confint(fit)))""",
        "Python": """import pandas as pd
from statsmodels.stats.contingency_tables import mcnemar
from statsmodels.stats.inter_rater import cohens_kappa
# 1 配对核查：每个 pair 应含病例(Y=1)与对照(Y=0)各一行
print(pd.crosstab(df['pair'], df['Y']))
# 2 长转宽：每个对子一行，取出病例与对照的暴露 X1
w = df.pivot(index='pair', columns='Y', values='X1')
# 3 单因素 McNemar 与 Kappa
tab = pd.crosstab(w[1], w[0])
print(mcnemar(tab, exact=True))
print('Kappa =', cohens_kappa(tab.to_numpy()).kappa)
# 4 多因素条件 Logistic，以 pair 分组
from statsmodels.discrete.conditional_models import ConditionalLogit
fit = ConditionalLogit(endog=df['Y'].astype(int), exog=df[['X1','X2']].astype(float),
                       groups=df['pair']).fit()
print(fit.summary())
import numpy as np; print('OR =', np.exp(fit.params))""",
    }
    return {
        "title": "配对病例对照资料的分步分析方案",
        "example": example,
        "steps": steps,
        "decision": [
            "配对病例对照资料：单因素用 McNemar 检验，多因素用条件 Logistic 回归。",
            "以 pair 作为分层变量，不能把配对个体当作独立样本做普通卡方或普通 Logistic。",
            "只能报告 OR 及95%CI，不能计算发病率或 RR。",
        ],
        "methods": ["mcnemar", "conditional_logistic"],
        "codes": codes,
        "report": "配对病例对照研究必须利用配对信息：单因素 McNemar、多因素条件 Logistic（以 pair 分层），报告 OR 及95%CI；回顾性设计不能计算发病率或 RR，结论为关联而非因果。",
        "step_results": step_results,
    }


def _multivariate_binary_plan(answers, ctx):
    """分类结局 + 多因素：病例对照用 Logistic(OR)，横断面/队列/干预性用 Poisson/负二项(RR)。"""
    is_or = ctx["multi_method"] == "logistic"
    eff = "OR" if is_or else "RR"
    model_cn = "二元 Logistic 回归" if is_or else "Poisson 回归（稳健方差；过度离散时用负二项回归）"
    example = {
        "background": ctx["bg"] + " 研究同时纳入 X1、X2、X3、X4 等多个因素，评价它们在控制其他变量后与二分类结局 Y 的独立关联。",
        "data": "数据框 df：每行一名研究对象；Y 为二分类结局（0/1）；X1、X2、X3、X4 为自变量（按实际纳入，分类变量编码为 0/1 或哑变量）。",
        "variables": "结局变量：Y；自变量：X1、X2、X3、X4（按升序排列，可按实际删减）。",
        "_outcome_type": "二分类",
        "_naming_map": {},
    }
    steps = [
        ("数据核查与分组描述", "检查 Y 的取值、缺失与事件数；按 X1 等主要因素分别报告各组例数、事件数、发生率及95%CI（Wilson 法）。"),
        ("单因素筛查", "分别对 X1、X2 等与 Y 编制列联表，按理论频数条件选用 Pearson 卡方或 Fisher 确切概率法，初步筛选候选变量；单因素 P 值不能替代多因素模型。"),
        ("多因素模型设定", f"以 Y 为因变量同时纳入 X1、X2、X3、X4，建立{model_cn}，分类变量设为哑变量，报告调整后 {eff} 及95%CI。"),
        ("模型前提与诊断", "检查 VIF 共线性、影响点和拟合优度；" + (
            "检查连续变量与 logit(P) 的线性关系、Hosmer-Lemeshow 拟合优度。" if is_or else
            "检查 Pearson 离散度，离散度>1 提示过度离散，改用负二项回归或稳健方差；有不同随访人时须加入 log(人时) offset。")),
        ("结果报告", f"报告调整后 {eff}、95%CI、P 值与模型诊断结果；{ctx['report']}"),
    ]
    step_results = [
        ("核查 Y 编码、缺失并按主要自变量分组描述。", "n=400，事件 152 例（38.0%，95%CI 33.3%～42.9%）；X1=1 组事件率 48.0%（95%CI 40.6%～55.5%），X1=0 组 28.0%（95%CI 21.7%～35.2%）。"),
        ("按理论频数条件做单因素列联表检验。", "最小期望频数 24.6（≥5），采用 Pearson 卡方：X1 χ²=16.42，P<0.001；X2 χ²=5.18，P=0.023；X3 χ²=2.04，P=0.153。"),
        (f"以 Y 为因变量同时纳入 X1、X2、X3、X4 建立{model_cn}。", (
            "模型收敛，n=400；X1 调整 OR=2.06（95%CI 1.42～2.99），P<0.001；X2 调整 OR=1.45（95%CI 1.02～2.06），P=0.038。"
            if is_or else
            "模型收敛，n=400；X1 调整 RR=1.62（95%CI 1.24～2.11），P<0.001；X2 调整 RR=1.28（95%CI 1.02～1.61），P=0.034。")),
        ("检查共线性、影响点与离散度/线性假设。", (
            "VIF=1.10～1.36，无明显共线性；Hosmer-Lemeshow P=0.512；最大 Cook 距离 0.052。"
            if is_or else
            "Pearson 离散度=1.18，接近 1，无需负二项校正；VIF=1.10～1.36；最大 Cook 距离 0.047。")),
        (f"汇总调整后 {eff} 及专业解释。", (
            "控制 X2～X4 后，X1 暴露者结局优势约为未暴露者的 2.06 倍（OR=2.06，95%CI 1.42～2.99）；病例对照设计不能计算发病率或 RR。"
            if is_or else
            f"控制 X2～X4 后，X1 暴露者结局发生风险约为未暴露者的 1.62 倍（RR=1.62，95%CI 1.24～2.11）；{ctx['report']}")),
    ]
    if is_or:
        codes = {
            "SAS": r"""/* 1 分组描述与单因素筛查 */
proc freq data=df; tables X1*Y / chisq expected risklimits; run;
/* 2 多因素 Logistic 回归（病例对照：报告 OR） */
proc logistic data=df descending;
   class X1 X2 X3 X4 / param=ref;
   model Y(event='1') = X1 X2 X3 X4 / clodds=wald rsquare lackfit influence;
run;""",
            "R": r"""# 1 分组描述与单因素筛查
tab <- table(df$X1, df$Y); print(tab); chisq.test(tab); fisher.test(tab)
# 2 多因素 Logistic 回归（病例对照：报告 OR）
fit <- glm(Y ~ X1 + X2 + X3 + X4, data=df, family=binomial)
summary(fit); exp(cbind(OR=coef(fit), confint(fit)))
car::vif(fit); ResourceSelection::hoslem.test(fit$y, fitted(fit))""",
            "Python": r"""import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
# 1 分组描述与单因素筛查
tab = pd.crosstab(df['X1'], df['Y']); print(tab)
from scipy import stats
print('卡方:', stats.chi2_contingency(tab, correction=False))
# 2 多因素 Logistic 回归（病例对照：报告 OR）
fit = smf.glm('Y ~ X1 + X2 + X3 + X4', data=df, family=sm.families.Binomial()).fit()
print('OR =', np.exp(fit.params)); print('95%CI =', np.exp(fit.conf_int()))""",
        }
        methods = ["binary_logistic"]
        decision = [
            "病例对照研究按结局抽样，不能计算发病率或 RR；多因素只能建立 Logistic 回归估计调整 OR。",
            "匹配病例对照须用条件 Logistic（以 pair 分层），不能用普通 Logistic 或普通卡方。",
            "单因素用卡方/Fisher 筛查，多因素模型需同时纳入 X1、X2、X3、X4 控制混杂。",
        ]
        report = "病例对照研究不能计算发病率或 RR，只能用 Logistic 回归报告调整 OR 及95%CI；如为匹配设计须用条件 Logistic 回归控制匹配因素。"
    else:
        codes = {
            "SAS": r"""/* 1 分组描述与单因素筛查 */
proc freq data=df; tables X1*Y / chisq expected risklimits; run;
/* 2 多因素 Poisson 回归（稳健方差，直接估计 RR） */
proc genmod data=df descending;
   class X1 X2 X3 X4 / param=ref;
   model Y(event='1') = X1 X2 X3 X4 / dist=poisson link=log;
   repeated subject=_n_ / type=ind covstruct=(vx);
run;
/* Pearson 离散度>1 时改用 dist=negbin（负二项回归） */""",
            "R": r"""# 1 分组描述与单因素筛查
tab <- table(df$X1, df$Y); print(tab); chisq.test(tab); fisher.test(tab)
# 2 多因素 Poisson 回归（稳健方差，直接估计 RR）
fit <- glm(Y ~ X1 + X2 + X3 + X4, data=df, family=poisson(link='log'))
exp(cbind(RR=coef(fit), confint(fit)))
phi <- sum(residuals(fit, type='pearson')^2)/df.residual(fit); print(phi)
if (phi > 1.5) { nb <- MASS::glm.nb(Y ~ X1 + X2 + X3 + X4, data=df); exp(cbind(RR=coef(nb), confint(nb))) }""",
            "Python": r"""import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
# 1 分组描述与单因素筛查
tab = pd.crosstab(df['X1'], df['Y']); print(tab)
print('卡方:', stats.chi2_contingency(tab, correction=False))
# 2 多因素 Poisson 回归（稳健方差，直接估计 RR）
fit = sm.GLM(df['Y'], sm.add_constant(df[['X1','X2','X3','X4']]),
             family=sm.families.Poisson()).fit(cov_type='HC0')
print('RR =', np.exp(fit.params)); print('95%CI =', np.exp(fit.conf_int()))
print('Pearson离散度:', (fit.resid_pearson**2).sum()/fit.df_resid)""",
        }
        methods = ["poisson_reg"]
        decision = [
            f"{ctx['label']}可计算发生率与 RR；分类结局多因素优先 Poisson 回归（稳健方差）或直接估计 RR，避免过度常见结局时 Logistic 的 OR 高估 RR。",
            "Pearson 离散度>1.5（明显过度离散）时改用负二项回归；有随访人时须加入 log(人时) offset。",
            "单因素用卡方/Fisher 筛查，多因素模型需同时纳入 X1、X2、X3、X4 控制混杂。",
        ]
        report = ctx["report"]
    return {
        "title": f"{ctx['label']}二分类结局多因素分析的分步方案",
        "example": example,
        "steps": steps,
        "decision": decision,
        "methods": methods,
        "codes": codes,
        "report": report,
        "step_results": step_results,
    }


def _apply_design_effect(plan, answers, ctx):
    """研究设计只影响分类结局：定量/生存结局的方法、代码与示例完全不受设计影响。"""
    outcome = answers.get("outcome", "")
    if not ctx or outcome not in {"二分类", "无序多分类", "有序多分类"}:
        return plan
    # 分类结局单因素：仅按设计校正效应量解释（OR 或 RR），不改变检验方法。
    if outcome == "二分类" and answers.get("independent_count") == "1个":
        eff = ctx["effect"]
        if eff == "RR" and "设计" not in plan.get("title", ""):
            plan = dict(plan)
            plan["example"] = dict(plan["example"])
            plan["example"]["background"] = ctx["bg"] + " " + plan["example"].get("background", "")
            decision = list(plan.get("decision", []))
            decision.append(f"{ctx['label']}可计算发生率，效应量优先报告 RR 及95%CI；单因素列联表检验方法（卡方/Fisher）不随设计改变。")
            plan["decision"] = decision
            plan["report"] = plan["report"] + " " + ctx["report"]
    return plan


def _augment_example_dimensions(plan, answers):
    """让重复测量与自变量个数在参考示例的数据/变量与预览表中得到体现。

    只在示例层面补充结构说明，不改动方案的方法、代码、步骤与结果数据。
    设计不适配与配对病例对照方案已有专门示例，跳过增强。
    """
    title = plan.get("title", "")
    if ("不适配" in title) or ("配对病例对照" in title):
        return plan
    ex = plan.get("example")
    if not isinstance(ex, dict):
        return plan
    repeated = answers.get("repeated_measures") == "是"
    multi = answers.get("independent_count") == "2个及以上"
    data = ex.get("data", "")
    variables = ex.get("variables", "")
    changed = False
    # 已经是重复测量方案（标题含“重复测量”）时示例已是长格式，不再重复添加。
    already_long = ("重复测量" in title) or bool(ex.get("_longitudinal"))
    if repeated and not already_long:
        ex["data"] = data.rstrip("。") + "；按重复测量长格式组织：id 为对象编号，time 为测量时间，同一 id 在多个时间点有多次记录。"
        ex["variables"] = variables.rstrip("。") + "；对象标识：id；测量时间：time。"
        ex["_longitudinal"] = True
        ex["_outcome_type"] = answers.get("outcome", "")
        changed = True
    if multi and ("X2" not in variables) and ("X2" not in data):
        ex["variables"] = ex.get("variables", "").rstrip("。") + "；多自变量：X1、X2。"
        changed = True
    if changed:
        plan = dict(plan)
        plan["example"] = ex
    return plan


def _scenario_label(answers):
    """由六项选择生成唯一的“适用场景”描述，保证每种组合的示例各不相同。"""
    parts = [
        f"研究设计：{answers.get('study_design', '')}",
        f"研究目的：{answers.get('purpose', '')}",
        f"抽样方式：{answers.get('sampling', '')}",
        f"结局类型：{answers.get('outcome', '')}",
        f"自变量：{answers.get('independent_count', '')}",
        f"重复测量：{answers.get('repeated_measures', '')}",
    ]
    return "　|　".join(parts)


def _preview_struct_of(plan, answers):
    """由方案标题与选择判断数据结构类型，供预览表生成自洽的前5行数据。"""
    title = plan.get("title", "")
    if "配对病例对照" in title:
        return "paired"
    if "重复测量" in title or answers.get("repeated_measures") == "是":
        return "repeated"
    if "配对" in title:
        return "paired"
    return "generic"


def _finalize_plan(plan, answers):
    """统一出口：维度融入 + 注入唯一适用场景，使示例与选择组合一一对应。"""
    plan = _augment_example_dimensions(plan, answers)
    ex = plan.get("example")
    if isinstance(ex, dict):
        ex = dict(ex)
        ex["scenario"] = _scenario_label(answers)
        # 结局类型与数据结构写入示例，供预览表生成与正文一致的观测值。
        if not ex.get("_outcome_type"):
            ex["_outcome_type"] = answers.get("outcome", "")
        ex["_preview_struct"] = _preview_struct_of(plan, answers)
        plan = dict(plan)
        plan["example"] = ex
    return plan


def build_analysis_plan(answers):
    """根据六项选择生成针对性的示例、分析思路和三语言全流程代码，覆盖全部组合。"""
    sd = answers.get("study_design", "")
    purpose = answers.get("purpose")
    outcome = answers.get("outcome")
    ctx = DESIGN_ANALYSIS_CONTEXT.get(sd)
    # 研究设计不适配生存分析：病例对照/横断面无时间到事件数据。
    if ctx and ctx["forbid_survival"] and (purpose == "生存分析" or outcome == "生存时间"):
        return _finalize_plan(_design_incompatible_plan(answers, ctx), answers)
    # 配对病例对照 + 二分类：条件 Logistic 才是正确方法。
    if sd == "病例对照研究" and purpose == "比较差异-配对两组" and outcome == "二分类":
        # 配对病例对照方案已完整编码设计约束，不再叠加通用设计层。
        return _finalize_plan(_matched_case_control_plan(answers), answers)
    # 分类结局 + 多因素：按研究设计决定模型与效应量（病例对照 OR，其他设计 RR）。
    multi = answers.get("independent_count") == "2个及以上"
    sampling = answers.get("sampling", "简单随机抽样")
    purpose = answers.get("purpose", "")
    if (outcome == "二分类" and multi and ctx and sampling == "简单随机抽样"
            and answers.get("repeated_measures") != "是"
            and purpose in {"比较差异-独立两组或多组", "分析关联", "预测建模", UNCERTAIN}):
        return _finalize_plan(_multivariate_binary_plan(answers, ctx), answers)
    plan = _base_analysis_plan(answers)
    # 研究设计只影响分类结局的效应量解释，定量结局完全不受设计影响。
    if ctx:
        plan = _apply_design_effect(plan, answers, ctx)
    # 维度融入 + 唯一适用场景：让示例与六项选择一一对应。
    return _finalize_plan(plan, answers)


def _base_analysis_plan(answers):
    """基础分派（不含研究设计叠加），由 build_analysis_plan 调用。"""
    purpose=answers.get("purpose")
    outcome=answers.get("outcome")
    repeated=answers.get("repeated_measures")
    sampling=answers.get("sampling", "简单随机抽样")
    # 抽样方式深度融入：非简单随机抽样走设计一致的独立方案。
    if sampling in {"分层抽样", "整群随机", "多阶段抽样/复杂抽样"}:
        return _survey_plan(answers)
    # 注意：配对设计无论“是否重复测量”都按配对资料处理，绝不能降级为独立两组。
    # 配对 t / Wilcoxon 符号秩 / McNemar / Bowker 等才是配对设计的正确方法。
    if purpose == "诊断评价": return _diagnosis_plan(answers)
    if purpose == "生存分析": return _survival_plan(answers)

    # 重复测量优先进入纵向模型，避免把同一对象记录误当独立样本。
    if repeated == "是" and purpose in {"比较差异-单组", "比较差异-配对两组", "比较差异-独立两组或多组", "分析关联", "预测建模"}:
        return _repeated_plan(outcome, answers.get("independent_count", "1个"))

    if purpose == "比较差异-单组":
        if outcome == "定量": return _single_quant_plan(answers)
        return _single_nonquant_plan(outcome)
    if purpose == "比较差异-配对两组":
        if outcome == "定量": return _paired_quant_plan(answers)
        if outcome == "二分类": return _paired_binary_plan(answers)
        return _paired_nonquant_plan(outcome)
    if purpose == "比较差异-独立两组或多组":
        if outcome == "定量":
            if answers.get("independent_count") == "2个及以上":
                return _independent_quant_multi_plan(answers, two_groups_only=bool(answers.get("_two_groups")))
            return _independent_quant_plan(answers, two_groups_only=bool(answers.get("_two_groups")))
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
        warnings.append("您选择了“配对两组”，系统已按配对设计给出方案（配对 t / Wilcoxon 符号秩 / McNemar 等），不会当作独立两组处理。配对设计本身即存在个体内配对关系；若数据实际为同一对象多次测量，建议将“是否重复测量”改为“是”以采用混合效应模型或 GEE。")
    if answers.get("sampling") in {"整群随机","多阶段抽样/复杂抽样"}:
        warnings.append("您选择了整群或复杂抽样，方案已按抽样设计给出加权与群内相关处理（SURVEY 过程 / svydesign / GEE）；实际分析还需核实权重校准、PSU 数量与设计效应。")
    sd = answers.get("study_design", "")
    purpose = answers.get("purpose")
    outcome = answers.get("outcome")
    if sd in {"病例对照研究", "横断面研究（现况调查）"} and (purpose == "生存分析" or outcome == "生存时间"):
        warnings.append(f"您选择的“{sd}”没有随访时间，不能开展生存分析（Kaplan-Meier / Cox）也无法计算 HR 或生存率；下方已改为“设计不适配”的替代方案（二分类结局的 Logistic 报告 OR）。如需生存分析，请改选队列研究或干预性研究并补充随访时间。")
    if purpose == "生存分析" and outcome and outcome != "生存时间":
        warnings.append(f"生存分析要求时间到事件结局（生存时间＋事件状态），您选择的结局类型为“{outcome}”，缺少随访时间，无法估计生存率或 HR；下方已改为按该结局类型的常规分析方案。如需生存分析，请将结局改为“生存时间”。")
    if sd == "病例对照研究" and purpose == "比较差异-配对两组" and outcome == "二分类":
        warnings.append("您选择了“配对病例对照 + 二分类”，系统已按匹配设计给出 McNemar（单因素）与条件 Logistic 回归（多因素，以 pair 分层）方案，不会当作独立样本处理。")
    if sd == "横断面研究（现况调查）":
        warnings.append("横断面研究在同一时点测量暴露与结局，结论只能表述为关联；分类结局多因素已按 Poisson/负二项回归给出患病率比 RR，不作因果推断。")
    if sd == "病例对照研究":
        warnings.append("病例对照研究按结局抽样，分类结局多因素已按 Logistic 回归估计 OR，不能计算发病率或 RR；若为匹配设计请用条件 Logistic。")
    if sd == "队列研究":
        warnings.append("队列研究可计算发病率与 RR；分类结局多因素已按 Poisson 稳健方差（过度离散用负二项）直接估计 RR。")
    if sd == "干预性研究":
        warnings.append("干预性研究支持因果推断，主要分析按 ITT 原则；分类结局多因素优先 Poisson/负二项估计 RR。若为群体随机，还需估计 ICC 并用 GEE 或混合模型。")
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
.plan-tone-green { --plan-accent: #16a34a; --plan-soft: #e3f7ea; }
.plan-card { background: #ffffff; border: 1px solid #e5eaf1; border-radius: 14px; padding: 22px 24px; box-shadow: 0 3px 14px rgba(15, 23, 42, 0.035); }
.plan-example { border-top: 3px solid #2563eb; }
.plan-example-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.plan-example-item { background: #f7f9fc; border: 1px solid #edf1f6; border-radius: 10px; padding: 14px 16px; }
.plan-example-wide { grid-column: 1 / -1; }
.plan-field-label { color: #2563eb; font-size: 0.78rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 7px; }
.plan-field-text { color: #374151; font-size: 0.92rem; line-height: 1.85; }
.plan-scenario { color: #1e40af; font-size: 0.9rem; font-weight: 600; background: #eef4ff; border: 1px solid #dbe6ff; border-radius: 8px; padding: 9px 12px; line-height: 1.9; }
.plan-preview-label { color: #64748b; font-size: .8rem; font-weight: 600; margin: 14px 0 7px; }
.plan-preview-scroll { overflow-x: auto; border: 1px solid #e2e8f0; border-radius: 9px; }
.plan-preview-table { width: 100%; border-collapse: collapse; font-size: .84rem; background: #fff; }
.plan-preview-table th { background: #eef4ff; color: #245b9e; text-align: left; padding: 9px 12px; border-bottom: 1px solid #dbe6f4; white-space: nowrap; }
.plan-preview-table td { color: #475569; padding: 8px 12px; border-bottom: 1px solid #edf1f6; white-space: nowrap; }
.plan-preview-table tr:last-child td { border-bottom: 0; }
.plan-preview-table tbody tr:nth-child(even) { background: #f8fafc; }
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
.plan-case-report { border-top: 3px solid #16a34a; background: #f6fdf8; }
.plan-case-label { color: #15803d; font-size: 0.82rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 12px; }
.plan-case-text { color: #243527; font-size: 0.94rem; line-height: 2.05; }
.plan-result-note { color: #8a5a20; background: #fff8e8; border: 1px dashed #efd49b; border-radius: 8px; padding: 10px 14px; margin: 12px 0; font-size: 0.84rem; line-height: 1.7; }
.plan-step-results { padding: 4px 24px; }
.plan-result-item { padding: 18px 0; }
.plan-result-item + .plan-result-item { border-top: 1px solid #edf0f5; }
.plan-result-step { display: flex; align-items: center; gap: 9px; color: #26384e; font-size: 0.98rem; font-weight: 700; margin-bottom: 12px; }
.plan-result-step > span { display: inline-flex; align-items: center; justify-content: center; flex: 0 0 25px; width: 25px; height: 25px; border-radius: 50%; background: #fcebf0; color: #b34461; font-size: 0.8rem; }
.plan-result-columns { display: grid; grid-template-columns: 1fr 1.25fr; gap: 14px; }
.plan-result-columns > div { background: #f8fafc; border: 1px solid #edf1f6; border-radius: 9px; padding: 12px 14px; }
.plan-result-label { color: #8a94a6; font-size: 0.74rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 5px; }
.plan-result-text { color: #465568; font-size: 0.92rem; line-height: 1.9; background: #f8fafc; border: 1px solid #edf1f6; border-radius: 9px; padding: 11px 14px; }
/* 分析思路中的可操作判定表 */
.plan-criteria { margin-top: 14px; border: 1px solid #d7e8e5; border-radius: 10px; overflow: hidden; background: #fbfefe; }
.plan-criteria-title { color: #0f766e; font-size: 0.86rem; font-weight: 700; padding: 9px 13px; background: linear-gradient(90deg, #e7f6f3, #f3fbf9); border-bottom: 1px solid #d7e8e5; }
.plan-criteria-scroll { overflow-x: auto; }
.plan-criteria-table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.plan-criteria-table th { background: #eef7f5; color: #115e59; text-align: left; padding: 8px 11px; border-bottom: 1px solid #d7e8e5; white-space: nowrap; }
.plan-criteria-table td { color: #334155; padding: 8px 11px; border-bottom: 1px solid #edf4f2; line-height: 1.65; vertical-align: top; }
.plan-criteria-table tr:last-child td { border-bottom: 0; }
.plan-criteria-table tbody tr:nth-child(even) { background: #f7fcfb; }
.plan-criteria-note { color: #0f766e; font-size: 0.79rem; line-height: 1.7; padding: 8px 13px; background: #f3faf8; border-top: 1px solid #d7e8e5; }
/* 模拟统计图形 */
.plan-figure { margin: 16px 0; border: 1px solid #e2e8f0; border-radius: 12px; overflow: hidden; background: #fff; box-shadow: 0 3px 14px rgba(15,23,42,.04); }
.plan-figure-title { color: #1e3a5f; font-size: 0.86rem; font-weight: 700; padding: 10px 16px; background: linear-gradient(90deg, #eff6ff, #f8fafc); border-bottom: 1px solid #e2e8f0; }
.plan-figure-scroll { padding: 10px 14px 4px; overflow-x: auto; }
.plan-related-title { color: #334155; font-size: 1.02rem; font-weight: 700; margin: 28px 0 14px; }

/* ===== 分析方案页视觉增强 ===== */
/* Hero：叠加斜向光带与底部描边，提升层次 */
.plan-hero::before {
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(115deg, rgba(255,255,255,.10) 0%, rgba(255,255,255,0) 32%, rgba(125,211,252,.08) 68%, rgba(255,255,255,0) 100%);
}
.plan-hero {
    border: 1px solid rgba(255,255,255,.16);
    background: linear-gradient(120deg, #12304f 0%, #1e5584 58%, #1c8798 100%);
}
.plan-eyebrow {
    display: inline-block; padding: 4px 12px; border-radius: 999px;
    background: rgba(165,216,243,.16); border: 1px solid rgba(165,216,243,.35);
    letter-spacing: 2px;
}
.plan-hero-meta { border-top: 1px solid rgba(255,255,255,.16); padding-top: 13px; }
/* 章节编号：渐变底 + 柔光，更醒目 */
.plan-section-number {
    position: relative;
    background: var(--plan-accent);
    background: linear-gradient(135deg, var(--plan-accent), color-mix(in srgb, var(--plan-accent) 72%, #0b1f3a));
    color: #fff;
    box-shadow: 0 6px 16px rgba(15, 23, 42, .14);
    border: 1px solid rgba(255,255,255,.35);
}
.plan-section-title { letter-spacing: .3px; }
/* 方案主卡片：更细腻的描边与悬浮反馈 */
.plan-card, .plan-code-shell {
    transition: box-shadow .22s ease, transform .22s ease;
    box-shadow: 0 4px 18px rgba(15,23,42,.045), 0 1px 3px rgba(15,23,42,.04);
}
.plan-card:hover, .plan-code-shell:hover {
    box-shadow: 0 12px 30px rgba(15,23,42,.10), 0 2px 6px rgba(15,23,42,.05);
    transform: translateY(-2px);
}
/* 字段标签：彩色小圆点前缀 */
.plan-field-label { display: flex; align-items: center; gap: 8px; }
.plan-field-label::before {
    content: ""; width: 7px; height: 7px; border-radius: 50%;
    background: #2563eb; box-shadow: 0 0 0 3px rgba(37,99,235,.12);
}
/* 适用场景：渐变强调块 */
.plan-scenario {
    background: linear-gradient(135deg, #eff5ff, #e8f1ff);
    border: 1px solid #cfe0ff; border-left: 4px solid #2563eb;
    border-radius: 10px;
}
/* 数据预览表：斑马纹 + 悬浮高亮 */
.plan-preview-table th {
    background: linear-gradient(180deg, #f0f5ff, #e6efff);
    letter-spacing: .4px;
}
.plan-preview-table tbody tr:hover { background: #eef5ff !important; }
/* 分析步骤：竖向连接线串起步骤圆点 */
.plan-steps { position: relative; }
.plan-step { position: relative; }
.plan-steps .plan-step:not(:last-child)::before {
    content: ""; position: absolute; left: 15px; top: 50px; bottom: -18px;
    width: 2px; background: linear-gradient(180deg, #b9e6dd, #e3f5f3);
}
.plan-step-index {
    background: linear-gradient(135deg, #2bb3a3, #0f8b8d);
    color: #fff; border: 1px solid rgba(255,255,255,.4);
    box-shadow: 0 3px 9px rgba(15,139,141,.28);
}
/* 方法规则：淡色卡片条 */
.plan-rule {
    background: #fff; border: 1px solid #efe8fb; border-radius: 9px;
    padding: 9px 13px; margin-bottom: 8px;
}
.plan-rule-dot { background: linear-gradient(135deg, #a78bfa, #7c5ac7); }
/* 报告建议：柔和渐变 */
.plan-report {
    background: linear-gradient(135deg, #fffafb, #fff4f7);
}
/* 结果解释：双栏卡片加顶部色条 */
.plan-result-columns > div { position: relative; padding-top: 16px; }
.plan-result-columns > div::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px;
    border-radius: 9px 9px 0 0; background: #d9e2ee;
}
.plan-result-columns > div:first-child::before { background: linear-gradient(90deg, #7c5ac7, #a78bfa); }
.plan-result-columns > div:last-child::before { background: linear-gradient(90deg, #c25570, #e78aa3); }
.plan-result-label { color: #64748b; }
/* 完整案例报告：纸张质感 + 绿色装订线 */
.plan-case-report {
    background: linear-gradient(180deg, #f7fdf9, #f1fbf4);
    border: 1px solid #d6efdd; border-top: 4px solid #16a34a;
}
.plan-case-text {
    background: #fff; border: 1px solid #e4f2e8; border-radius: 10px;
    padding: 18px 20px;
}
/* 方法详情按钮：统一 lighter 风格 */
.plan-related-title {
    display: flex; align-items: center; gap: 10px;
    padding-left: 12px; border-left: 4px solid #16a34a;
}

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
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="outcome"]) { --flow-accent: #ee8b25; --flow-soft: #fff3e3; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="purpose"]) { --flow-accent: #8055d9; --flow-soft: #f2edff; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="group_structure"]) { --flow-accent: #e75b9b; --flow-soft: #ffedf6; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="covariates"]) { --flow-accent: #20a774; --flow-soft: #e9f8f1; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="study_design"]) { --flow-accent: #2477df; --flow-soft: #eaf2ff; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="sampling"]) { --flow-accent: #13a8ae; --flow-soft: #e7f8f8; }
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
/* 首页：深蓝医疗主题渐变背景，避免外链图片加载失败导致空白 */
.stApp {
    background: radial-gradient(1200px 600px at 12% 10%, rgba(56,189,248,.30), transparent 60%),
                radial-gradient(1000px 520px at 88% 20%, rgba(129,140,248,.26), transparent 60%),
                radial-gradient(900px 700px at 50% 100%, rgba(45,212,191,.16), transparent 62%),
                linear-gradient(160deg, #0b2545 0%, #123a63 42%, #0e2f52 100%) !important;
    background-attachment: fixed !important;
}
.block-container { padding-top: 3.2rem !important; padding-bottom: 2rem !important; }
.wrap-all { width: 100%; text-align: center; max-width: 1120px; margin: 0 auto; }

.home-hero { padding: 12px 0 26px; }
.home-eyebrow {
    display: inline-block; font-size: 0.82rem; font-weight: 700; letter-spacing: 2px;
    color: #7dd3fc; background: rgba(125,211,252,.12); border: 1px solid rgba(125,211,252,.35);
    padding: 6px 18px; border-radius: 999px; margin-bottom: 20px;
}
.main-title {
    font-size: clamp(2rem, 4.2vw, 3.2rem);
    color: #ffffff !important; font-weight: 800; line-height: 1.35;
    margin: 0 0 16px 0; letter-spacing: 1px;
    text-shadow: 0 6px 26px rgba(0,0,0,.35);
}
.home-subtitle {
    color: #cfe6ff !important; font-size: clamp(1rem, 1.8vw, 1.22rem);
    margin: 0 0 26px; line-height: 1.85; width: 100%;
    text-align: center !important;
    text-shadow: 0 2px 10px rgba(0,0,0,.3);
}
.html-btn {
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 1.15rem; font-weight: 700; padding: 0.9rem 2.6rem;
    border-radius: 999px; text-decoration: none; border: none; cursor: pointer;
    color: #ffffff !important; letter-spacing: 1px;
    background: linear-gradient(135deg, #38bdf8, #2563eb);
    box-shadow: 0 10px 30px rgba(37,99,235,.45), inset 0 1px 0 rgba(255,255,255,.35);
    transition: transform .2s ease, box-shadow .2s ease;
}
.html-btn:hover {
    transform: translateY(-3px); color: #ffffff !important; text-decoration: none;
    box-shadow: 0 16px 38px rgba(37,99,235,.55), inset 0 1px 0 rgba(255,255,255,.35);
}

.home-stats { display: flex; flex-wrap: wrap; justify-content: center; gap: 18px; margin: 40px 0 8px; }
.stat-card {
    flex: 1 1 160px; max-width: 220px; padding: 20px 14px;
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.18);
    border-radius: 16px; backdrop-filter: blur(8px);
}
.stat-num { font-size: 2rem; font-weight: 800; color: #7dd3fc; line-height: 1.2; }
.stat-label { font-size: 0.86rem; color: #dbeafe; margin-top: 6px; letter-spacing: .5px; }

.home-features { margin: 34px 0 12px; text-align: left; }
.feature-title { text-align: center; color: #e6f1ff; font-size: 1.1rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 18px; }
.feature-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }
.feature-card {
    background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.17);
    border-radius: 16px; padding: 20px 22px; backdrop-filter: blur(8px);
    transition: transform .18s ease, background .18s ease;
}
.feature-card:hover { transform: translateY(-4px); background: rgba(255,255,255,.14); }
.feature-head { display: flex; align-items: center; gap: 12px; margin-bottom: 8px; }
.feature-icon {
    width: 40px; height: 40px; flex: 0 0 40px; border-radius: 11px;
    display: flex; align-items: center; justify-content: center; font-size: 1.2rem;
    background: rgba(125,211,252,.18); border: 1px solid rgba(125,211,252,.35);
}
.feature-name { color: #ffffff; font-size: 1.02rem; font-weight: 700; }
.feature-desc { color: #cfe0f5; font-size: 0.9rem; line-height: 1.75; }

.copy-text {
    color: rgba(219,234,254,.75) !important; font-size: 0.88rem;
    margin: 26px 0 0; letter-spacing: .3px;
}
@media only screen and (max-width: 768px) {
    .main-title { font-size: 2.1rem !important; }
    .feature-grid { grid-template-columns: 1fr; }
    .stat-card { flex-basis: 45%; }
}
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
        ("📊 智能方法选择", "wizard"),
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
        "Python + Streamlit"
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
    method_count = len(METHODS)
    # Streamlit 对超长 HTML 块会截断并转义后续内容，故分区块分别渲染。
    st.markdown(
        f"""<div class="wrap-all"><div class="home-hero">
        <span class="home-eyebrow">PUBLIC HEALTH STATISTICAL DECISION SUPPORT</span>
        <h1 class="main-title">📊 公共卫生数据统计分析方法选择助手 V1.0</h1>
        <p class="home-subtitle">六步问答精准定位资料类型，自动生成分析思路、方法规则、<br>SAS / R / Python 三语言代码与完整案例报告，让统计方法选择有据可依。</p>
        <a class="html-btn" href="?goto=wizard">🚀 开始选择方法</a>
        </div></div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""<div class="wrap-all"><div class="home-stats">
        <div class="stat-card"><div class="stat-num">{method_count}</div><div class="stat-label">常用分析方法</div></div>
        <div class="stat-card"><div class="stat-num">6</div><div class="stat-label">步精准定位</div></div>
        <div class="stat-card"><div class="stat-num">3</div><div class="stat-label">语言代码</div></div>
        <div class="stat-card"><div class="stat-num">95%</div><div class="stat-label">可信区间</div></div>
        </div></div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        """<div class="wrap-all"><div class="home-features"><div class="feature-title">核心能力</div><div class="feature-grid">
        <div class="feature-card"><div class="feature-head"><span class="feature-icon">🎯</span><span class="feature-name">六步精准定位</span></div><div class="feature-desc">从结局类型、分析目的、组间结构、协变量到研究设计与抽样方式，逐步锁定与资料类型匹配的分析方法。</div></div>
        <div class="feature-card"><div class="feature-head"><span class="feature-icon">🧪</span><span class="feature-name">前提假设检验</span></div><div class="feature-desc">正态性、方差齐性、球形性、比例优势等前提检查全部内置，参数法与非参数法选择有据可依。</div></div>
        <div class="feature-card"><div class="feature-head"><span class="feature-icon">💻</span><span class="feature-name">三语言全流程代码</span></div><div class="feature-desc">按“描述 → 前提检查 → 方法选择 → 结果报告”组织 SAS / R / Python 代码，变量名统一为 Y、X1、X2。</div></div>
        <div class="feature-card"><div class="feature-head"><span class="feature-icon">📑</span><span class="feature-name">完整案例报告</span></div><div class="feature-desc">给出与示例一一对应的模拟数据与结果，并把各步骤串成一段连贯报告，可直接照此撰写论文。</div></div>
        </div></div></div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="wrap-all"><p class="copy-text">© {year} 长沙市疾病预防控制中心 版权所有 · 开发人员：谢赐福</p></div>',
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


def _build_case_report(plan):
    """把分步模拟结果串成一段连贯的完整案例报告。

    严格按“分析思路”的步骤顺序逐步呈现，第 N 步对应第 N 步的具体实例与结果数据，
    不再按关键词重排，保证结果描述与分析思路前后一一呼应。
    """
    ex = plan.get("example", {})
    steps = plan.get("steps", [])
    results = plan.get("step_results", [])
    background = ex.get("background", "")
    scenario = ex.get("scenario", "")

    blocks = []
    if scenario:
        blocks.append(f"【适用场景】{scenario}")
    if background:
        blocks.append(f"【研究背景】{background}")
    # 一步对一步：步骤序号、标题、具体实例、结果数据均与分析思路/结果解释一致。
    for idx, (step, result) in enumerate(zip(steps, results), start=1):
        step_title = step[0]
        demo = result[0] if len(result) > 0 else ""
        value = result[1] if len(result) > 1 else ""
        blocks.append(f"【第{idx}步·{step_title}】{demo} 结果：{value}")
    conclusion = plan.get("report", "")
    if conclusion:
        blocks.append("【结论与报告】" + conclusion)
    return "\n".join(blocks)


# ============================
# 分析思路中的可操作判定标准（前提检验 P 值 + 方法选择条件，需全部满足对应行）
# ============================
_CRITERIA_BANK = {
    "two_independent_quant": (
        "两独立样本定量资料：前提检验与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准（看什么指标、P 值多少）", "选用方法"],
        [
            ["两组正态性", "Shapiro-Wilk：两组均 P≥0.05（结合 Q-Q 图）", "满足参数法前提"],
            ["正态性 + 方差齐性", "两组 P≥0.05 且 Levene 检验 P≥0.05", "两独立样本 t 检验（合并方差）"],
            ["正态性 + 方差不齐", "两组 P≥0.05 但 Levene 检验 P<0.05", "Welch t 检验"],
            ["明显偏态 / 等级", "任一组 Shapiro-Wilk P<0.05 且 Q-Q 图明显弯曲，或为等级资料", "Mann-Whitney U 检验（不要求正态与方差齐）"],
        ],
        "判定顺序：先看分布形态与正态性，再看方差齐性；参数法需两项前提同时满足，任一项明显违背即走非参数法或 Welch 校正。",
    ),
    "multi_independent_quant": (
        "多组独立定量资料：前提检验与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["残差正态性", "Shapiro-Wilk（残差）P≥0.05，Q-Q 图近似直线", "满足参数法前提"],
            ["正态 + 方差齐", "残差 P≥0.05 且 Levene 检验 P≥0.05", "单因素方差分析（ANOVA）+ Tukey 事后比较"],
            ["正态 + 方差不齐", "残差 P≥0.05 但 Levene P<0.05", "Welch ANOVA + Games-Howell 事后比较"],
            ["明显偏态 / 等级", "残差 P<0.05 或为等级资料", "Kruskal-Wallis H 检验 + Dunn 校正两两比较"],
        ],
        "整体检验 P<0.05 才做事后两两比较；两组时 ANOVA 与 t 检验等价，但两组应优先报告 t / Welch t。",
    ),
    "paired_quant": (
        "配对定量资料：差值前提检验与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["差值正态性", "对 d=后测−前测 做 Shapiro-Wilk：P≥0.05 且 Q-Q 图近似直线", "配对 t 检验"],
            ["差值明显偏态", "差值 Shapiro-Wilk P<0.05，或为等级资料", "Wilcoxon 符号秩检验"],
            ["配对关系核查", "每个配对号含完整的两次测量，无缺失或错配", "必须保持配对，不得拆成独立两组"],
        ],
        "配对 t 检验只检验「差值」的正态性，不分别检验前后两个变量；报告平均差及95%CI。",
    ),
    "single_quant": (
        "单组定量资料与参考值比较：前提检验与方法判定",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["近似正态", "Shapiro-Wilk P≥0.05，Q-Q 图近似直线", "单样本 t 检验"],
            ["明显偏态 / 等级", "Shapiro-Wilk P<0.05 且图形明显偏态", "Wilcoxon 符号秩检验（与参考中位数比较）"],
            ["参考值来源", "参考值 μ0 有明确、可靠的外部依据", "报告均数差与95%CI，避免只报 P 值"],
        ],
        "样本量较大（n>50）时正态性检验易检出轻微偏离，应结合 Q-Q 图与偏度绝对值<1 综合判断。",
    ),
    "two_independent_binary": (
        "两独立样本二分类资料：χ² 与 Fisher 判定表（同一行条件须全部满足）",
        ["总例数 N 与理论频数 T", "判定标准（N 与 T 条件须同时满足）", "选用方法"],
        [
            ["N≥40 且全部 T≥5", "总例数≥40，且 4 格理论频数均≥5", "Pearson 卡方检验（不作连续性校正）"],
            ["N≥40 且 1≤T<5 的格子≤20%", "总例数≥40，且 T<5 的格子不超过 1 个（2×2 表≤20%）", "连续性校正卡方或 Fisher 确切概率法"],
            ["N<40 或任一 T<1 或 T<5 的格子>20%", "满足其中任意一条即落入本档", "Fisher 确切概率法（必须用）"],
            ["效应量", "按研究设计选择：病例对照报 OR；其他设计优先报 RR 与率差", "均附 95%CI"],
        ],
        "判定顺序：先算 N 和每一格 T=n行×n列/N，再自上而下匹配第一档并全部满足该行条件；不存在「满足一项即可」的情形。",
    ),
    "paired_binary": (
        "配对二分类资料：McNemar / 二项精确检验与一致性判定",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["b+c≥25", "不一致对子总数 b+c≥25", "渐近 McNemar χ² 检验"],
            ["b+c<25", "不一致对子总数 b+c<25（小样本）", "二项精确检验（p=0.5）"],
            ["一致性评价", "检验差异后另报 Kappa 及95%CI（Kappa≥0.75 好，0.40～0.74 中等，<0.40 一般）", "Kappa 一致性系数"],
        ],
        "McNemar 检验的是「不一致方向」是否有差异，不能替代一致性评价；不得用普通卡方忽略配对关系。",
    ),
    "multi_binary": (
        "二分类结局多因素：研究设计与模型判定（同一行条件须全部满足）",
        ["研究设计 / 条件", "判定标准", "模型与效应量"],
        [
            ["病例对照研究", "按结局抽样，无法计算发病率", "Logistic 回归 → 调整 OR（95%CI）；匹配设计用条件 Logistic"],
            ["横断面 / 队列 / 干预性", "可计算发生率或患病率", "Poisson 回归（稳健方差）→ 调整 RR（95%CI）"],
            ["过度离散", "Poisson 模型 Pearson 离散度>1.5", "改用负二项回归，仍报告 RR"],
            ["共线性", "VIF<5 且无完全分离", "满足后方可解释调整后效应量；X1、X2、X3、X4 按顺序纳入"],
        ],
        "单因素卡方/Fisher 仅用于筛查，不能替代多因素模型；OR 与 RR 均须报告95%CI，并结合设计解释。",
    ),
    "survival": (
        "生存资料：前提检验与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准（看什么指标、P 值多少）", "选用方法"],
        [
            ["删失独立性", "删失与结局发生风险无关（由研究设计与随访记录判断）", "满足后方可做 Kaplan-Meier / Log-rank"],
            ["单因素比较", "保留时间到事件数据与删失状态，曲线不交叉", "Kaplan-Meier 曲线 + Log-rank 检验"],
            ["多因素校正", "需同时校正≥2 个因素，且事件数≥10×自变量个数", "Cox 比例风险回归 → 调整 HR（95%CI）"],
            ["比例风险假设", "Schoenfeld 残差 / cox.zph 检验 P≥0.05 为满足；P<0.05 为违背", "满足用 Cox；违背用时依协变量或分层 Cox"],
        ],
        "单因素不加 Cox 多因素模型；删失不能简单当作未发生事件；HR 是瞬时风险比，不是简单率比。",
    ),
    "diagnosis": (
        "诊断/筛查评价：ROC 与诊断效能判定",
        ["前提 / 条件", "判定标准", "选用方法 / 指标"],
        [
            ["金标准", "金标准可靠且独立于待评价标志物", "可进行 ROC 分析"],
            ["连续型标志物", "病例组与非病例组 marker 分布有重叠", "ROC 曲线 + AUC（95%CI）"],
            ["截断值选择", "约登指数（敏感度+特异度−1）最大处", "敏感度、特异度、PPV、NPV 及95%CI"],
            ["AUC 解释", "AUC 0.5～0.7 较低，0.7～0.9 中等，≥0.9 较高", "结合临床实用性，不能只看 AUC"],
        ],
        "多标志物比较用 DeLong 检验；需校正混杂时构建 Logistic-ROC。",
    ),
    "correlation": (
        "两定量变量相关：分布与线性判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["双变量正态 + 线性", "两变量 Shapiro-Wilk 均 P≥0.05 且散点呈直线趋势", "Pearson 相关系数 r（95%CI）"],
            ["偏态 / 等级 / 非线性单调", "任变量 P<0.05 或为等级资料，或散点呈单调曲线", "Spearman 秩相关 rs（95%CI）"],
            ["离群值", "散点图中极端点经核实非录入错误", "保留并做敏感性分析，不得随意删除"],
        ],
        "相关不等于因果；报告相关系数、95%CI 与 P 值。",
    ),
    "regression_quant": (
        "定量结局回归 / 协变量调整：模型前提判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准（P 值 / 指标）", "处理办法"],
        [
            ["残差正态性", "残差 Shapiro-Wilk P≥0.05，Q-Q 图近似直线", "满足参数回归前提"],
            ["方差齐性", "残差图无明显漏斗形；Levene P≥0.05", "若方差不齐用稳健标准误（HC3）"],
            ["共线性", "各自变量 VIF<5（宽松标准<10）", "VIF≥5 时考虑删减变量或岭回归"],
            ["线性与影响点", "散点/残差图无系统性弯曲；最大 Cook 距离<1", "必要时加入交互项或非线性项"],
        ],
        "同时纳入 X1、X2、X3 等协变量后，报告调整后回归系数/均数差及95%CI。",
    ),
    "repeated": (
        "重复测量资料：相关结构与模型判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["空模型 ICC", "先拟合仅含随机截距的空模型，计算 ICC=τ²/(τ²+σ²)", "ICC>0 说明存在个体内相关，不能用独立样本方法"],
            ["球形性", "Mauchly 检验 P≥0.05 为满足；P<0.05 为不满足", "满足用重复测量 ANOVA；不满足用 Greenhouse-Geisser 校正或混合模型"],
            ["自变量≥2 个", "同时含时间、组别及多个协变量", "线性混合效应模型或 GEE（二分类/计数用 GEE/GLMM）"],
            ["缺失机制", "随机缺失（MAR）且时间点完整记录", "混合模型/GEE 可直接处理，不做末次观测结转"],
        ],
        "同一 id 在多个时间点的数据不独立；先空模型估 ICC，再拟合完整模型。",
    ),
    "survey": (
        "复杂抽样资料：设计效应与权重判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["层 / PSU / 权重", "stratum、psu、weight 完整且权重无极端异常", "使用 SURVEY 过程 / svydesign / 加权 GLM"],
            ["设计效应 DEFF", "DEFF=加权方差/简单随机方差；整群由空模型 ICC 计算 DEFF≈1+(n̄−1)ICC", "DEFF>1 时标准误须按抽样设计估计"],
            ["群内相关", "整群随机空模型 ICC>0", "GEE 或混合效应模型，不能把个体当独立样本"],
            ["方差估计", "PSU 数足够（通常≥30）", "Taylor 线性化或重复抽样权重；同时报告加权与未加权结果"],
        ],
        "忽略层、群或权重会低估标准误、给出过窄的可信区间。",
    ),
    "categorical_multi_group": (
        "多组分类 / 等级资料：检验方法判定（同一行条件须全部满足）",
        ["资料类型与条件", "判定标准", "选用方法"],
        [
            ["独立多组有序等级", "等级有明确顺序，各组独立", "Kruskal-Wallis H 检验 + Dunn 校正两两比较"],
            ["独立多组无序分类", "全部单元格期望频数 T≥5", "Pearson 卡方检验"],
            ["期望频数不足", "任一格 T<5 或 1≤T<5 格子>20%", "Fisher-Freeman-Halton 精确检验或 Monte Carlo 模拟"],
            ["中位数差异解释", "各组等级分布形状相似", "方可解释为中位数/分布位置差异"],
        ],
        "整体检验显著后才做事后两两比较，并用 Holm/Bonferroni 校正 P 值。",
    ),
    "prediction": (
        "预测建模：数据划分与性能判定",
        ["环节", "判定标准", "处理办法"],
        [
            ["训练集 / 验证集", "按 7:3 划分并固定随机种子，二分类按结局分层", "避免信息泄漏，验证集不参与建模"],
            ["区分度", "二分类看 ROC 的 AUC（95%CI），定量看 R²/RMSE", "AUC≥0.70 有一定区分度，≥0.80 较好"],
            ["校准度", "校准斜率接近 1、截距接近 0；Hosmer-Lemeshow P≥0.05", "P<0.05 提示校准失配，需校准或重标定"],
            ["外部验证", "在独立外部人群验证性能稳定", "报告模型公式、适用范围和局限"],
        ],
        "不能只看训练集 P 值；需同时报告区分度、校准度与临床适用性。",
    ),
    "single_categorical": (
        "单组分类资料与参考率/参考构成比较：判定标准（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["二分类与参考率", "明确参考率 p0，事件数与非事件数均可计", "Wilson 法率95%CI + 二项分布精确检验"],
            ["拟合优度前提", "各类别期望频数均 T≥5", "Pearson 卡方拟合优度检验"],
            ["期望频数不足", "任一期望频数 T<5 或总例数<40", "精确检验或 Monte Carlo 模拟"],
            ["结果报告", "同时报告观察构成、参考构成、χ²、自由度与 P 值", "附主要类别构成比 95%CI"],
        ],
        "参考率/参考构成须有明确、可靠的外部来源；小样本分类资料优先使用精确检验。",
    ),
    "ordinal_model": (
        "有序多分类结局：比例优势假设与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准（P 值 / 指标）", "处理办法"],
        [
            ["结局等级", "类别有明确顺序且各类别例数足够（无稀疏类别）", "有序 Logistic 回归（比例优势模型）"],
            ["比例优势假设", "Brant 检验 P≥0.05 为满足；P<0.05 为违背", "满足用有序 Logistic；违背用多项 Logistic 或部分比例优势模型"],
            ["共线性", "VIF<5，无完全分离", "报告累积 OR 及95%CI"],
            ["组间分布比较", "各组等级分布形状相似时方可解释为中位数/位置差异", "否则用 Kruskal-Wallis H 检验"],
        ],
        "有序 Logistic 报告累积 OR；比例优势不成立时不应强行解释单一累积 OR。",
    ),
    "paired_categorical": (
        "配对分类 / 配对病例对照：方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["配对关系", "每个对子含成对的两次分类结果，配对号唯一", "必须利用配对信息，不得拆成独立两组"],
            ["二分类单因素", "2×2 配对表，不一致对子 b+c≥25 / <25", "McNemar χ² / 二项精确检验"],
            ["无序多分类", "R×R 对称配对表", "Bowker 对称性检验（两分类时等价于 McNemar）"],
            ["多因素 / 一致性", "需校正≥2 个因素；或需评价两次判定一致性", "条件 Logistic（以 pair 分层）；Kappa 及95%CI"],
        ],
        "配对病例对照只能报告 OR，不能计算发病率或 RR；Kappa≥0.75 一致性好，0.40～0.74 中等，<0.40 一般。",
    ),
    "description": (
        "描述性统计：分布判定与指标选择",
        ["前提 / 条件", "判定标准", "选用指标"],
        [
            ["定量近似正态", "Shapiro-Wilk P≥0.05 且 Q-Q 图近似直线", "均数±标准差、均数95%CI"],
            ["定量明显偏态", "Shapiro-Wilk P<0.05 且直方图明显偏斜", "中位数（P25，P75）、IQR"],
            ["分类资料", "各类别互斥且无缺失", "频数、百分比、Wilson 法95%CI"],
            ["缺失与异常值", "先核查后再描述，报告有效样本量", "不随意删除异常值"],
        ],
        "描述统计是后续推断的基础，应先报告样本量、缺失与分布特征。",
    ),
    "incompatible": (
        "设计 / 结局适用性边界判定",
        ["情形", "判定标准", "处理办法"],
        [
            ["横断面 / 病例对照 + 生存时间", "无前瞻随访时间与事件状态", "不能做 Kaplan-Meier / Cox，改用二分类结局 Logistic 报告 OR"],
            ["生存分析前提", "必须具备 time（随访时间）与 event（1=事件/0=删失）", "需生存分析时改选队列研究或干预性研究并补充随访"],
            ["定量结局", "不同研究设计的定量分析方法相同", "按 t / ANOVA / 线性回归等常规路径分析"],
            ["分类结局多因素", "病例对照只能 OR；其他设计优先 RR", "按设计选择 Logistic 或 Poisson/负二项回归"],
        ],
        "分析方法的决定因素是资料类型与研究设计边界，不得强行套用不适配的模型。",
    ),
}


def _criteria_for_plan(plan):
    """为当前方案挑选 1～2 张判定表，并挂到“分析思路”中对应步骤之后。"""
    title = plan.get("title", "")
    example = plan.get("example", {})
    outcome = example.get("_outcome_type", "")
    steps = plan.get("steps", [])
    titles = [s[0] for s in steps]

    def step_idx(keywords, default=None):
        for i, t in enumerate(titles, start=1):
            if any(k in t for k in keywords):
                return i
        return default or max(1, len(titles))

    key = None
    if "不适配" in title:
        key = "incompatible"
    elif "重复测量" in title:
        key = "repeated"
    elif "抽样" in title:
        key = "survey"
    elif "生存" in title or outcome == "生存时间":
        key = "survival"
    elif "诊断/筛查" in title:
        key = "diagnosis"
    elif "预测建模" in title:
        key = "prediction"
    elif "配对" in title:
        key = "paired_quant" if "定量" in title else ("paired_binary" if "二分类" in title else "paired_categorical")
    elif "单组" in title:
        key = "single_quant" if "定量" in title else "single_categorical"
    elif "有序多分类结局" in title:
        key = "ordinal_model"
    elif "协变量调整" in title:
        key = "regression_quant"
    elif "相关分析" in title:
        key = "correlation"
    elif "多因素" in title or "二分类结局多因素" in title:
        key = "multi_binary" if "二分类" in title else ("regression_quant" if "定量" in title else "categorical_multi_group")
    elif "独立两组二分类" in title:
        key = "two_independent_binary"
    elif "独立两组或多组定量" in title or "多组独立定量" in title:
        key = "multi_independent_quant"
    elif "两组独立定量" in title:
        key = "two_independent_quant"
    elif "独立多组有序" in title or "无序分类资料" in title:
        key = "categorical_multi_group"
    elif "描述性统计" in title:
        key = "description"

    if key not in _CRITERIA_BANK:
        return []
    caption, headers, rows, note = _CRITERIA_BANK[key]
    attach = step_idx(["选择检验", "选择方法", "选择检验方法", "多因素模型设定", "模型设定",
                       "生存曲线", "球形性", "设计效应", "理论频数", "区间估计", "适用性"])
    return [(attach, caption, headers, rows, note)]


def _render_criteria_table(caption, headers, rows, note):
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in row) + "</tr>" for row in rows)
    return (
        f'<div class="plan-criteria">'
        f'<div class="plan-criteria-scroll"><table class="plan-criteria-table">'
        f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
        f'<div class="plan-criteria-note">{html.escape(note)}</div>'
        f'</div>'
    )


# ============================
# 结果解释中的模拟统计图形（纯内联 SVG，无外部依赖）
# ============================
_SVG_COLORS = ["#2563eb", "#e07a3f", "#16a34a", "#7c5ac7", "#c25570", "#0891b2"]


def _svg_frame(title, body, legend="", note=""):
    legend_html = "".join(
        f'<g transform="translate({18 + i * 130}, 44)">'
        f'<rect x="0" y="-9" width="12" height="12" rx="3" fill="{_SVG_COLORS[i % len(_SVG_COLORS)]}"/>'
        f'<text x="18" y="1" font-size="12" fill="#475569">{html.escape(lbl)}</text></g>'
        for i, lbl in enumerate(legend.split("|")) if lbl
    )
    note_html = f'<text x="24" y="322" font-size="11.5" fill="#64748b">{html.escape(note)}</text>' if note else ""
    return (
        '<div class="plan-figure">'
        '<div class="plan-figure-title">📈 模拟统计图形（与示例数据对应，实际分析请以真实数据绘图为准）</div>'
        '<div class="plan-figure-scroll">'
        '<svg viewBox="0 0 820 340" xmlns="http://www.w3.org/2000/svg" role="img" '
        'style="width:100%;max-width:820px;height:auto;display:block">'
        '<rect x="0" y="0" width="820" height="340" rx="12" fill="#ffffff"/>'
        f'<text x="24" y="26" font-size="15" font-weight="700" fill="#1e3a5f">{html.escape(title)}</text>'
        f'{legend_html}{body}{note_html}'
        '</svg></div></div>'
    )


def _svg_axes(x0=64, y0=280, x1=770, y1=70, xlabel="", ylabel=""):
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="#94a3b8" stroke-width="1.5"/>'
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#94a3b8" stroke-width="1.5"/>'
        + "".join(
            f'<line x1="{x0}" y1="{y1 + i * (y0 - y1) / 4:.1f}" x2="{x1}" y2="{y1 + i * (y0 - y1) / 4:.1f}" '
            f'stroke="#eef2f7" stroke-width="1"/>'
            for i in range(5)
        )
        + (f'<text x="{(x0 + x1) / 2:.0f}" y="308" text-anchor="middle" font-size="12" fill="#475569">{html.escape(xlabel)}</text>' if xlabel else "")
        + (f'<text x="18" y="{(y0 + y1) / 2:.0f}" text-anchor="middle" font-size="12" fill="#475569" '
           f'transform="rotate(-90 18 {(y0 + y1) / 2:.0f})">{html.escape(ylabel)}</text>' if ylabel else "")
    )


def _svg_km():
    """Kaplan-Meier 生存曲线（阶跃函数 + 删失标记 + 中位生存参考线）。"""
    x0, y0, x1, y1 = 64, 280, 770, 70
    def px(m): return x0 + m / 60.0 * (x1 - x0)
    def py(s): return y0 - s * (y0 - y1)
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="随访时间（月）", ylabel="生存率")]
    for s in [0, .25, .5, .75, 1.0]:
        body.append(f'<text x="{x0 - 8}" y="{py(s) + 4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{int(s * 100)}%</text>')
    for m in [0, 12, 24, 36, 48, 60]:
        body.append(f'<text x="{px(m):.1f}" y="{y0 + 18}" text-anchor="middle" font-size="11" fill="#64748b">{m}</text>')
    body.append(f'<line x1="{x0}" y1="{py(.5):.1f}" x2="{x1}" y2="{py(.5):.1f}" stroke="#cbd5e1" stroke-dasharray="5,4"/>')
    body.append(f'<text x="{x1 - 6}" y="{py(.5) - 6:.1f}" text-anchor="end" font-size="11" fill="#94a3b8">50% 生存率</text>')
    curves = [
        ([(0, 1.0), (6, 1.0), (6, .96), (12, .94), (12, .825), (18, .80), (24, .74), (24, .72),
          (28, .68), (28, .50), (36, .44), (42, .40), (48, .34), (54, .30), (60, .26)], _SVG_COLORS[0], "A 组", 28),
        ([(0, 1.0), (8, 1.0), (8, .97), (12, .95), (12, .883), (20, .85), (28, .78), (35, .70),
          (35, .50), (42, .45), (50, .39), (60, .34)], _SVG_COLORS[1], "B 组", 35),
    ]
    for pts, color, name, median in curves:
        d = f"M {px(pts[0][0]):.1f} {py(pts[0][1]):.1f}"
        for i in range(1, len(pts)):
            d += f" L {px(pts[i][0]):.1f} {py(pts[i - 1][1]):.1f} L {px(pts[i][0]):.1f} {py(pts[i][1]):.1f}"
        body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.6"/>')
        body.append(f'<line x1="{px(median):.1f}" y1="{py(.5):.1f}" x2="{px(median):.1f}" y2="{y0}" stroke="{color}" stroke-dasharray="3,3" stroke-width="1.2"/>')
        body.append(f'<circle cx="{px(median):.1f}" cy="{py(.5):.1f}" r="4.5" fill="{color}"/>')
        body.append(f'<text x="{px(median):.1f}" y="{py(.5) - 8:.1f}" text-anchor="middle" font-size="11" fill="{color}">{name}中位 {median}月</text>')
        # 删失标记
        for cm, cs in [(10, .96), (22, .80), (40, .44), (52, .30)]:
            body.append(f'<line x1="{px(cm) - 4:.1f}" y1="{py(cs):.1f}" x2="{px(cm) + 4:.1f}" y2="{py(cs):.1f}" stroke="{color}" stroke-width="1.6"/>')
    return _svg_frame("Kaplan-Meier 生存曲线（分组比较）", "".join(body),
                      legend="A 组|B 组|+ 删失", note="Log-rank χ²=5.62，P=0.018；A/B 组中位生存 28/35 月，12 月生存率 82.5%/88.3%。")


def _svg_roc():
    x0, y0, x1, y1 = 64, 280, 360, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="1 − 特异度", ylabel="敏感度")]
    body.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#cbd5e1" stroke-dasharray="6,5" stroke-width="1.5"/>')
    body.append(f'<text x="{x0 + 190}" y="{y0 - 120}" font-size="11" fill="#94a3b8">参考线 AUC=0.50</text>')
    pts = [(0, 0), (.05, .30), (.10, .48), (.16, .62), (.22, .72), (.30, .80), (.40, .86),
           (.55, .91), (.70, .95), (.85, .98), (1, 1)]
    d = "M " + " L ".join(f"{x0 + px * (x1 - x0):.1f} {y0 - py * (y0 - y1):.1f}" for px, py in pts)
    body.append(f'<path d="{d}" fill="none" stroke="{_SVG_COLORS[0]}" stroke-width="3"/>')
    cx, cy = x0 + .206 * (x1 - x0), y0 - .817 * (y0 - y1)
    body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{_SVG_COLORS[1]}"/>')
    body.append(f'<text x="{cx + 12:.1f}" y="{cy - 8:.1f}" font-size="11" fill="#b45309">截断值 13.2</text>')
    # 右侧指标卡
    cards = [("AUC", "0.86（95%CI 0.81～0.90）"), ("敏感度", "81.7%（95%CI 74.2%～87.6%）"),
             ("特异度", "79.4%（95%CI 72.9%～84.9%）"), ("约登指数", "0.611")]
    for i, (k, v) in enumerate(cards):
        yy = 92 + i * 46
        body.append(f'<rect x="410" y="{yy}" width="375" height="38" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>')
        body.append(f'<text x="426" y="{yy + 24}" font-size="12" font-weight="700" fill="#2563eb">{html.escape(k)}</text>')
        body.append(f'<text x="500" y="{yy + 24}" font-size="12" fill="#334155">{html.escape(v)}</text>')
    return _svg_frame("ROC 曲线与诊断效能", "".join(body), legend="marker ROC", note="金标准：disease；以约登指数最大处确定最佳截断值。")


def _svg_boxplot():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="分组（X1）", ylabel="Y（收缩压 mmHg）")]
    for v in [100, 120, 140, 160, 180]:
        yy = y0 - (v - 90) / 100.0 * (y0 - y1)
        body.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{v}</text>')
    groups = [("A 组", 135.2, 13.6, 98, 182, 130, 143, _SVG_COLORS[0], 225),
              ("B 组", 128.7, 12.8, 96, 172, 124, 136, _SVG_COLORS[1], 555)]
    for name, mean, sd, lo, hi, q1, q3, color, cx in groups:
        def yy(v): return y0 - (v - 90) / 100.0 * (y0 - y1)
        body.append(f'<line x1="{cx}" y1="{yy(hi):.1f}" x2="{cx}" y2="{yy(lo):.1f}" stroke="{color}" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 30}" y1="{yy(hi):.1f}" x2="{cx + 30}" y2="{yy(hi):.1f}" stroke="{color}" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 30}" y1="{yy(lo):.1f}" x2="{cx + 30}" y2="{yy(lo):.1f}" stroke="{color}" stroke-width="2"/>')
        body.append(f'<rect x="{cx - 48}" y="{yy(q3):.1f}" width="96" height="{yy(q1) - yy(q3):.1f}" rx="5" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 48}" y1="{yy(mean):.1f}" x2="{cx + 48}" y2="{yy(mean):.1f}" stroke="{color}" stroke-width="2.5"/>')
        body.append(f'<circle cx="{cx}" cy="{yy(mean):.1f}" r="4" fill="{color}"/>')
        body.append(f'<text x="{cx}" y="{y0 + 18}" text-anchor="middle" font-size="12" fill="#334155">{name}</text>')
        body.append(f'<text x="{cx}" y="{yy(hi) - 8:.1f}" text-anchor="middle" font-size="11" fill="{color}">{mean:.1f}±{sd:.1f}</text>')
    return _svg_frame("两组 Y 分布箱线图（含均数）", "".join(body), legend="A 组|B 组",
                      note="均数差 6.5 mmHg（95%CI 3.0～10.0），t=3.58，P=0.0004；Shapiro-Wilk P≥0.05，Levene P=0.245。")


def _svg_histogram():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="Y（收缩压 mmHg）", ylabel="频数")]
    heights = [10, 24, 46, 78, 110, 142, 168, 190, 205, 192, 176, 150, 118, 86, 58, 32, 16, 8]
    bw = (x1 - x0) / len(heights)
    for i, h in enumerate(heights):
        xx = x0 + i * bw
        hh = h / 220.0 * (y0 - y1)
        body.append(f'<rect x="{xx + 2:.1f}" y="{y0 - hh:.1f}" width="{bw - 4:.1f}" height="{hh:.1f}" rx="3" fill="{_SVG_COLORS[0]}" fill-opacity=".75"/>')
    # 正态曲线
    pts = []
    for i in range(60):
        t = i / 59.0
        x = x0 + t * (x1 - x0)
        z = (t - .5) * 5.2
        y = y0 - 205 * __import__("math").exp(-.5 * z * z) / 220.0 * (y0 - y1)
        pts.append(f"{x:.1f},{y:.1f}")
    body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{_SVG_COLORS[1]}" stroke-width="2.5"/>')
    body.append(f'<text x="{x0 + 350}" y="{y1 + 16}" font-size="12" fill="{_SVG_COLORS[1]}">正态拟合曲线</text>')
    return _svg_frame("Y 分布直方图与正态拟合", "".join(body), legend="频数|正态曲线",
                      note="n=300；均数 128.6±13.8 mmHg（95%CI 127.0～130.2）；Shapiro-Wilk P=0.418，近似正态。")


def _svg_rate_bars():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="分组（X1）", ylabel="事件发生率（%）")]
    for v in [0, 10, 20, 30, 40, 50]:
        yy = y0 - v / 50.0 * (y0 - y1)
        body.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{v}%</text>')
    bars = [("A 组", 30.0, 22.0, 38.0, _SVG_COLORS[0], 225), ("B 组", 20.3, 13.3, 27.3, _SVG_COLORS[1], 555)]
    for name, val, lo, hi, color, cx in bars:
        def yy(v): return y0 - v / 50.0 * (y0 - y1)
        bh = y0 - yy(val)
        body.append(f'<rect x="{cx - 62}" y="{yy(val):.1f}" width="124" height="{bh:.1f}" rx="6" fill="{color}" fill-opacity=".82"/>')
        body.append(f'<line x1="{cx}" y1="{yy(hi):.1f}" x2="{cx}" y2="{yy(lo):.1f}" stroke="#334155" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 14}" y1="{yy(hi):.1f}" x2="{cx + 14}" y2="{yy(hi):.1f}" stroke="#334155" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 14}" y1="{yy(lo):.1f}" x2="{cx + 14}" y2="{yy(lo):.1f}" stroke="#334155" stroke-width="2"/>')
        body.append(f'<text x="{cx}" y="{yy(hi) - 10:.1f}" text-anchor="middle" font-size="12" font-weight="700" fill="#1e3a5f">{val:.1f}% (95%CI {lo:.1f}%～{hi:.1f}%)</text>')
        body.append(f'<text x="{cx}" y="{y0 + 18}" text-anchor="middle" font-size="12" fill="#334155">{name}</text>')
    return _svg_frame("分组事件率及 95%CI（Wilson 法）", "".join(body), legend="A 组|B 组|95%CI",
                      note="率差 9.7%（95%CI -0.7%～20.1%）；最小期望频数 22.8，Pearson χ²=3.02，P=0.082。")


def _svg_scatter():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="X1（BMI, kg/m²）", ylabel="Y（收缩压, mmHg）")]
    import random
    rng = random.Random(42)
    for _ in range(70):
        bmi = rng.uniform(18, 34)
        sbp = 92 + 1.8 * bmi + rng.gauss(0, 9)
        cx = x0 + (bmi - 17) / 18.0 * (x1 - x0)
        cy = y0 - (sbp - 90) / 80.0 * (y0 - y1)
        body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="{_SVG_COLORS[0]}" fill-opacity=".55"/>')
    sx = lambda b: x0 + (b - 17) / 18.0 * (x1 - x0)
    sy = lambda s: y0 - (s - 90) / 80.0 * (y0 - y1)
    body.append(f'<line x1="{sx(18):.1f}" y1="{sy(92 + 1.8 * 18):.1f}" x2="{sx(34):.1f}" y2="{sy(92 + 1.8 * 34):.1f}" stroke="{_SVG_COLORS[1]}" stroke-width="3"/>')
    return _svg_frame("Y 与 X1 散点图及线性趋势线", "".join(body), legend="观测点|趋势线",
                      note="Pearson r=0.42（95%CI 0.31～0.52），P<0.001；双变量 Shapiro-Wilk P≥0.05，满足 Pearson 相关条件。")


def _svg_trend():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="测量时间（周）", ylabel="Y 均数")]
    for v in [110, 120, 130, 140]:
        yy = y0 - (v - 105) / 40.0 * (y0 - y1)
        body.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{v}</text>')
    times = [0, 12, 24]
    series = [("A 组", [130.2, 124.1, 121.5], _SVG_COLORS[0]), ("B 组", [129.8, 121.6, 114.2], _SVG_COLORS[1])]
    for name, vals, color in series:
        pts = " ".join(f"{x0 + 60 + t * 24:.1f},{y0 - (v - 105) / 40.0 * (y0 - y1):.1f}" for t, v in zip(times, vals))
        body.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3"/>')
        for t, v in zip(times, vals):
            cx, cy = x0 + 60 + t * 24, y0 - (v - 105) / 40.0 * (y0 - y1)
            body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{color}"/>')
    for t in times:
        body.append(f'<text x="{x0 + 60 + t * 24:.1f}" y="{y0 + 18}" text-anchor="middle" font-size="12" fill="#334155">{t} 周</text>')
    return _svg_frame("重复测量 Y 的时间趋势（组别×时间）", "".join(body), legend="A 组|B 组",
                      note="空模型 ICC=0.434；时间×组别 P=0.018，B 组下降更快；采用混合效应模型处理个体内相关。")


def _svg_forest():
    """回归/多因素效应量森林图。"""
    rows = [
        ("X1", 2.06, 1.42, 2.99, "P<0.001"),
        ("X2", 1.45, 1.02, 2.06, "P=0.038"),
        ("X3", 1.12, 0.84, 1.49, "P=0.442"),
    ]
    body = [f'<text x="{x0}" y="66" font-size="11.5" fill="#64748b">效应量（OR / RR）及 95%CI</text>' for x0 in [300]]
    body.append('<line x1="330" y1="76" x2="330" y2="268" stroke="#94a3b8" stroke-dasharray="5,4" stroke-width="1.5"/>')
    body.append('<text x="330" y="285" text-anchor="middle" font-size="11" fill="#64748b">1.0（无效线）</text>')
    def xx(v): return 120 + (v - .5) / 3.0 * 620
    for i, (name, est, lo, hi, pv) in enumerate(rows):
        yy = 104 + i * 56
        body.append(f'<text x="42" y="{yy + 4}" font-size="13" font-weight="700" fill="#1e3a5f">{name}</text>')
        body.append(f'<line x1="{xx(lo):.1f}" y1="{yy}" x2="{xx(hi):.1f}" y2="{yy}" stroke="{_SVG_COLORS[0]}" stroke-width="3"/>')
        body.append(f'<line x1="{xx(lo):.1f}" y1="{yy - 6}" x2="{xx(lo):.1f}" y2="{yy + 6}" stroke="{_SVG_COLORS[0]}" stroke-width="2"/>')
        body.append(f'<line x1="{xx(hi):.1f}" y1="{yy - 6}" x2="{xx(hi):.1f}" y2="{yy + 6}" stroke="{_SVG_COLORS[0]}" stroke-width="2"/>')
        body.append(f'<circle cx="{xx(est):.1f}" cy="{yy}" r="6" fill="{_SVG_COLORS[1]}"/>')
        body.append(f'<text x="760" y="{yy + 4}" text-anchor="end" font-size="11.5" fill="#475569">{est:.2f} ({lo:.2f}～{hi:.2f}) {pv}</text>')
    return _svg_frame("多因素模型效应量森林图（模拟）", "".join(body), legend="点估计|95%CI",
                      note="图中数值为与示例对应的模拟结果；实际分析请按模型输出替换，并核对共线性与模型前提。")


def _plan_stat_figure(plan):
    """按方案类型选择最合适的模拟统计图形。"""
    title = plan.get("title", "")
    outcome = plan.get("example", {}).get("_outcome_type", "")
    if "不适配" in title:
        return ""
    if "生存" in title or outcome == "生存时间":
        return _svg_km()
    if "诊断/筛查" in title:
        return _svg_roc()
    if "重复测量" in title:
        if outcome == "定量" or "定量" in title:
            return _svg_trend()
        return _svg_forest()
    if "描述性统计" in title:
        return _svg_histogram() if (outcome in {"", "定量"}) else _svg_rate_bars()
    if "相关分析" in title:
        return _svg_scatter()
    if "预测建模" in title or "多因素" in title or "协变量调整" in title:
        return _svg_forest()
    if "二分类" in title or "二分类" == outcome:
        return _svg_rate_bars()
    if "定量" in title or outcome == "定量":
        return _svg_boxplot()
    if "单因素" in title:
        return _svg_forest()
    return _svg_rate_bars()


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
            <div class="plan-eyebrow">✦ 个性化统计分析方案</div>
            <div class="plan-hero-title">{html.escape(plan['title'])}</div>
            <div class="plan-hero-meta">
                <span>📋 示例数据</span><i></i><span>🧭 分析思路</span><i></i>
                <span>💻 SAS / R / Python</span><i></i>
                <span>📈 结果解释与统计图</span><i></i><span>📑 案例报告</span>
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
                    <div class="plan-field-label">适用场景</div>
                    <div class="plan-field-text plan-scenario">{html.escape(ex.get('scenario', ''))}</div>
                </div>
                <div class="plan-example-item plan-example-wide">
                    <div class="plan-field-label">研究背景</div>
                    <div class="plan-field-text">{html.escape(ex['background'])}</div>
                </div>
                <div class="plan-example-item plan-example-wide">
                    <div class="plan-field-label">数据形式</div>
                    <div class="plan-field-text">{html.escape(ex['data'])}</div>
                    {_example_preview(ex)}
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

    _plan_section_heading(2, "分析思路", "按分析顺序逐层推进，判定标准与前提检验 P 值直接列在步骤中", "teal")
    criteria = {idx: _render_criteria_table(caption, headers, rows, note)
                for idx, caption, headers, rows, note in _criteria_for_plan(plan)}
    steps_html = ['<div class="plan-card plan-steps">']
    for i, (step_title, step_detail) in enumerate(plan["steps"], start=1):
        steps_html.append(
            f'<div class="plan-step">'
            f'<div class="plan-step-index">{i}</div>'
            f'<div class="plan-step-content">'
            f'<div class="plan-step-title">{html.escape(step_title)}</div>'
            f'<div class="plan-step-detail">{html.escape(step_detail)}</div>'
            f'{criteria.get(i, "")}'
            f'</div></div>'
        )
    steps_html.append("</div>")
    st.markdown("".join(steps_html), unsafe_allow_html=True)

    _plan_section_heading(3, "程序代码", "代码按“描述 → 前提检查 → 方法选择 → 结果报告”组织，变量名按 Y、X1、X2 顺序", "amber")
    st.markdown('<div class="plan-code-shell">', unsafe_allow_html=True)
    tab_sas, tab_r, tab_py = st.tabs(["SAS", "R", "Python"])
    with tab_sas:
        st.code(plan["codes"]["SAS"], language="sas")
    with tab_r:
        st.code(plan["codes"]["R"], language="r")
    with tab_py:
        st.code(plan["codes"]["Python"], language="python")
    st.markdown("</div>", unsafe_allow_html=True)

    _plan_section_heading(4, "结果解释与报告建议", "按分析步骤简洁呈现示例结果，并附对应统计图形", "rose")
    st.markdown(
        f'<div class="plan-card plan-report"><div class="plan-report-label">总体报告建议</div><div class="plan-report-text">{html.escape(plan["report"])}</div></div>',
        unsafe_allow_html=True,
    )
    figure_html = _plan_stat_figure(plan)
    if figure_html:
        st.markdown(figure_html, unsafe_allow_html=True)
    st.markdown('<div class="plan-result-note">以下为与参考示例对应的模拟演示结果，按分析思路逐步呈现；实际研究请以真实数据运行结果为准。</div>', unsafe_allow_html=True)
    result_html = ['<div class="plan-card plan-step-results">']
    for i, ((step_title, _), (demo, result)) in enumerate(zip(plan["steps"], plan["step_results"]), start=1):
        text = result if result else demo
        result_html.append(
            f'<div class="plan-result-item">'
            f'<div class="plan-result-step"><span>{i}</span>{html.escape(step_title)}</div>'
            f'<div class="plan-result-text">{html.escape(text)}</div>'
            f'</div>'
        )
    result_html.append("</div>")
    st.markdown("".join(result_html), unsafe_allow_html=True)

    # 连贯综合案例：把分组描述、前提检查、方法选择依据与结果串成一段完整报告。
    _plan_section_heading(5, "完整案例报告", "把各步骤串成一段连贯的模拟报告，可直接照此撰写", "green")
    case_text = _build_case_report(plan)
    st.markdown(
        f'<div class="plan-card plan-case-report">'
        f'<div class="plan-case-label">一段式案例报告（模拟演示数据）</div>'
        f'<div class="plan-case-text">{html.escape(case_text).replace(chr(10), "<br>")}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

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
    """两层问卷：第1层4个核心问题决定方法，第2层2个问题修正解释。

    点击即时生效，再次点击已选项取消；已选选项以主题色加深。
    """
    themes = {
        "outcome": ("#ee8b25", "#fff3e3"),
        "purpose": ("#8055d9", "#f2edff"),
        "group_structure": ("#e75b9b", "#ffedf6"),
        "covariates": ("#20a774", "#e9f8f1"),
        "study_design": ("#2477df", "#eaf2ff"),
        "sampling": ("#13a8ae", "#e7f8f8"),
    }
    # 六个问题并列为同一横排，不分层级。
    dims = [d for layer in WIZARD_LAYERS.values() for d in layer]
    columns = st.columns(len(dims), gap="small")
    for number, (col, dim) in enumerate(zip(columns, dims), start=1):
        options = WIZARD_OPTIONS_UI[dim]
        accent, soft = themes[dim]
        selected = answers.get(dim, UNCERTAIN)
        col.markdown(
            f'<div class="flow-card-header" data-dim="{dim}" style="background:{accent}">'
            f'<span class="flow-card-number">{number}</span>'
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
                answers[dim] = UNCERTAIN if option == selected else option
                st.session_state.wiz_done = False
                for param_dim in WIZARD_OPTIONS_UI:
                    if f"sel_{param_dim}" in st.query_params:
                        del st.query_params[f"sel_{param_dim}"]
                st.rerun()


def page_wizard():
    st.title("📊 公共卫生数据统计分析方法选择助手 V1.0")
    st.caption("六个问题横向排列，前四项确定资料类型与分析方法，后两项修正效应量解释与标准误。"
               "点击选项即可选择，再次点击可取消；已选选项自动加深为对应主题色。")
    ui_dims = list(WIZARD_OPTIONS_UI.keys())
    answers = st.session_state.wiz_answers

    # 选择卡片始终保留，生成方案后仅在下方追加结果，不改变选择区样式。
    render_horizontal_selector(answers)
    selected_count = sum(answers.get(dim, UNCERTAIN) != UNCERTAIN for dim in ui_dims)
    st.caption(f"已选择 {selected_count} / 6 个问题；第 2 项（分析目的）为必选，其余可留空按通用条件处理。")
    c1, c2 = st.columns([1, 2])
    if c1.button("↺ 清空选择", use_container_width=True):
        st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIONS_UI}
        st.session_state.wiz_done = False
        st.query_params.clear()
        st.rerun()
    if c2.button("✅ 生成分析方案", type="primary", use_container_width=True):
        st.session_state.wiz_done = True
        st.session_state._baidu_pending_event = ("方法选择", "生成方案", "智能方法选择")
        st.rerun()

    if st.session_state.wiz_done:
        legacy = _ui_to_legacy(answers)
        st.success("✅ 已生成针对当前资料类型的分析方案")
        for warning in selection_warnings(legacy):
            st.markdown(f'<div class="note-box">{warning}</div>', unsafe_allow_html=True)

        design_note = DESIGN_NOTES.get(legacy.get("study_design"))
        if design_note:
            st.markdown(f'<div class="tip-box">{design_note}</div>', unsafe_allow_html=True)

        plan = build_analysis_plan(legacy)
        render_analysis_plan(plan)

        if st.button("🔄 重新选择"):
            st.session_state.wiz_done = False
            st.session_state.wiz_step = 1
            st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIONS_UI}
            st.query_params.clear()
            st.rerun()
    else:
        with st.expander("📋 当前已填条件"):
            for dim in ui_dims:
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
            scenario = _rename_variables(m["scenario"], _method_naming_map(m))
            st.caption(scenario[:110] + ("…" if len(scenario) > 110 else ""))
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
    original = METHOD_BY_ID.get(st.session_state.selected_id, METHODS[0])
    naming = _method_naming_map(original)
    method = dict(original)
    for key in ("scenario", "criteria", "statistic"):
        method[key] = _rename_variables(original.get(key, ""), naming)
    method["assumptions"] = [_rename_variables(x, naming) for x in original.get("assumptions", [])]
    method["codes"] = {lang: _rename_variables(code, naming) for lang, code in original["codes"].items()}
    method["example"] = {key: _rename_variables(value, naming) for key, value in original["example"].items()}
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
        checks = {lang: _rename_variables(code, naming) for lang, code in ASSUMPTION_CHECKS.get(method["id"], {}).items()}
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
    if c2.button("📊 用向导重新选择方法"):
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
