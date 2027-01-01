LINES=[
"Never cut your nails at night.",
"People say it shortens your life.",
"You were just tidying up before bed. Now your host in Japan looks horrified.",
"And listen closely to the words.",
"You see, in Japanese, night nails and a shortened life can both be read yozume.",
"So the saying goes: you won't be there when your parents die.",
"The likely real reason: long ago, people trimmed nails with knives, in the dark.",
"So cut them in daylight. Your host can relax.",
"Follow, before your next mistake in Japan.",
]
SAY={4:"You see, in Japanese, night nails and a shortened life can both be read yo-zoo-meh."}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"clipping your nails at night","who":"most US adults clip their nails at home, often in the evening before bed","cost":("shortens",1),"reveal":("yozume",4)}
DARK=(4,5)
BELLS=[(0,.05,'low'),(3,.1,'low'),(7,.05,'chime')]
