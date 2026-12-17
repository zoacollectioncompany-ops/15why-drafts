LINES = [
 "A Chicago salesman was handing out chewing gum for free. Two packs with every can of baking powder.",
 "Strange, because gum wasn't even his business.",
 "His name was William Wrigley Junior.",
 "At 29, he moved from Philadelphia to sell his father's soap.",
 "But store owners didn't want soap. There was too little profit in it.",
 "So Wrigley sweetened the deal with free gifts, like red umbrellas.",
 "Then customers started wanting one gift more than the soap: baking powder.",
 "So he dropped the soap and sold that.",
 "Baking powder needed a freebie of its own. He picked chewing gum.",
 "And it happened again. People wanted the gum more.",
 "The giveaway was more popular than the product it came with.",
 "Most sellers would call that a problem. Wrigley called it a signal.",
 "He left baking powder behind and made gum the business.",
 "Spearmint and Juicy Fruit arrived in 1893.",
 "The freebies got bigger. Shops got coffee grinders, scales and display cases for stocking his gum.",
 "In the panic of 1907, he borrowed $250,000 and bought ads that normally cost $1.5 million.",
 "He mailed a free four-stick pack to every American home with a telephone.",
 "Sales climbed from $170,000 to more than $3 million.",
 "You see, a free gift is the cheapest survey there is.",
 "Whatever people grab first is what they will pay for next.",
 "Everybody likes something extra, for nothing, he once said.",
 "But the extra was never nothing. It told him what to sell.",
]
_R = [("$250,000", "two hundred fifty thousand dollars"), ("$1.5 million", "one and a half million dollars"),
      ("$170,000", "one hundred seventy thousand dollars"), ("$3 million", "three million dollars"),
      ("At 29", "At twenty-nine"), ("1893", "eighteen ninety-three"), ("1907", "nineteen-oh-seven")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
