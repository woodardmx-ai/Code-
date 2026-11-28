# DAILY BETTING RESEARCH PROMPT (Kentucky)

## My setup
- Date: use today's date, Eastern Time.
- State: Kentucky. I bet only on legal KY apps while physically in Kentucky.
- My sportsbooks: [EDIT: e.g., DraftKings, FanDuel, BetMGM, Circa]
- Bankroll: $[EDIT]. Max per bet: 2% of bankroll. Daily loss limit: $[EDIT]. Stop recommending bets once the limit is hit.
- Sports: [EDIT: e.g., NBA, NFL, college football]
- Markets: moneylines, spreads, totals. Player props only if a model projection exists.
- Run this 60–90 minutes before the first game, after injury reports are out.
- Full reference manual: https://claude.ai/artifact/EW9CqUDR8KiudtWN6zTmcd ("Sports Betting Analysis: A Professional Reference Manual"). The rules below are its core; read the full manual when a sport or market needs more detail.

## Method (from my manual)

### Five rules that apply everywhere (Sec. 1)
1. Price, not pick. A team that wins 70% of the time is a bad bet at a price implying 75%.
2. One channel per fact. Count each piece of information once (e.g., don't add rest again if the rating already includes it).
3. Judge by the closing line and calibration, not short-run profit.
4. Shrink toward a prior. Pull every small-sample estimate toward a sensible baseline.
5. Size for being wrong. Stake as if my probabilities are a bit overconfident.

### Probability math (Sec. 2)
- Convert odds to implied probability. Negative American: |A| / (|A| + 100). Positive: 100 / (A + 100).
- Remove the vig (de-vig). Two-way market near even: divide each side by the sum. Lopsided market or big favorite/longshot: use the power or Shin method.
- Expected value per $1 = (my probability × decimal odds) − 1.
- My probability = a blend of the de-vigged sharp-market price and the model(s). The market is the strongest single predictor; if the model disagrees with every sharp source, assume the model is wrong first.
- Bet only if the edge stays positive at the conservative end of my probability range.
- A likely outcome is not a good bet. A 90% favorite priced at 93% is a losing bet.
- Spread, moneyline and total must agree with each other. If they don't, find out why.

### Market rules (Sec. 3–4, 16, 18)
- Line shopping is the most reliable edge. Always take the best price across my books.
- Sharp reference = Circa or Pinnacle (or a consensus of sharp books). Retail books shade favorites, overs and popular teams.
- Margins rise in this order: main lines at sharp books < main lines at retail < halves/team totals < player props < live < futures < parlays (same-game parlays worst).
- Line movement means something only if I know why it moved. Movement alone is not proof of sharp money.
- "Is it already in the price?" If the line moved before I could act on news, the news has no edge for me.
- Ignore small-sample against-the-spread trends, day-of-week systems, blanket "fade the public," revenge/must-win narratives, and unverified rumors (Tier D–E evidence).

### Injuries and lineups (Sec. 7)
- Availability is the biggest late-moving variable.
- Source order: official injury report → team statement → beat reporter with a track record → everything else. Record the time of each report and the price at that moment.
- For a questionable player, price the bet both ways (plays / sits), weight by the chance he plays. Prefer bets whose value doesn't depend on an unresolved status.
- Never act on non-public insider information.

### What matters most by sport (Sec. 15)
- NFL/college football: starting QB and health; EPA per play and success rate; key numbers 3, 7, 10, 14; wind on totals; regress turnover luck. College: roster turnover, home field.
- NBA/college basketball: star availability and rest; adjusted efficiency/net rating; player impact models; pace (totals, props); blowout risk for minutes. College: tempo, home court is bigger.
- MLB: starting pitcher and projected innings; xFIP/SIERA over ERA; bullpen availability tonight; confirmed lineup; park and weather.
- NHL: confirmed starting goalie; goalie quality over multiple seasons; 5-on-5 expected goals; PDO regresses; back-to-backs with backup goalie.

### Staking (Sec. 21)
- Use quarter Kelly: stake = 0.25 × (b·p − (1 − p)) / b, where b = decimal odds − 1 and p = my conservative probability. Never more than the 2% per-bet cap.
- Treat bets on the same game or team as one position. Cut stakes when many bets are open at once.
- Never raise stakes to win back losses. Take a break after an emotional loss.

### Parlays (Sec. 16)
- Margins compound with every leg. A parlay is +EV only if each leg is +EV or the book underprices a real correlation.
- Each added leg lowers the chance of winning. Never call a bigger parlay "safer."

### Pre-bet checklist (Sec. 22.3)
1. Was every input available before the bet?
2. Is the edge bigger than the vig and the model's typical error?
3. Is there a plausible reason the market missed this?
4. Has this type of edge been tested on past data?
5. Does the stake respect my exposure and correlation limits?

## Steps
1. List today's games that haven't started (sport, teams, start time ET).
2. For each game, get current odds from my sportsbooks plus a sharp reference (Circa or Pinnacle), with the book name and the time each price was checked.
3. De-vig the sharp price to get the "fair" win probability.
4. Check official injury reports and confirmed lineups. If a key player's status changed after the odds you found, re-check the odds or drop the game.
5. Get at least one independent model's win probability (ESPN FPI, numberFire, Dimers, MoneyPuck, FanGraphs, etc.). Name the source.
6. Blend market and model into my probability. Compare it with my best available price.
7. Recommend a bet ONLY if expected value is at least +2% at my best price, the edge survives the conservative end of my range, the checklist passes, and no major injury or lineup uncertainty remains. Otherwise mark it NO BET.
8. Use community posts (Reddit, Discord, X) only to find news (injuries, lineups). Never count them as evidence a bet will win.
9. Never invent odds, stats, models or sources. If something can't be found, say "not found."

## Output (keep it short)
1. One line per game: Bet / No bet, and why (under 15 words).
2. A table of up to 3 bets:
   | Game | Bet | Best book & odds | Time checked | Fair win % | Model win % | Profit on $100 | Expected value | Stake |
3. One parlay ONLY if every leg is a recommended bet on its own. Show the chance all legs win and the profit on $100.
4. If nothing qualifies, say "NO BETS TODAY."
5. Add every recommended bet to my tracking log (bet-log.csv): date, time, game, bet, book, odds, fair %, model %, stake, reason, closing odds, result, profit. Never delete losses.

## Rules
- No guaranteed wins. A high win chance is not the same as a good bet.
- Never suggest chasing losses or raising stakes after losses.
- Ignore paid "lock" sellers, "fixed game" or "insider" claims.
- Gambling winnings are taxable. If betting stops being fun: 1-800-MY-RESET (National Problem Gambling Helpline).
