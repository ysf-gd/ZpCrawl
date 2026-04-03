# -*- coding: utf-8 -*-
"""爬虫配置文件"""
import os
import time


# MONGODB
SYSTEM = dict(
    linux=dict(
        url="mongodb://high:invt@172.16.165.95:27017/HrTalent?retryWrites=true&connectTimeoutMS=10000&authSource=HrTalent&authMechanism=SCRAM-SHA-1",
        database="HrTalent",
        resume_info="candidate",
        position="position",
        crawl_info="crawl_info"
    ),
    win=dict(
        url="mongodb://localhost:27017/",
        database="HrTalent",
        resume_info="candidate",
        position="position",
        crawl_info="crawl_info"
    )
)

# FILE PATH
WIN_PATH = "E:\\code\\resume\\"
LINUX_PATH = "/home/invt/resume_file/json/"

# PLATFORM TAG
LIEPIN_TAG = "_lp_"
BOSS_TAG = "_boss_"
ZHILIAN_TAG = "_zl_"
JOB51_TAG = "_51job_"

# 浏览器渲染
WEBDRIVER = dict(
    driver_path="C:\\Users\\Administrator\\Downloads\\chromedriver_109\\chromedriver.exe",
    debug_address="127.0.0.1:4856",
    browser_type="selenium",
    user="15592159063",
    pwd="lpuse0801"
)

# 报警 企业微信
# 企业微信报警
WECHAT_CORPID = "wx52843945d25519cc"  # 企业ID
WECHAT_CORPSECRET = "3p6uaE9lg_9q9Fpd5KuK-_7GTlhJRKSqDSP-vHrbOEk"  # 应用Secret
WECHAT_AGENTID = 1000089  # 应用Agentid
WECHAT_TOUSER = "76400" # 接收消息的userid
WECHAT_ACCESS_TOKEN_PATH = "access_token.conf"  # 存放access_token的路径
# 时间间隔
WARNING_INTERVAL = 3600  # 相同报警的报警时间间隔，防止刷屏; 0表示不去重
WARNING_LEVEL = "DEBUG"  # 报警级别， DEBUG / INFO / ERROR
WARNING_FAILED_COUNT = 1000  # 任务失败数 超过WARNING_FAILED_COUNT则报警
WARNING_CHECK_TASK_COUNT_INTERVAL = 1200  # 检查已做任务数量的时间间隔，若两次时间间隔之间，任务数无变化则报警

# 日志
LOG_NAME = os.path.basename(os.getcwd())
LOG_PATH = f"{os.path.dirname(os.path.abspath(__file__))}/log/{LOG_NAME}{int(time.time()*1000)}.log"  # log存储路径
LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")  # 日志级别
LOG_COLOR = True  # 是否带有颜色
LOG_IS_WRITE_TO_CONSOLE = True  # 是否打印到控制台
LOG_IS_WRITE_TO_FILE = True  # 是否写文件
LOG_MODE = "w"  # 写文件的模式
LOG_MAX_BYTES = 10 * 1024 * 1024  # 每个日志文件的最大字节数
LOG_BACKUP_COUNT = 6  # 日志文件保留数量
LOG_ENCODING = "utf8"  # 日志文件编码
# 是否详细的打印异常
PRINT_EXCEPTION_DETAILS = True
# 设置不带颜色的日志格式
LOG_FORMAT = "%(threadName)s|%(asctime)s|%(filename)s|%(funcName)s|line:%(lineno)d|%(levelname)s| %(message)s"
# 设置带有颜色的日志格式
os.environ["LOGURU_FORMAT"] = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>line:{line}</cyan> | <level>{message}</level>"
)
OTHERS_LOG_LEVAL = "ERROR"  # 第三方库的log等级
