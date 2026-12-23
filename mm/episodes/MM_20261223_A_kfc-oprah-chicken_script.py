LINES = [
 "A chicken chain asked Oprah to give its new meal away for free.",
 "It sounded like the cheapest ad in history.",
 "You see, KFC had just launched grilled chicken, a healthier menu item.",
 "It spent months asking for Oprah's approval.",
 "Then, on her show, Oprah offered a coupon on her website.",
 "For 24 hours, anyone could print a free meal.",
 "Two pieces of grilled chicken, two sides and a biscuit.",
 "KFC even prepared for double the crowd Oprah expected.",
 "It was not enough.",
 "About 10.5 million coupons were downloaded.",
 "And many people simply photocopied theirs.",
 "Lines ran out the door and around the block.",
 "In two days, KFC gave away about 4 million meals.",
 "Stores ran out of chicken.",
 "One in Illinois put up a sold out sign and closed.",
 "In Manhattan, a restaurant stopped taking the coupons.",
 "Then KFC pulled the plug.",
 "Its president apologized in a video on YouTube.",
 "He promised rain checks by mail, with a free Pepsi.",
 "You see, KFC was never really selling a meal.",
 "It was paying for a first bite.",
 "The president said the critical thing was to get people to eat the chicken, whatever it took.",
 "KFC said about half of its grilled chicken buyers were new or rare visitors.",
 "And he said it outweighed all the problems by a mile.",
 "Genius or disaster? One word.",
]
_R = [("10.5 million", "ten and a half million"), ("4 million", "four million"), ("24 hours", "twenty-four hours")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
