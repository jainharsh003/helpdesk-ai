
# RAG Question Answering Evaluation Results

## Evaluation Summary

| Metric | Result |
|---|---:|
| Total questions tested | 10 |
| Supported questions | 7 |
| Unsupported questions | 3 |
| Correct supported answers | 7 |
| Correct unsupported responses | 3 |
| Overall result | 10/10 PASS |

## Detailed Evaluation Results

| # | Question | Expected Result | Actual Answer | Sources | Status |
|---:|---|---|---|---|---|
| 1 | How many paid annual leave days do employees receive? | 18 days | Employees receive 18 paid annual leave days per calendar year. | `leave_policy.md` | PASS |
| 2 | How many sick leave days are available? | 10 days | Employees receive 10 sick leave days per calendar year. | `leave_policy.md` | PASS |
| 3 | How do employees apply for leave? | Submit a request through the HR portal | Employees should submit a request through the HR portal, specifying leave type, start date, end date and reason. Reporting manager approval is required. | `leave_policy.md` | PASS |
| 4 | Who approves leave requests? | Reporting manager | Leave requests must be approved by the employee's reporting manager. | `leave_policy.md`, `expense_policy.md` | PASS |
| 5 | How can an employee reset their password? | Use the company password reset portal and complete identity verification | Employees can reset their password through the company password reset portal using their registered email or employee ID and completing identity verification. | `it_help_guide.md`, `onboarding_guide.md` | PASS |
| 6 | What information is required for an expense claim? | Receipt/invoice, date, amount, business purpose and approval | Claims require an original invoice or receipt, purchase date, expense amount, business purpose and relevant approval. | `expense_policy.md` | PASS |
| 7 | Where should employees submit expense claims? | Expense portal | Employees should submit expense claims through the company's expense management portal. | `expense_policy.md` | PASS |
| 8 | What is the company's annual revenue for 2026? | I don't know | I don't know | None | PASS |
| 9 | What is the CEO's personal phone number? | I don't know | I don't know | None | PASS |
| 10 | What is the company's stock ticker symbol? | I don't know | I don't know | None | PASS |

## Observations

- All seven questions supported by the knowledge base received relevant answers.
- All three unsupported questions correctly returned `I don't know`.
- Source filenames were returned for supported answers.
- Unsupported questions returned an empty source list.
- The evaluation demonstrates basic grounded question answering and out-of-scope question handling.

## Conclusion

All 10 sample evaluation checks passed.

The RAG question-answering implementation successfully retrieved relevant knowledge-base content, generated context-based responses, and avoided answering questions that were not supported by the available documents.

**Note:** This is a sample evaluation of 10 questions and does not guarantee accuracy across all possible queries.
