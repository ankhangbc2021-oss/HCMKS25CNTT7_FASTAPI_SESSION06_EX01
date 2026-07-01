from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {
        "id": 2,
        "code": "API101",
        "name": "FastAPI Basic",
        "duration": 24,
        "fee": 2500000,
    },
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000},
]


class CourseCreate(BaseModel):
    code: str
    name: str
    duration: int
    fee: int


@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course: CourseCreate):
    # Kiểm tra trùng code
    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(status_code=400, detail="Course code already exists")
    new_course = {
        "id": len(courses) + 1,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee,
    }
    courses.append(new_course)
    return {"message": "Course created successfully", "data": new_course}


@app.get("/courses")
def list_courses(
    keyword: Optional[str] = Query(None),
    min_fee: Optional[int] = Query(None),
    max_fee: Optional[int] = Query(None),
):
    result = courses
    if keyword:
        result = [
            c
            for c in result
            if keyword.lower() in c["name"].lower()
            or keyword.lower() in c["code"].lower()
        ]
    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]
    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]
    return {"data": result}


@app.get("/courses/{course_id}")
def get_course(course_id: int):
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"data": course}


@app.put("/courses/{course_id}")
def update_course(course_id: int, course: CourseCreate):
    existing_course = next((c for c in courses if c["id"] == course_id), None)
    if not existing_course:
        raise HTTPException(status_code=404, detail="Course not found")
    # Kiểm tra trùng code với khóa học khác
    for c in courses:
        if c["code"] == course.code and c["id"] != course_id:
            raise HTTPException(status_code=400, detail="Course code already exists")
    existing_course.update(
        {
            "code": course.code,
            "name": course.name,
            "duration": course.duration,
            "fee": course.fee,
        }
    )
    return {"message": "Course updated successfully", "data": existing_course}


@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    course = next((c for c in courses if c["id"] == course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    courses.remove(course)
    return {"message": "Course deleted successfully"}
