from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql

app = Flask(__name__)
CORS(app)  # 开启跨域，前端就能正常调用接口了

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
    return "后端服务跑通！"

# ========== 课程管理接口 ==========

# 1. 获取所有课程列表 GET请求
@app.route('/api/courses', methods=['GET'])
def get_courses():
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor(pymysql.cursors.DictCursor)  # 返回字典格式，方便前端用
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

# 2. 新增一门课程 POST请求
@app.route('/api/course', methods=['POST'])
def add_course():
    # 接收前端传过来的JSON数据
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
        conn.commit()  # 提交事务，数据才会真正存进去
        return jsonify({"code": 200, "msg": "添加成功"})
    except Exception as e:
        conn.rollback()  # 出错就回滚
        return jsonify({"code": 500, "msg": f"添加失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 程序入口
if __name__ == '__main__':
    app.run(debug=True)