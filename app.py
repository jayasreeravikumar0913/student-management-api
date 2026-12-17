from flask import Flask, request
from pymongo import MongoClient
from dotenv import load_dotenv
from bson import ObjectId
from bson.errors import InvalidId
import os

load_dotenv()

app = Flask(__name__)

# MongoDB connection
client = MongoClient(os.getenv("MONGO_URI"))
db = client["StudentManagementDB"]
students = db["students"]


# Home route
@app.route("/")
def home():
    return {"message": "Student Management API is running!"}


# 1. CREATE - Add a student
@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json()

    if not data or not all(data.get(k) for k in ["name", "department", "year"]):
        return {"error": "Name, department and year are required"}, 400

    result = students.insert_one(data)

    return {
        "message": "Student added successfully",
        "student_id": str(result.inserted_id)
    }, 201


# 2. READ - Get all students
@app.route("/students", methods=["GET"])
def get_students():
    result = []

    for student in students.find():
        student["_id"] = str(student["_id"])
        result.append(student)

    return {"students": result}, 200


# 3. READ - Get one student by ID
@app.route("/students/<id>", methods=["GET"])
def get_student(id):
    try:
        student = students.find_one({"_id": ObjectId(id)})

        if student:
            student["_id"] = str(student["_id"])
            return student, 200

        return {"error": "Student not found"}, 404

    except InvalidId:
        return {"error": "Invalid student ID"}, 400


# 4. UPDATE - Update student
@app.route("/students/<id>", methods=["PUT"])
def update_student(id):
    try:
        data = request.get_json()

        if not data:
            return {"error": "Request body is required"}, 400

        data.pop("_id", None)

        result = students.update_one(
            {"_id": ObjectId(id)},
            {"$set": data}
        )

        if result.matched_count == 0:
            return {"error": "Student not found"}, 404

        return {"message": "Student updated successfully"}, 200

    except InvalidId:
        return {"error": "Invalid student ID"}, 400


# 5. DELETE - Delete student
@app.route("/students/<id>", methods=["DELETE"])
def delete_student(id):
    try:
        result = students.delete_one({"_id": ObjectId(id)})

        if result.deleted_count == 0:
            return {"error": "Student not found"}, 404

        return {"message": "Student deleted successfully"}, 200

    except InvalidId:
        return {"error": "Invalid student ID"}, 400


if __name__ == "__main__":
    app.run(debug=True)