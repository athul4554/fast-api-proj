from random import randrange
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Response, status,Depends
from fastapi.params import Body
from pydantic import BaseModel
import psycopg2
from psycopg2.extras import RealDictCursor
import time
from . import models
from .database import engine,get_db
from sqlalchemy.orm import Session 
models.Base.metadata.create_all(bind=engine)
app = FastAPI()
from . import schemas



while True:
    try:
        conn = psycopg2.connect(host='localhost',database='fastapi', user='postgres', password='postgres', cursor_factory=RealDictCursor)
        cur = conn.cursor()
        print("Database connection was succesfull!!!")
        break

    except Exception as err:
        print("Connection to database failed!!!")
        print(err)
        time.sleep(2)


@app.get("/posts")
def get_posts(db:Session = Depends(get_db)):
    posts = db.query(models.Post).all()
    # cur.execute(""" SELECT * FROM posts """)
    # posts = cur.fetchall()
    return {"data" : posts}

@app.post("/post",status_code=status.HTTP_201_CREATED)
def create_post(payload:schemas.Post,db:Session=Depends(get_db)):
    # cur.execute(""" INSERT INTO posts (title,content,published) VALUES (%s,%s,%s) RETURNING * """,(payload.title,payload.content,payload.published))
    # post = cur.fetchone()
    # conn.commit()
    new_post=models.Post(**payload.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return{"data":new_post}

@app.put("/post/{id}")
def update_post(id:int,payload:schemas.Post,db:Session = Depends(get_db)):
    # cur.execute(""" UPDATE posts SET title = %s , content = %s , published = %s WHERE id=%s RETURNING * """,(payload.title,payload.content,payload.published,str(id)))
    # post = cur.fetchone()
    # conn.commit()
    post = db.query(models.Post).filter(models.Post.id==id)
    if not post.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    post.update(payload.model_dump(),synchronize_session=False)
    db.commit()
    return{"data":post.first()}

@app.get("/post/{id}")
def get_post(id:int,db:Session=Depends(get_db)):
    # cur.execute(""" SELECT * FROM posts WHERE id = %s  """,str(id))    
    # post = cur.fetchone()
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return{"data":post}


@app.delete("/post/{id}",status_code=status.HTTP_200_OK)
def delete_post(id:int,db:Session=Depends(get_db)):
    # cur.execute("""DELETE from posts WHERE id=%s""",str(id))
    # conn.commit()
    post = db.query(models.Post).filter(models.Post.id==id)

    if post.first()==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    post.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/sqlalchemy")
def test_posts(db:Session = Depends(get_db)):
    posts = db.query(models.Post).all()
    return{"data":posts}





