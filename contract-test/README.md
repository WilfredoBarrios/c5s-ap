# C5S-AP contract test

A generic, dependency-free contract test for any software that implements **C5S-AP 1.0**. It covers section 12 of the specification. Nothing in it belongs to one application.

## What it checks

- The envelope and its types (section 4): `c5s_ap`, `app`, `command`, `ok`, `data`, `error`, `ask_user`, `user_terms`, `next`, `elapsed_ms`.
- The error object (5.1): `code`, `message`, `suggestion`, `path`, `related`. The code follows `^[A-Z]{2,4}-[A-Z]{2,4}-\d{3}$` and the suggestion is not empty.
- Exit codes 0–8 (5.2), and that they agree with `ok`.
- `ask_user` is present exactly when the exit code is 5 (4.2).
- Each answer stays within about 2,000 tokens unless it says it was truncated (4.1).
- `hello` and `explain` answer quickly (3.1).
- The same command gives the same JSON twice, apart from `elapsed_ms` (3.1).
- No command reads standard input or opens a network connection.
- Card examples are marked as verified (7).

## Use

```python
from c5s_ap_contract import Contract, subprocess_runner

contract = Contract(subprocess_runner(["my-app.exe"]))
report = contract.run([["hello", "--user-lang", "es"], ["about"], ["guide"], ["capabilities"],
                       ["explain", "some.item"], ["no-such-command"]])
assert not report["problems"], report["problems"]
```

A *runner* is any function `runner(argv) -> (exit_code, stdout_text)`.

- `subprocess_runner(prefix)` runs your executable as a separate process with standard input closed.
- `inprocess_runner(main)` runs `main(argv)` in the same process and fails the command if it touches the network or standard input.

Python 3.10 or newer, standard library only.

## License

MIT (see `LICENSE`). The specification itself is CC BY 4.0.
