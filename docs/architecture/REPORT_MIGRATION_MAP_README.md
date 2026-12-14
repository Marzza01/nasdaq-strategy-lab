# Report migration map

This map covers 753 files currently stored directly under `reports/`. The target folders are provisional, based on filename prefixes and model scope. No report is moved by this map.

Report paths are consumed by Python modules, tests, Markdown research notes, review consoles and the Fede master issue. They must remain unchanged until every producer and consumer has been identified and updated together. Existing nested report folders are preserved.

Do not put raw Parquet datasets, local replay inputs, private source media or other unapproved assets into Git.