# Venue forms

Forms change every year: a form the user pastes always wins. The forms on file,
in the venue's own words, are `venue-forms/<venue><year>.txt`; `/research-review`
reads the same files. When this year's form is not there, copy it word for word
from the reviewer instructions on the venue's site and save it there (this
repository is public: the form's text and nothing else). The table gives the
field order and scales; use it alone only when the year's form is not out yet.

| Venue | Fields (in order) | Scales |
|---|---|---|
| **ICLR 2027** | AI Documentation For Reviewing (AC-only) · Paper Summary · Presentation · Informativeness · Soundness · Critical Strengths (1–2, or "None") · Critical Weaknesses (1–2, or "None") · Questions For Authors (only answers that could change the assessment; separate clarifications from future work) · Flag For Ethics Review · Details Of Ethics Concerns · Rating · Confidence | Presentation 1 Difficult to follow despite careful reading / 2 Generally understandable, but requires substantial effort in places / 3 Clear and easy to follow · Informativeness 1 I learned little or nothing new / 2 I learned something interesting or useful / 3 I gained a substantially deeper understanding · Soundness 1 significant concerns not easy to address / 2 minor or fixable concerns / 3 no substantive concerns · Rating 1 Clear rejection / 2 Weak rejection / 3 Weak acceptance / 4 Clear acceptance · Confidence: copy the form's options |
| NeurIPS | Summary · Strengths and Weaknesses · Quality / Clarity / Significance / Originality · Questions · Limitations · Ethical concerns | Overall 1–6, Confidence 1–5 (check the year) |
| ICML 2027 | [`venue-forms/icml2027.txt`](venue-forms/icml2027.txt) | the four ratings 1 poor / 2 fair / 3 good / 4 excellent · Overall 1 Strong Reject / 2 Reject / 3 Weak reject / 4 Weak accept / 5 Accept / 6 Strong Accept · Confidence 1–5 |
| CVPR / ICCV / ECCV | Summary · Strengths · Weaknesses · Justification of rating | the year's scale |
| ACL ARR | Paper summary · Strengths · Weaknesses · Comments / suggestions / typos | Overall 1–5 · Soundness 1–5 · Excitement 1–5 · Confidence 1–5 |
| Journal | Summary · Major comments · Minor comments | Accept / Minor / Major revision / Reject |
| Generic | Summary · Strengths · Weaknesses · Questions · Limitations · Minor issues | 1–10, Confidence 1–5 |

## ICLR 2027

- The form asks for **one or two** critical strengths / weaknesses, not a list.
  If the user wants more, keep the 1–2 decisive ones first and put the rest
  under a minor-issues subheading.
- Contemporaneous work = published at a peer-reviewed venue within 2 months of
  the deadline (on/after Jul 17, 2026); **arXiv-only papers never require a
  comparison**, whatever their age; reviewers may make authors aware of them,
  but missing comparisons "cannot be a basis for rejection".

## ICML 2027

- **LLM use in reviewing** (`https://icml.cc/Conferences/2027/LLM-Policy`):
  - Allowed: explaining the paper and its background concepts, answering the
    reviewer's clarifying questions, retrieving related work and naming its
    connections and overlaps, and polishing the reviewer's finished review and
    questions. The submission may go only to a privacy-compliant tool: one that
    does not train on logged data and limits how long it keeps them (an
    enterprise or institutional API subscription, a consumer subscription with
    training explicitly opted out, a self-hosted model).
  - Not allowed: summarizing the paper, assessing its quality or significance,
    naming strengths or weaknesses, suggesting key points or an outline, writing
    the review, or suggesting questions for the authors.
  - The form has the reviewer affirm full compliance; a deviation "can lead to
    desk rejection of my own submissions".
- So on an ICML 2027 assignment this skill explains, searches related work, runs
  the injection scan and polishes what the reviewer wrote. It writes no summary,
  findings, ratings, questions or follow-up comment, and sends the paper to no
  reviewer model. The policy mentions neither checking the reviewer's own text
  against the paper (`check` mode) nor translating it: ask the reviewer before
  either.
- Concurrent work = made public less than two months before the full-paper
  deadline: authors are not required to discuss it. For an older paper that is
  not peer-reviewed yet, the form asks for good judgment by the subfield's
  practice.

## AI documentation

A field of the ICLR 2027 form and similar ones. It must be true at submission
time and is **re-written whenever the content changes**: who wrote which section,
what the AI did (read the full paper? drafted? translated? checked numbers?), and
the reviewer's own input text verbatim if the AI polished it. It is visible to
ACs/SACs, so it must not identify the reviewer: no repo URLs, project names, or
the user's own prompts if they reveal their work — ask before including the
user's prompts.
