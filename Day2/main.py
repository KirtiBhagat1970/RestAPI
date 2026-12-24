from fastapi import FastAPI,HTTPException
from pydantic import EmailStr,BaseModel
from pymongo import MongoClient

app=FastAPI()

class Student(BaseModel):
    name:str
    email:str
    course:str

class Update_student(BaseModel):
    name:str | None=None   
    email:str |  None=None
    course:str | None=None 

#Mongo Connection
client=MongoClient("mongodb://localhost:27017/")    

# Select Database
db = client["student_db"]

# Select Collection
students_collection = db["students"]

@app.get("/db-check")
def database_check():
    try:
        client.admin.command("ping")
        
        return {
            "message":"MongoDB connected successfully"
        }
    
    except Exception as e:
        return {
            "message":"MongoDb connection failed",
            "error":str(e)
        }
        
@app.post("/students")
def create_student(student:Student):
    
    #student_data=student.model_dump()
    # students_collection.insert_one(student.name)
    # students_collection.insert_one(student.email)
    # students_collection.insert_one(student.course)
    student_data=dict(student)
    result=students_collection.insert_one(student_data)
    
    return {
        "message":"Student inserted successfully",
        "student_id":str(result.inserted_id)
    }    

def format_student(student):
    return{
        "id":str(student["_id"]),
        "name":student["name"],
        "email":student["email"],
        "course":student["course"]
    }
    
    
def format_student(student):
    return{
        "id":str(student["_id"]),
        "name":student["name"],
        "email":student["email"],
        "course":student["course"]
    }

@app.get("/students")
def get_students():
    students = students_collection.find()

    result = []

    for student in students:
        result.append(format_student(student))

    return result  

@app.get("/students/{student_id}")
def get_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return format_student(student)
     
@app.get("/")
def greet():
    return {
        "message":"welcome"
    }
@app.get("/health")
def health():
    return {
        "message":"Your server is healthy"
    }


@app.patch("/students/{student_id}")
def patch_student(student_id: str, student: StudentUpdate):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    # Check whether the student exists
    existing_student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Update only the fields provided
    if student.name is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"name": student.name}}
        )

    if student.email is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"email": student.email}}
        )

    if student.course is not None:
        students_collection.update_one(
            {"_id": ObjectId(student_id)},
            {"$set": {"course": student.course}}
        )

    return {
        "message": "Student details updated successfully"
    }