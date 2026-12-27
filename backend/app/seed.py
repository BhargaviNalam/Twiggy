import random,json
from .db import db
CUISINES=["Andhra","South Indian","North Indian","Chinese","Italian","Cafe","Biryani","Healthy"]
DISHES=[
("Paneer Tikka","Chargrilled paneer and peppers",220,["vegetarian"],["dairy"],2),
("Veg Hakka Noodles","Wok-tossed noodles and vegetables",180,["vegetarian"],["soy","gluten"],2),
("Chicken Biryani","Basmati rice with chicken",260,["non-veg"],["dairy"],3),
("Mushroom Pepper Fry","Mushrooms, pepper and curry leaves",190,["vegan","vegetarian"],[],3),
("Dal Tadka","Yellow lentils with tempering",150,["vegan","vegetarian","jain"],[],1),
("Margherita Pizza","Tomato, mozzarella and basil",240,["vegetarian"],["dairy","gluten"],1),
("Gongura Chicken","Andhra-style chicken",280,["non-veg"],[],4),
("Idli Sambar","Steamed idlis with sambar",90,["vegan","vegetarian"],[],1),
("Egg Fried Rice","Rice with egg and vegetables",190,["non-veg"],["egg","soy"],2),
("Fruit Bowl","Seasonal fresh fruit",130,["vegan","vegetarian","jain"],[],0)]
AREAS=["Madhapur","Kondapur","Gachibowli","Kukatpally","Ameerpet","Begumpet","Jubilee Hills","Hitech City"]
def seed():
    with db() as c:
        if c.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0]: return
        rng=random.Random(20261226)
        for i in range(120):
            area=AREAS[i%len(AREAS)]; cuisine=CUISINES[i%len(CUISINES)]; rid=f"r{i+1:03d}"
            name=f"{['Spice','Urban','The','Little','Royal','Green'][i%6]} {cuisine} {['Kitchen','Bowl','Cafe','Express'][i%4]}"
            c.execute("INSERT INTO restaurants VALUES(?,?,?,?,?,?,?,?,?,?)",(rid,name,cuisine,"Hyderabad",f"{i+1}, {area}, Hyderabad",round(3.5+rng.random()*1.4,1),1+i%3,0 if i%13==0 else 1,15+i%20,f"Fresh {cuisine} favourites. Check ingredients before ordering."))
            for j in range(25):
                x=DISHES[(i*7+j)%len(DISHES)]
                c.execute("INSERT INTO dishes VALUES(?,?,?,?,?,?,?,?,?)",(f"d{i+1:03d}_{j+1:02d}",rid,x[0],x[1],x[2]+(j%4)*10,json.dumps(x[3]),json.dumps(x[4]),x[5],1))
