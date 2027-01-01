LINES=[
"Never tip twenty percent in Italy.",
"You'd overpay at almost every dinner.",
"And look at your bill. This line isn't the tip either.",
"It's the coperto, a charge for every seat.",
"Usually two to four euros each, for your plate, your cutlery, your napkin.",
"Tipping isn't required here, so skip the twenty percent.",
"Great service? Leave a euro or two each, or just round up.",
"Follow, so you don't get the next country wrong.",
]
SAY={}
# first-3-seconds rule (tools/hook/HOOK3.md): word, line index
HOOK3={"act":"leaving a 20% tip after a sit-down meal","who":"most US adults tipped at a restaurant in the last month","cost":("overpay",1),"reveal":("coperto",3)}
BELLS=[(0,.05,'door'),(2,.3,'low'),(3,.1,'chime'),(7,.1,'door')]
