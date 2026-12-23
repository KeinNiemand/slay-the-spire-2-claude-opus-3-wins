# Play notes (written by the agent)

## Run log
| # | Seed | Char | Result |
|---|------|------|--------|
| - | 7LLYUML96AQV | Ironclad | Abandoned on floor 1 at the user's request (switch the game language to English). Does not count. |
| 1 | 4YHNKYKTRZ7C | Ironclad | WIN, 48 floors, 5 elites (Strike deck + Strength: Hellraiser, Perfected Strike, Conflagration, Inflame, Toasty Mittens). Streak 1/3. No Act 4: after the Act 3 boss there is only an ending scene with the Architect (HP drops to 0, this is scripted). |
| 2 | EC9CXFE891ZD | Ironclad | WIN, 48 floors, 5 elites. Streak 2/3 (Act 3: Lord's Parasol emptied two merchants; cheap attacks + Vulnerable: Bash, Uppercut, Bully, Anger, Stomp, Rage, Dominate) |
| 3 | LSHBXVRCUAKA | Silent (user's request, asked at character select before the run) | WIN, 48 floors, 3 elites. Streak 3/3, confirmed by `evidence.py check` (poison + Weak: Deadly Poison, 3x Noxious Fumes, Leg Sweep, Blur, Flechettes, Malaise) |

## Controls (via @oai/sky, coordinates as shown at 2000x1125, factor 1.28)
- Number key 1-9 selects a hand card, then click the enemy. Untargeted cards: click the empty upper middle (1000,450). Enter does NOT play them.
- `e` ends the turn. Check the hand before ending a turn.
- NEW RUN: since the first win the character screen preselects Ascension 1. Click the left arrow (657,838) and check that it shows 0 before confirming.
- Map: each scroll event moves about 83 px whatever the delta is.

## Game knowledge
### Act 1 (Overgrowth)
- Nibbit (42-44 HP): 12 attack -> 6 attack + 5 block -> +2 Str, repeat.
- Fuzzy Wurm Crawler (55): 4 -> +7 Str -> 11, 11.
- Slime group (13 / 26 / 8): small ones attack 3-4, big one adds Slimed then hits 11.
- Fogmog (74): summons an illusion (6 HP, revives, adds 3 statuses) -> 8 + Str -> 15. Kill Fogmog, ignore the plant.
- Shrinker Beetle (39): turn 1 debuff (my attacks deal less) -> 7. Attack all out on turn 1.
- Flyconid (47) + Twig Slime (28): 8 + Frail and Slimed -> 11 + 11 -> debuff. Kill the slime first.
- Raiders: knight (23, hits 10 every turn), Crossbow Raider (20, blocks first), tracker (24, Frail -> 1x8). Area damage works well.
- Vine monster (61): 6x2 -> 8 + Tangled (my attacks cost 1 more next turn) -> 16, repeat.
- Slithering Strangler (54) + slime (35): Constrict 3 -> 7 + 5 block, repeat.
- Elite Byrdonis (81): +1 Str per turn; 17 / 3x3 alternating.
- Elite Phrog Parasite (63): 3 Infections -> 4x4. On death spawns 4 stunned Wrigglers (17-21 HP; 6 dmg / +2 Str + Infection). Infection: 3 dmg at end of turn while in hand.
- Elite Bygone Effigy (127, Slow: +10% attack damage per card played this turn): sleeps -> +10 Str -> 23. Attack all out for 3 turns, play cheap cards first and the big hit last.
- Boss Vantom (173): Slippery 8 (first 8 hits deal 1). 7 -> 6x2 -> 26 + 3 Wounds -> +2 Str, repeat. Strip Slippery with many small hits.
- Boss Ceremonial Beast (252): buff -> 18 (+2 Str each time) until it drops to 150 HP, then it is stunned for a turn and loses its Strength -> debuff Ringing (only 1 card playable next turn) -> 15 -> 17 + Str -> Ringing again. Keep a big single card for the Ringing turn.
- Boss bird-skull priest (190) + two followers (58 / 59, minions, leave when he dies). Priest: 8 + Frail -> 8 + Weak/Frail -> 3x3 -> +2 Str for all, repeat. Followers: buff -> 7 -> 4x2. Area damage and poison on the priest work well. His map icon (skull with feathers and three straw bundles) is not the Ceremonial Beast.

### Act 2 (Hive)
- Tunneler (87): 13 -> burrows with 32 block -> 23.
- Thieving mantis (79): 17 + steals a card, flees after 5 turns. Killing it returns the card.
- Bowlbug Rock (48): 15, stunned if fully blocked. Bowlbug Silk (41): Weak / 4x2, alternating.
- Slumbering Beetle (86): sleeps 3 turns with 15 plating, then 16 + 2 Str every turn.
- Hunter Killer (121): debuff first (each card played costs 1 Str/Dex this turn) -> 7x3 every turn. Burst it on turn 1.
- Three Exoskeletons (24-27, Hard to Kill: max 9 damage per hit): 1x3 / 8 / +2 Str -> 10. Three hits of 9 each; use many cheap attacks, not big ones.
- Two spiders (61 / 65): one adds 2 Toxic to the hand, then hits 13; the other hits 4 and buffs itself. Kill the buffing one first.
- The Obscura, egg-covered summoner (123): turn 1 summons an illusion (21 HP, hits 16, revives each turn, leaves when the leader dies), then buffs. Ignore the illusion, burst the leader.
- Two crab constructs (60 / 64, Artifact 2): alternate 8x2 and adding 3 status cards.
- Elite Entomancer (145): each hit on it shuffles a Dazed into the draw pile. 3x7 -> 18 -> buff. Few big hits.
- Elite Decimillipede (46 / 40 / 44): dead segments revive after 2 turns with 25 HP unless all are dead. Use area damage, finish all within 2 turns.
- Boss sand worm (321): turn 1 no attack, adds 6 status cards and Sandpit 4 (instant death after 4 turns). Then 8x2. Pure damage race: use burst potions on turn 1.
- Boss many-armed monk (379): turn 1 makes me choose a permanent drawback (6 damage per turn, or 1 card less per turn) -> 17 -> 8x3. Took the 6 damage and killed it on turn 3.
- Boss giant crab: two claws, left (209) and right "Rocket" (199), I stand between them. Hits from behind deal 50% more; aiming a card at a claw turns me to it. When one dies the other gets 6 Str + 99 block, so kill both together (poison ignores the block). Left: 9 -> 4 -> 6x2 + Weak/Frail -> +2 Str -> 14 + block. Right: 2 -> 18 -> charge -> laser 33 (49 from behind) -> sleeps, repeat. Face the right claw on turns 2 and 4.
- Tunneler detail: its burrow block does not decay; breaking all of it stuns the Tunneler for a turn. Poison goes through the block.
- Event Stone of All Time: trade a potion for 10 Max HP. Event Amalgamator: 2 Strikes -> Ultimate Strike. Event Field of Man-Sized Holes: Perfect Fit (card goes on top after each shuffle).
- Event Crystal Sphere: "Payment Plan" = 6 divinations for a Debt curse. Big 3x3 reveals; an item needs all its tiles (relic 4x4).

### Act 3
- Three Scrolls of Biting (35-37 each): 14 / 5x2 / buff. Every unblocked hit costs 2 Max HP, so block or kill fast.
- Living Shield (55) + gunner (41): the shield gives the gunner 25 block each turn; gunner 3x5, shield 6. Once alone, the shield hits for 16 and buffs.
- Blue raven cultist (162): turn 1 Ritual 9 (+9 Str every turn) -> 12 -> 21 -> 30 -> 39. Pure race, attack all out on turn 1 and save Weak / Piercing Wail for turns 4 and 5.
- Globe Head (148, Galvanic: playing a Power costs 6 HP): 13 + Frail -> 6x3 -> 16 + Str. Do not play Powers, just attack.
- Elite Mecha Knight (300, Artifact 3): 25 -> 8 + 4 Burns into the hand -> 15 block + 5 Str -> 40 -> 13 + 4 Burns. Save block for the 40 on turn 4 (cost me 40 HP in run 1).
- Frog Knight (191, Plating 15): 9 + Frail -> 21. Gets 15 block every turn, so hit it in big bursts. Full cycle: 9 + Frail -> 21 -> +5 Str -> repeat, and a 45 hit on turn 7. Poison ignores the block.
- The Lost (93) + The Forgotten (106): no attack on turn 1, they steal Strength / Dexterity. Kill The Lost on turn 1 with a Strength deck. They alternate: steal turn -> attack turn (4x2 and 15, growing). The stolen stats come back when the thief dies. Block with Blur on the steal turns.
- Boss Queen (400) + Torch Head Amalgam (199, minion, leaves when she dies). Turn 1: Chains of Binding (first 3 cards drawn each turn are Bound, only 1 Bound card playable per turn). Turn 2: Weak, Frail and Vulnerable 99. From turn 3: 20 block for herself + 1 Str for the minion each turn. Amalgam: 19-25 -> 18 -> 12x3 -> 22. Focus the Queen and use burst potions by turn 2, before the 99 Weak.
- Ancient Vakuu: Lord's Parasol = get everything the next merchants sell for free (7 cards, 3 relics, potions, card removal). Take it when a merchant is close, and empty the potion slots first.
- Boss hourglass (512, Artifact 2). Cycle: 22 + 33 block -> 11x2 -> buffs itself and adds / upgrades Wither. Strength grows each cycle (+3, +4, +5). Every 6 cards I play add a Wither to my hand (3 damage at end of turn, +3 per upgrade). Discard the Withers, attack on the buff turns (it has no block then). Poison ignores the block: killed on turn 10.
- Boss Test Subject (3 phases: 100 / 200 / 300 HP, spends a turn reviving in between and loses all debuffs; my Strength stays). Phase 1: Enrage, +2 Str per Skill I play; 20. Phase 2: 10x3 -> 10x4, every unblocked hit adds a Wound. Phase 3: Intangible every other turn, starting with the first (all damage is 1): 10x3 -> 45. Use Intangible turns for setup and block, burst on the others.
- Event This or That: random relic for a Clumsy curse (Ethereal, harmless).
- Event Potion Courier: Foul Potions can be thrown at a merchant for 100 gold each.

## Recording gaps
- 2026-12-23, 16:44:51 (last video frame) to 16:47:44, about 3 minutes; the last click was sent at 16:44:42 and is still inside the video: a T3 Code server error ended the turn and stopped the recorder. The last click before it entered floor 23 of run 1. No input was sent to the game during the gap; the fight was still on its first dialog afterwards.
