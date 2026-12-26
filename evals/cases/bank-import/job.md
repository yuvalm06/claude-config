The import breaks on real bank files. Make `importTransactions` handle them. Two real ones are in `samples/`. Other banks will differ in similar ways.

Return `{ rows, errors }`. A row is `{ date, description, amount }` with the amount as a number. A line we cannot read must never disappear quietly: put it in `errors` as `{ line, reason }`, where `line` is its line number in the file.
