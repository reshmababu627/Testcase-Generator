import os
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import requests
from requests.auth import HTTPBasicAuth
from groq import Groq
from pydantic import BaseModel
from typing import Optional
import json

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class JiraCredentials(BaseModel):
    api_key: str
    username: str
    email: str
    project_url: str
    story_id: str

class GenerationRequest(BaseModel):
    groq_key: str
    story_title: str
    story_description: str

def fetch_jira_story(creds: JiraCredentials):
    base_url = creds.project_url.rstrip('/')
    api_url = f"{base_url}/rest/api/2/issue/{creds.story_id}"
    
    auth = HTTPBasicAuth(creds.email, creds.api_key)
    headers = {"Accept": "application/json"}
    
    try:
        response = requests.get(api_url, auth=auth, headers=headers)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=f"Jira API Error: {response.text}")
        
        data = response.json()
        return {
            "title": data['fields'].get('summary', 'No Title'),
            "description": data['fields'].get('description', 'No Description')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/fetch-story")
async def get_story(creds: JiraCredentials):
    return fetch_jira_story(creds)

@app.post("/generate-manual-testcases")
async def generate_manual(request: GenerationRequest):
    client = Groq(api_key=request.groq_key)
    prompt = f"""
    Based on the following Jira User Story, generate manual test cases (positive and negative).
    Title: {request.story_title}
    Description: {request.story_description}
    Return a JSON array of objects with keys: "Test Case Id", "Test Case Description", "Steps", "Expected Result", "Actual Result", "Status"
    """
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(completion.choices[0].message.content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-playwright-script")
async def generate_playwright(request: GenerationRequest):
    client = Groq(api_key=request.groq_key)
    prompt = f"Generate a Playwright Python script for this story:\nTitle: {request.story_title}\nDesc: {request.story_description}"
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}]
        )
        return {"script": completion.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

app.mount("/", StaticFiles(directory=".", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
