LINES = [
 "A company promised two free plane tickets to anyone who bought one of its vacuum cleaners.",
 "It sounded far too good to be true.",
 "You see, in the summer of 1992, Hoover's British branch wanted to sell more vacuums.",
 "The deal: spend £100 on Hoover products, get two return flights to Europe.",
 "Those flights were worth around £600.",
 "Then in November, Hoover added flights to America.",
 "New York or Orlando, for the price of a vacuum.",
 "The cheapest vacuum that counted cost about £119.",
 "Hoover expected around 50,000 people to apply.",
 "About 300,000 did.",
 "Its factory reportedly ran seven days a week to keep up.",
 "People bought vacuums they did not even want, just for the tickets.",
 "Unused vacuums flooded the second-hand market.",
 "But the tickets were hard to get. Forms, deadlines, and long waits.",
 "Angry buyers formed a pressure group.",
 "One man held a Hoover van in his driveway for thirteen days.",
 "Three Hoover executives lost their jobs.",
 "You see, each vacuum earned Hoover only about £30 in profit.",
 "But every buyer who flew cost it about £570.",
 "The free gift was worth nearly twenty times the profit.",
 "So the more vacuums Hoover sold, the more money it lost.",
 "In 1995, Hoover's European business was sold at a loss.",
 "Two free tickets. One very expensive vacuum.",
]
_R = [("£100", "one hundred pounds"), ("£600", "six hundred pounds"), ("£119", "one hundred nineteen pounds"), ("£30", "thirty pounds"), ("£570", "five hundred seventy pounds"),
      ("50,000", "fifty thousand"), ("300,000", "three hundred thousand"), ("1992", "nineteen ninety-two"), ("1995", "nineteen ninety-five")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
