LINES=[
"Never hand cash to a cashier in Japan.",
"You can make it awkward, and you do it every week.",
"Look at the counter. Something is sitting right there.",
"A little tray.",
"In Japan, you put your cash in the tray, not in their hand.",
"The cashier counts it there, where you can both see it.",
"And your change comes back on the same tray.",
"No touching hands, no dropped coins.",
"Follow, so you don't get the next country wrong.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"handing cash straight to a cashier","who":"most US adults paid a cashier by hand in the last month","cost":("awkward",1),"reveal":("tray",3)}
BELLS=[(0,.05,'door'),(2,.3,'low'),(3,.1,'chime'),(8,.1,'door')]
