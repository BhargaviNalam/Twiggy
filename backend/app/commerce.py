import json,time,secrets,uuid,hashlib
from fastapi import HTTPException
from .db import db

def profile(uid):
    with db() as c: r=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
    if not r: raise HTTPException(404,"Profile not found")
    x=dict(r); x["diet"]=json.loads(x["diet"]); x["allergens"]=json.loads(x["allergens"]); x.pop("password_hash",None); return x
def check_dish(d,u):
    diet=set(json.loads(d["diet"])); allergens=set(json.loads(d["allergens"]))
    if u["diet"] and not diet.intersection(u["diet"]): raise HTTPException(409,"This dish does not match your saved diet preference.")
    bad=allergens.intersection(u["allergens"])
    if bad: raise HTTPException(409,"Allergen warning: "+", ".join(sorted(bad)))
def search(q="",cuisine="",rating=0):
    sql="SELECT * FROM restaurants WHERE city='Hyderabad'"; args=[]
    if q: sql+=" AND (name LIKE ? OR cuisine LIKE ?)"; args += [f"%{q}%",f"%{q}%"]
    if cuisine: sql+=" AND cuisine LIKE ?"; args.append(f"%{cuisine}%")
    if rating: sql+=" AND rating>=?"; args.append(rating)
    sql+=" ORDER BY rating DESC LIMIT 50"
    with db() as c: return [dict(x) for x in c.execute(sql,args)]
def get_menu(rid):
    with db() as c:
        r=c.execute("SELECT * FROM restaurants WHERE id=?",(rid,)).fetchone()
        if not r: raise HTTPException(404,"Restaurant not found")
        ds=[dict(x) for x in c.execute("SELECT * FROM dishes WHERE restaurant_id=? AND is_available=1",(rid,))]
    for d in ds: d["diet"]=json.loads(d["diet"]); d["allergens"]=json.loads(d["allergens"])
    return {"restaurant":dict(r),"dishes":ds}
def cart(uid):
    with db() as c: rows=c.execute("SELECT d.*,r.name restaurant_name,ci.quantity FROM cart_items ci JOIN dishes d ON d.id=ci.dish_id JOIN restaurants r ON r.id=d.restaurant_id WHERE ci.user_id=?",(uid,)).fetchall()
    items=[]
    for row in rows:
        x=dict(row); x["diet"]=json.loads(x["diet"]); x["allergens"]=json.loads(x["allergens"]); x["line_total"]=x["price"]*x["quantity"]; items.append(x)
    return {"items":items,"subtotal":round(sum(x["line_total"] for x in items),2)}
def set_cart(uid,did,qty):
    u=profile(uid)
    with db() as c:
        d=c.execute("SELECT * FROM dishes WHERE id=? AND is_available=1",(did,)).fetchone()
        if not d: raise HTTPException(404,"Dish unavailable")
        check_dish(d,u)
        if qty==0: c.execute("DELETE FROM cart_items WHERE user_id=? AND dish_id=?",(uid,did))
        else: c.execute("INSERT INTO cart_items VALUES(?,?,?) ON CONFLICT(user_id,dish_id) DO UPDATE SET quantity=excluded.quantity",(uid,did,qty))
    return cart(uid)
def fingerprint(ca,address):
    raw=json.dumps({"items":[(x["id"],x["quantity"],x["price"]) for x in ca["items"]],"address":address},sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()
def preview(uid,address=None):
    u=profile(uid); address=(address or u["address"]).strip()
    if not address: raise HTTPException(400,"Add a delivery address in your profile.")
    ca=cart(uid)
    if not ca["items"]: raise HTTPException(400,"Your cart is empty.")
    for x in ca["items"]: check_dish(x,u)
    rids=list({x["restaurant_id"] for x in ca["items"]}); marks=",".join("?" for _ in rids)
    with db() as c: rs=c.execute(f"SELECT * FROM restaurants WHERE id IN ({marks})",rids).fetchall()
    if any(not r["is_open"] for r in rs): raise HTTPException(409,"A restaurant in your cart is closed.")
    eta=max([r["prep_minutes"] for r in rs] or [20])+25
    fee=round(25+4.2*7,2); tok=secrets.token_urlsafe(28)
    with db() as c: c.execute("INSERT INTO confirmations(token,user_id,fingerprint,expires_at) VALUES(?,?,?,?)",(tok,uid,fingerprint(ca,address),int(time.time())+300))
    return {"confirmation_token":tok,"items":ca["items"],"subtotal":ca["subtotal"],"delivery_fee":fee,"total":round(ca["subtotal"]+fee,2),"address":address,"eta_minutes":eta,"expires_in_seconds":300}
def place(uid,tok):
    u=profile(uid); ca=cart(uid)
    with db() as c:
        cf=c.execute("SELECT * FROM confirmations WHERE token=? AND user_id=?",(tok,uid)).fetchone()
        if not cf or cf["used"] or cf["expires_at"]<int(time.time()): raise HTTPException(409,"Confirmation expired. Preview again.")
        if cf["fingerprint"]!=fingerprint(ca,u["address"]): raise HTTPException(409,"Cart or delivery address changed. Preview again.")
        if not ca["items"]: raise HTTPException(400,"Cart empty")
        oid="TWG-"+uuid.uuid4().hex[:8].upper(); fee=54.4; total=round(ca["subtotal"]+fee,2); eta=35
        c.execute("INSERT INTO orders(id,user_id,status,subtotal,delivery_fee,total,address,eta_minutes) VALUES(?,?,?,?,?,?,?,?)",(oid,uid,"ACCEPTED",ca["subtotal"],fee,total,u["address"],eta))
        for x in ca["items"]: c.execute("INSERT INTO order_items VALUES(?,?,?,?)",(oid,x["name"],x["quantity"],x["price"]))
        c.execute("DELETE FROM cart_items WHERE user_id=?",(uid,)); c.execute("UPDATE confirmations SET used=1 WHERE token=?",(tok,))
    return {"order_id":oid,"status":"ACCEPTED","total":total,"eta_minutes":eta}
def track(uid,oid):
    with db() as c:
        o=c.execute("SELECT * FROM orders WHERE id=? AND user_id=?",(oid,uid)).fetchone()
        if not o: raise HTTPException(404,"Order not found")
        x=dict(o); x["items"]=[dict(z) for z in c.execute("SELECT * FROM order_items WHERE order_id=?",(oid,))]; return x
