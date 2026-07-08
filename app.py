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

# ========== 刷题题库接口 ==========

# 1. 获取刷题列表（支持按来源、难度、是否做对筛选）
@app.route('/api/problems', methods=['GET'])
def get_problems():
    # 从url参数里获取筛选条件
    source = request.args.get('source')
    difficulty = request.args.get('difficulty')
    is_correct = request.args.get('is_correct')

    conn = pymysql.connect(**db_config)
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        # 动态拼接SQL，有筛选条件就加上，没有就查全部
        sql = "SELECT * FROM problems WHERE 1=1"
        params = []

        if source:
            sql += " AND source = %s"
            params.append(source)
        if difficulty:
            sql += " AND difficulty = %s"
            params.append(difficulty)
        if is_correct is not None:
            sql += " AND is_correct = %s"
            params.append(int(is_correct))

        sql += " ORDER BY create_time DESC"
        cursor.execute(sql, params)
        problems = cursor.fetchall()
        return jsonify({"code": 200, "data": problems, "msg": "获取成功"})
    except Exception as e:
        return jsonify({"code": 500, "data": None, "msg": f"获取失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 2. 新增一条刷题记录
@app.route('/api/problem', methods=['POST'])
def add_problem():
    data = request.get_json()
    title = data.get('title')
    source = data.get('source', '')
    difficulty = data.get('difficulty', '简单')
    tag = data.get('tag', '')
    is_correct = data.get('is_correct', 1)
    solution = data.get('solution', '')
    wrong_reason = data.get('wrong_reason', '')

    if not title:
        return jsonify({"code": 400, "msg": "题目名称不能为空"})

    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    try:
        sql = """
            INSERT INTO problems 
            (title, source, difficulty, tag, is_correct, solution, wrong_reason)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (title, source, difficulty, tag, is_correct, solution, wrong_reason))
        conn.commit()
        return jsonify({"code": 200, "msg": "添加成功"})
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"添加失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 3. 删除一条刷题记录
@app.route('/api/problem/<int:problem_id>', methods=['DELETE'])
def delete_problem(problem_id):
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    try:
        sql = "DELETE FROM problems WHERE id = %s"
        cursor.execute(sql, (problem_id,))
        conn.commit()
        return jsonify({"code": 200, "msg": "删除成功"})
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"删除失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 4. 更新编辑刷题记录
@app.route('/api/problem/<int:problem_id>', methods=['PUT'])
def update_problem(problem_id):
    data = request.get_json()
    title = data.get('title')
    source = data.get('source', '')
    difficulty = data.get('difficulty', '简单')
    tag = data.get('tag', '')
    is_correct = data.get('is_correct', 1)
    solution = data.get('solution', '')
    wrong_reason = data.get('wrong_reason', '')

    if not title:
        return jsonify({"code": 400, "msg": "题目名称不能为空"})

    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    try:
        sql = """
            UPDATE problems 
            SET title = %s, source = %s, difficulty = %s, tag = %s, 
                is_correct = %s, solution = %s, wrong_reason = %s
            WHERE id = %s
        """
        cursor.execute(sql, (title, source, difficulty, tag, is_correct, solution, wrong_reason, problem_id))
        conn.commit()
        return jsonify({"code": 200, "msg": "更新成功"})
    except Exception as e:
        conn.rollback()
        return jsonify({"code": 500, "msg": f"更新失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 5. 获取单条记录详情（编辑时回显数据用）
@app.route('/api/problem/<int:problem_id>', methods=['GET'])
def get_problem_detail(problem_id):
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        sql = "SELECT * FROM problems WHERE id = %s"
        cursor.execute(sql, (problem_id,))
        problem = cursor.fetchone()
        return jsonify({"code": 200, "data": problem, "msg": "获取成功"})
    except Exception as e:
        return jsonify({"code": 500, "data": None, "msg": f"获取失败：{e}"})
    finally:
        cursor.close()
        conn.close()

# 程序入口
if __name__ == '__main__':
    app.run(debug=True)