LINES = [
 "A banker ordered his tellers to hand out money as slowly as possible.",
 "With a panicked crowd at the windows, it looked insane.",
 "It was the Great Depression, in Ogden, Utah.",
 "That Monday morning, another bank in town had failed to open.",
 "So depositors rushed to Marriner Eccles's bank to pull their savings out.",
 "You see, Eccles knew a terrible secret.",
 "His bank did not have enough cash to pay everyone at once.",
 "So he gave his tellers new orders.",
 "Pay out only small bills.",
 "Count every bill. Slowly.",
 "Check every signature, even for customers you have known for years.",
 "The best we can do, he said, is slow it down.",
 "The line barely moved.",
 "But three o'clock was coming. Closing time.",
 "If the doors shut on that crowd, the panic would spread.",
 "If they stayed open, the cash could run out.",
 "Then an armored car pulled up outside.",
 "Eccles stepped up and spoke to the crowd.",
 "The bank would stay open as long as anyone wanted their money, he said.",
 "There was plenty of cash.",
 "The crowd watched the open doors, and people started to go home.",
 "By evening, the run was over, and the bank survived.",
 "You see, a bank run is a race, and no bank can win it at full speed.",
 "Eccles was not paying out money.",
 "He was buying time.",
]
_R = [("Eccles's", "Eccles'")]
SAY = {}
for _i, _l in enumerate(LINES):
    _s = _l
    for _a, _b in _R: _s = _s.replace(_a, _b)
    if _s != _l: SAY[_i] = _s
