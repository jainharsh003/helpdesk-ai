# Ticket Classification Results

## Overview

This document records the evaluation of the Gemini-powered ticket
classification endpoint built with LangChain.

The evaluation includes five representative tickets across IT, HR, and
Finance, plus a live API check for a ticket outside those categories.

## Five-Ticket Evaluation

| Ticket | Expected Category | Actual Category | Priority | Assessment |
|---|---|---|---|---|
| Office Wi-Fi failure | IT | IT | High | Sensible |
| Leave balance correction | HR | HR | Low | Sensible |
| Travel reimbursement | Finance | Finance | Medium | Sensible |
| Production application unavailable | IT | IT | High | Sensible |
| Meal expense policy question | Finance | Finance | Low | Sensible |

## Detailed Observations

1. **Office Wi-Fi failure:** Correctly classified as IT. High priority is
   reasonable because the employee cannot connect to the office network.
2. **Leave balance correction:** Correctly classified as HR. Low priority
   is reasonable for an administrative leave balance correction.
3. **Travel reimbursement:** Correctly classified as Finance. Medium
   priority is reasonable because an approved reimbursement has been delayed.
4. **Production application unavailable:** Correctly classified as IT.
   High priority is appropriate because production access is unavailable
   and business operations are blocked.
5. **Meal expense policy:** Correctly classified as Finance. Low priority
   is appropriate because this is a general policy question.

## Out-of-Scope Category Verification

A cafeteria request asking for more vegetarian food options was submitted
to the live endpoint:

`POST /tickets/9/classify`

The API returned HTTP 200 with the following response:

```json
{
  "category": "other",
  "priority": "Low",
  "summary": "Request to add more vegetarian food options to the office cafeteria menu."
}
```

This confirms that a ticket outside IT, HR, and Finance can be classified
under the additional Other category. The response shown above preserves
the exact category casing returned by the running API.

## API and Automated Test Verification

- Classification endpoint: `POST /tickets/{ticket_id}/classify`
- Live API verification: HTTP 200
- Swagger documentation: The endpoint displays a successful
  `application/json` response and its response schema.
- Automated test command: `pytest -v`
- Automated test result: **16 passed**

The automated tests cover ticket operations, successful classification,
missing tickets, classification errors, retry behavior for invalid output
and rate limits, and failure after retries.

## Summary

- Sample evaluation tickets: 5
- Correct category classifications in the sample evaluation: 5
- Category accuracy in the sample evaluation: 100%
- Additional out-of-scope ticket check: Successful (`other`)
- Automated tests: 16 passed
- Live classification endpoint check: HTTP 200

All five sample evaluations produced the expected categories. The
additional live check also returned a structured classification for a
ticket outside the three original categories.

## Limitations

- The five-ticket evaluation is a small sample and does not establish
  performance on a broad real-world dataset.
- Priority assessments involve judgment and may vary by business context.
- More diverse real-world tickets are needed for a broader evaluation.
