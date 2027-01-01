LINES=[
"Never share your food like this.",
"In Japan, it's a funeral move.",
"You only offered your friend a dumpling. Now the whole table goes quiet.",
"Look closer. Two pairs of chopsticks, one piece of food.",
"You see, after a cremation in Japan, family members pass the bones like this, in pairs, with chopsticks.",
"So chopstick to chopstick belongs to that moment, not to dinner.",
"Put the bite on their plate instead.",
"Same dumpling. Now it's just sharing.",
"Follow, before your next mistake in Japan.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"handing a friend a bite of your food","who":"most US adults share a bite with a friend at dinner, often over sushi or dumplings","cost":("funeral",1),"reveal":("cremation",4)}
DARK=(4,5)
BELLS=[(0,.05,'low'),(3,.1,'low'),(7,.05,'chime')]
