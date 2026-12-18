LINES = [
 "A camera company started selling a camera for one dollar, and it aimed the camera at kids.",
 "It looked like madness. Photography was for rich hobbyists.",
 "You see, the company was Kodak, and its first camera had cost $25.",
 "So photos belonged to people with money.",
 "George Eastman asked an engineer, Frank Brownell, for a small camera that was cheap to make.",
 "The result was a simple box called the Brownie.",
 "It was named after cartoon elves from popular children's books.",
 "The ads spoke straight to Brownie boys and girls.",
 "Kids could join Brownie camera clubs and enter photo contests.",
 "The price was one dollar. Film was fifteen cents a roll.",
 "Each roll held just six pictures.",
 "In the first year, about 150,000 Brownies shipped.",
 "In five years, about ten million were sold.",
 "Then something odd happened. Adults bought them too.",
 "And many kept using the cheap Brownie instead of moving up to pricier cameras.",
 "Kodak dropped the children's Brownie books and sold it as a starter camera.",
 "But the plan had already worked.",
 "You see, a one dollar camera is sold once.",
 "Film is sold again every six pictures.",
 "Ten million cameras meant ten million people buying film.",
 "The camera was built to sell the film.",
 "The box cost a dollar. The film kept selling.",
]
_R = [("$25", "twenty-five dollars"), ("150,000", "one hundred fifty thousand")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
