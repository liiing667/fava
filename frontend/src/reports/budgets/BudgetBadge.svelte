<script lang="ts">
  import { interval_label } from "../../lib/interval.ts";
  import { budget_report } from "../../stores/budgets.ts";

  interface Props {
    /** The account to show the budget information for. */
    account: string;
  }

  let { account }: Props = $props();

  // All budget entries of the shared report for this account. This reads
  // the same store as the budgets report, so both consumers always show
  // the same data.
  let entries = $derived(
    ($budget_report?.budgets ?? []).filter((b) => b.account === account),
  );
</script>

{#each entries as entry (
  `${entry.account}-${entry.date_start}-${entry.currency}`
)}
  <span
    class="budget-badge"
    title={`${entry.number} ${entry.currency} / ${interval_label(
      entry.period,
    )}`}
  >
    {entry.number} {entry.currency}
  </span>
{/each}

<style>
  .budget-badge {
    margin-left: 0.5em;
    padding: 0 0.4em;
    font-size: 0.85em;
    color: var(--text-color);
    background: var(--sidebar-border);
    border-radius: 3px;
    white-space: nowrap;
  }
</style>
