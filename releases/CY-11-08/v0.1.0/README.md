# NULLIFY CSV Column Mask and Tokenize v0.1.0 (CY-11-08)

Replace selected CSV cells with a fixed mask or a keyed pseudonym. The program creates a new CSV, preserves the original, and reports only row and column counts. It makes no network calls.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Python 3.10+. Generate a masked report:

```
python csv_mask.py example.csv masked.csv --column customer_id --column contact
```

For stable joins, create a new local key once and pass its file and a scope:

```
python -c "import os; from secrets import token_bytes; fd=os.open('local.key', os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os,'O_BINARY',0), 0o600); f=os.fdopen(fd,'wb'); f.write(token_bytes(32)); f.close()"
python csv_mask.py example.csv tokenized.csv --mode token --key-file local.key --scope project-a --column customer_id
```

Restrict access to the key and store it outside shared folders. Same key, scope, column, and source value produce the same HMAC-SHA-256 token. A different scope or column separates token domains. Repeated values remain linkable within a token domain; treat tokenized files as pseudonymous, not anonymous. Empty cells stay empty. Unselected columns are copied as data; select every column that contains fields you must conceal.

Input is UTF-8 CSV with unique headers. The output must be new and on a filesystem with hard-link support. Invalid rows leave no published output. Exit 0 means success, 2 means invalid input or write failure. JSON summary goes to stdout; attribution and errors go to stderr.
