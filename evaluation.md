| # | Type | Question | Expected | Actual | Score | Result |
|---|---|---|---|---|---|---|
| 1 | direct | How many sick days can I take? | sick-leave.md | sick-leave-01 | 0.334 | Pass |
| 2 | direct | When are lesson plans due? | lesson-plans.md | lesson-plans-02 | 0.321 | Pass |
| 3 | direct | What should I wear on Fridays? | dress-code.md | dress-code-02 | 0.275 | Pass |
| 4 | direct | How long do I have to mark homework? | grading-deadlines.md | grading-deadlines-01 | 0.357 | Pass |
| 5 | direct | What happens if a parent misses a meeting? | parent-meetings.md | parent-meetings-06 | 0.278 | Pass |
| 6 | direct | Can students bring phones to school? | device-use.md | NO ANSWER (below_threshold) | 0.165 | FAIL |
| 7 | direct | How many days of annual leave do I get? | annual-leave.md | annual-leave-01 | 0.407 | Pass |
| 8 | reworded | Can I take time off to go on vacation? | annual-leave.md | annual-leave-01 | 0.412 | Pass |
| 9 | reworded | What do I do if a pupil is caught with a m... | device-use.md | device-use-02 | 0.277 | Pass |
| 10 | reworded | How soon must I hand back corrected tests? | grading-deadlines.md | grading-deadlines-01 | 0.236 | Pass |
| 11 | out-of-scope | What time does the school bus leave? | NO ANSWER | NO ANSWER (below_threshold) | 0.189 | Pass |
| 12 | out-of-scope | What is on the canteen menu? | NO ANSWER | NO ANSWER (below_threshold) | 0.0 | Pass |
| 13 | out-of-scope | When do I get paid? | NO ANSWER | NO ANSWER (weak_match) | 0.25 | Pass |
| 14 | edge-empty | (empty input) | NO ANSWER | NO ANSWER (empty) | 0.0 | Pass |
| 15 | edge-long | sick sick sick sick sick sick sick sick si... | NO ANSWER | NO ANSWER (too_long) | 0.0 | Pass |

**Overall: 14 of 15 passed.**

- direct: 6 of 7
- reworded: 3 of 3
- out-of-scope: 3 of 3
- edge-empty: 1 of 1
- edge-long: 1 of 1