import psycopg

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "password": "postgres"
}

try:
    with psycopg.connect(**DB_CONFIG) as conn:
        conn.autocommit = True
        conn.execute("CREATE DATABASE courses_students WITH ENCODING 'UTF8'")
except BaseException as e:
    print(e)

def do_sql(db_name, sql_request):
    try:
        with psycopg.connect(**DB_CONFIG, dbname=db_name) as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql_request)
    except BaseException as e:
        print(e)

def do_sql_select(db_name, sql_request):
    with psycopg.connect(**DB_CONFIG, dbname=db_name) as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql_request)
            rows = cursor.fetchall()
            for row in rows:
                print(row)

do_sql("courses_students", """
CREATE TABLE students(
id SERIAL PRIMARY KEY,
name VARCHAR NOT NULL,
surname VARCHAR NOT NULL,
patronymic VARCHAR,
email VARCHAR
);
""")

do_sql("courses_students", """
CREATE TABLE courses(
id SERIAL PRIMARY KEY,
name VARCHAR NOT NULL,
description TEXT
);
""")

do_sql("courses_students", """
CREATE TABLE course_student(
student_id INT REFERENCES students(id) ON DELETE CASCADE,
course_id INT REFERENCES courses(id) ON DELETE CASCADE,
PRIMARY KEY (student_id, course_id)
);
""")

do_sql_select("courses_students", """
SELECT
    s.id,
    s.name,
    s.surname,
    s.patronymic,
    s.email,
    COUNT(course_student.course_id) FILTER (WHERE course_student.course_id IS NOT NULL) as course_count,
    ARRAY_AGG(courses.name ORDER BY courses.name) FILTER (WHERE courses.name IS NOT NULL) as courses_names
FROM students s
LEFT JOIN course_student ON s.id = course_student.student_id
LEFT JOIN courses ON courses.id = course_student.course_id
GROUP BY s.id, s.name, s.surname, s.patronymic, s.email;
""")

do_sql_select("courses_students", """
SELECT
    c.id,
    c.name,
    c.description,
    COUNT(course_student.student_id) as student_count,
    ARRAY_AGG(students.name ORDER BY students.name) FILTER (WHERE students.name IS NOT NULL) as students_names
FROM courses c
LEFT JOIN course_student ON c.id = course_student.course_id
LEFT JOIN students ON students.id = course_student.student_id
GROUP BY c.id, c.name, c.description;
""")