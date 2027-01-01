LINES=[
"Never clean your ears like this.",
"You can push wax deeper and hurt your eardrum.",
"About 34 kids a day end up in the ER with swab injuries.",
"You see, your ears clean themselves.",
"Wax slowly slides out on its own. The swab shoves it back in.",
"So leave the inside alone.",
]
SAY={2:"About thirty four kids a day end up in the E R with swab injuries."}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"cleaning your ears with a cotton swab","who":"most adults have used a cotton swab in their ear in the last month","cost":("deeper",1),"reveal":("themselves",3)}
BELLS=[(0,.05,'low'),(1,.5,'low'),(5,.4,'chime')]
