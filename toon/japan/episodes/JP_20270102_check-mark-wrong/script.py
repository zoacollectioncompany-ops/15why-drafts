LINES=[
"Never check your answers like this.",
"In Japan, that tick can mean wrong.",
"You marked your friend's quiz. All correct. Now they think they failed.",
"Look at the paper again.",
"You see, Japanese teachers mark a right answer with a circle.",
"And a check mark is often used for a wrong one.",
"So a page full of ticks can look like a page full of mistakes.",
"Draw circles instead. Add petals if it's perfect.",
"Follow, before your next mistake in Japan.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"ticking a check mark to mean correct","who":"most US adults tick boxes or check off a list every week","cost":("wrong",1),"reveal":("circle",4)}
DARK=(3,4)
BELLS=[(0,.05,'low'),(3,.1,'low'),(7,.05,'chime')]
