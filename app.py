from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import sqlite3
import os
import pickle
import secrets
import uuid
from functools import wraps

import torch
import cv2
import numpy as np
from model_registry import MODEL_CONFIG
from utils import create_dir

app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
app.config['SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY') or secrets.token_hex(32)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULTS_FOLDER'] = 'results'

# 初始化目录
create_dir(app.config['UPLOAD_FOLDER'])
create_dir(app.config['RESULTS_FOLDER'])

# 全局模型字典
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
models = {}

@app.route('/api/predict_batch', methods=['OPTIONS'])
def predict_batch_options():
    return '', 204

@app.route('/api/predict', methods=['OPTIONS'])
def predict_options():
    return '', 204

def init_model():
    """加载可用于 Web 推理的单通道分割模型。"""
    models.clear()
    for model_name, (model_class, checkpoint_path) in MODEL_CONFIG.items():
        if not os.path.isfile(checkpoint_path):
            print(f"[WARN] 未找到模型文件 {checkpoint_path}")
            continue

        try:
            state_dict = torch.load(checkpoint_path, map_location='cpu', weights_only=True)
            model = model_class(out_channels=1)
            model.load_state_dict(state_dict)
            models[model_name] = model.to(device).eval()
            print(f"[OK] {model_name} 加载成功: {checkpoint_path}")
        except (EOFError, OSError, RuntimeError, TypeError, ValueError, pickle.UnpicklingError) as error:
            print(f"[WARN] {model_name} 权重无法加载: {error}")

    return models

def init_db():
    """初始化数据库"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # 用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            role TEXT DEFAULT 'doctor',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 历史记录表 - 扩展多分类字段
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            original_image TEXT NOT NULL,
            gray_image TEXT,
            result_image TEXT NOT NULL,
            overlay_image TEXT,
            vessel_only_image TEXT,
            jaccard REAL,
            f1 REAL,
            recall REAL,
            precision REAL,
            accuracy REAL,
            vessel_density REAL,
            fractal_dim REAL,
            vessel_width REAL,
            optic_disc_ratio REAL,
            macula_ratio REAL,
            lesion_count INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # 检查并添加新字段（兼容逻辑）
    cursor.execute("PRAGMA table_info(records)")
    columns = [col[1] for col in cursor.fetchall()]
    new_cols = {
        'fractal_dim': 'REAL',
        'vessel_width': 'REAL',
        'optic_disc_ratio': 'REAL',
        'macula_ratio': 'REAL',
        'lesion_count': 'INTEGER'
    }
    for col_name, col_type in new_cols.items():
        if col_name not in columns:
            cursor.execute(f'ALTER TABLE records ADD COLUMN {col_name} {col_type}')
            print(f"✅ 已添加 {col_name} 列到 records 表")
    
    admin_password = os.environ.get('RETINA_ADMIN_PASSWORD')
    if admin_password:
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, password, name, role)
            VALUES (?, ?, ?, ?)
        ''', ('admin', generate_password_hash(admin_password), '系统管理员', 'admin'))

    conn.commit()
    conn.close()
    print("[OK] 数据库初始化完成")

def token_required(f):
    """JWT 验证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Token格式错误'}), 401
        
        if not token:
            return jsonify({'message': '缺少Token'}), 401
        
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE id = ?', (data['user_id'],))
            current_user = cursor.fetchone()
            conn.close()
            
            if not current_user:
                return jsonify({'message': '用户不存在'}), 401
                
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token已过期'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token无效'}), 401
        except Exception as e:
            return jsonify({'message': f'验证失败: {str(e)}'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

def admin_required(f):
    @wraps(f)
    @token_required
    def decorated(current_user, *args, **kwargs):
        if current_user[4] != 'admin':
            return jsonify({'message': '无管理员权限'}), 403
        return f(current_user, *args, **kwargs)
    return decorated

def compute_metrics(pred_mask, true_mask):
    """计算分割指标"""
    pred = (pred_mask > 0).astype(np.uint8)
    true = (true_mask > 0).astype(np.uint8)
    TP = np.sum((pred == 1) & (true == 1))
    TN = np.sum((pred == 0) & (true == 0))
    FP = np.sum((pred == 1) & (true == 0))
    FN = np.sum((pred == 0) & (true == 1))
    
    jaccard = TP / (TP + FP + FN + 1e-6)
    f1 = 2 * TP / (2 * TP + FP + FN + 1e-6)
    recall = TP / (TP + FN + 1e-6)
    precision = TP / (TP + FP + 1e-6)
    accuracy = (TP + TN) / (TP + FP + FN + TN + 1e-6)
    
    return round(float(jaccard), 4), round(float(f1), 4), round(float(recall), 4), round(float(precision), 4), round(float(accuracy), 4)

def compute_fractal_dimension(mask):
    """计算分形维数 (Box-counting) 评估血管网络复杂度"""
    Z = (mask > 0)
    if not np.any(Z): return 0.0
    p = min(Z.shape)
    n = int(np.floor(np.log(p)/np.log(2)))
    sizes = 2**np.arange(n, 1, -1)
    counts = []
    for size in sizes:
        S = np.add.reduceat(
            np.add.reduceat(Z, np.arange(0, Z.shape[0], size), axis=0),
                               np.arange(0, Z.shape[1], size), axis=1)
        counts.append(len(np.where(S > 0)[0]))
    if len(counts) < 2: return 0.0
    coeffs = np.polyfit(np.log(sizes), np.log(counts), 1)
    return round(float(-coeffs[0]), 4)

def compute_vessel_width(mask):
    """基于距离变换估算平均血管宽度 (像素)"""
    if np.sum(mask) == 0: return 0.0
    dist = cv2.distanceTransform((mask>0).astype(np.uint8), cv2.DIST_L2, 5)
    width = np.mean(dist[dist > 0]) * 2
    return round(float(width), 2)

def compute_vessel_density(mask):
    """计算血管密度（像素占比）"""
    # 因为 mask 的值是 255 (背景域为 0)
    # 所以血管像素点数量为 mask.sum() / 255
    vessel_pixels = float(mask.sum()) / 255.0
    density = (vessel_pixels / float(mask.size)) * 100.0
    return density

def generate_result_images(image, pred_mask, size=(512, 512)):
    """
    生成多种结果图：
    - gray: 灰度图
    - result: 原图 | 灰度图 | 分割图 并排
    - overlay: 血管高亮叠加图
    - vessel_only: 纯黑背景红色血管图
    """
    # 确保尺寸一致
    # image = cv2.resize(image, size)
    # pred_mask = cv2.resize(pred_mask, size)
    
    # 灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray_rgb = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    
    # 分割图（红色血管）
    pred_rgb = np.zeros_like(image)
    pred_rgb[pred_mask > 0] = [0, 0, 255]  # 红色血管
    
    # 纯黑背景红色血管图（新增）
    vessel_only = np.zeros_like(image)
    vessel_only[pred_mask > 0] = [0, 0, 255]  # 红色血管，黑色背景
    
    # 三图并排：原图 | 灰度图 | 分割图
    line = np.ones((image.shape[0], 10, 3), dtype=np.uint8) * 128
    result_combined = np.concatenate([image, line, gray_rgb, line, pred_rgb], axis=1)
    
    # 血管高亮叠加图
    overlay = image.copy()
    vessel_pixels = pred_mask > 0
    if vessel_pixels.any():
        overlay[vessel_pixels] = cv2.addWeighted(overlay[vessel_pixels], 0.4, pred_rgb[vessel_pixels], 0.6, 0)
    
    return gray_rgb, result_combined, overlay, vessel_only, compute_vessel_density(pred_mask)

@app.route('/api/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        return jsonify({'message': '用户名和密码不能为空'}), 400
    
    if len(password) < 6:
        return jsonify({'message': '密码长度至少6位'}), 400
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # 检查用户名是否已存在
    cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'message': '用户名已存在'}), 409
    
    # 创建新用户，name 默认使用 username
    hashed_password = generate_password_hash(password)
    cursor.execute('''
        INSERT INTO users (username, password, name, role)
        VALUES (?, ?, ?, ?)
    ''', (username, hashed_password, username, 'doctor'))
    
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'message': '注册成功',
        'user': {
            'id': user_id,
            'username': username,
            'name': username,
            'role': 'doctor'
        }
    }), 201

@app.route('/api/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'message': '请输入用户名和密码'}), 400
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    
    if not user or not check_password_hash(user[2], password):
        return jsonify({'message': '用户名或密码错误'}), 401
    
    token = jwt.encode({
        'user_id': user[0],
        'username': user[1],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm="HS256")
    
    return jsonify({
        'token': token,
        'user': {
            'id': user[0],
            'username': user[1],
            'name': user[3],
            'role': user[4]
        }
    })

@app.route('/api/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """获取个人信息"""
    return jsonify({
        'id': current_user[0],
        'username': current_user[1],
        'name': current_user[3],
        'role': current_user[4],
        'created_at': current_user[5]
    })

@app.route('/api/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """修改个人信息（仅密码）"""
    data = request.get_json()
    old_password = data.get('old_password', '').strip()
    new_password = data.get('new_password', '').strip()
    
    if not old_password or not new_password:
        return jsonify({'message': '请输入原密码和新密码'}), 400
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    if not check_password_hash(current_user[2], old_password):
        conn.close()
        return jsonify({'message': '原密码错误'}), 400
    
    if len(new_password) < 6:
        conn.close()
        return jsonify({'message': '新密码长度至少6位'}), 400
    
    cursor.execute('UPDATE users SET password = ? WHERE id = ?',
                   (generate_password_hash(new_password), current_user[0]))
    conn.commit()
    conn.close()
    
    return jsonify({'message': '密码修改成功'})

@app.route('/api/admin/users', methods=['GET'])
@admin_required
def get_users(current_user):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, name, role, created_at FROM users')
    users = []
    for row in cursor.fetchall():
        users.append({
            'id': row[0],
            'username': row[1],
            'name': row[2],
            'role': row[3],
            'created_at': row[4]
        })
    conn.close()
    return jsonify({'users': users})

@app.route('/api/admin/users', methods=['POST'])
@admin_required
def add_user(current_user):
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    name = data.get('name', '').strip() or username
    role = data.get('role', 'doctor')
    if not username or not password:
        return jsonify({'message': '用户名和密码不能为空'}), 400
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'message': '用户名已存在'}), 400
    cursor.execute('INSERT INTO users (username, password, name, role) VALUES (?, ?, ?, ?)',
                   (username, generate_password_hash(password), name, role))
    conn.commit()
    conn.close()
    return jsonify({'message': '用户添加成功'})

@app.route('/api/admin/users/<int:user_id>', methods=['PUT', 'DELETE'])
@admin_required
def manage_user(current_user, user_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    if request.method == 'DELETE':
        if user_id == current_user[0]:
            conn.close()
            return jsonify({'message': '不能删除自己'}), 400
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
        cursor.execute('DELETE FROM records WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
        return jsonify({'message': '用户删除成功'})
    elif request.method == 'PUT':
        data = request.get_json()
        name = data.get('name', '').strip()
        password = data.get('password', '').strip()
        if name:
            cursor.execute('UPDATE users SET name = ? WHERE id = ?', (name, user_id))
        if password:
            cursor.execute('UPDATE users SET password = ? WHERE id = ?', (generate_password_hash(password), user_id))
        conn.commit()
        conn.close()
        return jsonify({'message': '用户更新成功'})

@app.route('/api/predict', methods=['POST'])
@token_required
def predict(current_user):
    """单张图片预测"""
    if 'image' not in request.files:
        return jsonify({'message': '没有上传图片'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'message': '文件名为空'}), 400

    model_name = request.form.get('model_type', 'unet')
    selected_model = models.get(model_name)
    if selected_model is None:
        return jsonify({'message': f'模型 {model_name} 未就绪，请检查对应的单通道模型权重'}), 503
    
    file_id = str(uuid.uuid4())
    original_filename = f"{file_id}_original.png"
    original_path = os.path.join(app.config['UPLOAD_FOLDER'], original_filename)
    file.save(original_path)
    
    image = cv2.imread(original_path, cv2.IMREAD_COLOR)
    if image is None:
        return jsonify({'message': '无法读取图片'}), 400
        
    # 强制将原图转存为标准 PNG 格式，防止浏览器无法解析 TIF/GIF 等格式
    cv2.imwrite(original_path, image)
    
    orig_h, orig_w = image.shape[:2]
    
    image_resized = cv2.resize(image, (512, 512))
    x_input = np.transpose(image_resized, (2, 0, 1))
    x_input = x_input / 255.0
    x_input = np.expand_dims(x_input, axis=0).astype(np.float32)
    x_input = torch.from_numpy(x_input).to(device)
    
    with torch.no_grad():
        pred = selected_model(x_input)
        pred = torch.sigmoid(pred)
        pred = pred[0].cpu().numpy().squeeze()
        pred_mask_512 = (pred > 0.5).astype(np.uint8) * 255
        
    pred_mask = cv2.resize(pred_mask_512, (orig_w, orig_h), interpolation=cv2.INTER_NEAREST)
    
    # 生成多种结果图
    gray_rgb, result_combined, overlay, vessel_only, vessel_density = generate_result_images(image, pred_mask)
    
    # 无需 Ground Truth 的医学客观指标
    fractal_dim = compute_fractal_dimension(pred_mask)
    vessel_width = compute_vessel_width(pred_mask)
    
    gray_filename = f"{file_id}_gray.png"
    gray_path = os.path.join(app.config['RESULTS_FOLDER'], gray_filename)
    cv2.imwrite(gray_path, gray_rgb)
    
    result_filename = f"{file_id}_result.png"
    result_path = os.path.join(app.config['RESULTS_FOLDER'], result_filename)
    cv2.imwrite(result_path, result_combined)
    
    overlay_filename = f"{file_id}_overlay.png"
    overlay_path = os.path.join(app.config['RESULTS_FOLDER'], overlay_filename)
    cv2.imwrite(overlay_path, overlay)
    
    vessel_only_filename = f"{file_id}_vessel.png"
    vessel_only_path = os.path.join(app.config['RESULTS_FOLDER'], vessel_only_filename)
    cv2.imwrite(vessel_only_path, vessel_only)
    
    # 保存到历史记录
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO records (user_id, original_image, gray_image, result_image, overlay_image, vessel_only_image, vessel_density, fractal_dim, vessel_width)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (current_user[0], original_filename, gray_filename, result_filename, overlay_filename, vessel_only_filename, vessel_density, fractal_dim, vessel_width))
    record_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'record_id': record_id,
        'original_image': f"/uploads/{original_filename}",
        'gray_image': f"/results/{gray_filename}",
        'result_image': f"/results/{result_filename}",
        'overlay_image': f"/results/{overlay_filename}",
        'vessel_only_image': f"/results/{vessel_only_filename}",
        'vessel_density': round(vessel_density, 2),
        'fractal_dim': fractal_dim,
        'vessel_width': vessel_width,
        'message': '预测成功'
    })

@app.route('/api/predict_batch', methods=['POST'])
@token_required
def predict_batch(current_user):
    """批量图片预测"""
    if 'images' not in request.files:
        return jsonify({'message': '没有上传图片'}), 400
    
    files = request.files.getlist('images')
    model_name = request.form.get('model_type', 'unet')
    selected_model = models.get(model_name)
    if selected_model is None:
        return jsonify({'message': f'模型 {model_name} 未就绪，请检查对应的单通道模型权重'}), 503
    
    results = []
    
    for i, file in enumerate(files):
        if file.filename == '':
            continue
        
        file_id = str(uuid.uuid4())
        original_filename = f"{file_id}_original.png"
        original_path = os.path.join(app.config['UPLOAD_FOLDER'], original_filename)
        file.save(original_path)
        
        image = cv2.imread(original_path, cv2.IMREAD_COLOR)
        if image is None:
            continue
            
        # 强制将原图转存为标准 PNG 格式，防止浏览器无法解析 TIF/GIF 等格式
        cv2.imwrite(original_path, image)
        
        orig_h, orig_w = image.shape[:2]
        
        image_resized = cv2.resize(image, (512, 512))
        x_input = np.transpose(image_resized, (2, 0, 1)) / 255.0
        x_input = np.expand_dims(x_input, axis=0).astype(np.float32)
        x_input = torch.from_numpy(x_input).to(device)
        
        with torch.no_grad():
            pred = selected_model(x_input)
            pred = torch.sigmoid(pred)
            pred = pred[0].cpu().numpy().squeeze()
            pred_mask_512 = (pred > 0.5).astype(np.uint8) * 255
            
        pred_mask = cv2.resize(pred_mask_512, (orig_w, orig_h), interpolation=cv2.INTER_NEAREST)
        
        gray_rgb, result_combined, overlay, vessel_only, vessel_density = generate_result_images(image, pred_mask)
        fractal_dim = compute_fractal_dimension(pred_mask)
        vessel_width = compute_vessel_width(pred_mask)
        
        gray_filename = f"{file_id}_gray.png"
        gray_path = os.path.join(app.config['RESULTS_FOLDER'], gray_filename)
        cv2.imwrite(gray_path, gray_rgb)
        
        result_filename = f"{file_id}_result.png"
        result_path = os.path.join(app.config['RESULTS_FOLDER'], result_filename)
        cv2.imwrite(result_path, result_combined)
        
        overlay_filename = f"{file_id}_overlay.png"
        overlay_path = os.path.join(app.config['RESULTS_FOLDER'], overlay_filename)
        cv2.imwrite(overlay_path, overlay)
        
        vessel_only_filename = f"{file_id}_vessel.png"
        vessel_only_path = os.path.join(app.config['RESULTS_FOLDER'], vessel_only_filename)
        cv2.imwrite(vessel_only_path, vessel_only)
        
        # 保存记录
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO records (user_id, original_image, gray_image, result_image, overlay_image, vessel_only_image, vessel_density, fractal_dim, vessel_width)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (current_user[0], original_filename, gray_filename, result_filename, overlay_filename, vessel_only_filename, vessel_density, fractal_dim, vessel_width))
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        results.append({
            'record_id': record_id,
            'original_image': f"/uploads/{original_filename}",
            'gray_image': f"/results/{gray_filename}",
            'result_image': f"/results/{result_filename}",
            'overlay_image': f"/results/{overlay_filename}",
            'vessel_only_image': f"/results/{vessel_only_filename}",
            'vessel_density': round(vessel_density, 2),
            'fractal_dim': fractal_dim,
            'vessel_width': vessel_width,
            'name': file.filename
        })
    
    return jsonify({
        'results': results,
        'count': len(results),
        'message': f'成功处理 {len(results)} 张图片'
    })

@app.route('/api/history', methods=['GET'])
@token_required
def get_history(current_user):
    """获取历史记录"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    offset = (page - 1) * per_page
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM records WHERE user_id = ?', (current_user[0],))
    total = cursor.fetchone()[0]
    
    cursor.execute('''
        SELECT id, original_image, gray_image, result_image, overlay_image, vessel_only_image,
               fractal_dim, vessel_width, vessel_density, created_at
        FROM records
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    ''', (current_user[0], per_page, offset))
    
    records = []
    for row in cursor.fetchall():
        records.append({
            'id': row[0],
            'original_image': f"/uploads/{row[1]}",
            'gray_image': f"/results/{row[2]}" if row[2] else None,
            'result_image': f"/results/{row[3]}",
            'overlay_image': f"/results/{row[4]}" if row[4] else None,
            'vessel_only_image': f"/results/{row[5]}" if row[5] else None,
            'fractal_dim': row[6],
            'vessel_width': row[7],
            'vessel_density': row[8],
            'created_at': row[9]
        })
    
    conn.close()
    
    return jsonify({
        'records': records,
        'total': total,
        'page': page,
        'per_page': per_page
    })

@app.route('/api/record/<int:record_id>', methods=['DELETE'])
@token_required
def delete_record(current_user, record_id):
    """删除历史记录"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM records WHERE id = ? AND user_id = ?', (record_id, current_user[0]))
    record = cursor.fetchone()
    
    if not record:
        conn.close()
        return jsonify({'message': '记录不存在或无权限'}), 404
    
    try:
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], record[2]))
        if record[3]: os.remove(os.path.join(app.config['RESULTS_FOLDER'], record[3]))
        os.remove(os.path.join(app.config['RESULTS_FOLDER'], record[4]))
        if record[5]: os.remove(os.path.join(app.config['RESULTS_FOLDER'], record[5]))
    except:
        pass
    
    cursor.execute('DELETE FROM records WHERE id = ?', (record_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'message': '删除成功'})

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/results/<filename>')
def result_file(filename):
    return send_from_directory(app.config['RESULTS_FOLDER'], filename)

if __name__ == '__main__':
    init_db()
    init_model()
    app.run(host='127.0.0.1', port=5000)
