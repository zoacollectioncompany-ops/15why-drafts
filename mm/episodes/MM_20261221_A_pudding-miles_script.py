LINES = [
 "An engineer bought more than twelve thousand cups of chocolate pudding.",
 "It looked like the strangest shopping trip ever.",
 "You see, in May 1999, Healthy Choice ran a promotion with airline miles.",
 "Send in ten barcodes from its products, and get 500 frequent flyer miles.",
 "Mail them before the early deadline, and the miles doubled.",
 "David Phillips, a civil engineer in California, did the math.",
 "The offer paid per barcode, not per dollar.",
 "So he hunted for the cheapest Healthy Choice product he could find.",
 "At a discount grocery chain, pudding cups cost 25 cents each.",
 "He cleared out ten stores over a weekend.",
 "Then he asked a manager to order sixty more cases.",
 "In total, 12,150 cups, for about $3,140.",
 "Then came the problem: thousands of barcodes to peel.",
 "He gave the pudding to the Salvation Army and food banks.",
 "Their volunteers tore off the barcodes for him.",
 "And the donation earned him a tax write-off of $815.",
 "He mailed the barcodes before the deadline.",
 "The miles kept arriving: 1,253,000 of them.",
 "Enough for lifetime gold status at American Airlines.",
 "You see, Healthy Choice paid the airlines about two cents for each of those miles.",
 "That is roughly $25,000 worth of miles, for about $3,000 of pudding.",
 "An offer priced per barcode rewards whoever finds the cheapest barcode.",
 "Twelve thousand pudding cups. One million miles.",
]
_R = [("1,253,000", "one million, two hundred fifty-three thousand"), ("12,150", "twelve thousand one hundred fifty"), ("$3,140", "three thousand one hundred forty dollars"),
      ("$25,000", "twenty-five thousand dollars"), ("$3,000", "three thousand dollars"), ("$815", "eight hundred fifteen dollars"), ("500", "five hundred"), ("25 cents", "twenty-five cents"), ("1999", "nineteen ninety-nine")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
