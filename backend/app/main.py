import uuid
from fastapi import FastAPI,Depends,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field
from .db import init
from .seed import seed
from .config import ORIGINS
from .security import pw_hash,pw_ok,token,user_id
from .db import db
from .commerce import profile,search,get_menu,cart,set_cart,preview,place,track
from .mcp_server import mcp
app=FastAPI(title="Twiggy Genie API",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=ORIGINS,allow_methods=["*"],allow_headers=["*"])
@app.on_event("startup")
def startup(): init(); seed()
class Auth(BaseModel):
    email:str
    password:str=Field(min_length=6)
    name:str="Food lover"
class ProfileUpdate(BaseModel):
    name:str|None=None
    city:str|None=None
    address:str|None=None
    diet:list[str]|None=None
    allergens:list[str]|None=None
    budget:int|None=Field(default=None,ge=1,le=10000)
class CartUpdate(BaseModel):
    dish_id:str
    quantity:int=Field(ge=0,le=20)
class Preview(BaseModel):
    address:str|None=None
class Place(BaseModel):
    confirmation_token:str
@app.get("/health")
def health(): return {"ok":True,"service":"twiggy-genie"}
@app.post("/api/auth/signup")
def signup(b:Auth):
    uid=str(uuid.uuid4())
    try:
        with db() as c: c.execute("INSERT INTO users(id,email,password_hash,name) VALUES(?,?,?,?)",(uid,b.email.lower(),pw_hash(b.password),b.name))
    except Exception: raise HTTPException(409,"Email already registered")
    return {"token":token(uid),"profile":profile(uid)}
@app.post("/api/auth/login")
def login(b:Auth):
    with db() as c: u=c.execute("SELECT * FROM users WHERE email=?",(b.email.lower(),)).fetchone()
    if not u or not pw_ok(b.password,u["password_hash"]): raise HTTPException(401,"Email or password is incorrect")
    return {"token":token(u["id"]),"profile":profile(u["id"])}
@app.get("/api/profile")
def get_profile(uid:str=Depends(user_id)): return profile(uid)
@app.put("/api/profile")
def update_profile(b:ProfileUpdate,uid:str=Depends(user_id)):
    vals=[]; cols=[]
    for k,v in b.model_dump(exclude_none=True).items():
        import json
        cols.append(k+"=?"); vals.append(json.dumps(v) if isinstance(v,list) else v)
    if cols:
        vals.append(uid)
        with db() as c: c.execute("UPDATE users SET "+",".join(cols)+" WHERE id=?",vals)
    return profile(uid)
@app.get("/api/restaurants")
def restaurants(q:str="",cuisine:str="",min_rating:float=0): return search(q,cuisine,min_rating)
@app.get("/api/restaurants/{rid}/menu")
def restaurant_menu(rid:str): return get_menu(rid)
@app.get("/api/cart")
def get_cart(uid:str=Depends(user_id)): return cart(uid)
@app.put("/api/cart")
def update_cart(b:CartUpdate,uid:str=Depends(user_id)): return set_cart(uid,b.dish_id,b.quantity)
@app.post("/api/orders/preview")
def order_preview(b:Preview,uid:str=Depends(user_id)): return preview(uid,b.address)
@app.post("/api/orders")
def create_order(b:Place,uid:str=Depends(user_id)): return place(uid,b.confirmation_token)
@app.get("/api/orders/{oid}")
def order_status(oid:str,uid:str=Depends(user_id)): return track(uid,oid)
app.mount("/mcp",mcp.streamable_http_app())
