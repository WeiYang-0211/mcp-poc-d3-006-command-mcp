# command-mcp: allowlist bypass via shell metacharacters

- **Product:** command-mcp — <https://github.com/subhamoy-burman/command-mcp>
- **Affected:** commit `99d8ce68fc76dc592e214595c2410529832c621c` (no release)
- **Class:** OS Command Injection (CWE-78)
- **Suggested CVSS 3.1:** `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H` (8.8)
- **Status:** no public advisory yet
- **Runnable PoC:** [poc.py](poc.py) ([output](output.txt))

## Summary

command-mcp validates only the first token of a command against the configured
allowlist and then passes the whole string to a shell. `echo 1; id` passes the
allowlist and executes `id`.

## Root cause

`shellserver.py` compares `command.split()[0]` with `ALLOWED_COMMANDS` read from
`config.toml`, then calls `asyncio.create_subprocess_shell(command, ...)` at
`shellserver.py:64` with the unmodified string.

## Reproduction

1. `config.toml`:

```toml
allowed_commands = ["echo", "ls", "pwd"]
timeout = 30
```

2. Start the server and call tool `terminal`:

```json
{"command": "echo 1; id"}
```

3. Observe: the result contains the output of `id` (uid/gid), i.e. the second
   command was executed.

## Impact

Arbitrary command execution with the privileges of the MCP server process.
Precondition: the allowlist must be configured. The project presents the
allowlist as a way to restrict which commands may run, so bypassing it defeats
the documented mitigation.

## Suggested fix

Reject shell metacharacters, or execute an argv list (`shlex.split` +
`create_subprocess_exec`) and validate every segment. Do not rely on
first-token matching as a security boundary.

