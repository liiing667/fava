import { equal, ok } from "node:assert/strict";
import { test } from "node:test";

import { budget_report_validator } from "../src/api/validators.ts";

test("validate a budget report", () => {
  const res = budget_report_validator({
    budgets: [
      {
        account: "Expenses:Books",
        date_start: "2012-11-20",
        period: "week",
        number: "20.00",
        currency: "EUR",
      },
    ],
  });
  ok(res.is_ok);
  const report = res.unwrap();
  equal(report.budgets.length, 1);
  equal(report.budgets[0]?.account, "Expenses:Books");
  equal(report.budgets[0]?.number, 20);
  equal(report.budgets[0]?.date_start.getUTCFullYear(), 2012);
});

test("an empty budget report is valid", () => {
  const res = budget_report_validator({ budgets: [] });
  ok(res.is_ok);
  equal(res.unwrap().budgets.length, 0);
});

test("an invalid budget entry fails validation", () => {
  const res = budget_report_validator({
    budgets: [
      {
        account: "Expenses:Books",
        date_start: "not-a-date",
        period: "week",
        number: "20.00",
        currency: "EUR",
      },
    ],
  });
  ok(!res.is_ok);
});
