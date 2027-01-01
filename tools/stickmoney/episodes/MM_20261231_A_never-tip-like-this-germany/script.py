LINES=[
"Never leave a tip like this in Germany.",
"Your tip can look awkward there, and you do it almost every meal.",
"The waiter is still standing there. Look at what's missing.",
"You never said a number.",
"In Germany, you hand over the money and say the total, tip included.",
"Bill is sixteen thirty? Hand over twenty and say eighteen.",
"Paying by card? Say the total before they charge it.",
"Most people just round up a euro or two.",
"Follow, so you don't get the next country wrong.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"leaving a tip on the table after a meal","who":"most US adults left a tip at a restaurant in the last month","cost":("awkward",1),"reveal":("number",3)}
BELLS=[(0,.05,'door'),(2,.3,'low'),(3,.1,'chime'),(8,.1,'door')]
