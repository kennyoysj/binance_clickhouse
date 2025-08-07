# Superset specific config
ROW_LIMIT = 5000

# Flask App Builder configuration
# Your App secret key will be used for securely signing the session cookie
# and encrypting sensitive information on the database
# Make sure you are changing this key for your deployment with a strong key.
# Alternatively you can set it with `SUPERSET_SECRET_KEY` environment variable.
# You MUST set this for production environments or the server will refuse
# to start and you will see an error in the logs accordingly.
# Superset 在启动时检测到你正在使用默认的 SECRET_KEY，这是不安全的。为了继续，必须为 Superset 配置一个自定义的 SECRET_KEY。你可以通过创建和修改 superset_config.py 文件来设置它。
# 你可以通过以下命令创建 superset_config.py 文件：
# openssl rand -base64 42
# 将输出的字符串添加到 superset_config.py 文件 SECRET_KEY 中，如下所示：
SECRET_KEY = "yHVvWmeNYwBjIhtC6aNDnpLl8hY/Z2gBqqaOJFDWioULGs7sK9dbEE6S"

# The SQLAlchemy connection string to your database backend
# This connection defines the path to the database that stores your
# superset metadata (slices, connections, tables, dashboards, ...).
# Note that the connection information to connect to the datasources
# you want to explore are managed directly in the web UI
# The check_same_thread=false property ensures the sqlite client does not attempt
# to enforce single-threaded access, which may be problematic in some edge cases

import os

# 获取当前脚本文件的目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# 构建相对于用户主目录的 SQLite 数据库路径
DB_PATH = os.path.abspath(os.path.join(SCRIPT_DIR, ".superset", "quantguard.db"))
SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}?check_same_thread=false"
print(f"SQLite database path: {DB_PATH}")
PREVENT_UNSAFE_DB_CONNECTIONS = False
