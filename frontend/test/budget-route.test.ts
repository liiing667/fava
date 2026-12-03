import { equal, match, ok } from "node:assert/strict";
import { test } from "node:test";

import type { BudgetReport } from "../src/api/validators.ts";
import Budgets from "../src/reports/budgets/Budgets.svelte";
import { Route } from "../src/reports/route.ts";

interface Props {
  report: BudgetReport;
}

const first: Props = {
  report: {
    budgets: [
      {
        account: "Expenses:Books",
        date_start: new Date("2012-11-20T00:00:00.000Z"),
        period: "week",
        number: 20,
        currency: "EUR",
      },
    ],
  },
};

test("a failed refresh keeps the previous complete report", async () => {
  let should_fail = false;
  const route = new Route<Props>(
    "budgets",
    Budgets,
    async () => {
      if (should_fail) {
        throw new Error("refresh failed");
      }
      return first;
    },
    () => "Budgets",
  );
  const target = document.createElement("div");
  document.body.append(target);

  const url = new URL("http://localhost:3000/example/budgets/");
  const first_controller = new AbortController();
  const rendered = await route.render(
    target,
    url,
    first_controller.signal,
  );
  match(target.textContent ?? "", /Expenses:Books/);

  // A failing refresh of the same route must not throw and keeps the data.
  should_fail = true;
  const second_controller = new AbortController();
  const rerendered = await route.render(
    target,
    url,
    second_controller.signal,
    rendered,
  );
  equal(rerendered, rendered);
  match(target.textContent ?? "", /Expenses:Books/);

  // A first load of the route (no previous report) still fails loudly.
  const other_target = document.createElement("div");
  const other_controller = new AbortController();
  let failed = false;
  try {
    await route.render(other_target, url, other_controller.signal, undefined);
  } catch {
    failed = true;
  }
  equal(failed, true);

  rendered.destroy();
  target.remove();
  other_target.remove();
  ok(!target.textContent);
}
