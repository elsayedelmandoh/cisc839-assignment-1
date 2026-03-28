# cisc839 assignment 1 -- review effort analysis of agentic pull requests
**elmandoua, elsayed | march 2026**

---

## part 1 -- paper review (10%)

**paper:** *understanding dominant themes in reviewing agentic ai-authored code* (paper 05)

**q1: main analytical questions and evaluation**

the paper addresses three research questions: (rq1) how accurately can llms annotate themes of code reviews on agentic prs? (rq2) what topics receive the most attention when reviewing agentic prs? (rq3) what comment themes dominate in accepted vs rejected prs? these are well-formulated because they follow a logical pipeline -- rq1 validates the annotation tool before rq2 and rq3 apply it at scale. establishing llm reliability first makes the downstream findings defensible, and rq3 directly connects review themes to pr outcomes, which is the most actionable result.

**q2: data preparation**

the authors used the aidev-pop dataset, joining pull_request, pr_reviews, and pr_review_comments to produce 19,450 review comments across 3,177 prs. all review comment bodies per pr were concatenated into a single document. bertopic modeling was applied to discover themes, then chatgpt was used to consolidate them into 12 thematic categories. for rq3, "rejected" prs were defined as those with a valid closed_at but a null merged_at; "accepted" prs had both timestamps.

**q3: two critical limitations**

(1) *data quality -- definition of rejection:* classifying a pr as "rejected" solely by the absence of merged_at is unreliable. prs can be closed for administrative reasons (repo archival, duplicate, author withdrawal) unrelated to code quality. this contaminates the rejected group with false negatives, potentially skewing the rq3 theme distributions toward non-technical causes.

(2) *methodology -- annotation reliability:* the validation set used to benchmark the llm annotator was labelled by a single author, lacking inter-rater reliability. this introduces potential bias into the ground truth. even with high agreement scores, llm labelling may misinterpret project-specific terminology, skewing the final theme frequency distribution.

---

## part 2 -- review effort analysis (60%)

### task 1: research question refinement

**refined rq:** do agentic pull requests authored by ai coding agents require significantly greater review effort than human-authored prs in popular open-source repositories, as measured by time-to-merge and reviewer-engagement signals?

**review effort metrics:**

| metric | source | rationale |
|--------|--------|-----------|
| time-to-merge (hours) | merged_at - created_at | only metric covering both agentic and human prs; captures full review cycle |
| formal review count | pr_reviews | each review round signals the pr was not accepted on first inspection |
| inline review comment count | pr_review_comments | code-level scrutiny: each comment reflects a flagged line |

general pr comments were excluded (contain bot messages). commit count reflects author iteration, not reviewer effort. churn is a size confounder controlled in regression, not a metric.

**scope:** aidev-pop (2,807 repos with 100+ stars), december 2024 to july 2025, merged prs only, top-5% churn outliers removed. final dataset: **27,640 prs** (22,559 agentic, 5,081 human). note: pr_reviews and pr_review_comments cover agentic prs only; time-to-merge is the sole cross-group metric.

### task 2: exploratory data analysis

![viz 1 -- time-to-merge distribution: agentic vs human](docs/06-results/viz1_time_to_merge_binary.png)

**viz 1 -- ttm distribution:** agentic prs merge dramatically faster than human prs (median 0.04 h vs 3.89 h). on the log scale the two distributions are clearly separated: agentic prs concentrate in the sub-hour range while human prs spread across hours to days. this suggests agentic prs face less review friction or benefit from auto-merge ci workflows.

![viz 2 -- time-to-merge by individual agent](docs/06-results/viz2_time_to_merge_by_agent.png)

**viz 2 -- ttm by agent:** within the agentic group, merge speed varies widely. openai codex (median 0.01 h) and cursor (0.47 h) are the fastest; copilot (12.93 h) is the slowest and the only agent exceeding the human baseline (3.89 h). this suggests copilot prs face genuine reviewer engagement rather than auto-merge.

![viz 3 -- reviewer engagement by agent (agentic prs only)](docs/06-results/viz3_review_engagement_by_agent.png)

**viz 3 -- reviewer engagement (agentic prs with review data, n=5,125):** copilot receives the most scrutiny (median 3 formal reviews, 2 inline comments), consistent with its slow merge time. cursor and devin receive 1 formal review each. the engagement pattern mirrors the ttm results -- agents with more reviews take longer to merge. human prs are excluded because pr_reviews was not collected for them by design.

**descriptive statistics summary:**

| agent | prs | review data coverage | median ttm (h) | median formal reviews |
|-------|-----|---------------------|----------------|----------------------|
| human | 5,081 | 0% | 3.89 | n/a |
| openai_codex | 17,424 | 10% | 0.01 | n/a |
| devin | 2,240 | 61% | 1.44 | 1 |
| copilot | 1,793 | 84% | 12.93 | 3 |
| cursor | 887 | 54% | 0.47 | 1 |
| claude_code | 215 | 48% | 0.94 | 2 |

### task 3: hypothesis testing

**h0:** the distribution of time-to-merge for agentic and human prs are identical. **h1 (two-sided):** the distributions differ significantly.

**test:** mann-whitney u (non-parametric; data is heavily right-skewed, ruling out a t-test). effect size: cliff's delta (delta).

**primary result:** u = 23,994,678, p < 0.001, delta = -0.581 (large effect). **reject h0.** agentic prs are stochastically much faster to merge. per-agent bonferroni-corrected tests (alpha = 0.05/6 = 0.0083) show all five agents individually reject h0:

| agent | median ttm (h) | cliff's delta | direction |
|-------|---------------|--------------|-----------|
| openai_codex | 0.01 | -0.735 (large) | much faster |
| cursor | 0.47 | -0.334 (medium) | faster |
| claude_code | 0.94 | -0.184 (small) | faster |
| devin | 1.44 | -0.151 (small) | faster |
| **copilot** | **12.93** | **+0.208 (small)** | **slower than human** |

copilot is the sole exception: its prs take longer than human prs, consistent with its high reviewer engagement.

### task 4: regression analysis

**model design:** the response variable is `log1p(ttm)` -- ttm is heavily right-skewed (confirmed in task 2-3), so a logtransformation  produces  a  near-normal  response  suitable  for  ols.  churn  is  likewise  log-transformed  for  the  samereason. `files_changed` is retained on the original scale as a linear pr-size proxy. pr review counts (formal reviews,inline  comments)  were  not  used  as  the  dependent  variable  because  `pr_reviews`  and  `pr_review_comments`  coveragentic prs only, making cross-group regression impossible. `is_agentic_int` (1=agentic, 0=human) is the key binary indicator; a negative coefficient means agentic prs merge faster than the human reference group after controlling forpr size.

**model 1 (binary):** `log1p(ttm) ~ is_agentic + log1p(churn) + files_changed`, n = 27,640. is_agentic coefficient = **-1.99** (p < 0.001, 95% ci: [-2.06, -1.92]). r-squared = 0.142. being agentic is associated with a 1.99-unit decrease in log1p(ttm) controlling for pr size. human pr size data (total_churn, total_files_changed) was filled to 0 due to missing pr_commit_details -- a limitation acknowledged below.

**model 2 (per-agent):** `log1p(ttm) ~ agent + log1p(churn) + files_changed`, human as reference category. `r-squared=0.293`. all agents except copilot have significantly negative coefficients. copilot coef=+0.122 (p=0.006)confirms slower merge than human after controlling for size. the jump from `r-squared=0.142 to 0.293` shows agentidentity -- not just the binary agentic flag -- is the primary driver of ttm variance

### task 5: summary and limitations

agentic prs overall do **not** require more review effort than human prs -- they merge significantly faster (p < 0.001, delta = -0.581, regression coef = -1.99). copilot is the sole exception, requiring more review effort by all three measures. agent identity explains more variance in ttm (r-squared = 0.293) than the binary flag alone (0.142).

**limitations:** (1) human pr review data (pr_reviews, pr_review_comments) is absent from aidev by dataset design, restricting cross-group comparison to time-to-merge only. (2) human pr size variables are structurally zero due to missing pr_commit_details, biasing size controls. (3) time-to-merge proxies calendar time, not cognitive effort; fast merges may reflect auto-merge rather than easy code. (4) openai codex has only 10% review data coverage, limiting engagement metric reliability.

---

## part 3 -- genai-augmented reanalysis (30%)

### task 1: ai usage (10%)

**tool used:** claude code (claude sonnet 4.6, claude.ai/code cli). in part 2, ai was restricted to coding support and conceptualclarification; all analytical decisions were made by elsayed elmandoua

**part 2 usage -- coding support only:**

| prompt | ai role | classification |
|--------|---------|----------------|
| "write load_data() and prepare_analysis_df() with top-5% churn filter" | wrote helper.py functions and settings.py constants | coding support |
| "does pr_reviews cover human prs or only agentic?" | confirmed coverage is agentic-only; suggested has_review_data flag | conceptual clarification |
| "write code for viz 1: overlapping histograms, linear and log scale" | wrote seaborn/matplotlib code; fixed a colormap keyerror on first run | coding support |
| "implement mann_u_and_cliffs_delta() and write per-agent bonferroni loop" | implemented test function and loop | coding support |
| "write ols model: log_ttm ~ is_agentic_int + log_churn + files_changed" | wrote model code; diagnosed silent dropna() removing all 5,081 human rows | coding support + bug fix |

all analytical decisions in part 2 -- metric selection, test choice, model design, interpretation -- were made by the analyst. ai was restricted to implementing already-decided designs and clarifying a dataset scope question.

**part 3 usage -- ai as co-engineer:** ai identified pr_task_type and human_pr_task_type as unused tables with 100% coverage for both groups, proposed adding task_type and log_stars as controls, designed models 3-5, and interpreted the counter-intuitive coefficient direction.

### task 2: pipeline comparison (20%)

**pipeline differences:**

| dimension | part 2 baseline | part 3 genai-augmented |
|-----------|----------------|------------------------|
| control variables | log_churn, files_changed | + task_type (both groups), log_stars (agentic-only) |
| data sources used | 5 tables | + pr_task_type, human_pr_task_type, repository |
| model count | 2 | 3 |

**results comparison:**

| model | r-squared | is_agentic coef |
|-------|-----------|----------------|
| part2 model 1 (binary) | 0.142 | -1.99 |
| part3 model 3 (binary + task_type) | 0.156 | -2.10 |
| part2 model 2 (per-agent) | 0.293 | -- |
| part3 model 4 (per-agent + task_type) | 0.297 | -- |
| part3 model 5 (agentic-only + task_type + log_stars) | 0.318 | -- |

adding task_type improved r-squared by 10% in the binary model. the is_agentic coefficient became **more negative** (-1.99 to -2.10) because human prs skew toward fix tasks, which carry a significant positive coefficient (+0.43 vs feat reference): fix prs take longer to merge. controlling for task type reveals the part 2 pipeline understated the agentic speed advantage. log_stars has a positive coefficient (+0.194, p < 0.001): agentic prs in more popular repos take longer to merge, likely due to stricter review cultures. core conclusions are unchanged -- agentic prs merge faster; copilot is the sole exception.

**did genai improve the pipeline?** yes. the ai identified task_type as an unused control covering both groups at 100% -- a variable the analyst had not considered -- and the addition meaningfully reduced omitted variable bias. this is the clearest example of ai contributing analytically rather than only executing code.

### bonus (+1): non-trivial ai mistake

**mistake:** the ai characterised the `fillna(0)` for human pr size data as a *conservative assumption* that "understates human pr complexity." this framing is incorrect and misleading.

**why it is non-trivial:** ols minimises residuals across all observations. by forcing total_files_changed = 0 for all human prs (the slow group), the model associates the human group's high ttm with near-zero complexity. this distorts the files_changed coefficient and forces the is_agentic coefficient to absorb the human-agentic difference that should belong to the complexity confound. the bias makes is_agentic more negative -- i.e., it inflates the agentic speed advantage, which is the paper's central finding. the ai correctly identified and documented the data limitation, but incorrectly characterised the direction of the bias: calling it "conservative" implies the finding is understated, when it is actually overstated. a reviewer trusting the documentation would not catch this. the correct fix is to add a binary `is_human_size_missing` indicator to allow the model to estimate a separate intercept for the missing-data group rather than encoding them as zero-complexity prs.