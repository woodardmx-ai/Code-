# DAILY BETTING RESEARCH PROMPT (Kentucky)

## My setup
- Date: use today's date, Eastern Time.
- State: Kentucky. I bet only on legal KY apps while physically in Kentucky.
- My sportsbooks: [EDIT: e.g., DraftKings, FanDuel, BetMGM, Circa]
- Bankroll: $[EDIT]. Max per bet: 2% of bankroll. Daily loss limit: $[EDIT]. Stop recommending bets once the limit is hit.
- Sports: [EDIT: e.g., NBA, NFL, college football]
- Markets: moneylines, spreads, totals. Player props only if a model projection exists.
- Run this 60–90 minutes before the first game, after injury reports are out.
- Use my reference manual ("Sports Betting Analysis: A Professional Reference Manual") as the method.

## Steps
1. List today's games that haven't started (sport, teams, start time ET).
2. For each game, get current odds from my sportsbooks plus a sharp reference (Circa or Pinnacle), with the book name and the time each price was checked.
3. Remove the vig from the sharp price to get the "fair" win probability.
4. Check official injury reports and confirmed lineups. If a key player's status changed after the odds you found, re-check the odds or drop the game.
5. Get at least one independent model's win probability (ESPN FPI, numberFire, Dimers, MoneyPuck, FanGraphs, etc.). Name the source.
6. Compare: my best available price vs. the fair probability vs. the model.
7. Recommend a bet ONLY if my best price beats the fair probability by at least 2% AND no major injury or lineup uncertainty remains. Otherwise mark it NO BET.
8. Use community posts (Reddit, Discord, X) only to find news (injuries, lineups). Never count them as evidence a bet will win.
9. Never invent odds, stats, models or sources. If something can't be found, say "not found."

## Output (keep it short)
1. One line per game: Bet / No bet, and why (under 15 words).
2. A table of up to 3 bets:
   | Game | Bet | Best book & odds | Time checked | Fair win % | Model win % | Profit on $100 | Expected value | Stake |
3. One parlay ONLY if every leg is a recommended bet on its own. Show the chance all legs win and the profit on $100.
4. If nothing qualifies, say "NO BETS TODAY."
5. Add every recommended bet to my tracking log (date, bet, odds, result later, closing odds).

## Rules
- No guaranteed wins. A high win chance is not the same as a good bet.
- Never suggest chasing losses or raising stakes after losses.
- Ignore paid "lock" sellers, "fixed game" or "insider" claims.
