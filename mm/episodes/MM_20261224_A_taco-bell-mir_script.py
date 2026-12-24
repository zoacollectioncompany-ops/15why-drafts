LINES = [
 "A taco chain floated a giant target in the middle of the ocean.",
 "Everyone thought Taco Bell had lost its mind.",
 "The target was forty feet wide, anchored off Australia.",
 "In big letters it said: Free Taco Here.",
 "Because high above it, a space station was falling.",
 "Russia's Mir, about 135 tons, was coming home.",
 "You see, Taco Bell had made a public promise.",
 "If Mir's core hit the target, every person in America got a free taco.",
 "That was about 281 million tacos.",
 "If Mir rings our bell, an executive said, we will offer a free taco to everyone.",
 "By the company's own math, the bill was close to $10 million.",
 "News outlets around the world picked up the story.",
 "Experts said the odds of a hit were slim to none.",
 "Then Mir broke apart and fell into the South Pacific.",
 "The pieces splashed down far from the target.",
 "Taco Bell's website said it had Mir-ly missed.",
 "Not one free taco was owed.",
 "You see, Taco Bell was never going to pay that bill itself.",
 "It hired a prize insurer in Dallas to carry the risk.",
 "For a modest premium, the insurer would have covered the payout.",
 "So Taco Bell bought days of world headlines for the price of a policy.",
 "Then it sold everyone a consolation deal.",
 "Two tacos for 99 cents.",
 "Genius or reckless? One word.",
]
_R = [("135 tons", "one hundred thirty-five tons"), ("281 million", "two hundred eighty-one million"), ("$10 million", "ten million dollars"), ("99 cents", "ninety-nine cents"), ("Mir-ly", "Meer-ly"), ("Mir", "Meer")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
