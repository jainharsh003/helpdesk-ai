
# Day 8 – LangGraph Workflow Results

## Overview

The Helpdesk AI application uses LangGraph to classify incoming messages and route them to the appropriate workflow.

- Questions are answered using the Day 7 RAG implementation.
- Issues are converted into support tickets stored in PostgreSQL.

## Test 1 – Issue Classification and Ticket Creation

**Input:**

My laptop is not connecting to Wi-Fi. I have tried restarting it, but the problem continues.

**Output:**

- Category: issue
- Answer: Empty
- Ticket ID: 10

**Database verification:**

- Ticket ID: 10
- Status: open
- Title: My laptop is not connecting to Wi-Fi. I have tried restarting it, but the problem continues.
- Description: Successfully persisted in PostgreSQL.

**Result:** PASS

## Test 2 – Password Reset Question

**Input:**

What is the process for resetting an employee password?

**Output:**

- Category: question
- Ticket ID: None

**Answer:**

To reset your company account password:

1. Open the company password reset portal.
2. Enter your registered email address or employee ID.
3. Follow the identity verification instructions.

If you cannot access your registered email or verification method, create an IT support ticket.

**Result:** PASS

## Test 3 – VPN Support Question

**Input:**

What should an employee do if they cannot access the company VPN?

**Output:**

- Category: question
- Ticket ID: None

**Answer:**

If the company VPN is not connecting, you should follow these steps:

1. Check your internet connection.
2. Verify your VPN username and password.
3. Restart the VPN application.
4. Restart your computer if necessary.
5. Contact IT support if the issue continues.

**Result:** PASS

## Summary

| Test | Expected Path | Actual Result | Status |
|---|---|---|---|
| Wi-Fi issue | create_ticket | Ticket #10 created and verified | PASS |
| Password reset | answer_from_docs | RAG answer returned | PASS |
| VPN question | answer_from_docs | RAG answer returned | PASS |

All three real workflow scenarios completed successfully.

The issue workflow created a ticket in PostgreSQL, and both question workflows returned answers through the existing Day 7 RAG implementation.
