LINES = [
 "A man paid an airline a quarter of a million dollars for one ticket. It never expired.",
 "It sounded like a crazy way to spend that much money.",
 "You see, American Airlines was struggling, and it needed cash fast.",
 "So it sold the AAirpass: unlimited first-class flights for life, for $250,000.",
 "A companion pass cost another $150,000.",
 "The idea was that firms would buy it for their top performers.",
 "Steven Rothstein, a Chicago investment banker, bought both passes.",
 "Then he started flying.",
 "To London, sometimes a dozen times a month.",
 "Up to Canada, just for a sandwich.",
 "In one July, he flew eighteen times.",
 "At the gate, he offered his companion seat to strangers.",
 "Over twenty-five years, he booked more than ten thousand flights.",
 "And he never paid another cent for any of them.",
 "The airline raised the price for new buyers, then stopped selling the pass.",
 "Its own study found he was costing it more than a million dollars a year.",
 "Then, at the airport in Chicago, he was handed a letter. His pass was cancelled.",
 "The airline accused him of fraud, and the fight went to court.",
 "You see, a fixed price for unlimited use has a hidden flaw.",
 "The people most eager to buy it are the ones who will use it most.",
 "The airline got its cash once. The flying never stopped.",
 "One payment. Ten thousand flights.",
]
_R = [("$250,000", "two hundred fifty thousand dollars"), ("$150,000", "one hundred fifty thousand dollars"), ("AAirpass", "Double-A pass")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
