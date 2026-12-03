import { writable } from "svelte/store";

import type { BudgetReport } from "../api/validators.ts";

/**
 * The last complete budget report.
 *
 * This is shared between all consumers of budget data (the budgets report
 * and any other component) so that every consumer sees the same data. It is
 * only overwritten with a complete successful response, so a failed refresh
 * leaves the previous complete result in place.
 */
export const budget_report = writable<BudgetReport | undefined>(undefined);

/**
 * Replace the shared budget report with a complete result.
 */
export function set_budget_report(report: BudgetReport): void {
  budget_report.set(report);
}

/**
 * Clear the shared budget report (e.g. when switching to a different ledger).
 */
export function clear_budget_report(): void {
  budget_report.set(undefined);
}
