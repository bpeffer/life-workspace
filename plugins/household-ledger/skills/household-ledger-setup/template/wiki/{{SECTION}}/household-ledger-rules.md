---
title: "Household ledger rules"
description: "How the household's money is budgeted: accounts by nickname, budget lines and targets, and the monthly check-in."
lastUpdated: {{TODAY}}
status: current
type: rules
---

The rules the household ledger runs on. They win over the household-ledger skill; change them here any time. The ledger program reads the **Budget lines** table and the **Mixed merchants** list exactly as written, so keep their shape. Set up {{TODAY}}.

The figures themselves are on the generated [Budget](./budget/index.md) pages.

## Who shares the money

{{HOUSEHOLD_MONEY}}

## Accounts

Nicknames only: account numbers, balances and sign-ins never go in this workspace. The program's copy of this list is in `projects/household-ledger/settings.json`; change both together.

{{ACCOUNTS_TABLE}}

## Budget lines

Group is `bills`, `everyday`, `personal` (spending that belongs to one person: a joint charge here asks "Whose was this?"), `one-time` (outside the monthly total) or `income`. Matches are words found in the bank's wording, separated by commas; answers teach the ledger the rest.

{{BUDGET_LINES}}

## Mixed merchants

Stores where one charge can cover several lines. They never get a learned rule, and a big charge there asks which line.

{{MIXED_MERCHANTS}}

## One-time, reimbursed and allowances

{{SPECIAL_RULES}}

## What the wiki shows

{{DETAIL_RULE}}

## The monthly check-in

{{CHECKIN_RULE}}
