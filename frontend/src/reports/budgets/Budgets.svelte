<script lang="ts">
  import type { BudgetReport } from "../../api/validators.ts";
  import { _ } from "../../i18n.ts";
  import BudgetTable from "./BudgetTable.svelte";

  interface Props {
    /** The budget report data. */
    report: BudgetReport;
  }

  let { report }: Props = $props();
</script>

<h3>{_("Budgets")}</h3>

{#if report.budgets.length}
  <BudgetTable budgets={report.budgets} />
{:else}
  <p>
    {_("No budgets.")}
  </p>
{/if}
