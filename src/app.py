"""
High School Management API

A very small FastAPI application for listing and signing up students
for Mergington High School's after-school activities.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for after-school activities")

# mount static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# in-memory activity database
activities = {
    "Chess Club": {
        "description": "Learn strategies and participate in chess tournaments",
        "schedule": "Friday, 3:30 PM - 5:00 PM",
        "max_participants": 5,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesday, Thursday, 3:30 PM - 4:30 PM",
        "max_participants": 10,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Monday, Wednesday, Friday, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Team practices and competitive matches",
        "schedule": "Tuesday, Thursday, 4:00 PM - 6:00 PM",
        "max_participants": 20,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Club": {
        "description": "Basketball drills and friendly games",
        "schedule": "Wednesday, Friday, 4:00 PM - 6:00 PM",
        "max_participants": 18,
        "participants": ["mia@mergington.edu"]
    },
    "Art Club": {
        "description": "Drawing, painting, and portfolio development",
        "schedule": "Monday, Wednesday, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["ava@mergington.edu"]
    },
    "Music Ensemble": {
        "description": "Instrumental and vocal ensemble rehearsals",
        "schedule": "Tuesday, Friday, 3:30 PM - 5:00 PM",
        "max_participants": 25,
        "participants": ["oliver@mergington.edu"]
    },
    "Debate Team": {
        "description": "Competitive debate practice and tournaments",
        "schedule": "Thursday, 5:00 PM - 6:30 PM",
        "max_participants": 16,
        "participants": ["sophia@mergington.edu"]
    },
    "Science Club": {
        "description": "Experiments, science fairs, and research projects",
        "schedule": "Friday, 3:30 PM - 5:00 PM",
        "max_participants": 20,
        "participants": ["liam@mergington.edu", "emma@mergington.edu"]
    }
}


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity."""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the activity
    activity = activities[activity_name]

    # Validate student is not already signed up
    if email in activity["participants"]:
        raise HTTPException(status_code=400, detail="Student is already signed up for this activity")

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/participants")
def unregister_from_activity(activity_name: str, email: str):
    """Remove a student from an activity."""
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    activity = activities[activity_name]

    if email not in activity["participants"]:
        raise HTTPException(status_code=404, detail="Participant not found in this activity")

    activity["participants"].remove(email)
    return {"message": f"Unregistered {email} from {activity_name}"}
