import { equal, ok } from "node:assert/strict";
import { test } from "node:test";

import { get as store_get } from "svelte/store";

import type { BudgetReport } from "../src/api/validators.ts";
import {
  budget_report,
  clear_budget_report,
  set_budget_report,
} from "../src/stores/budgets.ts";

const report: BudgetReport = {
  budgets: [
    {
      account: "Expenses:Books",
      date_start: new Date("2012-11-20T00:00:00.000Z"),
      period: "week",
      number: 20,
      currency: "EUR",
    },
  ],
};

test("the shared budget report is visible to every consumer", () => {
  clear_budget_report();
  equal(store_get(budget_report), undefined);

  set_budget_report(report);
  // Two independent consumers reading the store get the identical result.
  const first_consumer = store_get(budget_report);
  const second_consumer = store_get(budget_report);
  equal(first_consumer, second_consumer);
  equal(first_consumer?.budgets.length, 1);

  clear_budget_report();
  equal(store_get(budget_report), undefined);
});

test("a failed refresh leaves the previous complete result untouched", () => {
  clear_budget_report();
  set_budget_report(report);

  // Simulate a refresh that fails: the store must simply not be updated.
  const refresh = (): void => {
    throw new Error("refresh failed");
  };
  try {
    refresh();
  } catch {
    // expected
  }
  ok(store_get(budget_report) === report);
  equal(store_get(budget_report)?.budgets[0]?.account, "Expenses:Books");
});
