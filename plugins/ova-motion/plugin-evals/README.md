# Ova Motion plugin evals

Cases for `claude plugin eval` (the manifest points it here with `experimental.evals`).

- `trigger-*` (11) and `no-trigger-*` (10): does the `motion-design` skill fire for requests that need it,
  and stay quiet for the rest. Cheap: no MCP server needed.

      claude plugin eval . --tag trigger --ablation none

- `behavior-*`: in a clean context, the agent renders and lints before saying it is done, asks at
  most one question when the brief is vague, and avoids the generic look. These call the real MCP
  server, so `egg` must be on the PATH and its tools granted:

      claude plugin eval . --tag behavior --ablation none --mocks off --allow-tools 'mcp__plugin_ova-motion_ova-motion__*' Write

With the plugin removed (the default with/without arm) there are no egg tools at all, so the
with/without comparison of how good the drawings are is `egg eval` instead: run it with and
without `--no-guide` on `evals/illustrate.json` and `evals/drawing.json`.
