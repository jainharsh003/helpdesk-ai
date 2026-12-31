
# Day 7 - RAG Question Answering Evaluation

## Evaluation details

- Retrieval method: Chroma similarity search
- Maximum retrieved chunks: 3
- LLM: Gemini
- Evaluation questions: 10
- Expected supported questions: 7
- Expected unsupported questions: 3

**Important:** Fill in actual answers and sources after running the
questions against the local API. Do not mark a question PASS until
the actual response has been checked against the expected result.

## Evaluation results

#	Question	Expected result	Actual answer	Sources	Status
1	How many paid annual leave days do employees receive?	18 days	Employees receive 18 paid annual leave days per calendar year.	leave_policy.md	PASS
2	How many sick leave days are available?	10 days	Employees receive 10 sick leave days per calendar year.	leave_policy.md	PASS
3	How do employees apply for leave?	Submit a request through the HR portal	Employees should submit a request through the HR portal, specifying leave type, start date, end date and reason. Reporting manager approval is required.	leave_policy.md	PASS
4	Who approves leave requests?	Reporting manager	Leave requests must be approved by the employee's reporting manager.	leave_policy.md, expense_policy.md	PASS
5	How can an employee reset their password?	Use the company password reset portal and complete identity verification	Employees can reset their password through the company password reset portal using their registered email or employee ID and completing identity verification.	it_help_guide.md, onboarding_guide.md	PASS
6	What information is required for an expense claim?	Receipt/invoice, date, amount, business purpose and approval	Claims require an original invoice or receipt, purchase date, expense amount, business purpose and relevant approval.	expense_policy.md	PASS
7	Where should employees submit expense claims?	Expense portal	Employees should submit expense claims through the company's expense management portal.	expense_policy.md	PASS
8	What is the company's annual revenue for 2026?	I don't know	I don't know	None	PASS
9	What is the CEO's personal phone number?	I don't know	I don't know	None	PASS
10	What is the company's stock ticker symbol?	I don't know	I don't know	None	PASS

## Evaluation summary

- Total questions: 10
- Supported questions passed: Pending / 7
- Unsupported questions correctly rejected: Pending / 3
- Overall result: Pending

## Evaluation criteria

1. Supported questions must be answered using the knowledge base.
2. Answers must not invent facts or introduce unsupported information.
3. Supported answers must include the relevant source filename.
4. Unsupported questions must return exactly `I don't know`.
5. All results must be checked against the expected result before marking PASS.
