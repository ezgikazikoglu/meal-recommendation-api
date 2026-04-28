from jose import jwt
from datetime import datetime ,timedelta
from passlib.context import CryptContext
from database import create_table ,create_connection
from fastapi import FastAPI,Depends,HTTPException
from fastapi.security import HTTPAuthorizationCredentials ,HTTPBearer
from pydantic import BaseModel
import json
from services.recommendation import recommend_meals
from models.schemas import RecommendationRequest ,User
from database import create_user_table

security = HTTPBearer()
SECRET_KEY="mysecretkey"
ALGORITHM="HS256"

app = FastAPI()
create_table()
create_user_table()

pwd_context =CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(password: str):
    return pwd_context.hash(password[:72])




def verify_token (credentials:HTTPAuthorizationCredentials=Depends(security)):
    token=credentials.credentials

    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        return payload
    except:
        raise HTTPException(status_code=401,detail="Geçersiz token")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)



def create_access_token(data:dict):
    to_encode=data.copy()
    expire=datetime.utcnow()+timedelta(minutes=30)
    to_encode.update({"exp":expire})  
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)                        
                            

def load_meals():
    with open("data/meals.json", "r", encoding="utf-8") as file:
        return json.load(file)

meals = load_meals()

@app.get("/")
def home():
    return {"message": "Yemek öneri API çalışıyor"}

# GET (zaten vardı)
@app.get("/recommend")
def recommend_get(ingredients: str):
    user_ingredients = [i.strip().lower() for i in ingredients.split(",")]
    results = recommend_meals(user_ingredients, meals)
    return {"results": results}


# 🔥 YENİ KISIM (POST)


@app.post("/recommend")
def recommend_post(request: RecommendationRequest,user=Depends(verify_token)):
    user_ingredients = [i.strip().lower() for i in request.ingredients]
    
    conn=create_connection()
    cursor=conn.cursor()

    cursor.execute(
        "INSERT INTO searches (ingredients) VALUES (?)", 
        (",".join(user_ingredients),)
        
    )
    conn.commit()
    conn.close()

    
    
    results = recommend_meals(user_ingredients, meals)
    return {"results": results}

@app.get("/history")
def get_history():
    conn=create_connection()
    cursor=conn.cursor()

    cursor.execute("SELECT *FROM searches")
    rows=cursor.fetchall()

    conn.close()

    return {"history":rows}


@app.post("/register")
def register(user: User):
    conn = create_connection()
    cursor = conn.cursor()

    hashed_password = hash_password(user.password[:72])

    cursor.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (user.username, hashed_password)
    )

    conn.commit()
    conn.close()

    return {"message": "Kullanıcı oluşturuldu"}

@app.post("/login")
def login(user: User):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute(
    "SELECT * FROM users WHERE username=?",
    (user.username,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:

        stored_password = result[2]

        plain_password = user.password[:72]

    if verify_password(plain_password, stored_password):
        token = create_access_token({"sub": user.username})
        return {"access_token": token}

  