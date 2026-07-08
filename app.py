from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql

app = Flask(__name__)
CORS(app)

# ========== 数据库配置 ==========
db_config = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '',
    'database': 'personal_workbench',
    'charset': 'utf8mb4'
}

# 启动时测试数据库连接
try:
    conn = pymysql.connect(**db_config)
    print("数据库连接成功！")
    conn.close()
except Exception as e:
    print(f"数据库连接失败：{e}")

# 测试接口
@app.route('/')
def hello():
    return "后端服务跑通啦！"


# ========== 课程管理接口 ==========

# 1. 获取所有课程列表
@app.route('/api/courses', methods=['GET'])
def get_courses():
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        sql = "SELECT * FROM courses ORDER BY create_time DESC"
        cursor.execute(sql)
        courses = cursor.fetchall()
        return jsonify({"code": 200, "data": courses, "msg": "获取成功"})
    except Exception as e:
        return jsonify({"code": 500, "data": None, "msg": f"获取失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 2. 新增一门课程
@app.route('/api/course', methods=['POST'])
def add_course():
    data = request.get_json()
    course_name = data.get('course_name')
    credit = data.get('credit', 0)
    semester = data.get('semester', '大三上')
    remark = data.get('remark', '')

    if not course_name:
        return jsonify({"code": 400, "msg": "课程名称不能为空"})

    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO courses (course_name, credit, semester, remark) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (course_name, credit, semester, remark))
        conn.commit()
        return jsonify({"code": 200, "msg": "添加成功"})
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"添加失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 3. 删除一门课程（新增）
@app.route('/api/course/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    try:
        sql = "DELETE FROM courses WHERE id = %s"
        cursor.execute(sql, (course_id,))
        conn.commit()
        return jsonify({"code": 200, "msg": "删除成功"})
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"删除失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 4. 更新编辑课程（新增）
@app.route('/api/course/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    data = request.get_json()
    course_name = data.get('course_name')
    credit = data.get('credit', 0)
    semester = data.get('semester', '大三上')
    remark = data.get('remark', '')

    if not course_name:
        return jsonify({"code": 400, "msg": "课程名称不能为空"})

    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    try:
        sql = """
            UPDATE courses 
            SET course_name = %s, credit = %s, semester = %s, remark = %s
            WHERE id = %s
        """
        cursor.execute(sql, (course_name, credit, semester, remark, course_id))
        conn.commit()
        return jsonify({"code": 200, "msg": "更新成功"})
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"更新失败：{e}"})
    finally:
        cursor.close()
        conn.close()


# 程序入口
if __name__ == '__main__':
    app.run(debug=True)