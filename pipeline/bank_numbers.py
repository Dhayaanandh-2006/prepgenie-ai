"""More number problems for the built-in practice, written as templates.

## topic words | symbols used in this topic
level | question | numbers | calculation | unit | formula

numbers: "a=2..8" picks from a range, "a=2,5,9" picks from a list, "t={a}*{b}" is worked out.
Every template in a topic is a different kind of problem.
"""
import random
from functools import partial

from safe_math import safe_calculate

TEMPLATES = """
## percentage | %=part out of 100; value=the number you start with
easy | {a} is what percent of {b}? | b=40,50,80,200; p=5..19; a={b}*{p}*5/100 | {a}/{b}*100 | % | % = part / whole × 100
medium | {p}% of a number is {x}. Find the number. | p=5,10,20,25,40; n=4..30; x={p}*{n}*20/100 | {x}*100/{p} |  | Number = part × 100 / %
medium | A number is increased by {a}% and then decreased by {a}%. By what percent is it smaller in the end? | a=10,20,30,40 | {a}*{a}/100 | % | Loss % = a² / 100
medium | A town of {n}00 people grows by {p}% every year. Find its population after 2 years. | n=50,80,100,200; p=5,10,20 | {n}*100*(1+{p}/100)**2 | people | New value = old × (1 + % / 100)²
hard | Ravi’s pay is {p}% more than Sam’s. By what percent is Sam’s pay less than Ravi’s? | p=20,25,50,60,100 | {p}/(100+{p})*100 | % | % less = p / (100 + p) × 100
hard | In an election with two candidates, the winner got {p}% of the votes and won by {m} votes. Find the total votes. | p=55,60,65,70; k=5..40; m=(2*{p}-100)*{k} | {m}/(2*{p}-100)*100 | votes | Total = margin × 100 / (win % − lose %)
easy | A student scored {s} out of {t} marks. Find the percentage. | t=50,80,150,200; q=6..18; s={t}*{q}*5/100 | {s}*100/{t} | % | % = marks / total × 100
hard | The price of sugar rises by {p}%. By what percent must a family cut its use so that the bill stays the same? | p=10,20,25,30,50 | {p}/(100+{p})*100 | % | Cut % = p / (100 + p) × 100
## profit|discount | CP=cost price; SP=selling price; MP=marked price
easy | An item bought for ₹{c} is sold for ₹{s}. Find the profit percentage. | c=200,250,400,500; p=2..9; s={c}*(100+{p}*5)/100 | ({s}-{c})/{c}*100 | % | Profit % = (SP − CP) / CP × 100
medium | By selling a bag for ₹{s}, a trader loses {l}%. Find the cost price. | l=5,10,20,25; k=4..20; s=(100-{l})*{k} | {s}*100/(100-{l}) | ₹ | CP = SP × 100 / (100 − loss %)
medium | The cost price of {a} pens equals the selling price of {b} pens. Find the profit percentage. | b=8,10,16,20; d=2,4; a={b}+{d} | ({a}-{b})/{b}*100 | % | Profit % = (bought − sold) / sold × 100
medium | Find the single discount equal to discounts of {a}% and {b}% one after the other. | a=10,20,30; b=5,10,20 | {a}+{b}-{a}*{b}/100 | % | Single discount = a + b − ab / 100
hard | A dishonest shopkeeper sells at cost price but gives only {g} g for 1 kg. Find his profit percentage. | g=800,900,950,960 | (1000-{g})/{g}*100 | % | Profit % = error / (true weight − error) × 100
hard | Two watches are sold for the same price. One gains {p}% and the other loses {p}%. Find the overall loss percentage. | p=10,20,30,15 | {p}*{p}/100 | % | Loss % = p² / 100
easy | A shirt marked ₹{m} is sold at a discount of {d}%. Find the selling price. | m=400,600,800,1200; d=10,15,20,25 | {m}*(100-{d})/100 | ₹ | SP = MP × (100 − discount %) / 100
hard | How many percent above the cost must a trader mark an item to gain {p}% after a discount of {d}%? | p=20,25,35; d=10,20,25 | (100+{p})/(100-{d})*100-100 | % | MP / CP = (100 + profit %) / (100 − discount %)
## simple interest | P=principal; R=rate per year; T=years; SI=simple interest
medium | At what simple rate per year does a sum double in {t} years? | t=5,8,10,20,25 | 100/{t} | % | R = 100 / T
medium | ₹{p} at {r}% simple interest earns ₹{i}. For how many years was it invested? | p=1000,2000,5000; r=4..10; t=2..6; i={p}*{r}*{t}/100 | {i}*100/({p}*{r}) | years | T = SI × 100 / (P × R)
medium | What sum earns ₹{i} as simple interest at {r}% in {t} years? | r=4,5,8,10; t=2..5; k=5..30; i={r}*{t}*{k} | {i}*100/({r}*{t}) | ₹ | P = SI × 100 / (R × T)
easy | Find the total amount to be paid back on ₹{p} after {t} years at {r}% simple interest. | p=2000,4000,6000; r=5..12; t=2..4 | {p}+{p}*{r}*{t}/100 | ₹ | Amount = P + P × R × T / 100
hard | A sum becomes ₹{a} in 2 years and ₹{b} in 5 years at simple interest. Find the sum. | y=50..150; p=8..20; a={p}*100+2*{y}; b={p}*100+5*{y} | {a}-2*({b}-{a})/3 | ₹ | Yearly interest = difference / 3; P = amount − 2 × yearly interest
hard | ₹{p} is lent, one half at {a}% and the other half at {b}% simple interest. Find the total interest in {t} years. | p=2000,4000,8000; a=4..7; b=8..12; t=2..4 | {p}/2*({a}+{b})*{t}/100 | ₹ | Total SI = SI on part 1 + SI on part 2
## compound interest | P=principal; R=rate per period; n=number of periods
easy | Find the amount on ₹{p} after 2 years at {r}% compound interest a year. | p=1000,2000,5000; r=5,10,20 | {p}*(1+{r}/100)**2 | ₹ | Amount = P(1 + R / 100)ⁿ
medium | Find the difference between compound and simple interest on ₹{p} for 2 years at {r}%. | p=1000,4000,5000,8000; r=5,10,15,20 | {p}*({r}/100)**2 | ₹ | CI − SI = P(R / 100)² for 2 years
medium | ₹{p} is invested for 1 year at {r}% a year, compounded every half year. Find the interest. | p=1000,2000,4000; r=8,10,20 | {p}*(1+{r}/200)**2-{p} | ₹ | Use half the rate and twice the periods
hard | A sum grows to ₹{a} in 2 years at {r}% compound interest. Find the sum. | r=10,20; k=10..40; a={k}*100*(1+{r}/100)**2 | {a}/(1+{r}/100)**2 | ₹ | P = Amount / (1 + R / 100)ⁿ
hard | A sum doubles in {t} years at compound interest. In how many years does it become {m} times? | t=3..8; e=2,3,4; m=2**{e} | {t}*log2({m}) | years | 2ⁿ times takes n × doubling time
medium | A machine worth ₹{p} loses {r}% of its value every year. Find its value after 2 years. | p=10000,20000,40000; r=5,10,20 | {p}*(1-{r}/100)**2 | ₹ | Value = P(1 − R / 100)ⁿ
## ratio | ratio=comparison of two amounts by division; part=one number in the ratio
easy | If a : b = {a} : {b} and b = {x}, find a. | a=2,3,5; b=4,7,8; k=3..12; x={b}*{k} | {x}*{a}/{b} |  | a = b × first part / second part
medium | If a : b = {a} : {b} and b : c = {c} : {d}, then a : c = 1 : x. Find x. | a=2,3; b=4,5; c=2,3,6; d=5,7,8 | {b}*{d}/({a}*{c}) |  | a / c = (a / b) × (b / c)
medium | Two numbers are in the ratio {a} : {b} and their difference is {d}. Find the smaller number. | a=2,3,4; b=5,7,9; k=4..15; d=({b}-{a})*{k} | {d}*{a}/({b}-{a}) |  | Smaller = difference × small part / difference of parts
medium | Find the fourth proportional to {a}, {b} and {c}. | a=2,4,5; b=6,8,10; c=5,7,9 | {b}*{c}/{a} |  | a : b = c : x, so x = bc / a
medium | Find the mean proportional between {a} and {b}. | a=4,9,16; b=25,36,49 | sqrt({a}*{b}) |  | Mean proportional = √(ab)
hard | What must be added to both numbers of the ratio {a} : {b} to make it {c} : {d}? | c=2,3; d=4,5; k=4..9; x=1..5; a={c}*{k}-{x}; b={d}*{k}-{x} | ({b}*{c}-{a}*{d})/({d}-{c}) |  | (a + x) / (b + x) = c / d
hard | A bag has ₹1, ₹2 and ₹5 coins in the ratio {a} : {b} : {c}. Their total value is ₹{t}. How many ₹5 coins are there? | a=2..5; b=2..5; c=1..4; k=3..12; t=({a}+2*{b}+5*{c})*{k} | {t}*{c}/({a}+2*{b}+5*{c}) | coins | Value of one set = a × 1 + b × 2 + c × 5
## mixture|alligation | mixture=things mixed together; fraction left=what stays after one replacement
easy | {a} litres of milk is mixed with {b} litres of water. What percent of the mixture is milk? | a=12,15,18,24; b=3,6,8 | {a}/({a}+{b})*100 | % | % = part / total × 100
medium | {a} kg of tea at ₹{x} per kg is mixed with {b} kg at ₹{y} per kg. Find the price of the mixture per kg. | a=2..6; b=3..8; x=100,120,150; y=180,200,250 | ({a}*{x}+{b}*{y})/({a}+{b}) | ₹ | Mean price = total cost / total weight
medium | How many litres of water must be added to {v} litres of a {p}% salt solution to make it {q}%? | v=20,30,40,60; q=10,15; p=20,30,45 | {v}*{p}/{q}-{v} | litres | Salt stays the same: V₁ × %₁ = V₂ × %₂
hard | From {v} litres of milk, {x} litres is taken out and replaced with water. This is done once more. How much milk is left? | v=40,50,80,100; x=4,5,8,10 | {v}*(1-{x}/{v})**2 | litres | Left = V(1 − x / V)²
hard | A {v} litre mixture has milk and water in the ratio {a} : 1. How much water must be added to make the ratio {b} : 1? | a=4,5; b=2,3; k=4..10; v=({a}+1)*{k}*6 | {v}*{a}/({a}+1)/{b}-{v}/({a}+1) | litres | New water = milk / new ratio
medium | In what ratio x : 1 must water be mixed with milk costing ₹{c} per litre to get a mixture worth ₹{m} per litre? | c=40,50,60; d=5,10,8; m={c}-{d} | ({c}-{m})/{m} |  | Water : Milk = (C − M) : M
## partnership | capital=money invested; share=part of the profit
easy | A and B invest ₹{a}000 and ₹{b}000 for the same time. The profit is ₹{t}. Find B’s share. | a=2..5; b=6..9; k=3..12; t=({a}+{b})*{k}*100 | {t}*{b}/({a}+{b}) | ₹ | Share = profit × own capital / total capital
medium | A, B and C invest in the ratio {a} : {b} : {c}. C’s share of the profit is ₹{s}. Find the total profit. | a=2..4; b=3..6; c=5..8; k=2..9; s={c}*{k}*100 | {s}*({a}+{b}+{c})/{c} | ₹ | Total = share × sum of parts / own part
hard | A starts a business with ₹{a}000. B joins after {m} months with ₹{b}000. After a year their profits are in the ratio x : 1. Find x. | a=4,6,9; b=3,6,8; m=3,4,6 | {a}*12/({b}*(12-{m})) |  | Ratio = capital × months
hard | A manages the business and gets {p}% of the profit as salary. The rest is shared equally by A and B. The profit is ₹{t}. How much does A get? | p=10,20,30; t=2000,5000,8000 | {t}*{p}/100+{t}*(100-{p})/200 | ₹ | A’s money = salary + half of the rest
medium | A invests ₹{a}000 for a year. For how many months must B invest ₹{b}000 to get an equal share? | a=3,4,5; k=2,3; b={a}*{k} | {a}*12/{b} | months | Capital × months must be equal
## average | average=sum ÷ count; count=how many values
medium | The average of {n} numbers is {a}. Each number is multiplied by {k}. Find the new average. | n=5..12; a=11..40; k=2..6 | {a}*{k} |  | New average = old average × k
medium | The average age of {n} students is {a}. With the teacher, the average becomes {b}. Find the teacher’s age. | n=20,24,30,39; a=12..15; b={a}+1 | ({n}+1)*{b}-{n}*{a} | years | Teacher = new sum − old sum
hard | The average of {n} numbers was found as {a}, but {w} was read in place of {r}. Find the right average. | n=10,20,25; a=30..50; w=25..35; r=45..75 | {a}+({r}-{w})/{n} |  | Right average = wrong average + (right − wrong) / n
medium | Find the average of the first {n} odd numbers. | n=8..40 | {n}**2/{n} |  | Sum of the first n odd numbers = n²
hard | A batsman’s average after {n} innings is {a}. How many runs must he score in the next innings to raise it to {b}? | n=9..19; a=30..45; b={a}+3 | {b}*({n}+1)-{a}*{n} | runs | Runs = new total − old total
medium | {a} boys average {x} marks and {b} girls average {y} marks. Find the class average. | a=10,15,20; b=10,20,30; x=50..65; y=66..80 | ({a}*{x}+{b}*{y})/({a}+{b}) | marks | Combined average = total marks / total students
easy | The average of five consecutive numbers is {a}. Find the largest. | a=12..70 | {a}+2 |  | The middle number is the average
## \\bages?\\b | present age=age today; ratio=comparison of ages
easy | A is {d} years older than B. Their ages add up to {s}. How old is A? | d=2..10; b=10..30; s=2*{b}+{d} | ({s}+{d})/2 | years | Older = (sum + difference) / 2
medium | The ages of A and B are in the ratio {a} : {b}. After {t} years they add up to {s}. How old is A now? | a=2,3; b=4,5; k=3..8; t=4..8; s=({a}+{b})*{k}+2*{t} | ({s}-2*{t})*{a}/({a}+{b}) | years | Sum now = later sum − 2t
hard | A mother is {m} years old and her daughter is {d}. In how many years will the mother be twice as old? | d=8..14; k=8..18; m=2*{d}+{k} | {m}-2*{d} | years | m + x = 2(d + x)
medium | {t} years ago Tina was {k} times as old as her brother, who was {b} then. How old is Tina now? | t=3..8; k=2..4; b=3..8 | {k}*{b}+{t} | years | Age now = age then + t
hard | The average age of a couple was {a} at their wedding, {y} years ago. With their child, the family’s average is now {c}. How old is the child? | a=24,27,30; y=9; k=3,6; c=(2*({a}+{y})+{k})/3 | 3*{c}-2*({a}+{y}) | years | Child = 3 × family average − parents’ ages
## time and work | rate=work done in one day; total work=taken as 1 job
medium | A and B together finish a job in {t} days. A alone takes {a} days. How long does B take alone? | t=6,8,10,12; k=2,3; a={t}*{k} | {a}*{t}/({a}-{t}) | days | 1/B = 1/T − 1/A
medium | A, B and C can do a job in {a}, {b} and {c} days. How long do they take together? | a=10,12; b=15,20; c=30,60 | 1/(1/{a}+1/{b}+1/{c}) | days | 1/T = 1/A + 1/B + 1/C
hard | A can do a job in {a} days and B in {b} days. They work together for {d} days and then A leaves. In how many more days does B finish? | a=20,24; b=30,40; d=4,6 | (1-{d}*(1/{a}+1/{b}))*{b} | days | Work left = 1 − days × (1/A + 1/B)
medium | A is {k} times as fast as B. Together they finish in {t} days. How many days does A need alone? | k=2,3,4; t=6,8,12 | {t}*({k}+1)/{k} | days | Total rate = (k + 1) × B’s rate
hard | A and B can do a job in {a} days, B and C in {b} days, and A and C in {c} days. How long do all three take together? | a=10,12; b=15,20; c=12,30 | 2/(1/{a}+1/{b}+1/{c}) | days | Add the three rates and halve
hard | {m} men or {w} women can do a job in {d} days. How long will {x} men and {y} women take? | m=6,8; w=12,16; d=10,20; x=3,4; y=6,8 | {d}/({x}/{m}+{y}/{w}) | days | Turn everyone into a share of one full team
medium | A and B earn ₹{t} for a job. A alone needs {a} days and B alone needs {b} days. Find A’s share. | a=6,8; b=12,24; k=3..12; t={k}*300 | {t}*{b}/({a}+{b}) | ₹ | Pay is shared in the ratio of daily work
easy | A does {p}% of a job in {d} days. How many days does the whole job take? | p=20,25,40,50; d=3..12 | {d}*100/{p} | days | Whole = days × 100 / %
hard | {m} workers eat a stock of food in {d} days. After {x} days, {y} workers leave. For how many more days does the food last? | m=40,60; d=20,30; x=5,10; y=10,20 | {m}*({d}-{x})/({m}-{y}) | days | Food left = workers × days left
## pipe|cistern | rate=part of the tank filled in one unit of time
medium | Two pipes fill a tank in {a} and {b} hours. A third empties it in {c} hours. All are open. How long does the tank take to fill? | a=6,8; b=10,12; c=20,24 | 1/(1/{a}+1/{b}-1/{c}) | hours | Net rate = 1/a + 1/b − 1/c
hard | A pipe fills a tank in {a} hours, but with a leak it takes {b} hours. How long would the leak take to empty a full tank? | a=4,6,8; k=1,2; b={a}+{k} | {a}*{b}/({b}-{a}) | hours | 1/leak = 1/a − 1/b
hard | Pipes A and B fill a tank in {a} and {b} minutes. Both are opened, and A is closed after {t} minutes. How many more minutes does B need? | a=20,24; b=30,40; t=4,6 | (1-{t}*(1/{a}+1/{b}))*{b} | minutes | Part left = 1 − t(1/a + 1/b)
medium | Pipe A is {k} times as fast as pipe B. Together they fill a tank in {t} minutes. How long does B take alone? | k=2,3,4; t=12,20,36 | {t}*({k}+1) | minutes | Total rate = (k + 1) × B’s rate
easy | A tap fills {p}% of a tank in {t} minutes. How long does it take to fill the whole tank? | p=20,25,40; t=6..15 | {t}*100/{p} | minutes | Whole = time × 100 / %
medium | A leak empties a full tank in {a} hours. A tap adds {r} litres an hour, and then the tank empties in {b} hours. Find the capacity. | a=6,8; b=12,24; r=20,30,40 | {r}*{a}*{b}/({b}-{a}) | litres | C/a − r = C/b
## train | speed in m/s=km/h × 5 / 18; length=in metres
medium | A train {l} m long passes a man standing on a platform in {t} s. Find its speed in km/h. | v=36,54,72,90; t=8..15; l={v}*5/18*{t} | {l}/{t}*18/5 | km/h | Speed = length / time × 18 / 5
hard | A {l} m train at {a} km/h passes a man running at {b} km/h in the same direction. How many seconds does it take? | l=100,150,200; a=60,66,78; b=6,12 | {l}/(({a}-{b})*5/18) | s | Same direction: subtract the speeds
hard | A train crosses a pole in {p} s and a {b} m platform in {q} s. Find the length of the train. | v=15,20,25; p=8..14; d=10,12,20; b={v}*{d}; q={p}+{d} | {b}*{p}/({q}-{p}) | m | Speed = platform / extra time
hard | Two trains leave stations {d} km apart at the same time and run towards each other at {a} and {b} km/h. After how many hours do they meet? | a=40,50,60; b=70,80,90; t=2..5; d=({a}+{b})*{t} | {d}/({a}+{b}) | hours | Time = distance / sum of speeds
hard | A train {x} m long at {a} km/h overtakes a train {y} m long at {b} km/h on a parallel track. How many seconds does it take? | x=120,180; y=100,160; a=72,90; b=36,54 | ({x}+{y})/(({a}-{b})*5/18) | s | Time = sum of lengths / difference of speeds
medium | A train travels {d} km at {v} km/h and stops for {m} minutes at each of {n} stations. Find the total time in hours. | v=60,80; k=3..6; d={v}*{k}; m=5,10,15; n=2..6 | {d}/{v}+{n}*{m}/60 | hours | Total = running time + stopping time
## boat | B=speed in still water; S=speed of the stream
easy | A boat goes {a} km/h downstream and {b} km/h upstream. Find its speed in still water. | b=6..12; k=1..4; a={b}+2*{k} | ({a}+{b})/2 | km/h | B = (down + up) / 2
medium | A man rows {d} km downstream in {x} hours and returns in {y} hours. Find the speed of the stream. | d=24,36,48; x=2,3; y=4,6 | ({d}/{x}-{d}/{y})/2 | km/h | S = (down speed − up speed) / 2
hard | A boat moves at {b} km/h in still water in a {s} km/h stream. It goes {d} km downstream and comes back. Find the total time. | b=10,12,15; s=2,3,5; d=30,45,60 | {d}/({b}+{s})+{d}/({b}-{s}) | hours | Total = d / (B + S) + d / (B − S)
hard | A boat takes {k} times as long to go upstream as to come back. The stream flows at {s} km/h. Find the boat’s speed in still water. | k=2,3; s=2..6 | {s}*({k}+1)/({k}-1) | km/h | B / S = (k + 1) / (k − 1)
medium | A swimmer’s speed in still water is {b} km/h. He covers {d} km upstream in {t} hours. Find the speed of the stream. | b=5..9; s=1,2,3; t=2..5; d=({b}-{s})*{t} | {b}-{d}/{t} | km/h | S = B − upstream speed
hard | A boat floats without rowing for {t} hours in a {s} km/h stream. How long does it take to row back at {b} km/h in still water? | t=2..5; s=2,3; b=8,9,12 | {s}*{t}/({b}-{s}) | hours | Distance drifted = S × t
## speed | km/h to m/s=multiply by 5 / 18; time=distance ÷ speed
easy | Change {v} km/h to metres per second. | v=18,45,63,81,99 | {v}*5/18 | m/s | m/s = km/h × 5 / 18
medium | Walking at {a}/{b} of his usual speed, a man is {m} minutes late. Find his usual time. | b=4,5,6; a={b}-1; m=10,12,15,20 | {m}*{a}/({b}-{a}) | minutes | New time / usual time = b / a
hard | A thief runs at {a} km/h. A police officer {d} m behind chases at {b} km/h. How many minutes does it take to catch the thief? | a=8,9,10; b=11,12,15; d=100,200,300 | {d}/1000/({b}-{a})*60 | minutes | Time = gap / difference of speeds
medium | A bus covers {x} km at {a} km/h and the next {y} km at {b} km/h. Find its average speed for the whole trip. | x=60,120; a=30,40,60; y=80,160; b=80,40 | ({x}+{y})/({x}/{a}+{y}/{b}) | km/h | Average speed = total distance / total time
hard | At {a} km/h a boy reaches school {m} minutes late. At {b} km/h he is {m} minutes early. How far is the school? | a=4,5; b=6,10; m=5,6,10 | {a}*{b}/({b}-{a})*2*{m}/60 | km | d / a − d / b = total time gap
medium | A wheel is {c} cm around. How many turns does it make in {k} km? | c=125,200,250; k=1..5 | {k}*100000/{c} | turns | Turns = distance / circumference
medium | Two cars leave a town in opposite directions at {a} and {b} km/h. How far apart are they after {t} hours? | a=40..55; b=60..75; t=2..5 | ({a}+{b})*{t} | km | Gap = sum of speeds × time
## number system | remainder=what is left after dividing; factor=a number that divides exactly
easy | Find the remainder when {a} is divided by {b}. | a=100..999; b=7,8,9,11,13 | {a}%{b} |  | Number = divisor × quotient + remainder
medium | How many numbers from 1 to {n} are divisible by both {a} and {b}? | n=200,300,500; a=2,3; b=5,7 | {n}//({a}*{b}) |  | Divide by the LCM and drop the fraction
medium | How many factors does {n} have, if {n} = 2^{x} × 3^{y}? | x=2..5; y=1..3; n=2**{x}*3**{y} | ({x}+1)*({y}+1) |  | Factors = (x + 1)(y + 1)
hard | How many zeros are at the end of {n}! ({n} factorial)? | n=25..99 | {n}//5+{n}//25 |  | Zeros = ⌊n/5⌋ + ⌊n/25⌋ + …
medium | The sum of three consecutive whole numbers is {s}. Find the largest. | k=10..60; s=3*{k} | {s}/3+1 |  | Middle number = sum / 3
hard | A number leaves remainder {r} when divided by {a}. What remainder does {k} times the number leave when divided by {a}? | a=7,9,11,13; r=3,4,5,6; k=2,3,4,5 | {k}*{r}%{a} |  | Multiply the remainder, then divide again
easy | Find the sum of the first {n} odd numbers. | n=8..40 | {n}*{n} |  | Sum = n²
## \\bhcf\\b|\\blcm\\b | HCF=largest number that divides all; LCM=smallest number that all divide
medium | Bells ring every {a}, {b} and {c} minutes. They ring together at noon. After how many minutes do they next ring together? | a=2; b=3,9; c=5,7 | {a}*{b}*{c} | minutes | Time = LCM of the gaps
easy | Find the HCF of {a} and {b}. | h=4..15; x=4,8; y=9,15; a={h}*{x}; b={h}*{y} | {h}*1 |  | Take the common factors with their lowest powers
medium | Find the length of the longest rod that measures {a} m and {b} m exactly. | h=3..12; a={h}*5; b={h}*8 | {h}*1 | m | Longest measure = HCF
hard | Find the smallest number above 100 that leaves remainder {r} when divided by {a}, {b} and {c}. | r=1,2,3; a=4,5; b=7,9; c=11 | {a}*{b}*{c}+{r} |  | Number = LCM + remainder
hard | Two numbers are in the ratio {a} : {b} and their LCM is {l}. Find the smaller number. | a=2,3,4; b=5,7; h=3..12; l={a}*{b}*{h} | {l}/{b} |  | LCM = a × b × HCF
medium | {a} red and {b} blue pens are packed so that every box holds the same number and only one colour, with as many pens as possible. How many boxes are needed? | h=6..15; a={h}*4; b={h}*7 | ({a}+{b})/{h} | boxes | Pens per box = HCF
## logarithm | log=the power to which the base is raised; base=the number that is raised
easy | Find log₂({x}) − log₂({y}). | a=6..10; b=2..5; x=2**{a}; y=2**{b} | log2({x}/{y}) |  | log m − log n = log(m / n)
medium | If log₁₀(x) = {a}, find x. | a=2..5 | 10**{a} |  | x = 10ᵃ
medium | Given log₁₀2 = 0.301, find log₁₀({x}). | k=3..8; x=2**{k} | {k}*0.301 |  | log(2ᵏ) = k log 2
hard | Given log₁₀2 = 0.301, how many digits does 2^{n} have? | n=20..90 | {n}*0.301//1+1 | digits | Digits = whole part of log + 1
hard | Find the value of log base {a} of {b} × log base {b} of {c}, where {c} = {a}^{k}. | a=2,3,5; b=7,11; k=2..5; c={a}**{k} | {k}*1 |  | logₐb × log_b c = logₐc
medium | If log₃(x − {a}) = {k}, find x. | a=1..9; k=2..4 | 3**{k}+{a} |  | x − a = 3ᵏ
## mensuration | r=radius; l, b, h=length, breadth and height
easy | Find the area of a triangle with base {b} cm and height {h} cm. | b=6..20; h=5..18 | {b}*{h}/2 | cm² | Area = base × height / 2
medium | Find the area of a circle of radius {r} cm. Use π = 22/7. | r=7,14,21,28 | 22/7*{r}**2 | cm² | Area = πr²
medium | How many cubes of side {a} cm can be cut from a cube of side {b} cm? | a=2,3,4; k=3..6; b={a}*{k} | ({b}/{a})**3 | cubes | Number = big volume / small volume
hard | A path {w} m wide runs around the outside of a {l} m by {b} m garden. Find the area of the path. | w=1..3; l=20..40; b=10..18 | ({l}+2*{w})*({b}+2*{w})-{l}*{b} | m² | Path = outer area − inner area
medium | The diagonal of a rectangle is {d} cm and one side is {a} cm. Find its area. | k=1..4; d=13*{k}; a=5*{k} | {a}*sqrt({d}**2-{a}**2) | cm² | Other side = √(d² − a²)
hard | The radius of a sphere is increased by {p}%. By what percent does its surface area increase? | p=10,20,50,100 | ((1+{p}/100)**2-1)*100 | % | Area grows with the square of the radius
hard | A cone and a cylinder have the same base and height. The cylinder’s volume is {v} cm³. Find the cone’s volume. | k=30..200; v=3*{k} | {v}/3 | cm³ | Cone = cylinder / 3
medium | Find the total surface area of a box {l} cm × {b} cm × {h} cm. | l=8..15; b=5..7; h=2..4 | 2*({l}*{b}+{b}*{h}+{l}*{h}) | cm² | Area = 2(lb + bh + lh)
## height and distance | θ=angle of elevation or depression; tan θ=height ÷ distance
easy | A {h} m pole casts a {h} m shadow. Find the angle of elevation of the sun. | h=5..30 | atan({h}/{h})*180/pi | degrees | tan θ = height / shadow
medium | A ladder leans on a wall at 60° to the ground. Its foot is {d} m from the wall. Find the length of the ladder. | d=2..12 | {d}/0.5 | m | cos 60° = distance / length = 1/2
medium | From the top of a {h} m tower, the angle of depression of a car is 30°. How far is the car from the tower, to 2 decimals? | h=20,30,45,60 | {h}*sqrt(3) | m | tan 30° = height / distance
hard | The angle of elevation of a tower changes from 30° to 60° after walking {d} m towards it. Find its height, to 2 decimals. | d=20,40,60,100 | {d}*sqrt(3)/2 | m | h = d × √3 / 2 for 30° and 60°
medium | Two poles {a} m and {b} m tall stand {d} m apart. Find the distance between their tops. | a=8..12; k=1..3; b={a}+5*{k}; d=12*{k} | sqrt({d}**2+({b}-{a})**2) | m | Distance = √(gap² + height difference²)
hard | A tree breaks {a} m above the ground and its top touches the ground {b} m from the foot. Find the full height of the tree. | k=1..4; a=3*{k}; b=4*{k} | {a}+sqrt({a}**2+{b}**2) | m | Broken part is the hypotenuse
## coordinate geometry | (x, y)=a point; m=slope
easy | Find the slope of the line through ({a}, {b}) and ({c}, {d}). | a=1..3; c=5,7,9; b=1..5; d=8..20 | ({d}-{b})/({c}-{a}) |  | m = (y₂ − y₁) / (x₂ − x₁)
easy | Find the x-coordinate of the midpoint of ({a}, {b}) and ({c}, {d}). | a=1..9; c=11..25; b=2..9; d=2..9 | ({a}+{c})/2 |  | Midpoint x = (x₁ + x₂) / 2
medium | Find the area of the triangle with corners (0, 0), ({a}, 0) and ({b}, {c}). | a=4..12; b=1..9; c=3..10 | {a}*{c}/2 | square units | Area = base × height / 2
medium | Find the slope of a line at right angles to y = {m}x + {c}. | m=2,4,5; c=1..9 | -1/{m} |  | m₁ × m₂ = −1
medium | Where does the line {a}x + {b}y = {c} cut the x-axis? Give x. | a=2..5; b=3..7; k=2..9; c={a}*{k} | {c}/{a} |  | Put y = 0
hard | Find the distance from the origin to the line 3x + 4y = {c}. | k=2..12; c=5*{k} | {c}/sqrt(3**2+4**2) |  | Distance = |c| / √(a² + b²)
hard | A point divides the line from ({a}, 0) to ({b}, 0) in the ratio {m} : {n}. Find its x-coordinate. | a=1..5; b=12..30; m=1,2; n=3,5 | ({m}*{b}+{n}*{a})/({m}+{n}) |  | x = (m x₂ + n x₁) / (m + n)
## arithmetic progression | a=first term; d=common difference; n=number of terms
medium | How many terms are in {a}, {b}, …, {l}? | a=2..9; d=3..7; n=12..30; b={a}+{d}; l={a}+({n}-1)*{d} | ({l}-{a})/({b}-{a})+1 | terms | n = (last − first) / d + 1
medium | Term 3 of an arithmetic progression is {x} and term 7 is {y}. Find the common difference. | a=1..9; d=2..8; x={a}+2*{d}; y={a}+6*{d} | ({y}-{x})/4 |  | d = difference / number of steps
hard | Find the sum of all multiples of {m} between 1 and {l}. | m=3,4,6,7; n=10..25; l={m}*{n} | {n}*({m}+{l})/2 |  | Sum = n(first + last) / 2
medium | The middle one of {n} terms of an arithmetic progression is {m}. Find the sum of the terms. | n=5,7,9,11; m=10..40 | {n}*{m} |  | Sum = n × middle term
hard | The sum of n terms is {p}n² + {q}n. Find term number {k}. | p=2..5; q=1..6; k=5..12 | {p}*{k}**2+{q}*{k}-({p}*({k}-1)**2+{q}*({k}-1)) |  | aₖ = Sₖ − Sₖ₋₁
easy | A hall has {a} seats in row 1, and each row has {d} more than the row before. How many seats are in row {n}? | a=12..20; d=2..4; n=8..20 | {a}+({n}-1)*{d} | seats | aₙ = a + (n − 1)d
## geometric progression | a=first term; r=common ratio; n=number of terms
medium | Find the sum to infinity of {a}, {b}, {c}, … | k=2..9; a={k}*4; b={k}*2; c={k} | {a}/(1-0.5) |  | S = a / (1 − r), here r = 1/2
medium | Term 2 of a geometric progression is {x} and term 5 is {y}. Find the common ratio. | a=2..5; r=2,3; x={a}*{r}; y={a}*{r}**4 | ({y}/{x})**(1/3) |  | r³ = term 5 / term 2
easy | Find the geometric mean of {a} and {b}. | x=2..5; y=6..9; a={x}**2; b={y}**2 | sqrt({a}*{b}) |  | GM = √(ab)
hard | A ball falls from {h} m and always bounces to half its height. Find the total distance it travels. | h=8,10,16,20 | {h}+2*({h}/2)/(1-0.5) | m | Total = h + 2 × (sum of all bounces)
medium | Bacteria double every hour. There are {a} at the start. How many are there after {n} hours? | a=5..30; n=4..9 | {a}*2**{n} | bacteria | Number = a × 2ⁿ
hard | Three numbers in geometric progression have a product of {p}. Find the middle one. | m=4..12; p={m}**3 | {p}**(1/3) |  | (a / r) × a × (a r) = a³
## permutation|combination | nPr=arrangements, order matters; nCr=selections, order does not matter
easy | {n} people shake hands once with each other. How many handshakes are there? | n=6..20 | comb({n},2) | handshakes | Handshakes = C(n, 2)
medium | In how many ways can {n} people sit around a round table? | n=4..8 | factorial({n}-1) | ways | Circular arrangements = (n − 1)!
medium | How many {k}-digit numbers can be made from the digits 1 to {n} without repeating a digit? | n=5..8; k=3,4 | perm({n},{k}) |  | P(n, k) = n! / (n − k)!
hard | {n} people stand in a row. In how many ways can two friends always stand together? | n=5..7 | 2*factorial({n}-1) | ways | Treat the two friends as one person, then swap them
medium | How many triangles can be drawn using {n} points, no three of them in a line? | n=6..12 | comb({n},3) | triangles | Triangles = C(n, 3)
hard | A committee of {k} is chosen from {m} men and {w} women. In how many ways can it have at least one woman? | m=5,6,7; w=3,4; k=3,4 | comb({m}+{w},{k})-comb({m},{k}) | ways | At least one = all − none
hard | How many diagonals does a polygon with {n} sides have? | n=6..15 | {n}*({n}-3)/2 | diagonals | Diagonals = n(n − 3) / 2
## probability | favourable=results you want; total=all equally likely results
easy | A fair coin is tossed {n} times. Find the probability of getting heads every time, to 4 decimals. | n=2,3,4 | 1/2**{n} |  | P = (1/2)ⁿ
medium | A fair coin is tossed {n} times. Find the probability of at least one head, to 4 decimals. | n=2,3,4 | 1-1/2**{n} |  | P(at least one) = 1 − P(none)
easy | One card is drawn from a pack of 52. Find the probability that it is a {c} of any suit, to 4 decimals. | c=2,5,7,9 | 4/52 |  | P = 4 cards / 52
medium | One card is drawn from a pack of 52. Find the probability that it is a king or a heart, to 4 decimals. | n=1 | 16/52 |  | P(A or B) = P(A) + P(B) − P(both)
medium | Two balls are drawn together from {a} red and {b} blue balls. Find the probability that both are red, to 4 decimals. | a=4,5,6; b=3,4,5 | comb({a},2)/comb({a}+{b},2) |  | P = C(red, 2) / C(all, 2)
hard | A solves a problem with probability 1/{a} and B with probability 1/{b}. Both try. Find the probability that it is solved, to 4 decimals. | a=2,3; b=4,5 | 1-(1-1/{a})*(1-1/{b}) |  | P(solved) = 1 − P(both fail)
hard | {p}% of items come from machine A and the rest from B. A makes {x}% bad items and B makes {y}%. An item is bad. Find the probability that A made it, to 4 decimals. | p=40,60,70; x=2,3; y=4,5 | {p}*{x}/({p}*{x}+(100-{p})*{y}) |  | Bayes: P(A given bad) = P(A) × P(bad from A) / P(bad)
medium | A number is picked from 1 to {n}. Find the probability that it is a multiple of {m}, to 4 decimals. | n=20,30,50; m=3,4,7 | ({n}//{m})/{n} |  | P = how many multiples / n
hard | A game pays ₹{w} if a die shows 6 and costs ₹{l} otherwise. Find the average gain per game. | w=30,60,90; l=3,6 | {w}/6-{l}*5/6 | ₹ | Expected value = sum of value × probability
## number series|pattern completion | term=one number in the series; gap=difference between neighbours
easy | Find the missing number: {a}, {b}, ?, {d}, {e} | a=3..20; k=4..12; b={a}+{k}; d={a}+3*{k}; e={a}+4*{k} | {b}+{k} |  | Equal gaps
medium | Find the next number: {a}, {b}, {c}, {d}, ? Each is the sum of the two before it. | a=1..6; b=4..9; c={a}+{b}; d={b}+{c} | {c}+{d} |  | Term = sum of the previous two
hard | Find the next number: {a}, {b}, {c}, {d}, ? | a=2..5; b=2*{a}+1; c=2*{b}+1; d=2*{c}+1 | 2*{d}+1 |  | Each term = 2 × previous + 1
medium | Find the next number: {a}, {b}, {c}, {d}, {e}, ? Two series take turns. | a=2..9; k=2..5; b=30..40; c={a}+{k}; d={b}-3; e={a}+2*{k} | {d}-3 |  | Look at every second number
hard | Find the next number: {a}, {b}, {c}, {d}, ? | n=1..5; a={n}**3; b=({n}+1)**3; c=({n}+2)**3; d=({n}+3)**3 | ({n}+4)**3 |  | Terms are cubes: n³
## clock | H=hour hand; M=minute hand
medium | How many times do the two hands of a clock meet in {d} days? | d=2..7 | 22*{d} | times | The hands meet 11 times in 12 hours
medium | Through what angle does the hour hand turn in {m} minutes? | m=20..90 | {m}/2 | degrees | Hour hand: 0.5° a minute
easy | Through what angle does the minute hand turn in {m} minutes? | m=5..50 | {m}*6 | degrees | Minute hand: 6° a minute
hard | At how many minutes past {h} o’clock do the hands meet, to 2 decimals? | h=2..9 | {h}*60/11 | minutes | M = 60H / 11
hard | A clock loses {l} minutes every hour. It is right at noon. How many minutes behind is it at {h} p.m.? | l=2..5; h=3..10 | {l}*{h} | minutes | Total loss = loss per hour × hours
## direction sense | a, b=walks at right angles; distance=straight line to the start
medium | Meera walks {a} km north, {b} km east and then {c} km south. How far is she from the start? | k=1..3; b=3*{k}; d=4*{k}; c=2..6; a={c}+{d} | sqrt({b}**2+({a}-{c})**2) | km | Opposite walks cancel out
easy | Arun faces north. He turns {n} times to the right, by 90° each time. How many degrees clockwise from north does he face now? | n=5,6,7,9,10,11 | {n}*90%360 | degrees | Remove full turns of 360°
medium | From the same point, A walks {a} km east and B walks {b} km west. How far apart are they? | a=3..12; b=4..15 | {a}+{b} | km | Opposite directions add up
hard | Sita walks {a} m, turns left and walks {b} m, turns left and walks {a} m. How far is she from the start? | a=20..60; b=15..45 | {b}*1 | m | The two equal walks cancel out
## paper folding | layers=2 for each fold
easy | A sheet is folded in half {n} times. How many layers of paper are there? | n=2..6 | 2**{n} | layers | Layers = 2ⁿ
medium | A strip is folded in half {n} times and opened. How many crease lines are there? | n=2..6 | 2**{n}-1 | creases | Creases = 2ⁿ − 1
hard | A {a} cm by {b} cm sheet is folded in half {n} times. Find the area you see now. | a=16,32; b=24,48; n=2..4 | {a}*{b}/2**{n} | cm² | Area = total / 2ⁿ
medium | A sheet {t} mm thick is folded in half {n} times. How thick is it now? | t=0.1,0.2; n=3..7 | {t}*2**{n} | mm | Thickness doubles with each fold
## cubes | n=small cubes along one edge
easy | How many cubes of side 1 cm fit in a cube of side {n} cm? | n=3..9 | {n}**3 | cubes | Number = n³
medium | Two standard dice show {a} and {b} on top. Find the sum of the bottom faces. | a=1..6; b=1..6 | 14-{a}-{b} |  | Opposite faces add up to 7
hard | {n} standard dice are stacked in a tower on a table. The top face shows {t}. Find the sum of all hidden top and bottom faces. | n=2..5; t=1..6 | 7*{n}-{t} |  | Each die has 7 on its top and bottom together
hard | A {n} × {n} × {n} cube of small cubes loses its whole outer layer. How many small cubes are left? | n=4..9 | ({n}-2)**3 | cubes | Left = (n − 2)³
## bar chart|line graph|data table | total=all values added; change=new value − old value
medium | A shop sold {a}, {b} and {c} phones in three months. What percent of the total was sold in the second month? | a=20..50; b=30..80; c=20..60 | {b}/({a}+{b}+{c})*100 | % | % = part / total × 100
easy | A factory made {a} toys in May and {b} in June. How many more did it make in June? | a=200..400; b=450..800 | {b}-{a} | toys | Difference = larger − smaller
hard | Sales were {a} in 2022 and rose by {p}% in 2023 and by {q}% in 2024. Find the sales in 2024. | a=200,400,500; p=10,20; q=5,25,50 | {a}*(1+{p}/100)*(1+{q}/100) | units | Multiply by each growth factor
medium | Imports are ₹{i} crore and exports are ₹{e} crore. Find exports as a percent of imports. | i=200,250,400,500; e=120..380 | {e}/{i}*100 | % | % = exports / imports × 100
medium | The bars for A and B are {a} cm and {b} cm long. The scale is 1 cm = {s} students. How many more students does B have? | a=2..5; b=6..10; s=20,50,100 | ({b}-{a})*{s} | students | Value = length × scale
## pie chart | angle=part of 360°; total=the whole amount
easy | A slice has an angle of {a}°. What percent of the whole is it? | a=36,54,72,90,108,126 | {a}/360*100 | % | % = angle / 360 × 100
medium | Slices A and B are {a}° and {b}°. The total is ₹{t}. How much more is spent on B? | a=30,45,60; b=90,120,150; t=3600,7200 | ({b}-{a})/360*{t} | ₹ | Difference = angle gap / 360 × total
hard | A {a}° slice stands for ₹{x}. Find the total amount. | a=40,60,72; x=400..1200 | {x}*360/{a} | ₹ | Total = amount × 360 / angle
medium | Three slices take {a}%, {b}% and {c}%. Find the angle of the only slice left. | a=20,25; b=15,30; c=10,20 | (100-{a}-{b}-{c})*3.6 | degrees | Angle = % × 3.6
## ohm | V=voltage; I=current; R=resistance; P=power
easy | A current of {i} A flows through {r} Ω. Find the voltage. | i=2..9; r=3..20 | {i}*{r} | V | V = I × R
medium | Resistors of {a} Ω, {b} Ω and {c} Ω are in series across {v} V. Find the current. | a=2..6; b=3..8; c=1..5; k=2..5; v=({a}+{b}+{c})*{k} | {v}/({a}+{b}+{c}) | A | I = V / (R₁ + R₂ + R₃)
medium | Find the power used by a {r} Ω resistor carrying {i} A. | r=5..20; i=2..6 | {i}**2*{r} | W | P = I²R
medium | A {p} W bulb works at {v} V. Find its resistance. | p=40,60,100; v=120,220,240 | {v}**2/{p} | Ω | R = V² / P
hard | A wire of {r} Ω is stretched to {k} times its length. Find its new resistance. | r=2..12; k=2,3 | {r}*{k}**2 | Ω | Volume stays the same, so R grows with length²
hard | Resistors of {a} Ω and {b} Ω are in series across {v} V. Find the voltage across the {b} Ω one. | a=2,4,6; b=8,12,18; v=12,24,48 | {v}*{b}/({a}+{b}) | V | Voltage divides in the ratio of resistances
## kirchhoff | node=a point where wires meet; loop=a closed path
medium | A loop has a {v} V battery and two resistors. One drops {a} V. Find the drop across the other. | v=12,18,24; a=3..10 | {v}-{a} | V | Sum of drops = battery voltage
medium | Batteries of {a} V and {b} V oppose each other in a loop of {r} Ω in total. Find the current. | a=12,18,24; b=3,6; r=2,3,6 | ({a}-{b})/{r} | A | I = net voltage / total resistance
hard | {i} A enters a node and splits between {a} Ω and {b} Ω in parallel. Find the current in the {a} Ω branch. | i=6,9,12; a=2,3; b=4,6 | {i}*{b}/({a}+{b}) | A | I₁ = I × R₂ / (R₁ + R₂)
easy | Three wires carry {a} A, {b} A and {c} A away from a node. One wire feeds it. Find its current. | a=1..5; b=2..6; c=1..4 | {a}+{b}+{c} | A | Current in = current out
## transformer | V=voltage; I=current; N=turns
medium | An ideal transformer steps {a} V down to {b} V. The secondary current is {i} A. Find the primary current. | a=220,240; b=11,12,24; i=5,10,20 | {b}*{i}/{a} | A | Vp × Ip = Vs × Is
medium | A transformer takes in {p} W and gives out {q} W. Find its efficiency. | p=500,800,1000; q=400,450,480 | {q}/{p}*100 | % | Efficiency = output / input × 100
easy | A transformer has {a} primary and {b} secondary turns. Find the turns ratio Np / Ns. | b=50,100; k=2..12; a={b}*{k} | {a}/{b} |  | Turns ratio = Np / Ns
hard | A transformer with {n}% efficiency delivers {p} W. Find the power lost. | n=80,90,95; p=360,720,900 | {p}*100/{n}-{p} | W | Loss = input − output
## operational amplifier|op-?amp | Rf=feedback resistor; Rin=input resistor
easy | A non-inverting op-amp has Rf = {f} kΩ and Rin = {r} kΩ. Find the gain. | r=1,2,5; k=2..9; f={r}*{k} | 1+{f}/{r} |  | Gain = 1 + Rf / Rin
medium | A summing amplifier with equal resistors has inputs of {a} V and {b} V. Find the output. | a=1..4; b=2..5 | -({a}+{b}) | V | Vout = −(V₁ + V₂)
medium | A voltage follower has an input of {v} V. Find its output. | v=2..11 | {v}*1 | V | Gain of a follower = 1
hard | An op-amp has a gain of {a} and a bandwidth of {b} kHz. Find its gain–bandwidth product in kHz. | a=10,20,50; b=20,50,100 | {a}*{b} | kHz | GBP = gain × bandwidth
## binary search tree|binary tree|heap data | n=nodes; h=levels
medium | Find the smallest number of levels in a binary tree with {n} nodes. | h=3..9; n=2**{h}-1 | log2({n}+1) | levels | h = log₂(n + 1) for a full tree
medium | A full binary tree has {l} leaves. How many nodes have children? | l=8,16,20,32 | {l}-1 | nodes | Inner nodes = leaves − 1
easy | How many edges does a tree with {n} nodes have? | n=8..60 | {n}-1 | edges | Edges = nodes − 1
hard | How many different binary search trees can store {n} different keys? | n=3..6 | comb(2*{n},{n})/({n}+1) | trees | Catalan number = C(2n, n) / (n + 1)
medium | A heap is stored in an array from index 0. Find the index of the left child of the node at index {i}. | i=2..20 | 2*{i}+1 |  | Left child = 2i + 1
easy | How many nodes can level {l} of a binary tree hold, if the root is level 0? | l=2..8 | 2**{l} | nodes | Nodes at level l = 2ˡ
## binary search|time complexity | n=number of items; log₂n=how often n can be halved
easy | A linear search checks a list of {n} items for a value that is not there. How many comparisons does it make? | n=50..900 | {n}*1 |  | Worst case of linear search = n
medium | A binary search range goes from index {l} to {h}. Find the middle index, rounded down. | l=0..20; h=25..80 | ({l}+{h})//2 |  | mid = ⌊(low + high) / 2⌋
medium | An O(n²) program takes {t} s for {n} items. About how long does it take for {k} times as many? | t=2..6; n=100,500; k=2,3,4 | {t}*{k}**2 | s | Time grows with k²
hard | A list grows from {a} to {b} items. How many extra steps does binary search need in the worst case? | x=5..8; e=2..5; a=2**{x}; b=2**({x}+{e}) | log2({b}/{a}) | steps | Extra steps = log₂(b / a)
medium | Two nested loops each run {n} times. How many times does the inner line run? | n=10..60 | {n}*{n} | times | Total = n × n
hard | A loop starts at i = 1 and doubles i while i < {m}. How many times does it run? | e=4..11; m=2**{e} | log2({m}) | times | Runs = log₂(limit)
## graph data|graph theory | V=vertices; E=edges
easy | The degrees of all vertices of an undirected graph add up to {s}. How many edges does it have? | k=6..30; s=2*{k} | {s}/2 | edges | Sum of degrees = 2E
medium | How many edges does a spanning tree of a connected graph with {n} vertices have? | n=6..40 | {n}-1 | edges | Edges = V − 1
medium | How many cells does the adjacency matrix of a graph with {n} vertices have? | n=5..25 | {n}**2 | cells | Cells = V²
hard | A connected planar graph has {v} vertices and {e} edges. How many faces does it have? | v=6..10; x=2..6; e={v}+{x} | {e}-{v}+2 | faces | Euler: V − E + F = 2
## ^arrays?$ | base=address of the first item; size=bytes for one item
medium | A 2D array with {c} columns is stored row by row. How many items come before the one at row {r}, column {k} (counting from 0)? | c=5..10; r=2..6; k=1..4 | {r}*{c}+{k} | items | Items before = row × columns + column
easy | An array has indexes {a} to {b}. How many items does it hold? | a=0..5; b=20..60 | {b}-{a}+1 | items | Count = last − first + 1
medium | An item is inserted at index {i} of an array of {n} items. How many items must move? | i=2..9; n=15..40 | {n}-{i} | items | Moves = n − i
hard | How many continuous subarrays does an array of {n} items have? | n=5..20 | {n}*({n}+1)/2 | subarrays | Subarrays = n(n + 1) / 2
## subnet|ip address | /p=number of network bits; host bits=32 − p
easy | How many bits are left for hosts in a /{p} IPv4 network? | p=18..29 | 32-{p} | bits | Host bits = 32 − p
medium | A /24 network is split into /{p} subnets. How many subnets are there? | p=25..29 | 2**({p}-24) | subnets | Subnets = 2^(new prefix − old prefix)
medium | Find the last number of the subnet mask of a /{p} network. | p=25..30 | 256-2**(32-{p}) |  | Last octet = 256 − 2^(host bits)
hard | An address ends in .{h} in a /{p} network. What number does its network address end in? | h=70..250; p=26,27,28 | {h}//2**(32-{p})*2**(32-{p}) |  | Round down to a multiple of the block size
## paging|virtual memory | page=fixed-size block of memory; offset=place inside a page
medium | The page size is {k} KB. How many bits does the page offset need? | e=0..4; k=2**{e} | log2({k}*1024) | bits | Offset bits = log₂(page size in bytes)
medium | Logical address {a} is used with a page size of {s} bytes. Find the page number. | s=100,256,512; a=1000..5000 | {a}//{s} |  | Page = ⌊address / page size⌋
hard | A TLB takes {t} ns and memory takes {m} ns. The hit ratio is {h}%. Find the effective access time. | t=5,10,20; m=100,120; h=80,90 | {h}/100*({t}+{m})+(1-{h}/100)*({t}+2*{m}) | ns | EAT = hit × (t + m) + miss × (t + 2m)
easy | A program makes {n} memory requests and {f} are page faults. Find the fault rate. | n=50,80,200; f=4..20 | {f}/{n}*100 | % | Fault rate = faults / requests × 100
medium | A process of {p} bytes uses pages of {s} bytes. How many bytes of its last page are wasted? | s=1000,2000; k=3..9; u=100..900; p={s}*{k}+{u} | {s}-{u} | bytes | Waste = page size − bytes used in the last page
## process scheduling|cpu scheduling | burst=CPU time needed; turnaround=finish − arrival; waiting=turnaround − burst
easy | A process arrives at {a} ms and finishes at {f} ms. Find its turnaround time. | a=0..9; f=20..50 | {f}-{a} | ms | Turnaround = finish − arrival
medium | A process has a turnaround time of {t} ms and a burst time of {b} ms. Find its waiting time. | t=20..50; b=4..15 | {t}-{b} | ms | Waiting = turnaround − burst
hard | Jobs of {a}, {b} and {c} ms arrive together. Find the average waiting time with Shortest Job First, to 2 decimals. | a=8,9; b=2,3; c=5,6 | (0+{b}+{b}+{c})/3 | ms | Run the shortest job first
medium | The CPU was busy for {b} ms out of {t} ms. Find the CPU use. | t=100,200,400; b=60..95 | {b}/{t}*100 | % | CPU use = busy time / total time × 100
hard | {n} processes share the CPU by Round Robin with a time slice of {q} ms. What is the longest a process waits for its next turn? | n=4..10; q=5,10,20 | ({n}-1)*{q} | ms | Longest wait = (n − 1) × slice
"""


def read_templates():
    """[(topic words, [one maker function for each line])]"""
    table = []
    for line in filter(None, TEMPLATES.splitlines()):
        parts = [part.strip() for part in line.removeprefix("## ").split(" | ")]
        if line.startswith("## "):
            symbols = parts[1]
            table.append((parts[0], []))
        else:
            table[-1][1].append(partial(fill, symbols, *parts))
    return table


def fill(symbols, level, question, numbers, calculation, unit, formula, rng=random):
    """Choose the numbers for one template and work out the answer."""
    values = {}
    for rule in numbers.split("; "):
        name, rule = rule.split("=", 1)
        if ".." in rule:
            low, high = rule.split("..")
            values[name] = rng.randint(int(low), int(high))
        elif "{" in rule:
            value = round(safe_calculate(rule.format(**values)), 4)
            values[name] = int(value) if value == int(value) else value
        else:
            values[name] = rng.choice(rule.split(","))
    calculation = calculation.format(**values)
    value = safe_calculate(calculation)
    value = round(value, 2 if abs(value) >= 1 else 4)            # small numbers need more decimals
    working = calculation
    for old, new in (("**", "^"), ("//", " ÷ (drop the fraction) "), ("%", " mod "), ("*", " × "), ("/", " / "), ("+", " + "), ("-", " − "), (",", ", ")):
        working = working.replace(old, new)
    answer = f"Answer = {value:g} {unit}" if abs(value) < 1e6 else f"Answer = {value:.0f} {unit}"
    return {"question": question.format(**values), "difficulty": level, "formula": formula,
            "symbols": [dict(zip(("symbol", "meaning"), s.split("=", 1))) for s in symbols.split("; ")],
            "steps": ([] if calculation.endswith("*1") else [working]) + [answer.strip()],
            "expression": calculation, "final_value": value, "unit": unit}
