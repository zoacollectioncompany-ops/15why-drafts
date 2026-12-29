LINES=[
"Never stand your chopsticks like this.",
"In Japan, that feeds the dead.",
"You only wanted a free hand for your drink. Now the waiter looks away.",
"Look closer at the bowl.",
"You see, chopsticks standing straight up in rice are an offering to the dead.",
"That bowl belongs on a funeral altar, not a dinner table.",
"So lay them down flat, on the little rest.",
"No rest? Fold the paper sleeve into one.",
"Now you're just having dinner.",
"Follow, before your next mistake in Japan.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"putting your chopsticks down in a rice bowl","who":"most US adults eat sushi, ramen or takeout rice with chopsticks and set them down mid-meal","cost":("dead",1),"reveal":("standing",4)}
DARK=(4,5)
BELLS=[(0,.05,'low'),(3,.1,'low'),(8,.05,'chime')]
