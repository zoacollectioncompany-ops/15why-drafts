LINES = [
 "A writer just back from exile bought stacks of lottery tickets, and signed them with fake names.",
 "Madness. A lottery is built so the house wins.",
 "You see, France had cut its bond interest, and people stopped trusting the bonds.",
 "So the deputy finance minister, Desforts, made a lottery only bondholders could play.",
 "The prize: the bond's value back, plus a 500,000 livre jackpot.",
 "Then a mathematician, La Condamine, read the rules and bought the cheapest bonds.",
 "He split them into small pieces, 1,000 livres each.",
 "He brought in the writer and other investors. Every month, they bought tickets.",
 "Only a few notaries sold tickets, so they needed one on their side.",
 "And month after month, they won.",
 "The writer was Voltaire, and he loved a joke.",
 "On his tickets he wrote lines like: Long live Monsieur Desforts!",
 "The minister spotted the strange names and took them to court.",
 "But the draws kept going during the case.",
 "You see, each ticket cost one thousandth of its bond's value, but every ticket had the same odds.",
 "So a one livre ticket could win the same jackpot as a 100 livre ticket.",
 "With enough cheap tickets, prizes paid more than tickets cost.",
 "They had not broken a rule. They had read one.",
 "The court let them keep the money. The lottery was shut down.",
 "Voltaire's share was said to be half a million livres.",
 "He never again depended on writing for money.",
 "One livre at a time.",
]
_R = [("500,000", "five hundred thousand"), ("1,000", "one thousand"), ("100 ", "one hundred "),
      ("livres", "leevers"), ("livre", "leever"), ("Desforts", "Day-for"), ("La Condamine", "La Con-da-meen")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
