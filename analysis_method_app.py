# -*- coding: utf-8 -*-
# ============================================================
# 软件名称：公共卫生数据统计分析方法决策助手 V1.0
# 版权所有：长沙市疾病预防控制中心
# 开发人员：谢赐福
# 开发日期：2026年12月
# 著作权归长沙市疾病预防控制中心（长沙市卫生综合监督执法局）所有
# 运行方式：streamlit run analysis_method_app.py
# 依赖环境：Python 3.9+, Streamlit 1.28+
# ============================================================
"""
公共卫生数据统计分析方法决策助手 V1.0
功能：
1. 向导式方法选择：按结局类型、分析目的、组间结构、协变量数、研究设计、抽样方式
   六个问题生成针对性参考示例、分析思路、三语言分析程序、结果解释与完整案例报告。
2. 方法导航：按类别浏览统计方法的适用场景、前提假设、核心统计量与参考文献。
3. 三语言分析代码：SAS / R / Python 示例代码，可直接复制修改。
4. 前提假设与判定标准：在分析思路中给出可操作的检验指标、P 值阈值与判定表。
5. 模拟统计图形：按方案类型展示 Kaplan-Meier 曲线、ROC、箱线图等辅助图形。
运行：streamlit run analysis_method_app.py
说明：本文件为单文件版本，已内置全部方法知识库，无需依赖其他 .py 文件即可运行。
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
        "criteria": "先做正态性检验（Shapiro-Wilk 或 Kolmogorov-Smirnov，n>50 可结合偏度峰度与直方
        图）。近似正态用“均数±标准差”；明显偏态或存在极端值用“中位数（四分位数间距）”。",
        "assumptions": [
            "均数±标准差适用于近似正态分布且无极端离群值的资料",
            "中位数（P25, P75）适用于偏态分布、小样本或含极端值的资料",
            "分组描述时应同时报告各组例数 n"
        ],
        "statistic": "均数 x̄、标准差 s、中位数 M、四分位数 P25/P75、极小值与极大值。",
        "pitfalls": "不要用“均数±标准差”描述明显偏态资料（如住院天数、医疗费用）；标准差不能替代标准误，前者描述个体变异，后者描述均
        数估计精度。",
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
            "background": "某市疾控中心对 1200 名 35~65 岁居民开展慢性病危险因素调查，需要描述不同性别人群的收缩压（
        SBP）水平。",
            "data": "df 包含变量：id（编号）、sex（1=男，2=女）、sbp（收缩压，mmHg）。",
            "steps": "① 对全体 sbp 做 Shapiro-Wilk 正态性检验；② 若 P>0.10，按性别分别计算均数±标准差；
        ③ 若 P≤0.10，改用中位数（P25, P75），并绘制箱线图辅助判断。",
            "interpret": "本例 sbp 近似正态（P=0.21），男性 132.4±14.2 mmHg，女性 128.7±13.5
         mmHg，提示男性平均收缩压略高，但需进一步做两独立样本 t 检验判断差异是否有统计学意义。"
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
        "criteria": "结局为二分类或多分类时直接使用频数与百分比；要估计总体率的可信区间可用二项分布精确法或 Wilson 法；比较两组
        率则需进入“率的比较”类方法。",
        "assumptions": [
            "分类互斥且完备，各类别频数之和等于总例数",
            "计算率时分子与分母定义必须明确（分母为观察单位总数）",
            "样本量较小时不宜使用正态近似法计算可信区间"
        ],
        "statistic": "频数 n、百分比 %、率及其 95% 可信区间（Wilson 法或 Clopper-Pearson 精确法）。"
        ,
        "pitfalls": "构成比不能代替率（如某病死亡病例中男性占 60%，说明不了男性死亡率更高）；率的比较必须注意年龄等混杂因素，必要时
        标准化或分层分析。",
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
            "steps": "① 计算 disease=1 的人数与患病率；② 用 Wilson 法给出 95%CI；③ 列出 educ 各层
        频数与构成比。",
            "interpret": "共检出高血压 204 人，患病率 24.0%（95%CI 21.2%~27.0%）；文化程度以中学为主（
        52.4%）。注意构成比仅描述样本结构，不能推断不同文化程度的患病风险差异。"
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
        "scenario": "比较样本均数与已知总体均数（国家标准、历史数据、理论值）是否有差异，例如某地区居民平均 BMI 是否高于全国水平。
        ",
        "criteria": "单组连续资料、近似正态、总体标准差未知时选用；若明显偏态或样本量极小且分布不明，改用 Wilcoxon 符号秩检验
        。",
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
            "background": "已知全国成人平均收缩压为 120 mmHg。某市随机抽查 150 名成人，欲判断该市成人平均收缩压是否
        不同于全国水平。",
            "data": "df 含 sbp（收缩压，mmHg），n=150。",
            "steps": "① Shapiro-Wilk 检验正态性（P=0.34，满足）；② 以 μ₀=120 做双侧单样本 t 检验；③
         报告均数差及其 95%CI。",
            "interpret": "样本均数 124.6 mmHg，t=3.42，P=0.0008，均数差 4.6 mmHg（95%CI 1
        .9~7.3）。拒绝 H₀，认为该市成人平均收缩压高于全国水平，差值具有统计学意义；是否具公共卫生意义需结合临床阈值判断。"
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
        "criteria": "两组独立、连续近似正态资料首选。先做方差齐性检验（Levene/F 检验）：方差齐用合并方差 t 检验；方差不齐用
         Welch t 检验（Satterthwaite 自由度校正）。明显偏态或样本量极小时改用 Mann-Whitney U 检验。",
        "assumptions": [
            "两组样本相互独立",
            "各组近似正态（或样本量足够大，中心极限定理成立）",
            "方差齐性决定使用标准 t 还是 Welch t"
        ],
        "statistic": "t = (x̄₁-x̄₂)/√(s₁²/n₁ + s₂²/n₂)，Welch 法自由度由 Satterthwai
        te 公式近似。",
        "pitfalls": "方差不齐时仍使用合并方差 t 检验会增大 I 类错误；配对设计误用成组 t 检验会损失检验效能，应按设计选配对 t
        。",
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
            "background": "一项随机对照试验比较新药与常规药对收缩压的影响，每组 80 例，主要结局为治疗 8 周后的收缩压下降值
        （mmHg）。",
            "data": "df 含 group（A=新药，B=常规药）、sbp（收缩压下降值）。",
            "steps": "① Levene 方差齐性检验；② 据结果选择合并方差 t 或 Welch t；③ 报告两组均数差及 95%CI
        。",
            "interpret": "A 组下降 12.8±6.1 mmHg，B 组下降 9.3±7.4 mmHg。Levene P=0.03
        ，采用 Welch t 检验：t=3.31，P=0.0012，均数差 3.5 mmHg（95%CI 1.4~5.6）。新药降压效果优于常规药
        。"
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
        "criteria": "数据是成对出现的（同一个体两个时间点，或匹配好的两个个体），且差值近似正态时选用。若差值明显偏态，改用 Wilco
        xon 符号秩检验。",
        "assumptions": [
            "每一对数据具有配对关系，对间相互独立",
            "差值 d 近似正态分布（关键前提，检验对象是差值）",
            "差值为连续型变量"
        ],
        "statistic": "t = d̄/(s_d/√n)，自由度 n-1；同时估计差值的总体均数 μ_d 的 95%CI。",
        "pitfalls": "不要对配对数据用两独立样本 t 检验，这会损失配对信息、降低检验效能；正态性检验应针对差值 d，而不是原始两组数据
        。",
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
            "steps": "① 计算每人差值 d=after-before；② 检验 d 的正态性（P=0.42）；③ 做配对 t 检验并给
        出差值均数 95%CI。",
            "interpret": "平均下降 8.3 mmHg，t=-9.12，P<0.0001，差值 95%CI -10.1~-6.5 m
        mHg。说明用药后舒张压显著下降，平均降幅约 8 mmHg。"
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
        "criteria": "不满足正态性前提的两独立样本比较；也可用于有序分类变量的组间比较。若资料近似正态，优先用 t 检验以获得更高检验效
        能。",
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
            "R": r"""wilcox.test(cost ~ group, data=df, exact=FALSE, conf.int=
        TRUE)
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
            "steps": "① 正态性检验提示明显偏态（P<0.01）；② 采用 Mann-Whitney U 检验；③ 以中位数（P25,
         P75）描述两组。",
            "interpret": "A 组 6.0（4.0, 9.0）天，B 组 8.0（5.0, 13.0）天，U=1024.5，P=0.
        008。A 组住院天数显著短于 B 组。"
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
            "R": r"""wilcox.test(df$after, df$before, paired = TRUE, exact = F
        ALSE)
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
            "interpret": "治疗前 7（5,8）分，治疗后 4（3,6）分，W=245.0，P<0.0001。疼痛评分显著下降，理疗
        有效。"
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
        "criteria": "两组或多组（≥2）独立、结局近似正态、方差齐时选用。整体 F 检验有统计学意义后再做事后两两比较（Tukey、Bo
        nferroni 等）。方差不齐可用 Welch ANOVA；不满足正态性改用 Kruskal-Wallis。",
        "assumptions": [
            "各组样本独立随机抽样",
            "各组残差近似正态",
            "各组方差齐同（可用 Levene 检验判断）"
        ],
        "statistic": "F = 组间均方 / 组内均方，自由度 (k-1, N-k)；效应量常用 η² 或 ω²。",
        "pitfalls": "整体 F 检验显著不代表任意两组都不同，必须做事后多重比较并校正检验水准；不要对多组资料反复做 t 检验，会显著增
        加 I 类错误。",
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
            "steps": "① Levene 检验方差齐（P=0.28）；② 单因素方差分析（≥2组比较）；③ 整体显著后做 Tukey 事
        后比较。",
            "interpret": "三组得分分别为 68.2±9.1、75.6±8.4、79.3±10.2，F=18.64，P<0.0001
        。Tukey 检验显示：B 与 A、C 与 A 差异均有统计学意义（P<0.01），B 与 C 差异无统计学意义（P=0.21）。"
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
        "criteria": "多组独立 + 偏态连续或有序分类结局。整体 H 检验显著后，可做两两 Mann-Whitney 检验并进行 Bon
        ferroni 校正。",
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
            "steps": "① 等级资料不适合方差分析；② Kruskal-Wallis H 检验（≥3组比较）；③ 显著后做两两比较并 B
        onferroni 校正。",
            "interpret": "三组 health 中位数分别为 2、3、3，H=14.72，P=0.0006。事后比较显示 A 社区显
        著低于 B、C 社区（P_adj<0.01），B 与 C 无显著差异。"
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
        "criteria": "结局连续、同一对象多次观测（数据相关）时选用。传统重复测量方差分析可包含多个组间自变量，但通常要求各时间点完整、组
        内因素为分类变量并满足球形性；不满足时用 Greenhouse-Geisser 校正。连续协变量、不等时间间隔、缺失或多个复杂自变量更适合线
        性混合效应模型。",
        "assumptions": [
            "同一受试者内多次测量具有相关性，不能用普通方差分析",
            "传统方法要求球形性（sphericity）假设",
            "混合模型要求残差近似正态，随机效应结构设定合理"
        ],
        "statistic": "F 检验评估时间主效应、组间主效应及时间×组交互效应；混合模型同时估计固定效应与随机截距/斜率。",
        "pitfalls": "把重复测量数据当成独立样本会严重高估自由度、增大假阳性；存在缺失值时传统重复测量 ANOVA 会整例剔除，混合模型
        能更充分利用数据。",
        "ref": "刘红, 等. 重复测量资料分析方法比较[J]. 中国卫生统计, 2018.；Hedeker D, Gibbons RD. L
        ongitudinal Data Analysis[M]. Wiley, 2006.",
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
            "background": "一项随访研究对 120 名患者分别在基线、3 个月、6 个月测量收缩压，比较两种干预方案随时间的效果。
        ",
            "data": "df 为长格式：id、group（A/B）、time（0/3/6）、sbp。",
            "steps": "① 描述各时间点均数并绘制折线图；② 拟合含 group×time 交互项的线性混合模型（随机截距）；③ 检验交
        互效应并进行简单效应分析。",
            "interpret": "group×time 交互项 P=0.003，提示两组收缩压随时间变化趋势不同：A 组持续下降，B 组基
        本平稳。6 个月时 A 组比 B 组低 6.8 mmHg（P=0.01）。"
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
        "criteria": "独立样本的分类资料。四格表：所有理论频数 T≥5 用 Pearson 卡方；1≤T<5 且有 T<5 时用连续校正
        卡方；T<1 或 n<40 用 Fisher 确切法。R×C 表要求 T<5 的格子不超过 1/5。",
        "assumptions": [
            "各单元格相互独立",
            "理论频数满足适用条件（否则改用 Fisher 确切概率法或合并类别）",
            "R×C 表出现整体差异后，可做分割分析但需校正检验水准"
        ],
        "statistic": "χ² = Σ (A-T)²/T，自由度 (R-1)(C-1)；列联表可报告 Cramer's V 或 Phi 系
        数作为效应量。",
        "pitfalls": "不能直接用卡方检验处理配对资料（应用 McNemar）； ordered 分类资料用卡方会损失趋势信息（可选趋势卡
        方）；多个率比较整体显著后需两两比较并校正。",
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
            "steps": "① 列四格表并检查最小理论频数（均>5）；② Pearson 卡方检验；③ 计算 OR 值及 95%CI 衡量关
        联强度。",
            "interpret": "吸烟组患病率 18.2%，非吸烟组 6.5%，χ²=28.46，P<0.0001，OR=3.19（95%
        CI 1.98~5.14）。吸烟与慢性支气管炎患病存在显著关联，吸烟者患病风险约为非吸烟者的 3 倍。"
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
        "criteria": "小样本或理论频数过小的 2×2 表。对 2×2 表给出精确 P 值及优势比 OR 的精确置信区间。R×C 表可用 
        Monte Carlo 法。",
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
            "background": "某罕见病治疗研究，试验组 12 例中有效 1 例，对照组 11 例中有效 0 例，总例数不足 40。"
        ,
            "data": "df 含 group（A/B）、effect（0/1）。",
            "steps": "① 列四格表，发现最小理论频数 <5；② 采用 Fisher 确切概率法；③ 报告双侧精确 P 值与 OR。",
            "interpret": "Fisher 精确检验 P=1.000，OR 趋近无穷大但 95%CI 极宽。尚不能认为两组有效率有差异
        ，样本量过小是主要原因，需扩大样本后再评价。"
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
        "criteria": "二分类结局 + 配对/自身对照设计。只利用不一致对子（b、c）的信息；b+c<25 时用二项分布精确检验，≥25 
        时用卡方近似。",
        "assumptions": [
            "数据为配对二分类结果",
            "不一致对子相互独立",
            "关注的是边际率差异（阳性率是否不同）"
        ],
        "statistic": "χ² = (|b-c|-1)²/(b+c)（连续校正），自由度 1。注意与 Kappa 一致性检验的区别：McN
        emar 检验差异，Kappa 评价一致性。",
        "pitfalls": "不要用普通 Pearson 卡方分析配对四格表，那会忽略配对结构；McNemar 显著说明两方法阳性率不同，但不代
        表一致性好。",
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
            "steps": "① 列配对四格表，统计不一致对子 b、c；② b+c=24，采用精确 McNemar 检验；③ 同时计算 Kap
        pa 评价一致性。",
            "interpret": "A 法阳性 42 例，B 法阳性 55 例；b=15，c=2，精确 P=0.002。两法阳性率差异有统计
        学意义，B 法检出率更高；Kappa=0.61，一致性中等。"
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
        "criteria": "分组变量有自然顺序且希望检验单调趋势时使用。相比普通卡方检验，趋势检验自由度仅为 1，效能更高。调整混杂因素时改用
         Logistic 回归并将有序变量作为连续变量纳入。",
        "assumptions": [
            "分组变量为有序分类，且各水平间距可合理赋值（如 0,1,2,3）",
            "结局为二分类",
            "检验的是线性趋势，不能反映非单调关系"
        ],
        "statistic": "基于剂量评分与结局的协方差构造 Z 统计量，服从标准正态分布；等价于将有序分组作为连续变量纳入 Logistic
         回归的得分检验。",
        "pitfalls": "若率随剂量呈 U 型变化，趋势检验可能不显著，此时应改用普通卡方检验；评分赋值会影响结果，应有专业依据。",
        "ref": "Armitage P. Tests for linear trends in proportions and frequen
        cies[J]. Biometrics, 1955, 11: 375-386.",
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
df['dose_score'] = df['dose'].cat.codes if df['dose'].dtype.name=='category' e
        lse df['dose']
fit = smf.glm('disease ~ dose_score', data=df,
              family=sm.families.Binomial()).fit()
print(fit.summary())
"""
        },
        "example": {
            "background": "某药物安全性研究将受试者分为低、中、高三个剂量组，观察不良反应发生率是否随剂量增加而升高。",
            "data": "df 含 dose（1=低，2=中，3=高）、ae（0/1）。",
            "steps": "① 计算各组不良反应率并绘图观察趋势；② 以剂量评分为自变量做趋势检验；③ 必要时用 Logistic 回归校正
        年龄、性别。",
            "interpret": "三组不良反应率分别为 3.1%、7.8%、14.5%，趋势检验 Z=4.21，P<0.0001。提示不良
        反应发生率随剂量升高呈显著线性上升趋势。"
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
        "scenario": "按年龄、性别、中心等分层后，分析暴露与疾病的关联，同时控制分层变量的混杂作用，是多中心研究和流行病学分层分析的常用
        方法。",
        "criteria": "分类结局 + 存在一个明确的混杂分层变量时选用。可计算各层 OR 及 CMH 合并 OR，并做 Breslow-D
        ay 均一性检验判断各层 OR 是否一致。需同时校正多个混杂因素时改用 Logistic 回归。",
        "assumptions": [
            "各层内个体独立，分层变量为混杂因素而非中介变量",
            "各层 OR 具有齐性（Breslow-Day 检验 P>0.10 时合并有意义）",
            "不存在层间效应修饰（否则应分层报告结果）"
        ],
        "statistic": "CMH χ² 统计量基于各层观测频数与期望频数的加权合计；合并 OR 为各层 OR 的加权平均（Mantel-H
        aenszel 法）。",
        "pitfalls": "若 Breslow-Day 检验提示各层 OR 不一致，说明存在效应修饰，不应强行合并报告单一 OR，而应分层描述
        。",
        "ref": "Mantel N, Haenszel W. Statistical aspects of the analysis of d
        ata from retrospective studies of disease[J]. J Natl Cancer Inst, 1959
        , 22: 719-748.",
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
            "interpret": "三层 OR 分别为 3.2、2.9、3.5，Breslow-Day P=0.78（齐性成立）。CMH χ
        ²=24.6，P<0.0001，合并 OR=3.1（95%CI 2.0~4.8）。控制年龄后吸烟仍显著增加肺癌风险。"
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
        "criteria": "两变量均为连续型且近似正态、关系近似线性时选用。若为等级资料、明显偏态或非线性关系，改用 Spearman 秩相关
        。相关分析不区分自变量与因变量。",
        "assumptions": [
            "两变量为连续型且近似服从双变量正态",
            "关系是线性的",
            "观测对相互独立，无明显极端离群值"
        ],
        "statistic": "相关系数 r ∈ [-1,1]，正负表示方向，绝对值表示线性相关强度；t = r√[(n-2)/(1-r²)]。
        ",
        "pitfalls": "相关不等于因果；r 显著不代表关系有实际意义（大样本时很小的 r 也可显著）；离群值对 r 影响很大；非线性关系需
        先散点图判断。",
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
            "interpret": "散点图呈轻度正向线性趋势，r=0.42，P<0.0001，95%CI 0.35~0.49。BMI 与收缩
        压呈中等程度正相关。若要量化 BMI 每增加 1 单位收缩压的变化量，应进一步做线性回归。"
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
            "steps": "① 变量均为等级资料，不适合 Pearson 相关；② Spearman 秩相关分析；③ 报告 ρ 及 P 值。
        ",
            "interpret": "ρ=0.31，P<0.0001。文化程度越高，自评健康状况越好，二者存在弱到中等程度的正向单调关联。若需
        校正年龄、性别等混杂因素，可考虑有序 Logistic 回归。"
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
        "criteria": "结局为连续变量、需同时纳入多个自变量（含混杂因素）时选用。分类自变量需设置哑变量；若结局明显偏态，考虑对数变换或广
        义线性模型。",
        "assumptions": [
            "线性：自变量与结局均数呈线性关系",
            "独立性：观测相互独立",
            "方差齐性：残差方差恒定",
            "正态性：残差近似正态（而非原始变量）",
            "自变量间不存在严重多重共线性（VIF<10）"
        ],
        "statistic": "偏回归系数 β 表示其他变量固定时，自变量每增加 1 单位结局的平均变化；R² 表示模型解释的变异比例。",
        "pitfalls": "回归系数不等于因果效应；遗漏重要混杂变量会导致偏倚；逐步回归易产生假阳性，应以专业知识为主选择变量；注意检查残差诊
        断图。",
        "ref": "Hosmer DW, Lemeshow S. Applied Linear Regression Models[M]. 4t
        h ed. McGraw-Hill, 2005.",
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
            "steps": "① 单因素分析筛选变量；② 建立多重线性回归模型；③ 残差诊断与 VIF 检验；④ 报告偏回归系数及 95%CI
        。",
            "interpret": "模型 R²=0.28。校正其他因素后，BMI 每增加 1 kg/m²，收缩压平均升高 1.24 mmHg
        （95%CI 0.95~1.53，P<0.001）；男性比女性高 4.6 mmHg。残差诊断未见明显异常，VIF 均<2。"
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
        "scenario": "结局为二分类（患病/未患病、死亡/生存）时，筛选危险因素、校正混杂或构建预测模型，是公共卫生研究最常用的多因素分析
        方法。",
        "criteria": "二分类结局 + 多个自变量（连续或分类）。输出 OR 值及其 95%CI。若结局为稀有事件（发生率<10%），OR
         会高估 RR，可考虑 Poisson 回归稳健方差。",
        "assumptions": [
            "结局为二分类且观测独立",
            "自变量与 logit(P) 呈线性关系",
            "无严重多重共线性",
            "样本量足够（通常每个自变量至少需要 10~20 个结局事件）"
        ],
        "statistic": "logit(P) = β₀ + Σβᵢxᵢ，OR = exp(β)；优势比表示其他变量固定时，暴露组发生结局的优
        势是非暴露组的多少倍。",
        "pitfalls": "横断面研究中的 OR 是患病优势比，不能直接解释为风险比；不能把 OR 当作 RR 报告；分类变量需指定参照组；模
        型需做 Hosmer-Lemeshow 拟合优度检验。",
        "ref": "Hosmer DW, Lemeshow S, Sturdivant RX. Applied Logistic Regress
        ion[M]. 3rd ed. Wiley, 2013.",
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
            "steps": "① 单因素 Logistic 回归筛选（P<0.10）；② 多因素模型纳入有意义变量及重要混杂因素；③ 检验共线
        性与拟合优度；④ 计算 OR 及 95%CI。",
            "interpret": "校正其他因素后，BMI≥28 者患病优势是正常者的 2.34 倍（95%CI 1.52~3.61），有家
        族史者 OR=3.08（95%CI 1.89~5.02），吸烟者 OR=1.61（P=0.04）。Hosmer-Lemeshow P=0.4
        2，模型拟合良好。"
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
        "criteria": "结局变量为有序多分类且满足比例优势假设（各等级间自变量的 OR 相同）时选用。若比例优势假设不成立，改用多分类无序
         Logistic 回归或部分比例优势模型。",
        "assumptions": [
            "结局为有序分类",
            "比例优势假设：自变量对不同累计等级的影响一致",
            "观测独立，无严重共线性"
        ],
        "statistic": "累积 logit：logit[P(Y≥j)] = αⱼ + Σβᵢxᵢ；βᵢ 的 exp 为比例优势比，表示自变
        量每增加 1 单位，结局进入更高等级的优势比。",
        "pitfalls": "必须先检验比例优势假设（SAS 的 Score 检验、R 的 nominal_test）；不满足时强行使用会给出误
        导性结论。不要把有序结局简单当作连续变量做线性回归。",
        "ref": "Agresti A. Analysis of Ordinal Categorical Data[M]. 2nd ed. Wi
        ley, 2010.",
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
            "background": "一项干预性研究比较新药与对照药对某病的疗效，疗效分为无效、好转、显效三级，欲评价新药疗效并校正年龄与性
        别。",
            "data": "df 含 effect（1=无效，2=好转，3=显效）、treatment（0=对照，1=新药）、age、sex。
        ",
            "steps": "① 描述各组疗效等级构成；② 拟合累积比数模型；③ 比例优势假设检验；④ 计算比例优势比 OR。",
            "interpret": "比例优势假设检验 P=0.63（满足）。新药组的比例优势比 OR=2.45（95%CI 1.53~3.9
        2，P<0.001），即新药组达到更好疗效等级的优势约为对照组的 2.45 倍。"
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
        "scenario": "结局为事件发生次数（如某个观察期内的发病例数、跌倒次数）时，分析暴露因素对发生频率的影响；也常用于队列研究估计 R
        R。",
        "criteria": "结局为计数资料且近似服从 Poisson 分布。存在过度离散（方差>均数）时采用准 Poisson 或负二项回归；
        有明确观察时间/人年时应纳入 offset 项。",
        "assumptions": [
            "结局为计数，且均值与方差近似相等",
            "各观测独立",
            "事件发生概率在观察期内相对恒定",
            "必要时以人时（person-time）作为 offset"
        ],
        "statistic": "log(E[Y]) = log(offset) + β₀ + Σβᵢxᵢ，exp(β) 为发生率比 RR（率比）
        。",
        "pitfalls": "忽视过度离散会低估标准误、夸大显著性；不要对普通二分类结局随意用 Poisson 回归（除非为估计 RR 并使用稳
        健标准误）。",
        "ref": "Cameron AC, Trivedi PK. Regression Analysis of Count Data[M]. 
        2nd ed. Cambridge University Press, 2013.",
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
library(MASS); fit.nb <- glm.nb(cases ~ group + age + offset(log(person)), dat
        a=df)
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
            "steps": "① 以人年为 offset 拟合 Poisson 回归；② 检验过度离散；③ 计算发病密度比 RR 及 95%C
        I。",
            "interpret": "粉尘接触组发病密度为 12.4/1000 人年，非接触组为 5.1/1000 人年。校正年龄与吸烟后，R
        R=2.18（95%CI 1.44~3.30，P<0.001）。过度离散检验不显著，模型适用。"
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
        "scenario": "随访资料中结局为“是否发生事件（死亡、复发）”及发生时间，存在失访（删失），比较不同组生存曲线并估计某时点生存率。
        ",
        "criteria": "带有删失的时间-事件资料首选。KM 法估计生存率，Log-rank 检验比较组间曲线差异。需校正混杂因素或多因素分
        析时用 Cox 回归。",
        "assumptions": [
            "删失为随机删失，与结局无关",
            "各组生存时间相互独立",
            "生存时间准确测量，起点定义一致",
            "Log-rank 检验假定各组风险比恒定（比例风险）"
        ],
        "statistic": "KM 估计 S(t)=∏(1-dᵢ/nᵢ)；Log-rank 检验比较整个随访期内观察事件数与期望事件数的累计差
        异，服从 χ² 分布。",
        "pitfalls": "不能把删失当作“未发生事件”简单处理；生存曲线的尾部（风险人数很少时）不稳定，不宜过度解读；若曲线明显交叉，Log
        -rank 检验效能下降。",
        "ref": "Kleinbaum DG, Klein M. Survival Analysis: A Self-Learning Text
        [M]. 3rd ed. Springer, 2012.",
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
            "background": "一项肿瘤随访研究纳入 200 例患者，比较两种治疗方案的 3 年生存率，中位随访 28 个月，其中 4
        2 例失访。",
            "data": "df 含 time（随访月数）、status（1=死亡，0=删失）、group（A/B）。",
            "steps": "① KM 法估计两组生存曲线及 36 个月生存率；② Log-rank 检验比较曲线；③ 报告中位生存时间与风险
        人数。",
            "interpret": "A 组 3 年生存率 68.2%，B 组 49.5%；中位生存时间分别为 41 个月与 29 个月。Lo
        g-rank χ²=8.42，P=0.0037，A 组生存显著优于 B 组。若需校正分期、年龄等混杂因素，应进一步做 Cox 回归。"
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
        "criteria": "时间-事件结局 + 需校正多个混杂因素时选用，输出风险比 HR。必须先检验比例风险（PH）假设；不满足时考虑时依协
        变量、分层 Cox 或加速失效时间模型。",
        "assumptions": [
            "比例风险假设：各协变量对风险比的影响不随时间变化",
            "观测独立，删失随机",
            "协变量与 log(hazard) 呈线性关系",
            "样本量足够（通常每个事件至少 10 个）"
        ],
        "statistic": "h(t|X) = h₀(t)·exp(Σβᵢxᵢ)，HR = exp(β)，表示其他因素固定时某因素使瞬时风险增
        加/降低的倍数；基线风险 h₀(t) 无需指定。",
        "pitfalls": "不满足 PH 假设时 HR 的解释不成立；不要把 Cox 回归的 HR 直接当成风险比 RR；分类变量需指定参照组
        ；需检查 PH 假设（Schoenfeld 残差）。",
        "ref": "Cox DR. Regression models and life-tables[J]. J R Stat Soc B, 
        1972, 34: 187-220.",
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
            "steps": "① KM 曲线与 Log-rank 初步比较；② 拟合 Cox 模型；③ Schoenfeld 残差检验 PH 
        假设；④ 报告 HR 与 95%CI。",
            "interpret": "校正年龄、性别与分期后，靶向治疗组死亡风险降低 42%（HR=0.58，95%CI 0.41~0.82，
        P=0.002）。PH 假设检验 P=0.31，满足比例风险假设。"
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
        "criteria": "数据存在聚类/重复测量结构且关注群体平均效应（population-averaged effect）时选用。若关注
        个体特异效应，选混合效应模型。相关结构可选可交换、自回归 AR(1) 或非结构化。",
        "assumptions": [
            "聚类内相关结构设定合理（可用 QIC 选择）",
            "聚类间相互独立",
            "聚类数足够多（通常≥30 个簇）",
            "边缘均值模型设定正确"
        ],
        "statistic": "通过广义估计方程直接估计边缘均值模型的回归系数 β，采用稳健（sandwich）标准误校正组内相关，输出 RR/
        OR 等效应指标。",
        "pitfalls": "聚类数过少时稳健标准误估计偏小，需做小样本校正；GEE 与混合模型回答的问题不同（群体平均 vs 个体特异），不可
        混用解释。",
        "ref": "Liang KY, Zeger SL. Longitudinal data analysis using generaliz
        ed linear models[J]. Biometrika, 1986, 73: 13-22.",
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
              data=df, family=fam, cov_struct=sm.cov_struct.Exchangeable()).fi
        t()
print(fit.summary())
"""
        },
        "example": {
            "background": "某市 40 个社区开展健康干预，每个社区随访 3 年，每年调查居民吸烟率，评价干预效果并校正年龄构成。
        ",
            "data": "df 长格式：community（簇）、year、smoke（0/1）、intervene（0/1）、age。",
            "steps": "① 以社区为聚类单位；② 二分类结局用 logit 链接、可交换相关结构；③ 使用稳健标准误估计干预效应。",
            "interpret": "GEE 结果显示干预社区吸烟率下降更明显，校正年龄后 OR=0.68（95%CI 0.52~0.89，P
        =0.005）。说明干预使吸烟的优势降低约 32%。"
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
        "scenario": "连续结局的纵向随访或分层数据（学生属于班级、患者属于医院），同时考虑个体内相关与个体间差异，允许各对象有不同基线。
        ",
        "criteria": "连续结局 + 聚类/重复测量结构，关注个体特异效应或存在不平衡数据时选用。二分类结局应使用广义线性混合模型（GLM
        M）。",
        "assumptions": [
            "随机效应服从正态分布（通常假设随机截距）",
            "残差独立且近似正态、方差齐",
            "聚类间独立",
            "随机效应结构与真实数据结构相符"
        ],
        "statistic": "y = Xβ + Zb + ε，β 为固定效应（总体平均），b 为随机效应（个体偏离）；通过 REML/ML 估
        计方差成分。",
        "pitfalls": "随机效应结构过于复杂易导致拟合不收敛；聚类数很少（<20）时方差成分估计不可靠；与 GEE 的效应解释不同，不可混
        为一谈。",
        "ref": "Pinheiro JC, Bates DM. Mixed-Effects Models in S and S-PLUS[M]
        . Springer, 2000.",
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
            "background": "某研究在 15 家医院各纳入 20 名高血压患者，随访 3 次测量收缩压，评价两种管理模式效果，考虑医
        院与患者的层级结构。",
            "data": "df 含 hospital、id、time、group、sbp。",
            "steps": "① 以医院和患者为随机截距建立三层模型；② 固定效应为 group、time 及其交互；③ 比较模型 AIC 选
        择最优随机效应结构。",
            "interpret": "group×time 交互项 β=-3.2 mmHg/次（P=0.01），提示新模式组收缩压下降更快。医
        院间方差成分占总变异的 8.4%，提示存在一定中心效应，采用混合模型是必要的。"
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
        "criteria": "连续型检验变量 + 金标准二分类结局。比较多种标志物时用 Kruskal-Wallis 法或 DeLong 检验比
        较 AUC。需校正混杂因素时可在 Logistic 模型基础上绘制 ROC。",
        "assumptions": [
            "金标准可靠且独立于待评价试验",
            "研究对象具有代表性（应包括不同严重程度的病例）",
            "截断值的确定需结合临床实际，不能仅依赖统计最优"
        ],
        "statistic": "AUC（曲线下面积）表示随机抽取一例病例与一例非病例，前者检测值高于后者的概率；约登指数 = 敏感度 + 特异度
         - 1。",
        "pitfalls": "AUC 高不代表校准度好；病例对照构成的样本会高估诊断效能；用同一数据筛选截断值并评价效能会引入乐观偏倚，最好外部
        验证。",
        "ref": "Hanley JA, McNeil BJ. The meaning and use of the area under a 
        receiver operating characteristic (ROC) curve[J]. Radiology, 1982, 143
        : 29-36.",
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
coords(roc_obj, "best", ret=c("threshold","sensitivity","specificity","youden"
        ))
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
            "steps": "① 绘制 ROC 曲线并计算 AUC 及 95%CI；② 用约登指数最大法确定截断值；③ 报告该截断值下敏感度、
        特异度、阳性预测值。",
            "interpret": "AUC=0.87（95%CI 0.82~0.91），具有较好诊断价值。最佳截断值 15.6 ng/mL，
        此时敏感度 82.5%，特异度 79.4%，约登指数 0.619。"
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
        "scenario": "同一对象前后或两种检测方法得到无序多分类结果（如疗效类别、职业类别），比较两时点/两方法的类别分布是否对称。二分类
        特例即 McNemar 检验。",
        "criteria": "配对设计的无序多分类资料，构建方阵列联表并检验边际对称性。类别数≥3 时用 Bowker 检验；仅两类别时退化为 
        McNemar 检验。",
        "assumptions": [
            "同一对象有两个配对分类结果",
            "列联表为方阵（两时点类别集合相同）",
            "各对子相互独立"
        ],
        "statistic": "检验 H0：p_ij = p_ji（对角线外对称）。统计量近似 χ²，df=k(k-1)/2；两类别时等价于 M
        cNemar 的不一致对子检验。",
        "pitfalls": "Bowker 检验的是分布对称性而非一致性；对称性成立不代表一致性好，评价一致性应另算 Kappa。类别较多时部分
        格频数过小，需合并类别或精确/模拟法。",
        "ref": "Bowker AH. A test for symmetry in contingency tables[J]. J Am 
        Stat Assoc, 1948, 43(244):572-578.",
        "codes": {
            "SAS": r"""proc freq data=df; tables before*after / agree nocol no
        percent; run;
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
            "interpret": "Bowker χ²=8.32，df=6，P=0.216，尚不能认为前后类别分布不对称；但 Kappa=0
        .41，一致性一般，需结合专业意义解释。"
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
        "criteria": "结局为无序多分类且各类别互斥。以某一类别为参照，拟合广义 logit；不满足比例优势假设时用它替代有序 Logis
        tic。",
        "assumptions": [
            "结局为无序多分类，各类别互斥且穷尽",
            "观测独立，无严重共线性",
            "各参照类别下事件数足够，避免稀疏类别",
            "满足无关方案的独立性（IIA）假定"
        ],
        "statistic": "对每个非参照类别 j：log[P(Y=j)/P(Y=ref)] = αⱼ + Σβᵢⱼxᵢ，exp(βᵢⱼ) 为
        相对风险比（相对于参照类别）。",
        "pitfalls": "无序多分类不能用有序 Logistic 的比例优势假设；须明确参照类别并据此解释相对风险比；预测场景需在独立验证集
        上评价多分类 log-loss 与混淆矩阵，报告训练集 P 值不能代表泛化性能。",
        "ref": "Agresti A. Categorical Data Analysis[M]. 3rd ed. Wiley, 2013."
        ,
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
            "interpret": "以'其他'为参照，年龄每增加 10 岁成为'职员'的相对风险比 RR=1.45（95%CI 1.18~1
        .78）；性别对各职业类别的影响无统计学意义（P>0.05）。"
        }
    },
    {
        "id": "survey_analysis",
        "category": "诊断评价与专题方法",
        "name": "复杂抽样加权分析（分层/整群/多阶段）",
        "tags": ["抽样权重", "分层抽样", "整群随机", "多阶段抽样", "设计效应", "svydesign", "Taylor
        线性化"],
        "study_design": ['横断面研究（现况调查）', '队列研究', '病例对照研究', '干预性研究'],
        "purpose": ['比较差异-单组', '比较差异-配对两组', '比较差异-独立两组或多组', '分析关联', '预测建模', '生
        存分析', '诊断评价'],
        "sampling": ['分层抽样', '整群随机', '多阶段抽样/复杂抽样'],
        "outcome": ['定量', '二分类', '无序多分类', '有序多分类', '生存时间'],
        "independent_count": ['1个', '2个及以上'],
        "repeated_measures": ['否', '是'],
        "scenario": "分层、整群或多阶段复杂抽样资料：需利用层（stratum）、初级抽样单元（psu/cluster）和抽样权重（we
        ight）进行设计一致的估计与推断，不能直接套用简单随机抽样的标准误。",
        "criteria": "只要抽样方式不是简单随机抽样，就应使用与抽样设计一致的方法：分层抽样用 STRATA+权重；整群随机用随机截距/G
        EE 处理群内相关；多阶段复杂抽样同时用 STRATA、CLUSTER 和 WEIGHT。",
        "assumptions": [
            "层、群（PSU）与抽样权重变量在数据中完整且可识别",
            "权重经无应答与post-stratification校准，极端权重已处理",
            "PSU 数足够多（通常≥30）以保证 Taylor 线性化/重复抽样的方差估计稳定",
            "整群随机需正确设定随机效应结构，估计群内相关 ICC"
        ],
        "statistic": "用抽样权重得到对总体有代表性的点估计；方差用 Taylor 线性化、重复抽样或随机数模估计，并用设计效应 DEF
        F=加权方差/简单随机方差 衡量设计损失；整群资料可由空模型方差分量计算 ICC。",
        "pitfalls": "忽略抽样设计与权重会低估标准误、给出过窄的可信区间；把权重当频率权重用于普通 ANOVA 会得出错误 P 值；PS
        U 数过少时复杂抽样方差估计不可靠；整群随机不应把个体当独立样本。",
        "ref": "Lohr SL. Sampling: Design and Analysis[M]. 2nd ed. Boston: Cen
        gage Learning, 2010.",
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
            "background": "某全国性横断面调查采用分层多阶段抽样：先按城乡分层，再抽社区（PSU），最后在社区内随机抽居民，调查高
        血压患病率并分析其影响因素。",
            "data": "df 含 stratum（层）、psu（初级抽样单元）、weight（抽样权重）、Y（是否患病）、X1（年龄）、X
        2（性别）。",
            "steps": "① 用 svydesign 设定层、PSU 与权重；② 计算加权患病率与设计效应；③ 用 svyglm 做设计一
        致的回归；④ 报告加权估计及95%CI。",
            "interpret": "加权患病率为 27.4%（95%CI 25.1%~29.8%），设计效应 DEFF=1.86；未加权率为
         24.0%，因抽样权重校正后更接近总体真实水平。"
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
        "criteria": "配对病例对照 + 二分类结局：单因素用 McNemar 检验，多因素用条件 Logistic 回归（以匹配组 pa
        ir 为分层变量）；普通 Logistic 会浪费匹配信息并给出偏倚估计。",
        "assumptions": [
            "每个匹配组内病例与对照的匹配因素一致",
            "暴露效应在各匹配组内同质（无交互）",
            "连续自变量与 logit(P) 呈线性关系",
            "匹配组数足够（通常≥50 组）"
        ],
        "statistic": "条件似然：在每个匹配组内比较病例与对照的暴露差异，OR=exp(β)，表示匹配因素固定时暴露的独立效应。",
        "pitfalls": "不能把配对病例对照当作独立样本做普通卡方或普通 Logistic；匹配因素无需作为协变量再次纳入；McNemar 
        仅适合单因素，多因素必须用条件 Logistic；计算 OR 用条件似然而非普通似然。",
        "ref": "Breslow NE, Day NE. Statistical Methods in Cancer Research Vol
        .1[M]. Lyon: IARC, 1980.",
# ...... 中间部分省略（完整源程序详见随附电子文件 analysis_method_app.py） ......
        warnings.append(f"您选择的“{sd}”没有随访时间，不能开展生存分析（Kaplan-Meier / Cox）也无法计算 H
        R 或生存率；下方已改为“设计不适配”的替代方案（二分类结局的 Logistic 报告 OR）。如需生存分析，请改选队列研究或干预性研究并补
        充随访时间。")
    if purpose == "生存分析" and outcome and outcome != "生存时间":
        warnings.append(f"生存分析要求时间到事件结局（生存时间＋事件状态），您选择的结局类型为“{outcome}”，缺少随访时间
        ，无法估计生存率或 HR；下方已改为按该结局类型的常规分析方案。如需生存分析，请将结局改为“生存时间”。")
    if sd == "病例对照研究" and purpose == "比较差异-配对两组" and outcome == "二分类":
        warnings.append("您选择了“配对病例对照 + 二分类”，系统已按匹配设计给出 McNemar（单因素）与条件 Logisti
        c 回归（多因素，以 pair 分层）方案，不会当作独立样本处理。")
    if sd == "横断面研究（现况调查）":
        warnings.append("横断面研究在同一时点测量暴露与结局，结论只能表述为关联；分类结局多因素已按 Poisson/负二项回归给出
        患病率比 RR，不作因果推断。")
    if sd == "病例对照研究":
        warnings.append("病例对照研究按结局抽样，分类结局多因素已按 Logistic 回归估计 OR，不能计算发病率或 RR；若为
        匹配设计请用条件 Logistic。")
    if sd == "队列研究":
        warnings.append("队列研究可计算发病率与 RR；分类结局多因素已按 Poisson 稳健方差（过度离散用负二项）直接估计 R
        R。")
    if sd == "干预性研究":
        warnings.append("干预性研究支持因果推断，主要分析按 ITT 原则；分类结局多因素优先 Poisson/负二项估计 RR。若
        为群体随机，还需估计 ICC 并用 GEE 或混合模型。")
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
.rec-title { font-size: 1.15rem; font-weight: 700; color: #1a3a5c; margin-bott
        om: 4px; }
.rec-meta { font-size: 0.85rem; color: #64748b; }
.rec-hit { font-size: 0.82rem; color: #0369a1; margin-top: 6px; }
.score-bar { height: 6px; background: #e2e8f0; border-radius: 3px; margin-top:
         8px; overflow: hidden; }
.score-fill { height: 100%; background: linear-gradient(90deg,#2563eb,#38bdf8)
        ; border-radius: 3px; }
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
.block-container { max-width: 1180px !important; padding-top: 2rem !important;
         }
.plan-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(120deg, #17365d 0%, #245687 62%, #247f91 100%)
        ;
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
.plan-eyebrow { color: #a5d8f3; font-size: 0.78rem; letter-spacing: 3px; margi
        n-bottom: 10px; }
.plan-hero-title { color: #ffffff; font-size: clamp(1.35rem, 2.3vw, 1.9rem); f
        ont-weight: 750; line-height: 1.55; }
.plan-hero-meta { display: flex; align-items: center; flex-wrap: wrap; gap: 10
        px; margin-top: 16px; color: #dbeafe; font-size: 0.82rem; }
.plan-hero-meta i { width: 3px; height: 3px; background: #7dd3fc; border-radiu
        s: 50%; }
.plan-section-heading { display: flex; align-items: center; gap: 14px; margin:
         30px 0 16px; }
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
.plan-section-title { color: #172b4d; font-size: 1.25rem; font-weight: 750; li
        ne-height: 1.4; }
.plan-section-subtitle { color: #718096; font-size: 0.84rem; margin-top: 4px; 
        }
.plan-tone-blue { --plan-accent: #2563eb; --plan-soft: #e8f0ff; }
.plan-tone-teal { --plan-accent: #0f8b8d; --plan-soft: #e3f5f3; }
.plan-tone-violet { --plan-accent: #7c5ac7; --plan-soft: #f0ebfb; }
.plan-tone-amber { --plan-accent: #b7791f; --plan-soft: #fff3d9; }
.plan-tone-rose { --plan-accent: #c25570; --plan-soft: #fcebf0; }
.plan-tone-green { --plan-accent: #16a34a; --plan-soft: #e3f7ea; }
.plan-card { background: #ffffff; border: 1px solid #e5eaf1; border-radius: 14
        px; padding: 22px 24px; box-shadow: 0 3px 14px rgba(15, 23, 42, 0.035)
        ; }
.plan-example { border-top: 3px solid #2563eb; }
.plan-example-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px;
         }
.plan-example-item { background: #f7f9fc; border: 1px solid #edf1f6; border-ra
        dius: 10px; padding: 14px 16px; }
.plan-example-wide { grid-column: 1 / -1; }
.plan-field-label { color: #2563eb; font-size: 0.78rem; font-weight: 700; lett
        er-spacing: 1px; margin-bottom: 7px; }
.plan-field-text { color: #374151; font-size: 0.92rem; line-height: 1.85; }
.plan-scenario { color: #1e40af; font-size: 0.9rem; font-weight: 600; backgrou
        nd: #eef4ff; border: 1px solid #dbe6ff; border-radius: 8px; padding: 9
        px 12px; line-height: 1.9; }
.plan-preview-label { color: #64748b; font-size: .8rem; font-weight: 600; marg
        in: 14px 0 7px; }
.plan-preview-scroll { overflow-x: auto; border: 1px solid #e2e8f0; border-rad
        ius: 9px; }
.plan-preview-table { width: 100%; border-collapse: collapse; font-size: .84re
        m; background: #fff; }
.plan-preview-table th { background: #eef4ff; color: #245b9e; text-align: left
        ; padding: 9px 12px; border-bottom: 1px solid #dbe6f4; white-space: no
        wrap; }
.plan-preview-table td { color: #475569; padding: 8px 12px; border-bottom: 1px
         solid #edf1f6; white-space: nowrap; }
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
.plan-step-title { color: #20364f; font-size: 1rem; font-weight: 700; margin-b
        ottom: 7px; }
.plan-step-detail { color: #526174; font-size: 0.92rem; line-height: 1.9; }
.plan-rules { background: #fbf9ff; border-color: #e9e1f7; }
.plan-rule { display: flex; align-items: flex-start; gap: 11px; color: #4b5563
        ; font-size: 0.92rem; line-height: 1.85; padding: 7px 0; }
.plan-rule-dot { flex: 0 0 7px; width: 7px; height: 7px; border-radius: 50%; b
        ackground: #8b6bd1; margin-top: 11px; }
.plan-code-shell { background: #ffffff; border: 1px solid #e5eaf1; border-radi
        us: 14px; padding: 14px; box-shadow: 0 3px 14px rgba(15, 23, 42, 0.035
        ); }
.plan-code-shell .stTabs [data-baseweb="tab-list"] { gap: 8px; background: #f3
        f6fa; border-radius: 9px; padding: 4px; }
.plan-code-shell .stTabs [data-baseweb="tab"] { border-radius: 7px; padding: 7
        px 18px; }
.plan-code-shell .stCode { border-radius: 9px; }
.plan-report { background: #fffafb; border-color: #f4dfe5; border-left: 4px so
        lid #c25570; }
.plan-report-label { color: #b34461; font-size: 0.78rem; font-weight: 700; let
        ter-spacing: 1px; margin-bottom: 8px; }
.plan-report-text { color: #4b5563; font-size: 0.94rem; line-height: 2; }
.plan-case-report { border-top: 3px solid #16a34a; background: #f6fdf8; }
.plan-case-label { color: #15803d; font-size: 0.82rem; font-weight: 700; lette
        r-spacing: 1px; margin-bottom: 12px; }
.plan-case-text { color: #243527; font-size: 0.94rem; line-height: 2.05; }
.plan-result-note { color: #8a5a20; background: #fff8e8; border: 1px dashed #e
        fd49b; border-radius: 8px; padding: 10px 14px; margin: 12px 0; font-si
        ze: 0.84rem; line-height: 1.7; }
.plan-step-results { padding: 4px 24px; }
.plan-result-item { padding: 18px 0; }
.plan-result-item + .plan-result-item { border-top: 1px solid #edf0f5; }
.plan-result-step { display: flex; align-items: center; gap: 9px; color: #2638
        4e; font-size: 0.98rem; font-weight: 700; margin-bottom: 12px; }
.plan-result-step > span { display: inline-flex; align-items: center; justify-
        content: center; flex: 0 0 25px; width: 25px; height: 25px; border-rad
        ius: 50%; background: #fcebf0; color: #b34461; font-size: 0.8rem; }
.plan-result-columns { display: grid; grid-template-columns: 1fr 1.25fr; gap: 
        14px; }
.plan-result-columns > div { background: #f8fafc; border: 1px solid #edf1f6; b
        order-radius: 9px; padding: 12px 14px; }
.plan-result-label { color: #8a94a6; font-size: 0.74rem; font-weight: 700; let
        ter-spacing: 1px; margin-bottom: 5px; }
.plan-result-text { color: #465568; font-size: 0.92rem; line-height: 1.9; back
        ground: #f8fafc; border: 1px solid #edf1f6; border-radius: 9px; paddin
        g: 11px 14px; }
/* 分析思路中的可操作判定表 */
.plan-criteria { margin-top: 14px; border: 1px solid #d7e8e5; border-radius: 1
        0px; overflow: hidden; background: #fbfefe; }
.plan-criteria-title { color: #0f766e; font-size: 0.86rem; font-weight: 700; p
        adding: 9px 13px; background: linear-gradient(90deg, #e7f6f3, #f3fbf9)
        ; border-bottom: 1px solid #d7e8e5; }
.plan-criteria-scroll { overflow-x: auto; }
.plan-criteria-table { width: 100%; border-collapse: collapse; font-size: 0.82
        rem; }
.plan-criteria-table th { background: #eef7f5; color: #115e59; text-align: lef
        t; padding: 8px 11px; border-bottom: 1px solid #d7e8e5; white-space: n
        owrap; }
.plan-criteria-table td { color: #334155; padding: 8px 11px; border-bottom: 1p
        x solid #edf4f2; line-height: 1.65; vertical-align: top; }
.plan-criteria-table tr:last-child td { border-bottom: 0; }
.plan-criteria-table tbody tr:nth-child(even) { background: #f7fcfb; }
.plan-criteria-note { color: #0f766e; font-size: 0.79rem; line-height: 1.7; pa
        dding: 8px 13px; background: #f3faf8; border-top: 1px solid #d7e8e5; }
/* 模拟统计图形 */
.plan-figure { margin: 16px 0; border: 1px solid #e2e8f0; border-radius: 12px;
         overflow: hidden; background: #fff; box-shadow: 0 3px 14px rgba(15,23
        ,42,.04); }
.plan-figure-title { color: #1e3a5f; font-size: 0.86rem; font-weight: 700; pad
        ding: 10px 16px; background: linear-gradient(90deg, #eff6ff, #f8fafc);
         border-bottom: 1px solid #e2e8f0; }
.plan-figure-scroll { padding: 10px 14px 4px; overflow-x: auto; }
.plan-related-title { color: #334155; font-size: 1.02rem; font-weight: 700; ma
        rgin: 28px 0 14px; }
/* ===== 分析方案页视觉增强 ===== */
/* Hero：叠加斜向光带与底部描边，提升层次 */
.plan-hero::before {
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(115deg, rgba(255,255,255,.10) 0%, rgba(255,255
        ,255,0) 32%, rgba(125,211,252,.08) 68%, rgba(255,255,255,0) 100%);
}
.plan-hero {
    border: 1px solid rgba(255,255,255,.16);
    background: linear-gradient(120deg, #12304f 0%, #1e5584 58%, #1c8798 100%)
        ;
}
.plan-eyebrow {
    display: inline-block; padding: 4px 12px; border-radius: 999px;
    background: rgba(165,216,243,.16); border: 1px solid rgba(165,216,243,.35)
        ;
    letter-spacing: 2px;
}
.plan-hero-meta { border-top: 1px solid rgba(255,255,255,.16); padding-top: 13
        px; }
/* 章节编号：渐变底 + 柔光，更醒目 */
.plan-section-number {
    position: relative;
    background: var(--plan-accent);
    background: linear-gradient(135deg, var(--plan-accent), color-mix(in srgb,
         var(--plan-accent) 72%, #0b1f3a));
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
.plan-result-columns > div:first-child::before { background: linear-gradient(9
        0deg, #7c5ac7, #a78bfa); }
.plan-result-columns > div:last-child::before { background: linear-gradient(90
        deg, #c25570, #e78aa3); }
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
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="outcom
        e"]) { --flow-accent: #ee8b25; --flow-soft: #fff3e3; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="purpos
        e"]) { --flow-accent: #8055d9; --flow-soft: #f2edff; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="group_
        structure"]) { --flow-accent: #e75b9b; --flow-soft: #ffedf6; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="covari
        ates"]) { --flow-accent: #20a774; --flow-soft: #e9f8f1; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="study_
        design"]) { --flow-accent: #2477df; --flow-soft: #eaf2ff; }
[data-testid="stHorizontalBlock"] > div:has(.flow-card-header[data-dim="sampli
        ng"]) { --flow-accent: #13a8ae; --flow-soft: #e7f8f8; }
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
.flow-card-title { font-size: 14px; font-weight: 700; line-height: 1.45; paddi
        ng-top: 2px; }
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton {
    margin-bottom: 6px;
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton butto
        n {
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
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton butto
        n:hover {
    background: var(--flow-soft) !important;
    border-color: var(--flow-accent) !important;
    color: var(--flow-accent) !important;
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton butto
        n[kind="primary"] {
    background: var(--flow-accent) !important;
    border-color: var(--flow-accent) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    box-shadow: 0 3px 8px rgba(24,45,75,.15);
}
[data-testid="stHorizontalBlock"]:has(> div .flow-card-header) .stButton butto
        n[kind="primary"]:hover {
    color: #ffffff !important;
    filter: brightness(.94);
}
@media only screen and (max-width: 900px) {
    [data-testid="stHorizontalBlock"]:has(> div .flow-card-header) { flex-wrap
        : wrap !important; }
    [data-testid="stHorizontalBlock"]:has(> div .flow-card-header) > div { fle
        x: 1 1 28% !important; }
}
@media only screen and (max-width: 768px) {
    .plan-hero { padding: 24px 22px; }
    .plan-example-grid { grid-template-columns: 1fr; }
    .plan-example-wide { grid-column: auto; }
    .plan-card { padding: 16px; }
    .plan-section-title { font-size: 1.08rem; }
    .plan-section-subtitle { display: none; }
    .plan-section-number { flex-basis: 38px; width: 38px; height: 38px; font-s
        ize: 1.05rem; }
    .plan-steps { padding: 4px 16px; }
    .plan-step { gap: 12px; }
    .plan-step-results { padding: 4px 16px; }
    .plan-result-columns { grid-template-columns: 1fr; gap: 9px; }
    [data-testid="stSidebar"] { min-width: 200px !important; max-width: 280px 
        !important; }
    .rec-card { padding: 10px 12px; }
    .stButton button { font-size: 0.95rem !important; padding: 0.5rem 0.8rem !
        important; }
}
</style>
"""
HOME_CSS = """
<style>
/* 首页：深蓝医疗主题渐变背景，避免外链图片加载失败导致空白 */
.stApp {
    background: radial-gradient(1200px 600px at 12% 10%, rgba(56,189,248,.30),
         transparent 60%),
                radial-gradient(1000px 520px at 88% 20%, rgba(129,140,248,.26)
        , transparent 60%),
                radial-gradient(900px 700px at 50% 100%, rgba(45,212,191,.16),
         transparent 62%),
                linear-gradient(160deg, #0b2545 0%, #123a63 42%, #0e2f52 100%)
         !important;
    background-attachment: fixed !important;
}
.block-container { padding-top: 3.2rem !important; padding-bottom: 2rem !impor
        tant; }
.wrap-all { width: 100%; text-align: center; max-width: 1120px; margin: 0 auto
        ; }
.home-hero { padding: 12px 0 26px; }
.home-eyebrow {
    display: inline-block; font-size: 0.82rem; font-weight: 700; letter-spacin
        g: 2px;
    color: #7dd3fc; background: rgba(125,211,252,.12); border: 1px solid rgba(
        125,211,252,.35);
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
    border-radius: 999px; text-decoration: none; border: none; cursor: pointer
        ;
    color: #ffffff !important; letter-spacing: 1px;
    background: linear-gradient(135deg, #38bdf8, #2563eb);
    box-shadow: 0 10px 30px rgba(37,99,235,.45), inset 0 1px 0 rgba(255,255,25
        5,.35);
    transition: transform .2s ease, box-shadow .2s ease;
}
.html-btn:hover {
    transform: translateY(-3px); color: #ffffff !important; text-decoration: n
        one;
    box-shadow: 0 16px 38px rgba(37,99,235,.55), inset 0 1px 0 rgba(255,255,25
        5,.35);
}
.home-stats { display: flex; flex-wrap: wrap; justify-content: center; gap: 18
        px; margin: 40px 0 8px; }
.stat-card {
    flex: 1 1 160px; max-width: 220px; padding: 20px 14px;
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.18)
        ;
    border-radius: 16px; backdrop-filter: blur(8px);
}
.stat-num { font-size: 2rem; font-weight: 800; color: #7dd3fc; line-height: 1.
        2; }
.stat-label { font-size: 0.86rem; color: #dbeafe; margin-top: 6px; letter-spac
        ing: .5px; }
.home-features { margin: 34px 0 12px; text-align: left; }
.feature-title { text-align: center; color: #e6f1ff; font-size: 1.1rem; font-w
        eight: 700; letter-spacing: 1px; margin-bottom: 18px; }
.feature-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16p
        x; }
.feature-card {
    background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.17)
        ;
    border-radius: 16px; padding: 20px 22px; backdrop-filter: blur(8px);
    transition: transform .18s ease, background .18s ease;
}
.feature-card:hover { transform: translateY(-4px); background: rgba(255,255,25
        5,.14); }
.feature-head { display: flex; align-items: center; gap: 12px; margin-bottom: 
        8px; }
.feature-icon {
    width: 40px; height: 40px; flex: 0 0 40px; border-radius: 11px;
    display: flex; align-items: center; justify-content: center; font-size: 1.
        2rem;
    background: rgba(125,211,252,.18); border: 1px solid rgba(125,211,252,.35)
        ;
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
                             type="primary" if st.session_state.page == page e
        lse "secondary",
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
                                   and st.session_state.selected_id == m["id"]
        ) else "secondary",
                use_container_width=True,
            ):
                go("method", m["id"])
def render_footer():
    st.divider()
    year = datetime.now().year
    st.caption(
        f"© {year} 长沙市疾病预防控制中心（长沙市卫生综合监督执法局） 版权所有 · 开发人员：谢赐福 · "
        "Python + Streamlit"
    )
    st.caption("⚠️ 本工具提供方法学参考，不替代统计专业人员判断与伦理审查要求。")
def render_badges(method):
    st.markdown(
        f'<span class="badge">{method["category"]}</span>'
        + "".join(f'<span class="tag-chip">{t}</span>' for t in method["tags"]
        [:8]),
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
        <span class="home-eyebrow">PUBLIC HEALTH STATISTICAL DECISION SUPPORT<
        /span>
        <h1 class="main-title">📊 公共卫生数据统计分析方法决策助手 V1.0</h1>
        <p class="home-subtitle">六步问答精准定位资料类型，自动生成分析思路、方法规则、<br>SAS / R / Pyth
        on 三语言代码与完整案例报告，让统计方法选择有据可依。</p>
        <a class="html-btn" href="?goto=wizard">🚀 开始选择方法</a>
        </div></div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""<div class="wrap-all"><div class="home-stats">
        <div class="stat-card"><div class="stat-num">{method_count}</div><div 
        class="stat-label">常用分析方法</div></div>
        <div class="stat-card"><div class="stat-num">6</div><div class="stat-l
        abel">步精准定位</div></div>
        <div class="stat-card"><div class="stat-num">3</div><div class="stat-l
        abel">语言代码</div></div>
        <div class="stat-card"><div class="stat-num">95%</div><div class="stat
        -label">可信区间</div></div>
        </div></div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        """<div class="wrap-all"><div class="home-features"><div class="featur
        e-title">核心能力</div><div class="feature-grid">
        <div class="feature-card"><div class="feature-head"><span class="featu
        re-icon">🎯</span><span class="feature-name">六步精准定位</span></div><div cl
        ass="feature-desc">从结局类型、分析目的、组间结构、协变量到研究设计与抽样方式，逐步锁定与资料类型匹配的分析方法。</di
        v></div>
        <div class="feature-card"><div class="feature-head"><span class="featu
        re-icon">🧪</span><span class="feature-name">前提假设检验</span></div><div cl
        ass="feature-desc">正态性、方差齐性、球形性、比例优势等前提检查全部内置，参数法与非参数法选择有据可依。</div></d
        iv>
        <div class="feature-card"><div class="feature-head"><span class="featu
        re-icon">💻</span><span class="feature-name">三语言全流程代码</span></div><div 
        class="feature-desc">按“描述 → 前提检查 → 方法选择 → 结果报告”组织 SAS / R / Python 代码，
        变量名统一为 Y、X1、X2。</div></div>
        <div class="feature-card"><div class="feature-head"><span class="featu
        re-icon">📑</span><span class="feature-name">完整案例报告</span></div><div cl
        ass="feature-desc">给出与示例一一对应的模拟数据与结果，并把各步骤串成一段连贯报告，可直接照此撰写论文。</div></d
        iv>
        </div></div></div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="wrap-all"><p class="copy-text">© {year} 长沙市疾病预防控制中心（长沙市卫生综合监督执法局） 版权所有
         · 开发人员：谢赐福</p></div>',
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
            ["正态性 + 方差齐性", "两组 P≥0.05 且 Levene 检验 P≥0.05", "两独立样本 t 检验（合并方差）"]
        ,
            ["正态性 + 方差不齐", "两组 P≥0.05 但 Levene 检验 P<0.05", "Welch t 检验"],
            ["明显偏态 / 等级", "任一组 Shapiro-Wilk P<0.05 且 Q-Q 图明显弯曲，或为等级资料", "Mann-
        Whitney U 检验（不要求正态与方差齐）"],
        ],
        "判定顺序：先看分布形态与正态性，再看方差齐性；参数法需两项前提同时满足，任一项明显违背即走非参数法或 Welch 校正。",
    ),
    "multi_independent_quant": (
        "多组独立定量资料：前提检验与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["残差正态性", "Shapiro-Wilk（残差）P≥0.05，Q-Q 图近似直线", "满足参数法前提"],
            ["正态 + 方差齐", "残差 P≥0.05 且 Levene 检验 P≥0.05", "单因素方差分析（ANOVA）+ Tuke
        y 事后比较"],
            ["正态 + 方差不齐", "残差 P≥0.05 但 Levene P<0.05", "Welch ANOVA + Games-Ho
        well 事后比较"],
            ["明显偏态 / 等级", "残差 P<0.05 或为等级资料", "Kruskal-Wallis H 检验 + Dunn 校正两两
        比较"],
        ],
        "整体检验 P<0.05 才做事后两两比较；两组时 ANOVA 与 t 检验等价，但两组应优先报告 t / Welch t。",
    ),
    "paired_quant": (
        "配对定量资料：差值前提检验与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["差值正态性", "对 d=后测−前测 做 Shapiro-Wilk：P≥0.05 且 Q-Q 图近似直线", "配对 t 检验"
        ],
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
            ["明显偏态 / 等级", "Shapiro-Wilk P<0.05 且图形明显偏态", "Wilcoxon 符号秩检验（与参考中位
        数比较）"],
            ["参考值来源", "参考值 μ0 有明确、可靠的外部依据", "报告均数差与95%CI，避免只报 P 值"],
        ],
        "样本量较大（n>50）时正态性检验易检出轻微偏离，应结合 Q-Q 图与偏度绝对值<1 综合判断。",
    ),
    "two_independent_binary": (
        "两独立样本二分类资料：χ² 与 Fisher 判定表（同一行条件须全部满足）",
        ["总例数 N 与理论频数 T", "判定标准（N 与 T 条件须同时满足）", "选用方法"],
        [
            ["N≥40 且全部 T≥5", "总例数≥40，且 4 格理论频数均≥5", "Pearson 卡方检验（不作连续性校正）"],
            ["N≥40 且 1≤T<5 的格子≤20%", "总例数≥40，且 T<5 的格子不超过 1 个（2×2 表≤20%）", "连续
        性校正卡方或 Fisher 确切概率法"],
            ["N<40 或任一 T<1 或 T<5 的格子>20%", "满足其中任意一条即落入本档", "Fisher 确切概率法（必须用）
        "],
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
            ["一致性评价", "检验差异后另报 Kappa 及95%CI（Kappa≥0.75 好，0.40～0.74 中等，<0.40 一般
        ）", "Kappa 一致性系数"],
        ],
        "McNemar 检验的是「不一致方向」是否有差异，不能替代一致性评价；不得用普通卡方忽略配对关系。",
    ),
    "multi_binary": (
        "二分类结局多因素：研究设计与模型判定（同一行条件须全部满足）",
        ["研究设计 / 条件", "判定标准", "模型与效应量"],
        [
            ["病例对照研究", "按结局抽样，无法计算发病率", "Logistic 回归 → 调整 OR（95%CI）；匹配设计用条件 Lo
        gistic"],
            ["横断面 / 队列 / 干预性", "可计算发生率或患病率", "Poisson 回归（稳健方差）→ 调整 RR（95%CI）"]
        ,
            ["过度离散", "Poisson 模型 Pearson 离散度>1.5", "改用负二项回归，仍报告 RR"],
            ["共线性", "VIF<5 且无完全分离", "满足后方可解释调整后效应量；X1、X2、X3、X4 按顺序纳入"],
        ],
        "单因素卡方/Fisher 仅用于筛查，不能替代多因素模型；OR 与 RR 均须报告95%CI，并结合设计解释。",
    ),
    "survival": (
        "生存资料：前提检验与方法判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准（看什么指标、P 值多少）", "选用方法"],
        [
            ["删失独立性", "删失与结局发生风险无关（由研究设计与随访记录判断）", "满足后方可做 Kaplan-Meier / Log-
        rank"],
            ["单因素比较", "保留时间到事件数据与删失状态，曲线不交叉", "Kaplan-Meier 曲线 + Log-rank 检验"]
        ,
            ["多因素校正", "需同时校正≥2 个因素，且事件数≥10×自变量个数", "Cox 比例风险回归 → 调整 HR（95%CI）"
        ],
            ["比例风险假设", "Schoenfeld 残差 / cox.zph 检验 P≥0.05 为满足；P<0.05 为违背", "满足
        用 Cox；违背用时依协变量或分层 Cox"],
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
            ["AUC 解释", "AUC 0.5～0.7 较低，0.7～0.9 中等，≥0.9 较高", "结合临床实用性，不能只看 AUC"
        ],
        ],
        "多标志物比较用 DeLong 检验；需校正混杂时构建 Logistic-ROC。",
    ),
    "correlation": (
        "两定量变量相关：分布与线性判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["双变量正态 + 线性", "两变量 Shapiro-Wilk 均 P≥0.05 且散点呈直线趋势", "Pearson 相关系数
         r（95%CI）"],
            ["偏态 / 等级 / 非线性单调", "任变量 P<0.05 或为等级资料，或散点呈单调曲线", "Spearman 秩相关 rs
        （95%CI）"],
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
            ["空模型 ICC", "先拟合仅含随机截距的空模型，计算 ICC=τ²/(τ²+σ²)", "ICC>0 说明存在个体内相关，不能
        用独立样本方法"],
            ["球形性", "Mauchly 检验 P≥0.05 为满足；P<0.05 为不满足", "满足用重复测量 ANOVA；不满足用 G
        reenhouse-Geisser 校正或混合模型"],
            ["自变量≥2 个", "同时含时间、组别及多个协变量", "线性混合效应模型或 GEE（二分类/计数用 GEE/GLMM）"],
            ["缺失机制", "随机缺失（MAR）且时间点完整记录", "混合模型/GEE 可直接处理，不做末次观测结转"],
        ],
        "同一 id 在多个时间点的数据不独立；先空模型估 ICC，再拟合完整模型。",
    ),
    "survey": (
        "复杂抽样资料：设计效应与权重判定（同一行条件须全部满足）",
        ["前提 / 条件", "判定标准", "选用方法"],
        [
            ["层 / PSU / 权重", "stratum、psu、weight 完整且权重无极端异常", "使用 SURVEY 过程 / 
        svydesign / 加权 GLM"],
            ["设计效应 DEFF", "DEFF=加权方差/简单随机方差；整群由空模型 ICC 计算 DEFF≈1+(n̄−1)ICC", "
        DEFF>1 时标准误须按抽样设计估计"],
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
            ["期望频数不足", "任一格 T<5 或 1≤T<5 格子>20%", "Fisher-Freeman-Halton 精确检验或 
        Monte Carlo 模拟"],
            ["中位数差异解释", "各组等级分布形状相似", "方可解释为中位数/分布位置差异"],
        ],
        "整体检验显著后才做事后两两比较，并用 Holm/Bonferroni 校正 P 值。",
    ),
    "prediction": (
        "预测建模：数据划分与性能判定",
        ["环节", "判定标准", "处理办法"],
        [
            ["训练集 / 验证集", "按 7:3 划分并固定随机种子，二分类按结局分层", "避免信息泄漏，验证集不参与建模"],
            ["区分度", "二分类看 ROC 的 AUC（95%CI），定量看 R²/RMSE", "AUC≥0.70 有一定区分度，≥0.8
        0 较好"],
            ["校准度", "校准斜率接近 1、截距接近 0；Hosmer-Lemeshow P≥0.05", "P<0.05 提示校准失配，需
        校准或重标定"],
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
            ["比例优势假设", "Brant 检验 P≥0.05 为满足；P<0.05 为违背", "满足用有序 Logistic；违背用多项
         Logistic 或部分比例优势模型"],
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
            ["多因素 / 一致性", "需校正≥2 个因素；或需评价两次判定一致性", "条件 Logistic（以 pair 分层）；Kap
        pa 及95%CI"],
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
            ["横断面 / 病例对照 + 生存时间", "无前瞻随访时间与事件状态", "不能做 Kaplan-Meier / Cox，改用二分
        类结局 Logistic 报告 OR"],
            ["生存分析前提", "必须具备 time（随访时间）与 event（1=事件/0=删失）", "需生存分析时改选队列研究或干预性研
        究并补充随访"],
            ["定量结局", "不同研究设计的定量分析方法相同", "按 t / ANOVA / 线性回归等常规路径分析"],
            ["分类结局多因素", "病例对照只能 OR；其他设计优先 RR", "按设计选择 Logistic 或 Poisson/负二项回归
        "],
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
        key = "paired_quant" if "定量" in title else ("paired_binary" if "二分类" i
        n title else "paired_categorical")
    elif "单组" in title:
        key = "single_quant" if "定量" in title else "single_categorical"
    elif "有序多分类结局" in title:
        key = "ordinal_model"
    elif "协变量调整" in title:
        key = "regression_quant"
    elif "相关分析" in title:
        key = "correlation"
    elif "多因素" in title or "二分类结局多因素" in title:
        key = "multi_binary" if "二分类" in title else ("regression_quant" if "定量
        " in title else "categorical_multi_group")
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
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in
         row) + "</tr>" for row in rows)
    return (
        f'<div class="plan-criteria">'
        f'<div class="plan-criteria-scroll"><table class="plan-criteria-table"
        >'
        f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
        f'<div class="plan-criteria-note">{html.escape(note)}</div>'
        f'</div>'
    )
# ============================
# 结果解释中的模拟统计图形（纯内联 SVG，无外部依赖）
# ============================
_SVG_COLORS = ["#2563eb", "#e07a3f", "#16a34a", "#7c5ac7", "#c25570", "#0891b2
        "]
def _svg_frame(title, body, legend="", note=""):
    legend_html = "".join(
        f'<g transform="translate({18 + i * 130}, 44)">'
        f'<rect x="0" y="-9" width="12" height="12" rx="3" fill="{_SVG_COLORS[
        i % len(_SVG_COLORS)]}"/>'
        f'<text x="18" y="1" font-size="12" fill="#475569">{html.escape(lbl)}<
        /text></g>'
        for i, lbl in enumerate(legend.split("|")) if lbl
    )
    note_html = f'<text x="24" y="322" font-size="11.5" fill="#64748b">{html.e
        scape(note)}</text>' if note else ""
    return (
        '<div class="plan-figure">'
        '<div class="plan-figure-title">📈 模拟统计图形（与示例数据对应，实际分析请以真实数据绘图为准）</div>
        '
        '<div class="plan-figure-scroll">'
        '<svg viewBox="0 0 820 340" xmlns="http://www.w3.org/2000/svg" role="i
        mg" '
        'style="width:100%;max-width:820px;height:auto;display:block">'
        '<rect x="0" y="0" width="820" height="340" rx="12" fill="#ffffff"/>'
        f'<text x="24" y="26" font-size="15" font-weight="700" fill="#1e3a5f">
        {html.escape(title)}</text>'
        f'{legend_html}{body}{note_html}'
        '</svg></div></div>'
    )
def _svg_axes(x0=64, y0=280, x1=770, y1=70, xlabel="", ylabel=""):
    return (
        f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="#94a3b8" strok
        e-width="1.5"/>'
        f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#94a3b8" strok
        e-width="1.5"/>'
        + "".join(
            f'<line x1="{x0}" y1="{y1 + i * (y0 - y1) / 4:.1f}" x2="{x1}" y2="
        {y1 + i * (y0 - y1) / 4:.1f}" '
            f'stroke="#eef2f7" stroke-width="1"/>'
            for i in range(5)
        )
        + (f'<text x="{(x0 + x1) / 2:.0f}" y="308" text-anchor="middle" font-s
        ize="12" fill="#475569">{html.escape(xlabel)}</text>' if xlabel else "
        ")
        + (f'<text x="18" y="{(y0 + y1) / 2:.0f}" text-anchor="middle" font-si
        ze="12" fill="#475569" '
           f'transform="rotate(-90 18 {(y0 + y1) / 2:.0f})">{html.escape(ylabe
        l)}</text>' if ylabel else "")
    )
def _svg_km():
    """Kaplan-Meier 生存曲线（阶跃函数 + 删失标记 + 中位生存参考线）。"""
    x0, y0, x1, y1 = 64, 280, 770, 70
    def px(m): return x0 + m / 60.0 * (x1 - x0)
    def py(s): return y0 - s * (y0 - y1)
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="随访时间（月）", ylabel="生存
        率")]
    for s in [0, .25, .5, .75, 1.0]:
        body.append(f'<text x="{x0 - 8}" y="{py(s) + 4:.1f}" text-anchor="end"
         font-size="11" fill="#64748b">{int(s * 100)}%</text>')
    for m in [0, 12, 24, 36, 48, 60]:
        body.append(f'<text x="{px(m):.1f}" y="{y0 + 18}" text-anchor="middle"
         font-size="11" fill="#64748b">{m}</text>')
    body.append(f'<line x1="{x0}" y1="{py(.5):.1f}" x2="{x1}" y2="{py(.5):.1f}
        " stroke="#cbd5e1" stroke-dasharray="5,4"/>')
    body.append(f'<text x="{x1 - 6}" y="{py(.5) - 6:.1f}" text-anchor="end" fo
        nt-size="11" fill="#94a3b8">50% 生存率</text>')
    curves = [
        ([(0, 1.0), (6, 1.0), (6, .96), (12, .94), (12, .825), (18, .80), (24,
         .74), (24, .72),
          (28, .68), (28, .50), (36, .44), (42, .40), (48, .34), (54, .30), (6
        0, .26)], _SVG_COLORS[0], "A 组", 28),
        ([(0, 1.0), (8, 1.0), (8, .97), (12, .95), (12, .883), (20, .85), (28,
         .78), (35, .70),
          (35, .50), (42, .45), (50, .39), (60, .34)], _SVG_COLORS[1], "B 组", 
        35),
    ]
    for pts, color, name, median in curves:
        d = f"M {px(pts[0][0]):.1f} {py(pts[0][1]):.1f}"
        for i in range(1, len(pts)):
            d += f" L {px(pts[i][0]):.1f} {py(pts[i - 1][1]):.1f} L {px(pts[i]
        [0]):.1f} {py(pts[i][1]):.1f}"
        body.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width=
        "2.6"/>')
        body.append(f'<line x1="{px(median):.1f}" y1="{py(.5):.1f}" x2="{px(me
        dian):.1f}" y2="{y0}" stroke="{color}" stroke-dasharray="3,3" stroke-w
        idth="1.2"/>')
        body.append(f'<circle cx="{px(median):.1f}" cy="{py(.5):.1f}" r="4.5" 
        fill="{color}"/>')
        body.append(f'<text x="{px(median):.1f}" y="{py(.5) - 8:.1f}" text-anc
        hor="middle" font-size="11" fill="{color}">{name}中位 {median}月</text>')
        # 删失标记
        for cm, cs in [(10, .96), (22, .80), (40, .44), (52, .30)]:
            body.append(f'<line x1="{px(cm) - 4:.1f}" y1="{py(cs):.1f}" x2="{p
        x(cm) + 4:.1f}" y2="{py(cs):.1f}" stroke="{color}" stroke-width="1.6"/
        >')
    return _svg_frame("Kaplan-Meier 生存曲线（分组比较）", "".join(body),
                      legend="A 组|B 组|+ 删失", note="Log-rank χ²=5.62，P=0.018；A/
        B 组中位生存 28/35 月，12 月生存率 82.5%/88.3%。")
def _svg_roc():
    x0, y0, x1, y1 = 64, 280, 360, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="1 − 特异度", ylabel="敏感
        度")]
    body.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#cbd5e
        1" stroke-dasharray="6,5" stroke-width="1.5"/>')
    body.append(f'<text x="{x0 + 190}" y="{y0 - 120}" font-size="11" fill="#94
        a3b8">参考线 AUC=0.50</text>')
    pts = [(0, 0), (.05, .30), (.10, .48), (.16, .62), (.22, .72), (.30, .80),
         (.40, .86),
           (.55, .91), (.70, .95), (.85, .98), (1, 1)]
    d = "M " + " L ".join(f"{x0 + px * (x1 - x0):.1f} {y0 - py * (y0 - y1):.1f
        }" for px, py in pts)
    body.append(f'<path d="{d}" fill="none" stroke="{_SVG_COLORS[0]}" stroke-w
        idth="3"/>')
    cx, cy = x0 + .206 * (x1 - x0), y0 - .817 * (y0 - y1)
    body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{_SVG_COLORS
        [1]}"/>')
    body.append(f'<text x="{cx + 12:.1f}" y="{cy - 8:.1f}" font-size="11" fill
        ="#b45309">截断值 13.2</text>')
    # 右侧指标卡
    cards = [("AUC", "0.86（95%CI 0.81～0.90）"), ("敏感度", "81.7%（95%CI 74.2%～87.6
        %）"),
             ("特异度", "79.4%（95%CI 72.9%～84.9%）"), ("约登指数", "0.611")]
    for i, (k, v) in enumerate(cards):
        yy = 92 + i * 46
        body.append(f'<rect x="410" y="{yy}" width="375" height="38" rx="8" fi
        ll="#f8fafc" stroke="#e2e8f0"/>')
        body.append(f'<text x="426" y="{yy + 24}" font-size="12" font-weight="
        700" fill="#2563eb">{html.escape(k)}</text>')
        body.append(f'<text x="500" y="{yy + 24}" font-size="12" fill="#334155
        ">{html.escape(v)}</text>')
    return _svg_frame("ROC 曲线与诊断效能", "".join(body), legend="marker ROC", note=
        "金标准：disease；以约登指数最大处确定最佳截断值。")
def _svg_boxplot():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="分组（X1）", ylabel="Y（收
        缩压 mmHg）")]
    for v in [100, 120, 140, 160, 180]:
        yy = y0 - (v - 90) / 100.0 * (y0 - y1)
        body.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" text-anchor="end" fo
        nt-size="11" fill="#64748b">{v}</text>')
    groups = [("A 组", 135.2, 13.6, 98, 182, 130, 143, _SVG_COLORS[0], 225),
              ("B 组", 128.7, 12.8, 96, 172, 124, 136, _SVG_COLORS[1], 555)]
    for name, mean, sd, lo, hi, q1, q3, color, cx in groups:
        def yy(v): return y0 - (v - 90) / 100.0 * (y0 - y1)
        body.append(f'<line x1="{cx}" y1="{yy(hi):.1f}" x2="{cx}" y2="{yy(lo):
        .1f}" stroke="{color}" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 30}" y1="{yy(hi):.1f}" x2="{cx + 30}" y2
        ="{yy(hi):.1f}" stroke="{color}" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 30}" y1="{yy(lo):.1f}" x2="{cx + 30}" y2
        ="{yy(lo):.1f}" stroke="{color}" stroke-width="2"/>')
        body.append(f'<rect x="{cx - 48}" y="{yy(q3):.1f}" width="96" height="
        {yy(q1) - yy(q3):.1f}" rx="5" fill="{color}" fill-opacity=".18" stroke
        ="{color}" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 48}" y1="{yy(mean):.1f}" x2="{cx + 48}" 
        y2="{yy(mean):.1f}" stroke="{color}" stroke-width="2.5"/>')
        body.append(f'<circle cx="{cx}" cy="{yy(mean):.1f}" r="4" fill="{color
        }"/>')
        body.append(f'<text x="{cx}" y="{y0 + 18}" text-anchor="middle" font-s
        ize="12" fill="#334155">{name}</text>')
        body.append(f'<text x="{cx}" y="{yy(hi) - 8:.1f}" text-anchor="middle"
         font-size="11" fill="{color}">{mean:.1f}±{sd:.1f}</text>')
    return _svg_frame("两组 Y 分布箱线图（含均数）", "".join(body), legend="A 组|B 组",
                      note="均数差 6.5 mmHg（95%CI 3.0～10.0），t=3.58，P=0.0004；Shapi
        ro-Wilk P≥0.05，Levene P=0.245。")
def _svg_histogram():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="Y（收缩压 mmHg）", ylabel
        ="频数")]
    heights = [10, 24, 46, 78, 110, 142, 168, 190, 205, 192, 176, 150, 118, 86
        , 58, 32, 16, 8]
    bw = (x1 - x0) / len(heights)
    for i, h in enumerate(heights):
        xx = x0 + i * bw
        hh = h / 220.0 * (y0 - y1)
        body.append(f'<rect x="{xx + 2:.1f}" y="{y0 - hh:.1f}" width="{bw - 4:
        .1f}" height="{hh:.1f}" rx="3" fill="{_SVG_COLORS[0]}" fill-opacity=".
        75"/>')
    # 正态曲线
    pts = []
    for i in range(60):
        t = i / 59.0
        x = x0 + t * (x1 - x0)
        z = (t - .5) * 5.2
        y = y0 - 205 * __import__("math").exp(-.5 * z * z) / 220.0 * (y0 - y1)
        pts.append(f"{x:.1f},{y:.1f}")
    body.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{_SVG
        _COLORS[1]}" stroke-width="2.5"/>')
    body.append(f'<text x="{x0 + 350}" y="{y1 + 16}" font-size="12" fill="{_SV
        G_COLORS[1]}">正态拟合曲线</text>')
    return _svg_frame("Y 分布直方图与正态拟合", "".join(body), legend="频数|正态曲线",
                      note="n=300；均数 128.6±13.8 mmHg（95%CI 127.0～130.2）；Shapir
        o-Wilk P=0.418，近似正态。")
def _svg_rate_bars():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="分组（X1）", ylabel="事件发
        生率（%）")]
    for v in [0, 10, 20, 30, 40, 50]:
        yy = y0 - v / 50.0 * (y0 - y1)
        body.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" text-anchor="end" fo
        nt-size="11" fill="#64748b">{v}%</text>')
    bars = [("A 组", 30.0, 22.0, 38.0, _SVG_COLORS[0], 225), ("B 组", 20.3, 13.3
        , 27.3, _SVG_COLORS[1], 555)]
    for name, val, lo, hi, color, cx in bars:
        def yy(v): return y0 - v / 50.0 * (y0 - y1)
        bh = y0 - yy(val)
        body.append(f'<rect x="{cx - 62}" y="{yy(val):.1f}" width="124" height
        ="{bh:.1f}" rx="6" fill="{color}" fill-opacity=".82"/>')
        body.append(f'<line x1="{cx}" y1="{yy(hi):.1f}" x2="{cx}" y2="{yy(lo):
        .1f}" stroke="#334155" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 14}" y1="{yy(hi):.1f}" x2="{cx + 14}" y2
        ="{yy(hi):.1f}" stroke="#334155" stroke-width="2"/>')
        body.append(f'<line x1="{cx - 14}" y1="{yy(lo):.1f}" x2="{cx + 14}" y2
        ="{yy(lo):.1f}" stroke="#334155" stroke-width="2"/>')
        body.append(f'<text x="{cx}" y="{yy(hi) - 10:.1f}" text-anchor="middle
        " font-size="12" font-weight="700" fill="#1e3a5f">{val:.1f}% (95%CI {l
        o:.1f}%～{hi:.1f}%)</text>')
        body.append(f'<text x="{cx}" y="{y0 + 18}" text-anchor="middle" font-s
        ize="12" fill="#334155">{name}</text>')
    return _svg_frame("分组事件率及 95%CI（Wilson 法）", "".join(body), legend="A 组|B 组
        |95%CI",
                      note="率差 9.7%（95%CI -0.7%～20.1%）；最小期望频数 22.8，Pearson χ²=
        3.02，P=0.082。")
def _svg_scatter():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="X1（BMI, kg/m²）", yla
        bel="Y（收缩压, mmHg）")]
    import random
    rng = random.Random(42)
    for _ in range(70):
        bmi = rng.uniform(18, 34)
        sbp = 92 + 1.8 * bmi + rng.gauss(0, 9)
        cx = x0 + (bmi - 17) / 18.0 * (x1 - x0)
        cy = y0 - (sbp - 90) / 80.0 * (y0 - y1)
        body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="{_SVG_
        COLORS[0]}" fill-opacity=".55"/>')
    sx = lambda b: x0 + (b - 17) / 18.0 * (x1 - x0)
    sy = lambda s: y0 - (s - 90) / 80.0 * (y0 - y1)
    body.append(f'<line x1="{sx(18):.1f}" y1="{sy(92 + 1.8 * 18):.1f}" x2="{sx
        (34):.1f}" y2="{sy(92 + 1.8 * 34):.1f}" stroke="{_SVG_COLORS[1]}" stro
        ke-width="3"/>')
    return _svg_frame("Y 与 X1 散点图及线性趋势线", "".join(body), legend="观测点|趋势线",
                      note="Pearson r=0.42（95%CI 0.31～0.52），P<0.001；双变量 Shapir
        o-Wilk P≥0.05，满足 Pearson 相关条件。")
def _svg_trend():
    x0, y0, x1, y1 = 64, 280, 770, 70
    body = [_svg_axes(x0=x0, y0=y0, x1=x1, y1=y1, xlabel="测量时间（周）", ylabel="Y 
        均数")]
    for v in [110, 120, 130, 140]:
        yy = y0 - (v - 105) / 40.0 * (y0 - y1)
        body.append(f'<text x="{x0 - 8}" y="{yy + 4:.1f}" text-anchor="end" fo
        nt-size="11" fill="#64748b">{v}</text>')
    times = [0, 12, 24]
    series = [("A 组", [130.2, 124.1, 121.5], _SVG_COLORS[0]), ("B 组", [129.8, 
        121.6, 114.2], _SVG_COLORS[1])]
    for name, vals, color in series:
        pts = " ".join(f"{x0 + 60 + t * 24:.1f},{y0 - (v - 105) / 40.0 * (y0 -
         y1):.1f}" for t, v in zip(times, vals))
        body.append(f'<polyline points="{pts}" fill="none" stroke="{color}" st
        roke-width="3"/>')
        for t, v in zip(times, vals):
            cx, cy = x0 + 60 + t * 24, y0 - (v - 105) / 40.0 * (y0 - y1)
            body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{c
        olor}"/>')
    for t in times:
        body.append(f'<text x="{x0 + 60 + t * 24:.1f}" y="{y0 + 18}" text-anch
        or="middle" font-size="12" fill="#334155">{t} 周</text>')
    return _svg_frame("重复测量 Y 的时间趋势（组别×时间）", "".join(body), legend="A 组|B 组",
                      note="空模型 ICC=0.434；时间×组别 P=0.018，B 组下降更快；采用混合效应模型处理个体内相
        关。")
def _svg_forest():
    """回归/多因素效应量森林图。"""
    rows = [
        ("X1", 2.06, 1.42, 2.99, "P<0.001"),
        ("X2", 1.45, 1.02, 2.06, "P=0.038"),
        ("X3", 1.12, 0.84, 1.49, "P=0.442"),
    ]
    body = [f'<text x="{x0}" y="66" font-size="11.5" fill="#64748b">效应量（OR / R
        R）及 95%CI</text>' for x0 in [300]]
    body.append('<line x1="330" y1="76" x2="330" y2="268" stroke="#94a3b8" str
        oke-dasharray="5,4" stroke-width="1.5"/>')
    body.append('<text x="330" y="285" text-anchor="middle" font-size="11" fil
        l="#64748b">1.0（无效线）</text>')
    def xx(v): return 120 + (v - .5) / 3.0 * 620
    for i, (name, est, lo, hi, pv) in enumerate(rows):
        yy = 104 + i * 56
        body.append(f'<text x="42" y="{yy + 4}" font-size="13" font-weight="70
        0" fill="#1e3a5f">{name}</text>')
        body.append(f'<line x1="{xx(lo):.1f}" y1="{yy}" x2="{xx(hi):.1f}" y2="
        {yy}" stroke="{_SVG_COLORS[0]}" stroke-width="3"/>')
        body.append(f'<line x1="{xx(lo):.1f}" y1="{yy - 6}" x2="{xx(lo):.1f}" 
        y2="{yy + 6}" stroke="{_SVG_COLORS[0]}" stroke-width="2"/>')
        body.append(f'<line x1="{xx(hi):.1f}" y1="{yy - 6}" x2="{xx(hi):.1f}" 
        y2="{yy + 6}" stroke="{_SVG_COLORS[0]}" stroke-width="2"/>')
        body.append(f'<circle cx="{xx(est):.1f}" cy="{yy}" r="6" fill="{_SVG_C
        OLORS[1]}"/>')
        body.append(f'<text x="760" y="{yy + 4}" text-anchor="end" font-size="
        11.5" fill="#475569">{est:.2f} ({lo:.2f}～{hi:.2f}) {pv}</text>')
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
        return _svg_histogram() if (outcome in {"", "定量"}) else _svg_rate_bars
        ()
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
    subtitle_html = f'<div class="plan-section-subtitle">{html.escape(subtitle
        )}</div>' if subtitle else ""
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
                    <div class="plan-field-text plan-scenario">{html.escape(ex
        .get('scenario', ''))}</div>
                </div>
                <div class="plan-example-item plan-example-wide">
                    <div class="plan-field-label">研究背景</div>
                    <div class="plan-field-text">{html.escape(ex['background']
        )}</div>
                </div>
                <div class="plan-example-item plan-example-wide">
                    <div class="plan-field-label">数据形式</div>
                    <div class="plan-field-text">{html.escape(ex['data'])}</di
        v>
                    {_example_preview(ex)}
                </div>
                <div class="plan-example-item">
                    <div class="plan-field-label">变量与设计</div>
                    <div class="plan-field-text">{html.escape(ex['variables'])
        }</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _plan_section_heading(2, "分析思路", "按分析顺序逐层推进，判定标准与前提检验 P 值直接列在步骤中", "teal")
    criteria = {idx: _render_criteria_table(caption, headers, rows, note)
                for idx, caption, headers, rows, note in _criteria_for_plan(pl
        an)}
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
    _plan_section_heading(3, "程序代码", "代码按“描述 → 前提检查 → 方法选择 → 结果报告”组织，变量名按 Y、X1
        、X2 顺序", "amber")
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
        f'<div class="plan-card plan-report"><div class="plan-report-label">总体
        报告建议</div><div class="plan-report-text">{html.escape(plan["report"])}<
        /div></div>',
        unsafe_allow_html=True,
    )
    figure_html = _plan_stat_figure(plan)
    if figure_html:
        st.markdown(figure_html, unsafe_allow_html=True)
    st.markdown('<div class="plan-result-note">以下为与参考示例对应的模拟演示结果，按分析思路逐步呈现；实际研
        究请以真实数据运行结果为准。</div>', unsafe_allow_html=True)
    result_html = ['<div class="plan-card plan-step-results">']
    for i, ((step_title, _), (demo, result)) in enumerate(zip(plan["steps"], p
        lan["step_results"]), start=1):
        text = result if result else demo
        result_html.append(
            f'<div class="plan-result-item">'
            f'<div class="plan-result-step"><span>{i}</span>{html.escape(step_
        title)}</div>'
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
        f'<div class="plan-case-text">{html.escape(case_text).replace(chr(10),
         "<br>")}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="plan-related-title">本方案涉及的方法详情</div>', unsafe_all
        ow_html=True)
    related = [METHOD_BY_ID[mid] for mid in plan["methods"] if mid in METHOD_B
        Y_ID]
    if related:
        for row_start in range(0, len(related), 3):
            cols = st.columns(min(3, len(related) - row_start))
            for col, method in zip(cols, related[row_start:row_start + 3]):
                if col.button(f"查看《{method['name']}》", key=f"plan_detail_{meth
        od['id']}", use_container_width=True):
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
            f'<div class="flow-card-header" data-dim="{dim}" style="background
        :{accent}">'
            f'<span class="flow-card-number">{number}</span>'
            f'<span class="flow-card-title">{html.escape(DIM_LABEL[dim])}</spa
        n></div>',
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
    st.title("📊 公共卫生数据统计分析方法决策助手 V1.0")
    st.caption("六个问题横向排列，前四项确定资料类型与分析方法，后两项修正效应量解释与标准误。"
               "点击选项即可选择，再次点击可取消；已选选项自动加深为对应主题色。")
    ui_dims = list(WIZARD_OPTIONS_UI.keys())
    answers = st.session_state.wiz_answers
    # 选择卡片始终保留，生成方案后仅在下方追加结果，不改变选择区样式。
    render_horizontal_selector(answers)
    selected_count = sum(answers.get(dim, UNCERTAIN) != UNCERTAIN for dim in u
        i_dims)
    st.caption(f"已选择 {selected_count} / 6 个问题；第 2 项（分析目的）为必选，其余可留空按通用条件处理。")
    c1, c2 = st.columns([1, 2])
    if c1.button("↺ 清空选择", use_container_width=True):
        st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIONS_U
        I}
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
            st.markdown(f'<div class="note-box">{warning}</div>', unsafe_allow
        _html=True)
        design_note = DESIGN_NOTES.get(legacy.get("study_design"))
        if design_note:
            st.markdown(f'<div class="tip-box">{design_note}</div>', unsafe_al
        low_html=True)
        plan = build_analysis_plan(legacy)
        render_analysis_plan(plan)
        if st.button("🔄 重新选择"):
            st.session_state.wiz_done = False
            st.session_state.wiz_step = 1
            st.session_state.wiz_answers = {k: UNCERTAIN for k in WIZARD_OPTIO
        NS_UI}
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
    keyword = st.text_input("🔎 关键词检索（方法名 / 适用条件 / 标签）", placeholder="例如：配对、生存、
        logistic、偏态")
    filter_values = {}
    for row_start in range(0, len(WIZARD_OPTIONS), 3):
        cols = st.columns(3)
        for offset, dim in enumerate(list(WIZARD_OPTIONS)[row_start:row_start 
        + 3]):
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
            if st.button("查看详情", key=f"lib_{m['id']}", use_container_width=Tru
        e):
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
    method["assumptions"] = [_rename_variables(x, naming) for x in original.ge
        t("assumptions", [])]
    method["codes"] = {lang: _rename_variables(code, naming) for lang, code in
         original["codes"].items()}
    method["example"] = {key: _rename_variables(value, naming) for key, value 
        in original["example"].items()}
    st.markdown(f"### 📖 方法详情 / {method['category']}")
    st.title(method["name"])
    render_badges(method)
    tab_overview, tab_sas, tab_r, tab_py, tab_checks, tab_example = st.tabs(
        ["📌 方法要点", "💻 SAS 代码", "💻 R 代码", "💻 Python 代码", "🔎 前提假设检验", "📝 分析示例"]
    )
    with tab_overview:
        st.markdown('<div class="section-title">适用场景</div>', unsafe_allow_html
        =True)
        st.write(method["scenario"])
        st.markdown('<div class="section-title">选择依据</div>', unsafe_allow_html
        =True)
        st.markdown(f'<div class="tip-box">{method["criteria"]}</div>', unsafe
        _allow_html=True)
        st.markdown('<div class="section-title">前提条件与假设</div>', unsafe_allow_h
        tml=True)
        for a in method["assumptions"]:
            st.markdown(f"- {a}")
        st.markdown(
            '<div class="note-box">提示：前提假设不能仅凭一个 P 值机械判定。'
            '独立性、随机抽样、随机删失、金标准可靠性等需结合研究设计判断；'
            'Shapiro-Wilk 检验在样本量过大或过小时效能有限，应同时查看 Q-Q 图、直方图、偏度与峰度。'
            '可执行的 SAS / R / Python 前提检验代码已追加到各分析程序末尾，并在“前提假设检验”页单独列出。</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="section-title">核心统计量</div>', unsafe_allow_htm
        l=True)
        st.write(method["statistic"])
        st.markdown('<div class="section-title">常见误区</div>', unsafe_allow_html
        =True)
        st.markdown(f'<div class="note-box">{method["pitfalls"]}</div>', unsaf
        e_allow_html=True)
        st.markdown('<div class="section-title">参考文献</div>', unsafe_allow_html
        =True)
        st.caption(method["ref"])
    code_note = {
        "SAS": "说明：变量名需替换为实际数据；`df` 表示分析数据集。SAS 过程步中分类变量通常用 CLASS 语句声明。",
        "R": "说明：需先读入数据（如 `df <- read.csv(\"data.csv\")`）；部分方法需安装 car / lme4 /
         survival / pROC 等包。",
        "Python": "说明：需安装 pandas、scipy、statsmodels；生存分析需 lifelines，ROC 需 sciki
        t-learn。示例默认 df 为 DataFrame。",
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
        check_sas, check_r, check_py = st.tabs(["SAS 前提检验", "R 前提检验", "Python 
        前提检验"])
        checks = {lang: _rename_variables(code, naming) for lang, code in ASSU
        MPTION_CHECKS.get(method["id"], {}).items()}
        for tab, lang, label in [
            (check_sas, "SAS", "sas"), (check_r, "R", "r"), (check_py, "Python
        ", "python"),
        ]:
            with tab:
                st.code(checks.get(lang, "# 暂无"), language=label, line_numbers
        =True)
    with tab_example:
        ex = method["example"]
        st.markdown('<div class="section-title">研究背景</div>', unsafe_allow_html
        =True)
        st.write(ex["background"])
        st.markdown('<div class="section-title">数据说明</div>', unsafe_allow_html
        =True)
        st.write(ex["data"])
        st.markdown('<div class="section-title">分析步骤</div>', unsafe_allow_html
        =True)
        st.write(ex["steps"])
        st.markdown('<div class="section-title">结果解读</div>', unsafe_allow_html
        =True)
        st.markdown(f'<div class="tip-box">{ex["interpret"]}</div>', unsafe_al
        low_html=True)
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
