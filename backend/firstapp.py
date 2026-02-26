from fastapi import FastAPI, HTTPException
import uvicorn
import pandas as pd
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods
    allow_headers=["*"],  # Allows all headers
)

class DonorRegistration(BaseModel):
    name: str
    surname: str
    email: str
    phone_number: str
    blood_group: str
    date_of_birth: str
    address: str
    city: str
    pincode: str
    password: str

class BloodRequest(BaseModel):
    name: str
    email: str
    EmergencyPhoneNumber: str
    Bloodgroup: str
    age: str
    quantity: str

class BloodDonor(BaseModel):
    Dateofappointment: str
    Timeofappointment: str
    Hospital_name: str
    Address: str
    City: str
    Pincode: str

class LoginRequest(BaseModel):
    email: str
    password: str

FILE_PATH = "donors.csv"
FILE_PATH1 = "Blood.csv"
FILE_PATH2 = "Donorregistration.csv"

@app.post("/registers")
def register_donor(donor: DonorRegistration):
    donor_dict = donor.dict()

    # Read CSV safely
    try:
        df = pd.read_csv(FILE_PATH)
    except FileNotFoundError:
        df = pd.DataFrame(columns=["name", "surname", "email", "phone_number", "blood_group", "date_of_birth", "address", "city", "pincode", "password"])

    # Check for duplicate email safely
    if not df.empty and "email" in df.columns and donor.email in df["email"].values:
        raise HTTPException(status_code=400, detail="Email already registered")

    df = pd.concat([df, pd.DataFrame([donor_dict])], ignore_index=True)
    df.to_csv(FILE_PATH, index=False)

    return {"message": "Donor registered successfully", "donor": donor_dict}

@app.post("/authenticate")
def authenticate_user(login: LoginRequest):
    try:
        df = pd.read_csv(FILE_PATH)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="No users registered yet.")

    user = df[(df["email"] == login.email) & (df["password"] == login.password)]

    if not user.empty:
        return {"message": "Login successful", "email": login.email}

    raise HTTPException(status_code=401, detail="Invalid email or password")

@app.post("/Bloodrequest")
def blood_request_donor(blood_request: BloodRequest):
    blood_request_dict = blood_request.dict()

    try:
        df = pd.read_csv(FILE_PATH1)
    except FileNotFoundError:
        df = pd.DataFrame(columns=["name", "email", "EmergencyPhoneNumber", "Bloodgroup", "age", "quantity"])

    df = pd.concat([df, pd.DataFrame([blood_request_dict])], ignore_index=True)
    df.to_csv(FILE_PATH1, index=False)

    return {"message": "Blood request submitted successfully", "BloodRequest": blood_request_dict}

@app.post("/Donor_registration")
def donor_registration(donor_reg: BloodDonor):
    donor_reg_dict = donor_reg.dict()

    try:
        df = pd.read_csv(FILE_PATH2)
    except FileNotFoundError:
        df = pd.DataFrame(columns=["Dateofappointment", "Timeofappointment", "Hospital_name", "Address", "City", "Pincode"])

    df = pd.concat([df, pd.DataFrame([donor_reg_dict])], ignore_index=True)
    df.to_csv(FILE_PATH2, index=False)

    return {"message": "Donor registered successfully", "DonorRegister": donor_reg_dict}

# New endpoint to fetch all registered donors
@app.get("/get_registered_donors")
def get_registered_donors():
    try:
        df = pd.read_csv(FILE_PATH)
        return df.to_dict(orient="records")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="No registered donors found.")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9000, reload=True)
