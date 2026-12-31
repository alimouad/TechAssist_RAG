from fastapi import FastAPI
import uvicorn

app = FastAPI(
title="My FastAPI Application",
description="This is a sample FastAPI application.",
)


app.get("/")
def read_root():
    return {"message": "Hello, World!"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=1411, reload=True)

