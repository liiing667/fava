import { get_budgets } from "../../api/index.ts";
import { _ } from "../../i18n.ts";
import { set_budget_report } from "../../stores/budgets.ts";
import { get_url_filters } from "../../stores/filters.ts";
import { Route } from "../route.ts";
import Budgets from "./Budgets.svelte";

export interface BudgetsReportProps {
  report: Awaited<ReturnType<typeof get_budgets>>;
}

export const budgets = new Route<BudgetsReportProps>(
  "budgets",
  Budgets,
  async (url, signal) => {
    const report = await get_budgets(get_url_filters(url), signal);
    // Only a complete successful response updates the shared budget data,
    // so a failed refresh keeps the previous complete result.
    set_budget_report(report);
    return { report };
  },
  () => _("Budgets"),
);
