LINES=[
"Never tap this tip button in America.",
"You can pay a little extra, and never notice.",
"Look at the number above the button.",
"Your meal was fifty dollars. But this says fifty-four.",
"You see, some screens add the sales tax first.",
"So you tip on your food, and on the tax too.",
"Twenty percent of fifty is ten dollars. Of fifty-four, it's ten eighty.",
"Etiquette experts say: tip on the price before tax.",
"So find the subtotal, and tap custom.",
"One country. One money rule. Every day. Follow. Next, France.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"tapping a suggested tip on a payment screen","who":"ordinary US adult who pays at a cafe or restaurant tip screen","cost":("extra",1),"reveal":("tax",4)}
BELLS=[(0,.05,'door'),(1,.6,'low'),(4,.9,'chime'),(9,.1,'door')]
