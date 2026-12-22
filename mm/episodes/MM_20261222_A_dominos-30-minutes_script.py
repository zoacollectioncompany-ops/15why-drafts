LINES = [
 "A pizza company promised every customer a race against the clock.",
 "It sounded like the best deal in town.",
 "You see, Domino's promised your pizza at the door in thirty minutes.",
 "At first, a late pizza was free.",
 "Later, a late pizza meant $3 off.",
 "Customers loved it. In the 1980s, Domino's grew from about 300 stores to more than 2,000.",
 "By 1993, it had 5,400 stores in more than 30 countries.",
 "But every order now came with a ticking clock.",
 "In a company survey, 17 percent of drivers said the deadline stressed them.",
 "And 10 percent admitted to driving recklessly.",
 "Then, in St. Louis, a Domino's driver ran a red light.",
 "He hit the car of a woman named Jean Kinder.",
 "She suffered head and spinal injuries, and she sued.",
 "In December 1993, the jury gave its answer.",
 "$750,000 to cover her damages.",
 "And $78 million more, to punish.",
 "Her lawyer said the jury wanted Domino's to stop the policy.",
 "Four days later, Domino's dropped the thirty-minute guarantee.",
 "The founder said the verdict put it over the edge.",
 "You see, the promise priced a late pizza at just $3.",
 "But the real cost of speed was out on the road.",
 "One report says that $78 million matched a year of Domino's late-pizza discounts.",
 "Fast pizza or safe roads? One word.",
]
_R = [("$750,000", "seven hundred fifty thousand dollars"), ("$78 million", "seventy-eight million dollars"), ("5,400", "fifty-four hundred"), ("2,000", "two thousand"), ("300", "three hundred"),
      ("$3", "three dollars"), ("1980s", "nineteen eighties"), ("1993", "nineteen ninety-three"), ("17 percent", "seventeen percent"), ("10 percent", "ten percent"), ("30 countries", "thirty countries")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
