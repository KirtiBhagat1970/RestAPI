from fastapi import FastAPI,HTTPException
from pydantic import EmailStr,BaseModel

app=FastAPI()

import mysql.connector

def get_db_connection():
    connection=mysql.connector.connect(
        host="localhost",
        user="root",
        password="kirtiimcc2026@#",
        database="student_db"
    )
    
    return connection

class Student(BaseModel):
    name:str
    email:str
    course:str

class StudentUpdate(BaseModel):
    name:str | None=None
    email:str | None=None
    course:str | None=None
    
       
@app.get("/health")
def health():
    # return {
    #     "message":"Your Server is fine"
    # }
    try:
        connection=get_db_connection()
                
        if connection.is_connected():
            connection.close()
                    
            return {
                    "status":"success",
                    "message":"MySQL connected successfully"
            }
    except mysql.connect.Error as error:
            return {
                "status":"error",
                "message":str(error)
            }
@app.get("/")
def greet():
    return{
        "message":"Welcome"
    }
 
@app.post("/students",status_code=201)
def create_student(student:Student):
    
    connection=get_db_connection()
    cursor=connection.cursor()
    
    query=""" 
          insert into students(name,email,course)
          values(%s,%s,%s)
    """
    
    values=(
        student.name,
        student.email,
        student.course
    )
    
    cursor.execute(query,values)
    
    connection.commit()
    
    stud_id=cursor.lastrowid
    
    cursor.close()
    connection.close()
    
    return{
        "message":"Student created successfully",
        "student id":"student_id"
    }
 
@app.get("/students")
def get_students():
    connection=get_db_connection()
    
    cursor=connection.cursor(dictionary=True)
    
    query="select * from students"
    
    cursor.execute(query)
    students=cursor.fetchall()
    
    cursor.close()
    connection.close()
    
    return{
        "students":students
    }

@app.get("/students/{student_id}")
def get_student(student_id:int):
    
    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)
    query="select * from students where id = %s"
    cursor.execute(query,(student_id,))
    student=cursor.fetchone()
    
    cursor.close()
    connection.close()
    
    if student is None:
        raise HTTPException(
            status=404,
            detail="record not found"
        )
    return student

@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE students
        SET name = %s, email = %s, course = %s
        WHERE id = %s
    """
    values = (
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query, values)

    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student updated successfully"
    }


@app.patch("/students/{student_id}")
def update_student(student_id:int,student:StudentUpdate):
    connection=get_db_connection()
    cursor=connection.cursor()   
    
    cursor.execute("select * from students where id=%s",(student_id,))
    
    existing_student=cursor.fetchone()
    
    if existing_student is None:
        cursor.close()
        connection.close()
        
        raise HTTPException(
            status=404,
            detail="Record not found"
        )
    
    if student.name is not None:
        cursor.execute("update students set name=%s where id=%s",(student.name,student_id))
    
    if student.email is not None:
        cursor.execute("update students set email=%s where id=%s",(student.email,student_id))
    
    if student.course is not None:
        cursor.execute("update students set name=%s where id=%s",(student.course,student_id))
        
     
    connection.commit()
    cursor.close()
    connection.close()
    
    return {
        "message":"student updated successfully"
    }               

@app.delete("/students/{student_id}")
def delete_student(student_id:int):
    connection=get_db_connection()
    cursor=connection.cursor()
    
    query="delete from students where id=%s"
    
    cursor.execute(query,(student_id,))
    
    connection.commit()
    deleted_rows=cursor.rowcount
    cursor.close()
    connection.close()
    
    if deleted_rows==0:
        raise HTTPException(
            status=404,
            details="Student not deleted"
        )
        
    return {
        "message":"Student record deleted successfully"
    }
           
    
      
    
      
