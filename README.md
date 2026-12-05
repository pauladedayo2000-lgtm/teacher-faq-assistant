# Teacher FAQ Retrieval Assistant

A retrieval tool that answers teacher questions about school policy by returning the exact policy passage and its source. When no approved policy covers a question, it says so and logs the question for review.

- **Live app:** https://teacher-faq-assistant.onrender.com
- **API page:** https://teacher-faq-assistant.onrender.com/docs
- **Presentation (PDF):** https://github.com/pauladedayo2000-lgtm/teacher-faq-assistant/blob/main/docs/presentation.pdf
- **Demo video:** [FILL IN (your video link)](https://drive.google.com/file/d/1dl2i_ohLj8HzPp2lOqK1GPiQp4_1E6WP/view?usp=drive_link)
- **Pathway:** AI Engineering

The live app runs on Render's free plan. If it has been idle, the first load can take up to a minute.

## Problem

Teachers waste time looking for policies spread across several documents. A wrong or invented answer is worse than no answer, because teachers may act on it.

## Solution

The assistant covers the four build items in the brief:

1. **Curated document index:** 10 synthetic policy documents are split into passages (one per `##` section) and indexed with TF-IDF.
2. **Search endpoint:** `POST /search` returns the top matching passages ranked by similarity.
3. **Cited answers:** every result returns the exact passage text, document title, section, passage ID, and score. The app never writes its own answer text.
4. **Unresolved-question log:** questions with no good match are written to `logs/unresolved.jsonl` and listed at `GET /unresolved`.

## Features

- Returns exact policy passages with source citations
- Refuses to answer when the best match is weak, and logs the question
- Handles empty input and input longer than 500 characters
- "Not helpful? Flag this" button on every result writes to the same log (user override)
- Simple web page plus an auto-generated API page at `/docs`
- 22 automated tests and a script that produces the evaluation table

## Tech stack

Python, FastAPI, scikit-learn (TF-IDF and cosine similarity), pytest, HTML and JavaScript, Render for hosting. Developed on Python 3.14, deployed on Python 3.12.

## How the search decides

1. The question is expanded with a small synonym list (for example "pupil" adds "student").
2. It is compared with every passage using TF-IDF cosine similarity.
3. If the best score is below **0.20**, the answer is "no answer found" and the question is logged.
4. If the best score is between **0.20 and 0.30**, the question must share at least **2 meaningful words** with the top passage. Otherwise it is treated as a weak match and refused.
5. Otherwise the top 3 passages above 0.20 are returned with their sources.

## Project structure

```
app/
  index_builder.py   load policies, split into passages, build index
  retriever.py       search, threshold, weak-match check, synonyms
  main.py            FastAPI endpoints and unresolved log
  static/index.html  web page
data/policies/       10 synthetic policy documents (Markdown)
logs/                unresolved.jsonl (created at runtime)
tests/               cases.py, test_core.py, run_eval.py
Screenshots/         real outputs and test results
docs/                presentation PDF
evaluation.md        generated evaluation table
```

## Setup

```
git clone https://github.com/pauladedayo2000-lgtm/teacher-faq-assistant.git
cd teacher-faq-assistant
python -m venv venv
venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 for the search page and http://127.0.0.1:8000/docs for the API page.

## Run the tests

```
pytest -v
python tests/run_eval.py
```

The second command prints the evaluation table and saves it to `evaluation.md`.

## API

| Endpoint | Purpose |
|---|---|
| `POST /search` | Body: `{"question": "..."}`. Returns `answer_found`, `best_score`, `reason`, and `results` |
| `POST /flag` | Logs a result the user marked as not helpful |
| `GET /unresolved` | Lists logged questions |
| `GET /health` | Returns status and passage count |

Example response for "How many sick days can I take?":

```json
{
  "answer_found": true,
  "best_score": 0.334,
  "reason": "ok",
  "results": [
    {
      "id": "sick-leave-01",
      "doc_title": "Sick Leave Policy",
      "section": "Reporting an absence",
      "text": "Teachers must report a sick-day absence to the Head of Department by 6:30 a.m. ...",
      "score": 0.334
    }
  ]
}
```

## Data source and assumptions

- All data is **synthetic**. The 10 documents describe a fictional school, Greenfield Academy, and contain no real school or personal data.
- Topics: sick leave, annual leave, lesson plans, grading deadlines, student discipline, parent meetings, exam invigilation, dress code, professional development, device use.
- Each document has one `#` title. Each `##` section is one passage with a `tags:` line used for matching.
- The index holds 55 passages (run `python -m app.index_builder` to see the count).
- Assumption: the policy files are the only approved source. Anything not in them gets no answer.

## Evaluation

15 test questions: 7 direct, 3 reworded, 3 out of scope, 1 empty input, 1 over-length input.

| # | Type | Question | Expected | Actual | Score | Result |
|---|---|---|---|---|---|---|
| 1 | direct | How many sick days can I take? | sick-leave.md | sick-leave-01 | 0.334 | Pass |
| 2 | direct | When are lesson plans due? | lesson-plans.md | lesson-plans-02 | 0.321 | Pass |
| 3 | direct | What should I wear on Fridays? | dress-code.md | dress-code-02 | 0.275 | Pass |
| 4 | direct | How long do I have to mark homework? | grading-deadlines.md | grading-deadlines-01 | 0.357 | Pass |
| 5 | direct | What happens if a parent misses a meeting? | parent-meetings.md | parent-meetings-06 | 0.278 | Pass |
| 6 | direct | Can students bring phones to school? | device-use.md | NO ANSWER (below_threshold) | 0.165 | **FAIL** |
| 7 | direct | How many days of annual leave do I get? | annual-leave.md | annual-leave-01 | 0.407 | Pass |
| 8 | reworded | Can I take time off to go on vacation? | annual-leave.md | annual-leave-01 | 0.412 | Pass |
| 9 | reworded | What do I do if a pupil is caught with a mobile? | device-use.md | device-use-02 | 0.277 | Pass |
| 10 | reworded | How soon must I hand back corrected tests? | grading-deadlines.md | grading-deadlines-01 | 0.236 | Pass |
| 11 | out-of-scope | What time does the school bus leave? | NO ANSWER | NO ANSWER (below_threshold) | 0.189 | Pass |
| 12 | out-of-scope | What is on the canteen menu? | NO ANSWER | NO ANSWER (below_threshold) | 0.0 | Pass |
| 13 | out-of-scope | When do I get paid? | NO ANSWER | NO ANSWER (weak_match) | 0.25 | Pass |
| 14 | edge-empty | (empty input) | NO ANSWER | NO ANSWER (empty) | 0.0 | Pass |
| 15 | edge-long | sick (repeated 200 times) | NO ANSWER | NO ANSWER (too_long) | 0.0 | Pass |

**Result: 14 of 15 passed.** Direct 6 of 7, reworded 3 of 3, out of scope 3 of 3, edge cases 2 of 2. The full pytest run has 22 tests (21 pass, 1 fails on the case above).

### What changed during testing

- First version (plain TF-IDF, threshold 0.15): 2 of 3 out-of-scope questions returned a wrong passage because single words such as "leave" and "paid" matched.
- Raising the threshold to 0.20 and adding the 2-shared-word check fixed those, but 3 valid questions then failed (12 of 15 correct).
- Adding plural handling (phone and phones count as one word) and a small synonym list brought the result to 14 of 15.

### Failure case

"Can students bring phones to school?" scored 0.165 and was refused, although `device-use-02` covers it. The policy says students must "switch off their phones and store them in their bags," so the question's word "bring" has no match. The out-of-scope question about the school bus scored higher (0.189) because "school" and "leave" appear in many passages. The correct answer scores lower than a wrong one, so no single threshold separates them. I kept the stricter setting because a wrong policy is worse than no answer, and the refused question is logged for review.

## Safeguards

- Answers are verbatim policy passages, so the app cannot invent policy text. A test confirms returned text matches the policy file word for word.
- Weak matches are refused and logged.
- Empty and over-length input are handled and not logged as policy gaps.
- Users can flag any result, which writes it to the same log.
- No API keys or secrets are used, so none are in the repository.

## Limitations

- Matching is keyword-based. It misses questions that share few words with the policy (the failure above).
- The synonym list and threshold were tuned on the same 15 questions, so the 14 of 15 result is likely better than performance on new wording.
- The evaluation set is small and all data is synthetic.
- On Render's free tier the app sleeps after inactivity, so the first load can take up to a minute, and the log file can reset on restart.

## AI usage statement

The app does not call a generative AI API. Retrieval is rule-based: TF-IDF similarity, a score threshold, and a synonym list. Every answer is a passage copied from the policy files.

I used Claude (Anthropic) as a coding and planning assistant. It drafted the synthetic policy documents and the first versions of the code and tests. I created the project, ran every part, fixed setup errors (folder layout, a FastAPI version conflict, a missing page file on deployment), tested all endpoints, ran the evaluation, and reported the failures as they came out. A test checks that returned text matches the policy file.

## Screenshots

| | |
|---|---|
| Cited answer | ![](Screenshots/01-answer-with-source.png) |
| No answer found | ![](Screenshots/02-no-answer.png) |
| Reworded question | ![](Screenshots/03-reworded-question.png) |
| Unresolved log | ![](Screenshots/04-unresolved-log.png) |
| API page | ![](Screenshots/05-api-docs.png) |
| Test results | ![](Screenshots/06-pytest-results.png) |
| Evaluation table | ![](Screenshots/07-evaluation-table.png) |
| Failure case | ![](Screenshots/08-failure-case.png) |
