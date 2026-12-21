# 重编码手册与双编码一致性流程（提案）

状态：**前瞻性提案，未对现有 60 个 token 使用，也不改变 `REPORT.md` 的任何数字。**
本手册把 [`discourse-activation-manual.md`](discourse-activation-manual.md) 的字段和
[`deixis-as-sentence-category.md`](deixis-as-sentence-category.md) 的 `position` 变量合成一份
可执行的编码表。`data/recode_template.csv` 是 60 行空表，含 id、form 以及 P/T/F 三句上下文，没有填入任何编码。

## 1. 什么时候用

只有在**两个编码员都完成独立编码并达到可接受一致性之后**，新编码才能用于检验 H1–H4。
现有 `data/manual_codes.csv` 来自单一 AI 辅助编码员，不能冒充双人金标准，也不被本工具改写。

## 2. 编码单位

- 单位是 `data/tokens.csv` 中的每个指示词 token，id 1–60。
- 判断激活时只看该行提供的 P（前一句）、T（目标句）、F（后一句），不得查原文补上下文。
- 目标词义先判 `unit_type`。若非限定词或代词（如 degree adverb），后续不适用字段填 `NA`，并在 `note` 写明理由。

## 3. 字段与允许值

| 字段 | 允许值 | 判据 |
|---|---|---|
| `unit_type` | `determiner`, `pronoun`, `degree_adverb`, `elliptical_NP`, `other` | 看目标词在句中的结构功能，不看形式；`these two` 这类省略名词的数为 `elliptical_NP`，`this rich` 这类程度用法为 `degree_adverb`。 |
| `mention_type` | `pronoun`, `proper_name`, `definite_NP`, `demonstrative`, `generic`, `other`, `NA` | 指称对象以什么形式被提及；kind-referring（如 `those young ladies who…` 泛指一类）记 `generic`。 |
| `information_status` | `discourse_new`, `hearer_new`, `discourse_old`, `inferrable`, `NA` | `discourse_old`：前文已明说；`inferrable`：可由前文 bridging 推出但未明说；`hearer_new`/`discourse_new` 按 SLP3 术语区分听话人新与语篇新。 |
| `grammatical_role` | `subject`, `object`, `possessor`, `other`, `NA` | 指称对象（不是指示词本身）在目标句中的句法角色。 |
| `centering_status` | `Cb_continue`, `Cb_retain`, `Cb_shift`, `no_antecedent`, `NA` | 按目标句的 backward-looking center 与上一句 Cb 的关系判；没有可识别先行语时记 `no_antecedent`。 |
| `distance_sentences` | 非负整数或 `NA` | 最近一次明说同一实体距目标句的句数；本句内（P 或 T 前半）记 0；无先行语记 `NA`。 |
| `competitor` | `0`, `1`, `NA` | 窗口内是否有另一个与指示词指称对象同性别/同类型、更中心化的实体，能竞争“最近提及”的判断。 |
| `position` | `topic`, `subject`, `object`, `other`, `NA` | 按 `deixis-as-sentence-category.md` 判据；英语非话题优先语料大多为 `NA`，不要硬套汉语话题标准。 |
| `note` | 自由文本 | 一句话写依据或边界判断；参与复核，不参与 kappa。 |

## 4. 编码流程

1. 生成空表：`python -m deixis recode-template --out data/recode_template.csv`。模板已带 `preceding_sentence`、`target_sentence`、`following_sentence` 三列，编码员不必再另开 `tokens.csv` 对照。
2. 复制为 `recode_A.csv` 与 `recode_B.csv`，两位编码员**背靠背**独立填写；不得看对方文件，不得看假设方向。
3. 填完后运行一致性检查：
   `python -m deixis agreement --a recode_A.csv --b recode_B.csv --json results/recode_agreement.json`
4. 工具会拒绝空值、非法值、重复 id，以及两人 id 集合不一致的输入（退出码 2），避免悄悄丢掉样本。
5. 对每个字段报告一致率和 Cohen's kappa；某一字段在两人中只有一个取值时 kappa 无定义，工具显示 `undefined`。
6. 导出分歧单元格：`python -m deixis disagreements --a recode_A.csv --b recode_B.csv --out disagreements.csv`。每行一个分歧单元格，含 `value_a`、`value_b`、空白的 `resolved_value` 与 `note`，供两位编码员逐条讨论、记录裁定依据。
7. 先讨论分歧、修订判据，再重新独立编码；**不得只改一方使数字好看**。修订记录写进预注册文件。

## 5. 报告口径

- 主要报告 `information_status` 与 `centering_status` 的 kappa，其他字段作为描述。
- 不要为 kappa 设事后门槛；若要设，需在编码前写定（常见参考口径：Landis & Koch 1977 的 0.41–0.60 中等、0.61–0.80 较高，这是参考而非硬标准）。
- 原 60 token 的零结果保持原样；重编码是新研究问题，样本量 n=60、两个 19 世纪小说，外推仍受限。
- 本手册不声称 H1–H4 成立或失败；没有新结果。

## 6. 文件

- 模板：`data/recode_template.csv`（空表，含 P/T/F 上下文，不含编码）
- 分歧导出：`python -m deixis disagreements`，只导出不一致单元格，不自动改任何一方标签
- 工具：`deixis/recode.py`，CLI 入口见 `deixis/__main__.py`
- 测试：`tests/test_recode.py`
