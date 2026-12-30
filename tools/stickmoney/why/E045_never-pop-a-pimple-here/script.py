LINES=[
"Never pop a pimple right here.",
"You can, rarely, send an infection toward your brain.",
"Doctors call this spot the danger triangle.",
"You see, the veins here drain back behind your eyes.",
"That's a big vein space right next to your brain.",
"Serious cases are very rare. Use a warm cloth, not your fingers.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"popping a pimple near your nose","who":"most adults squeeze a pimple on their face now and then","cost":("infection",1),"reveal":("veins",3)}
BELLS=[(0,.05,'low'),(1,.5,'low'),(5,.9,'chime')]
