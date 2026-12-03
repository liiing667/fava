import { equal, ok } from "node:assert/strict";
import { test } from "node:test";

import { mount, tick, unmount } from "svelte";

import type { BudgetReport } from "../src/api/validators.ts";
import BudgetBadge from "../src/reports/budgets/BudgetBadge.svelte";
import Budgets from "../src/reports/budgets/Budgets.svelte";
import {
  clear_budget_report,
  set_budget_report,
} from "../src/stores/budgets.ts";

const report_with_budgets: BudgetReport = {
  budgets: [
    {
      account: "Expenses:Books",
      date_start: new Date("2012-11-20T00:00:00.000Z"),
      period: "week",
      number: 20,
      currency: "EUR",
    },
    {
      account: "Expenses:Groceries",
      date_start: new Date("2016-01-01T00:00:00.000Z"),
      period: "week",
      number: 100,
      currency: "CNY",
    },
  ],
};

test("render budgets report with entries", async () => {
  const component = mount(Budgets, {
    target: document.body,
    props: { report: report_with_budgets },
  });
  await tick();

  const rows = document.querySelectorAll("table tbody tr");
  equal(rows.length, 2);
  const text = document.body.textContent ?? "";
  ok(text.includes("2012-11-20"));
  ok(text.includes("Expenses:Books"));
  ok(text.includes("EUR"));
  ok(text.includes("Expenses:Groceries"));
  ok(text.includes("CNY"));
  ok(text.includes("Weekly"));

  await unmount(component);
});

test("render budgets report empty state", async () => {
  const component = mount(Budgets, {
    target: document.body,
    props: { report: { budgets: [] } },
  });
  await tick();

  equal(document.querySelectorAll("table").length, 0);
  ok((document.body.textContent ?? "").includes("No budgets."));

  await unmount(component);
});

test("the budget badge shows the shared budget for an account", async () => {
  clear_budget_report();
  set_budget_report(report_with_budgets);

  const component = mount(BudgetBadge, {
    target: document.body,
    props: { account: "Expenses:Books" },
  });
  await tick();

  const badges = document.querySelectorAll(".budget-badge");
  equal(badges.length, 1);
  ok((document.body.textContent ?? "").includes("20 EUR"));

  // An account without a budget shows nothing.
  const other = mount(BudgetBadge, {
    target: document.body,
    props: { account: "Assets:Cash" },
  });
  await tick();
  equal(document.querySelectorAll(".budget-badge").length, 1);

  await unmount(component);
  await unmount(other);
  clear_budget_report();
});
