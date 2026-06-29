from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from typing import List

app = FastAPI(title="Hệ thống quản lý đăng ký học viên")

# Giả lập Database lưu trữ học viên hiện tại trong hệ thống (Đã có 1 học viên để test bẫy 3)
db_students = [
    {
        "id": 1,
        "full_name": "Học Viên Cũ",
        "email": "existing@gmail.com",
        "age": 22,
        "course": "python",
        "phone": "0123456789"
    }
]

# ----------------------------------------------------
# ĐỊNH NGHĨA PYDANTIC SCHEMA (GIẢI PHÁP 2)
# Khung dữ liệu này xử lý tự động Bẫy 1 (Thiếu trường) và Bẫy 2 (Email sai định dạng)
# ----------------------------------------------------
class StudentCreate(BaseModel):
    # Quy tắc 1: Bắt buộc, không trống, dài tối thiểu 3 ký tự
    full_name: str = Field(..., min_length=3, description="Họ tên học viên (Tối thiểu 3 ký tự)")
    
    # Quy tắc 2: Bắt buộc, định dạng email chuẩn
    email: EmailStr = Field(..., description="Email học viên")
    
    age: int = Field(..., gt=0, description="Tuổi học viên phải lớn hơn 0")
    course: str = Field(..., description="Khóa học đăng ký")
    phone: str = Field(..., description="Số điện thoại")

# ----------------------------------------------------
# API ENDPOINT
# ----------------------------------------------------
@app.post("/students", status_code=status.HTTP_201_CREATED)
def register_student(student_in: StudentCreate):
    
    # Xử lý Quy tắc 2 / Bẫy 3: Kiểm tra Email trùng lặp trong hệ thống
    for student in db_students:
        if student["email"] == student_in.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email đã tồn tại trong hệ thống"
            )
            
    # Xử lý nghiệp vụ: Tạo ID tự tăng và thêm vào Database giả lập
    new_id = db_students[-1]["id"] + 1 if db_students else 1
    
    new_student = {
        "id": new_id,
        "full_name": student_in.full_name,
        "email": student_in.email,
        "age": student_in.age,
        "course": student_in.course,
        "phone": student_in.phone
    }
    
    db_students.append(new_student)
    
    # Trả về kết quả thành công đúng định dạng
    return {
        "message": "Đăng ký học viên thành công",
        "data": new_student
    }

# Endpoint phụ để kiểm tra danh sách học viên hiện tại
@app.get("/students")
def get_all_students():
    return db_students