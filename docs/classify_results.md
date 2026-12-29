# Ticket Classification Results

## Overview

This document records the results of testing the Gemini-powered
ticket classification endpoint using LangChain.

A total of five sample tickets were tested across IT, HR, and Finance.

## Classification Results

| Ticket | Expected Category | Actual Category | Priority | Assessment |
|---|---|---|---|---|
| Office Wi-Fi failure | IT | IT | High | Sensible |
| Leave balance correction | HR | HR | Low | Sensible |
| Travel reimbursement | Finance | Finance | Medium | Sensible |
| Production application unavailable | IT | IT | High | Sensible |
| Meal expense policy question | Finance | Finance | Low | Sensible |

## Detailed Observations

1. Office Wi-Fi failure:
   Correctly classified as IT. High priority is reasonable because
   the employee cannot connect to the office network.

2. Leave balance correction:
   Correctly classified as HR. Low priority is reasonable for an
   administrative leave balance correction.

3. Travel reimbursement:
   Correctly classified as Finance. Medium priority is reasonable
   because an approved reimbursement has been delayed.

4. Production application unavailable:
   Correctly classified as IT. High priority is appropriate because
   production access is unavailable and business operations are blocked.

5. Meal expense policy:
   Correctly classified as Finance. Low priority is appropriate
   because this is a general policy question.

## Summary

- Total tickets tested: 5
- Correct category classifications: 5
- Category accuracy: 100%
- Sensible priority assessments: 5
- Sensible summaries: 5
- Successful API responses: 5

All five classifications produced valid structured responses
with category, priority, and summary fields.

## Limitations

- Testing was performed on five sample tickets only.
- Priority assessments involve judgment and may vary by business context.
- More diverse real-world tickets are needed for broader evaluation.
