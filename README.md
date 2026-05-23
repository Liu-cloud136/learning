# Personalized Learning System

一个基于AI的个性化学习系统，使用FastAPI后端和Vue.js前端构建。

## 项目结构

```
jz\task1
├── backend/              # FastAPI后端
│   ├── main.py          # 主应用入口
│   ├── models.py        # 数据模型
│   ├── database.py     # 数据库配置
│   ├── auth.py         # 认证模块
│   ├── ai_service.py   # AI服务
│   ├── config.py       # 配置文件
│   ├── requirements.txt # Python依赖
│   └── venv/           # Python虚拟环境
├── frontend/            # Vue.js前端
│   ├── src/
│   │   ├── views/      # 页面组件
│   │   ├── utils/      # 工具函数
│   │   ├── router/    # 路由配置
│   │   ├── App.vue    # 根组件
│   │   └── main.js    # 入口文件
│   ├── package.json   # Node.js依赖
│   └── vite.config.js # Vite配置
├── setup.sh           # 环境设置脚本
└── start.sh           # 启动脚本
```

## 技术栈

### 后端
- FastAPI - Web框架
- SQLAlchemy - ORM
- SQLite - 数据库
- Python-JOSE - JWT认证
- Passlib - 密码加密

### 前端
- Vue.js 3 - 框架
- Vue Router - 路由
- Axios - HTTP客户端
- Element Plus - UI组件库
- Vite - 构建工具

## 功能特性

- 用户认证与权限管理（管理员/教师/学生）
- 知识点管理
- 诊断考试
- AI生成题目
- 薄弱点追踪
- 个性化学习推荐

## 快速开始

### 后端启动

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

或使用项目脚本：

```bash
./setup.sh   # 安装依赖
./start.sh  # 启动项目
```

## 默认账户

| 用户名   | 密码        | 角色     |
|---------|------------|---------|
| admin   | admin123   | admin   |
| teacher | teacher123 | teacher |
| student | student123 | student |

## API文档

启动后端服务后，访问 http://localhost:8000/docs 查看API文档。

## 环境要求

- Python 3.11+
- Node.js 18+
- npm 9+