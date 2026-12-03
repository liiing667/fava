from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fava.beans.abc import Price
from fava.beans.funcs import hash_entry
from fava.core import EntryNotFoundForHashError
from fava.core import FilteredLedger
from fava.core.filters import FilterError
from fava.util.date import local_today
from fava.util.date import Month

if TYPE_CHECKING:  # pragma: no cover
    from collections.abc import Sequence

    from fava.beans.abc import Directive
    from fava.core import FavaLedger


def test_attributes(example_ledger: FavaLedger) -> None:
    assert len(example_ledger.attributes.accounts) == 61
    assert "Assets" not in example_ledger.attributes.accounts


def test_filtered_ledger(
    small_example_ledger: FavaLedger,
) -> None:
    filtered = FilteredLedger(small_example_ledger, account="NONE")
    assert not filtered.entries
    assert (
        filtered.entries_with_all_prices
        == small_example_ledger.all_entries_by_type.Price
    )
    assert filtered.prices("EUR", "USD")
    assert filtered.prices("UNKNOWN1", "UNKNOWN2") == []
    assert filtered.date_range is None
    assert not filtered.interval_ranges(Month)

    all_entries = FilteredLedger(small_example_ledger)
    closed_acc = "Assets:Account1"
    unclosed_acc = "Expenses:Food"
    assert all_entries.account_is_closed(closed_acc)
    assert not all_entries.account_is_closed(unclosed_acc)

    year_2012 = FilteredLedger(small_example_ledger, time="2012")
    assert not year_2012.account_is_closed(closed_acc)
    assert not year_2012.account_is_closed(unclosed_acc)


def test_entries_with_all_prices_unfiltered(
    small_example_ledger: FavaLedger,
) -> None:
    """Without filters, the query view keeps all entries and all prices."""
    filtered = FilteredLedger(small_example_ledger)
    assert filtered.date_range is None

    entries = filtered.entries_with_all_prices
    all_prices = small_example_ledger.all_entries_by_type.Price

    # Pages without a filter keep the original results: the entries are
    # exactly the ledger entries and all prices are added back in (once
    # from the entries themselves and once added back for the query view).
    prices = [e for e in entries if isinstance(e, Price)]
    assert len(prices) == 2 * len(all_prices)
    assert {hash_entry(e) for e in prices} == {
        hash_entry(e) for e in all_prices
    }
    non_prices = [e for e in entries if not isinstance(e, Price)]
    expected = [
        e
        for e in small_example_ledger.all_entries
        if not isinstance(e, Price)
    ]
    assert len(non_prices) == len(expected)
    assert {hash_entry(e) for e in non_prices} == {
        hash_entry(e) for e in expected
    }


def test_entries_with_all_prices_respects_time_filter(
    small_example_ledger: FavaLedger,
) -> None:
    """With a time filter, queries only see prices visible in the range."""
    historical = FilteredLedger(small_example_ledger, time="2012-11-30")
    date_range = historical.date_range
    assert date_range
    assert date_range.end_inclusive == dt.date(2012, 11, 30)

    prices = [
        entry
        for entry in historical.entries_with_all_prices
        if isinstance(entry, Price)
    ]
    # The price published on 2012-12-01 must not leak into this view.
    assert [entry.date for entry in prices] == [dt.date(2012, 11, 30)]

    next_day = FilteredLedger(small_example_ledger, time="2012-12-01")
    next_prices = [
        entry
        for entry in next_day.entries_with_all_prices
        if isinstance(entry, Price)
    ]
    # Prices before the range remain available for conversions and no
    # entry is included twice.
    assert [entry.date for entry in next_prices] == [
        dt.date(2012, 11, 30),
        dt.date(2012, 12, 1),
    ]

    # The non-price entries are exactly the filtered entries.
    non_prices = [
        e
        for e in historical.entries_with_all_prices
        if not isinstance(e, Price)
    ]
    assert len(non_prices) == len(historical.entries_without_prices)
    assert {hash_entry(e) for e in non_prices} == {
        hash_entry(e) for e in historical.entries_without_prices
    }


def test_get_filtered_consistent_across_cache_and_reload(
    example_ledger: FavaLedger,
) -> None:
    """The same filters yield the same entries after cache clears/reloads."""
    kwargs = {"account": "Assets", "filter": "#test", "time": "2014"}
    first = example_ledger.get_filtered(**kwargs)
    # A repeated request hits the cache and returns the same view.
    assert first is example_ledger.get_filtered(**kwargs)

    example_ledger.get_filtered.cache_clear()
    recomputed = example_ledger.get_filtered(**kwargs)
    assert list(first.entries) == list(recomputed.entries)
    assert list(first.entries_with_all_prices) == list(
        recomputed.entries_with_all_prices
    )

    example_ledger.load_file()
    reloaded = example_ledger.get_filtered(**kwargs)
    assert list(first.entries) == list(reloaded.entries)
    assert list(first.entries_with_all_prices) == list(
        reloaded.entries_with_all_prices
    )


def test_get_filtered_bad_filter_raises_and_allows_retry(
    example_ledger: FavaLedger,
) -> None:
    """A bad filter expression raises an explicit error and can be fixed."""
    with pytest.raises(
        FilterError,
        match=r"Failed to parse filter 'who:\"fff'",
    ):
        example_ledger.get_filtered(filter='who:"fff')
    # The failed filter is not cached - a corrected filter can be applied.
    filtered = example_ledger.get_filtered(filter="#test")
    assert len(filtered.entries) == 2


def test_ledger_get_entry(
    small_example_ledger: FavaLedger,
) -> None:
    first = small_example_ledger.all_entries[0]
    assert small_example_ledger.get_entry(hash_entry(first)) == first

    with pytest.raises(EntryNotFoundForHashError):
        small_example_ledger.get_entry("asdfa")


def test_paths_to_watch(
    example_ledger: FavaLedger,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert example_ledger.paths_to_watch() == (
        [Path(example_ledger.beancount_file_path)],
        [],
    )
    monkeypatch.setitem(example_ledger.options, "documents", ["folder"])  # ty:ignore[invalid-argument-type]
    base = Path(example_ledger.beancount_file_path).parent / "folder"
    assert example_ledger.paths_to_watch() == (
        [Path(example_ledger.beancount_file_path)],
        [
            base / account
            for account in [
                "Assets",
                "Liabilities",
                "Equity",
                "Income",
                "Expenses",
            ]
        ],
    )


def test_account_metadata(example_ledger: FavaLedger) -> None:
    data = example_ledger.accounts["Assets:US:BofA"].meta
    assert data["address"] == "123 America Street, LargeTown, USA"
    assert data["institution"] == "Bank of America"

    assert not example_ledger.accounts["Assets"].meta
    assert not example_ledger.accounts["NOACCOUNT"].meta


def test_group_entries(
    example_ledger: FavaLedger,
    load_doc_entries: Sequence[Directive],
) -> None:
    """
    2010-11-12 * "test"
        Assets:T   4.00 USD
        Expenses:T
    2010-11-12 * "test"
        Assets:T   4.00 USD
        Expenses:T
    2012-12-12 note Expenses:T "test"
    """

    assert len(load_doc_entries) == 3
    data = example_ledger.group_entries_by_type(load_doc_entries)
    assert data.Note == [load_doc_entries[2]]
    assert data.Transaction == load_doc_entries[0:2]


def test_account_uptodate_status(example_ledger: FavaLedger) -> None:
    accounts = example_ledger.accounts
    assert accounts["Assets:US:BofA"].uptodate_status is None
    assert accounts["Assets:US:BofA:Checking"].uptodate_status == "yellow"
    assert accounts["Liabilities:US:Chase:Slate"].uptodate_status == "green"


def test_account_balance_directive(example_ledger: FavaLedger) -> None:
    today = local_today()
    bal = f"{today} balance Assets:US:BofA:Checking              1632.79 USD\n"

    assert (
        example_ledger.accounts["Assets:US:BofA:Checking"].balance_string
        == bal
    )
    assert example_ledger.accounts.all_balance_directives() == bal


def test_commodity_names(example_ledger: FavaLedger) -> None:
    assert example_ledger.commodities.name("USD") == "US Dollar"
    assert example_ledger.commodities.name("NOCOMMODITY") == "NOCOMMODITY"
    assert example_ledger.commodities.name("VMMXX") == "VMMXX"


def test_paginate_journal(small_example_ledger: FavaLedger) -> None:
    empty = FilteredLedger(small_example_ledger, filter="never")
    first_page = empty.paginate_journal(1)
    assert first_page
    assert not first_page.entries
    assert first_page.total_pages == 1

    filtered = FilteredLedger(small_example_ledger)
    total_entries = len(filtered.entries_without_prices)
    assert total_entries > 4, "Need at least 4 entries for this test"

    per_page = 2
    expected_total_pages = (total_entries + per_page - 1) // per_page

    all_indices = []
    all_entries = []
    for page in range(1, expected_total_pages + 1):
        journal_page = filtered.paginate_journal(page, per_page)
        assert journal_page
        assert journal_page.total_pages == expected_total_pages
        assert journal_page.entries
        all_indices.extend(
            [entry_tuple[0] for entry_tuple in journal_page.entries]
        )
        all_entries.extend(
            [id(entry_tuple[1]) for entry_tuple in journal_page.entries]
        )

    assert len(set(all_indices)) == total_entries
    assert all(0 <= idx < total_entries for idx in all_indices)
    assert len(set(all_entries)) == total_entries
