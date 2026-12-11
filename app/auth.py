from passlib.context import CryptContext # library for securely hashing passwords
from jose import jwt # library for creating and verifying JWTs
from datetime import datetime, timedelta

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "your-secret-key-change-this"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def hash_password(password: str) -> str:
    # one-way hash, used when storing a password (signup, add user, reset password)
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # compares a typed password against the stored hash, used during login
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    # data should contain user_id, workspace_id, role
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> dict:
    # verifies signature and expiry, raises an error automatically if invalid/expired
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload


from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

# tells FastAPI where to look for the token (used for API docs/testing in Swagger UI)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    # FastAPI automatically extracts the token from the "Authorization: Bearer <token>" header
    # and passes just the token string into this function as the 'token' parameter
    try:
        payload = decode_access_token(token)  # verify signature + expiry
        return payload  # contains user_id, workspace_id, role
    except Exception:
        # if the token is missing, invalid, or expired, decode_access_token() raises an error
        # we catch it here and convert it into a proper 401 response
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )