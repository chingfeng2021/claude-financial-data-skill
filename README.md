# Claude skill: financial data without an API key

A [Claude skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that lets Claude Code (or any agent that reads `SKILL.md`) pull structured market data from [Firefly](https://fireflyai.xyz/en.html):

- **Point-in-time financials**: what a company's numbers looked like on a past date, for backtests without look-ahead bias
- **SEC Form 4 insider trades** with transaction codes, so tax withholding is not mistaken for selling
- **13F / 13D / 13G** holdings and filings, **SEC filings search**
- **CFTC Commitments of Traders** positioning with percentiles
- **US Treasury yield curve**, spreads and inversion flags
- BTC / ETH **options implied volatility**, **perp funding**, **event studies**, **support / resistance**, portfolio risk

No API key and nothing to `pip install`: one Python file, standard library only. It works without a key at 10 calls a day; set `FIREFLY_API_KEY` for more.

## Install

```bash
npx skills add chingfeng2021/claude-financial-data-skill
```

That works for Claude Code, Cursor, Codex, Cline and the other agents the [skills CLI](https://www.skills.sh/chingfeng2021/claude-financial-data-skill/firefly-financial-data) supports. Or without Node:

```bash
git clone https://github.com/chingfeng2021/claude-financial-data-skill ~/.claude/skills/firefly-financial-data
```

(For one project only, clone into `.claude/skills/firefly-financial-data` inside it.) Then ask Claude things like:

- "Did any NVIDIA insiders actually sell on the open market this quarter, or was it all tax withholding?"
- "What did Apple's quarterly revenue look like as known on 2024-02-01? Nothing filed later."
- "How crowded is speculative positioning in gold futures?"
- "Is the 2s10s curve inverted, and which way has it moved this month?"

## Try it by hand

```bash
python3 scripts/firefly.py --list
python3 scripts/firefly.py get_yield_curve
python3 scripts/firefly.py get_cot_positioning market=gold weeks=4
python3 scripts/firefly.py get_financials_pit symbol=US:AAPL as_of=2024-02-01 period=quarterly
```

Every response carries `as_of`, `source`, `delayed` and `unit`:

```json
{
  "ok": true,
  "as_of": "2026-12-22",
  "source": "US Treasury",
  "unit": "yields in annualized percent; spreads and changes in basis points (bp)",
  "data": { "curve": { "3M": 4.45, "2Y": 4.85, "10Y": 5.02 }, "spreads_bp": { "2s10s": 17.0 } }
}
```

(Shortened.)

## Using it from your own skill or script

```python
from firefly import call
cot = call("get_cot_positioning", market="gold", weeks=52)
```

## Notes

- Prefer MCP? `claude mcp add --transport http firefly https://fireflyai.xyz/mcp` gives the same tools. See [firefly-mcp](https://github.com/chingfeng2021/firefly-mcp).
- Limits and plans: <https://fireflyai.xyz/en.html>. A few tools (analyst ratings, earnings calendar, screener, news) need a paid plan.
- Data and calculations only, not investment advice.
- MIT licensed.
