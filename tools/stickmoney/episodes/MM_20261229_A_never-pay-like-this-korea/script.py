LINES=[
"Never pay like this in Korea.",
"It can look rude. And you do it every day.",
"The cashier isn't upset about the money. Look closer. Something is missing.",
"It's your other hand.",
"You see, in Korea, two hands show respect. One hand can feel like you don't care.",
"But what if you're holding a bag?",
"Pay with your right hand, and touch that arm with your left.",
"That counts as two.",
"Same money. Now it's polite.",
"Follow, so you don't get the next country wrong.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"paying a cashier with one hand","who":"almost everyone hands over cash or a card one-handed at a till","cost":("rude",1),"reveal":("other",3)}
BELLS=[(0,.05,'door'),(3,.1,'low'),(7,.3,'chime'),(9,.1,'door')]
