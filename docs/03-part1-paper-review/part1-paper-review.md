# Paper 05 Review: Understanding Dominant Themes in Reviewing Agentic AI-authored Code

Q1: What are the main analytical questions answered in this paper? Do you think these are well-formulated analytical questions? Explain your reasoning.

The paper addresses three main research questions [1]:
- RQ1: How accurately can LLMs annotate themes of code reviews commented on Agentic PRs?
- RQ2: What aspects/topics/themes are the most prevalent ones that receive attention while reviewing Agentic PRs?
- RQ3: What comment themes are dominant in successful vs rejected PRs?

are these well-formulated? Yes, these are highly well-formulated analytical questions because they follow a logical, progressive pipeline. RQ1 establishes the methodological validity by evaluating whether an LLM can reliably act as a data annotator for unstructured text without introducing severe hallucinations. Once the tool's accuracy is validated, RQ2 and RQ3 apply it at scale to uncover hidden patterns and measure real-world impact by identifying what actually drives PR acceptance or rejection.


Q2: How do the authors prepare the data to answer their analytical questions?

1. They utilized a curated subset of the AIDev dataset and narrowed their focus to the pr_review_comments table, which contains inline code review comments[2]

2. To connect PR-level metadata with detailed inline comments, they executed a join query combining the pull_request, pr_reviews, and pr_review_comments tables, resulting in 19,450 review comments across 3,177 PRs[3].

3. For topic modeling, they concatenated all review comment bodies for each PR into a single document. They then applied BERTopic modeling to identify unique themes and utilized ChatGPT to consolidate these into 12 distinct thematic categories[3.1].

4. To analyze outcomes (RQ3), they defined "rejected" PRs as those with a valid closed_at entry but a null merged_at value, while "accepted" PRs had both valid entries[5].


Q3: What are the two most critical limitations of the study? (methodology, hypothesis, data quality, etc.)

Data Quality (Definition of Rejection): Categorizing a PR as "rejected" solely based on the absence of a valid merged_at timestamp is a critical limitation. This approach might mistakenly include PRs that were closed due to administrative reasons, such as repository maintenance or archival, rather than actual technical flaws in the AI-generated code.

Methodology (Annotation Bias & Reliability): The validation set used to evaluate the LLM's accuracy was primarily annotated by only one author. This lacks inter-rater reliability and introduces potential human bias into the "ground truth". Furthermore, despite high agreement scores, LLM-based labeling may still misinterpret highly nuanced technical terms or project-specific keywords, which could skew the final distribution of the themes.