LINES=[
"Never whistle like this at night.",
"People say you're calling snakes.",
"You were just happy. Now this street in Japan is staring at you.",
"And look closer. That snake isn't a snake.",
"You see, the story goes that in old Japan, thieves whistled to signal each other at night.",
"So in the saying, the snake is a thief.",
"Today it mostly means: don't bother the neighbors.",
"So hum it inside. The snakes can sleep.",
"Follow, before your next mistake in Japan.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"whistling a tune","who":"most US adults whistle a tune now and then, also after dark","cost":("snakes",1),"reveal":("thieves",4)}
DARK=(3,5)
BELLS=[(0,.05,'low'),(3,.1,'low'),(7,.05,'chime')]
