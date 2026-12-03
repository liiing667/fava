<script lang="ts">
  import type { BudgetEntry } from "../../api/validators.ts";
  import { day } from "../../format.ts";
  import { _ } from "../../i18n.ts";
  import { interval_label } from "../../lib/interval.ts";
  import { NumberColumn, Sorter, StringColumn } from "../../sort/index.ts";
  import SortHeader from "../../sort/SortHeader.svelte";

  interface Props {
    /** The budget entries to show. */
    budgets: BudgetEntry[];
  }

  let { budgets }: Props = $props();

  const columns = [
    new NumberColumn<BudgetEntry>(_("Date"), (d) =>
      d.date_start.valueOf(),
    ),
    new StringColumn<BudgetEntry>(_("Account"), (d) => d.account),
    new StringColumn<BudgetEntry>(_("Period"), (d) => interval_label(d.period)),
    new NumberColumn<BudgetEntry>(_("Budget"), (d) => d.number),
    new StringColumn<BudgetEntry>(_("Currency"), (d) => d.currency),
  ] as const;
  let sorter = $state(new Sorter(columns[0], "asc"));

  let sorted_budgets = $derived(sorter.sort(budgets));
</script>

<table>
  <thead>
    <tr>
      {#each columns as column (column)}
        <SortHeader bind:sorter {column} />
      {/each}
    </tr>
  </thead>
  <tbody>
    {#each sorted_budgets as budget (
      `${budget.account}-${budget.date_start}-${budget.currency}`
    )}
      <tr>
        <td>{day(budget.date_start)}</td>
        <td>{budget.account}</td>
        <td>{budget.period}</td>
        <td class="num">{budget.number}</td>
        <td>{budget.currency}</td>
      </tr>
    {/each}
  </tbody>
</table>
