import hashlib,hmac,time,jwt
from fastapi import Header,HTTPException
from .config import SECRET
def pw_hash(p): return hashlib.pbkdf2_hmac("sha256",p.encode(),b"twiggy-demo",180000).hex()
def pw_ok(p,h): return hmac.compare_digest(pw_hash(p),h)
def token(uid):
    now=int(time.time())
    return jwt.encode({"sub":uid,"iat":now,"exp":now+604800},SECRET,algorithm="HS256")
def user_id(authorization:str=Header(default="")):
    if not authorization.startswith("Bearer "): raise HTTPException(401,"Please sign in.")
    try: return jwt.decode(authorization[7:],SECRET,algorithms=["HS256"])["sub"]
    except Exception: raise HTTPException(401,"Session expired. Sign in again.")
